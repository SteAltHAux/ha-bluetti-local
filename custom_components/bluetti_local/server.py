"""Local EL30V2/PR30V2 data receiver with optional cloud MITM bridge."""
from __future__ import annotations

import asyncio
from contextlib import suppress
from datetime import timedelta
import logging
import socket

from homeassistant.helpers import device_registry as dr
from homeassistant.helpers.event import async_track_time_interval
from homeassistant.core import callback

from .models import BluettiDevice
from .protocol import Protocol, MAX_PACKET
from .local_dns import LocalDNS, BROKER_ROUTING_ADDRESS
from .const import DEFAULT_DNS_PORT, DOMAIN, STALE_SECONDS

_LOGGER = logging.getLogger(__name__)
SAMPLE_TIMEOUT_SECONDS = STALE_SECONDS


def _enable_tcp_nodelay(writer: asyncio.StreamWriter | None) -> None:
    if writer is None:
        return
    sock = writer.get_extra_info("socket")
    if sock is not None:
        with suppress(OSError):
            sock.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)


class LocalReceiver:
    def __init__(self, hass, device: BluettiDevice, listen_host: str, port: int, device_ip: str, dns_port: int = DEFAULT_DNS_PORT, *, direct_dns=False, external_dns=False, cloud_proxy=False):
        self.hass = hass
        self.device = device
        self.listen_host = listen_host
        self.port = port
        self.device_ip = device_ip
        self._server = None
        self._writer = None
        self._tasks = set()
        self._remove_freshness_check = None
        self._stopping = False
        self.rejected_connections = 0
        self.protocol_errors = 0
        self.telemetry_reconnects = 0
        self.cloud_proxy = bool(cloud_proxy)
        self.cloud_connected = False
        self.cloud_connects = 0
        self.cloud_disconnects = 0
        self.cloud_tx_bytes = 0
        self.cloud_rx_bytes = 0
        self.cloud_external_requests = 0
        self._last_cloud_external_time = None
        self.last_cloud_error = None
        self.dns = None if external_dns else LocalDNS(listen_host, dns_port, device_ip, listen_host if direct_dns else BROKER_ROUTING_ADDRESS)
        self.direct_dns = direct_dns

    async def start(self):
        self._server = await asyncio.start_server(
            self._client, self.listen_host, self.port, limit=MAX_PACKET
        )
        try:
            if self.dns:
                await self.dns.start()
        except Exception:
            self._server.close()
            await self._server.wait_closed()
            self._server = None
            raise
        # A five-second local check changes state only at the freshness boundary.
        # It sends no traffic to the UPS and does not poll the network.
        self._remove_freshness_check = async_track_time_interval(
            self.hass, self._check_freshness, timedelta(seconds=5)
        )

    @callback
    def _check_freshness(self, now):
        """Publish availability from the Home Assistant event loop."""
        self.device.check_freshness()

    @callback
    def _on_model_detected(self, model: str) -> None:
        if self.device.model == model:
            return
        self.device.model = model
        registry = dr.async_get(self.hass)
        device_entry = registry.async_get_device(identifiers={(DOMAIN, self.device.device_id)})
        if device_entry is not None:
            registry.async_update_device(device_entry.id, model=model)

    async def stop(self):
        self._stopping = True
        if self.dns:
            await self.dns.stop()
        if self._remove_freshness_check:
            self._remove_freshness_check()
            self._remove_freshness_check = None
        if self._server:
            self._server.close()
        if self._writer:
            self._writer.close()
        tasks = tuple(self._tasks)
        for task in tasks:
            task.cancel()
        if tasks:
            await asyncio.gather(*tasks, return_exceptions=True)
        if self._server:
            # Python 3.13+ waits for accepted transports too: close clients
            # before waiting, otherwise a live UPS can stall reload/shutdown.
            await self._server.wait_closed()
            self._server = None
        self.device.disconnect()

    async def _client(self, reader, writer):
        peer = writer.get_extra_info("peername")
        if self._stopping or not peer or peer[0] != self.device_ip:
            self.rejected_connections += 1
            writer.close()
            with suppress(OSError, TimeoutError):
                await asyncio.wait_for(writer.wait_closed(), 2)
            return
        _enable_tcp_nodelay(writer)
        task = asyncio.current_task()
        # After a Wi-Fi drop the UPS can open a new socket while the old TCP
        # session still appears alive. Accept its replacement immediately;
        # an old handler must not invalidate a newer session on exit.
        if self._writer is not None:
            self._writer.close()
            for previous in tuple(self._tasks):
                previous.cancel()
            self.device.disconnect()
        self._tasks.add(task)
        self._writer = writer
        write_lock = asyncio.Lock()
        protocol = Protocol(self.device.accept_sample, expected_serial=self.device.sn,
                            on_output_status=self.device.accept_output_status,
                            on_report=self.device.discovery.receive,
                            on_model=self._on_model_detected)
        handshake_deadline = asyncio.get_running_loop().time() + 15
        sample_deadline = asyncio.get_running_loop().time() + SAMPLE_TIMEOUT_SECONDS
        cloud_reader = None
        cloud_writer = None
        cloud_task = None
        last_cloud_attempt = 0.0

        async def _write_ups(payload: bytes) -> None:
            async with write_lock:
                writer.write(payload)
                await asyncio.wait_for(writer.drain(), 5)

        async def _cloud_to_ups(c_reader, c_writer):
            nonlocal cloud_reader, cloud_writer
            try:
                while not self._stopping:
                    cloud_data = await c_reader.read(4096)
                    if not cloud_data:
                        self.last_cloud_error = "cloud_eof"
                        _LOGGER.debug("MITM bridge: cloud closed connection (EOF)")
                        break
                    self.cloud_rx_bytes += len(cloud_data)
                    if (cloud_data[0] >> 4) == 3:
                        self.cloud_external_requests += 1
                        self._last_cloud_external_time = asyncio.get_running_loop().time()
                        self.device.record_cloud_external_request()
                    await _write_ups(cloud_data)

            except asyncio.CancelledError:
                raise
            except (OSError, TimeoutError) as err:
                self.last_cloud_error = f"rx_err:{type(err).__name__}"
                _LOGGER.debug("MITM bridge: cloud read error: %s", err)
            finally:
                self.cloud_connected = False
                self.cloud_disconnects += 1
                if cloud_writer is c_writer:
                    cloud_reader = None
                    cloud_writer = None
                if not c_writer.is_closing():
                    c_writer.close()

        async def _ensure_cloud():
            nonlocal cloud_reader, cloud_writer, cloud_task, last_cloud_attempt
            if not self.cloud_proxy:
                return False
            if cloud_writer is not None and not cloud_writer.is_closing():
                return True
            now = asyncio.get_running_loop().time()
            if now - last_cloud_attempt < 10.0:
                return False
            last_cloud_attempt = now
            try:
                c_reader, c_writer = await asyncio.wait_for(
                    asyncio.open_connection(BROKER_ROUTING_ADDRESS, self.port), 5
                )
                _enable_tcp_nodelay(c_writer)
                cloud_reader, cloud_writer = c_reader, c_writer
                self.cloud_connected = True
                self.cloud_connects += 1
                self.last_cloud_error = None
                _LOGGER.debug("MITM bridge connected to Bluetti cloud broker")
                cloud_task = asyncio.create_task(_cloud_to_ups(c_reader, c_writer))
                return True
            except (OSError, TimeoutError) as err:
                self.cloud_connected = False
                self.last_cloud_error = f"connect_err:{type(err).__name__}"
                _LOGGER.debug("MITM bridge cloud connect failed: %s", err)
                return False

        await _ensure_cloud()

        try:
            while not self._stopping:
                # MQTT keepalives or incomplete/duplicate reports must not keep
                # a stalled telemetry socket open indefinitely. Close only the
                # data session so the UPS can perform its normal reconnect.
                timeout = sample_deadline - asyncio.get_running_loop().time()
                if timeout <= 0:
                    self.telemetry_reconnects += 1
                    break
                if not protocol.model_seen:
                    timeout = min(timeout, handshake_deadline - asyncio.get_running_loop().time())
                    if timeout <= 0:
                        raise TimeoutError
                samples_before = self.device.valid_samples
                data = await asyncio.wait_for(reader.read(4096), timeout)
                if not data:
                    break

                local_responses = list(protocol.feed(data))
                if self.device.valid_samples > samples_before:
                    sample_deadline = asyncio.get_running_loop().time() + SAMPLE_TIMEOUT_SECONDS

                if await _ensure_cloud() and cloud_writer is not None:
                    try:
                        cloud_writer.write(data)
                        await asyncio.wait_for(cloud_writer.drain(), 5)
                        self.cloud_tx_bytes += len(data)
                    except (OSError, TimeoutError) as err:
                        self.last_cloud_error = f"tx_err:{type(err).__name__}"
                        self.cloud_connected = False
                        cloud_writer.close()
                        cloud_writer = None
                        for response in local_responses:
                            await _write_ups(response)
                else:
                    for response in local_responses:
                        await _write_ups(response)
        except asyncio.CancelledError:
            raise
        except (ValueError, OSError, EOFError, TimeoutError):
            # MQTT CONNECT contains credentials. Never log payloads, exceptions
            # containing packet contents, identities or topics, even at DEBUG.
            self.protocol_errors += 1
            if asyncio.get_running_loop().time() >= sample_deadline:
                self.telemetry_reconnects += 1
            _LOGGER.debug("Local UPS data connection ended; waiting for reconnection")
        finally:
            self.cloud_connected = False
            if cloud_task is not None:
                cloud_task.cancel()
                with suppress(asyncio.CancelledError):
                    await cloud_task
            if cloud_writer is not None:
                cloud_writer.close()
                with suppress(OSError, TimeoutError):
                    await asyncio.wait_for(cloud_writer.wait_closed(), 2)
            if self._writer is writer:
                self._writer = None
                self.device.disconnect()
            self._tasks.discard(task)
            writer.close()
            with suppress(OSError, TimeoutError):
                await asyncio.wait_for(writer.wait_closed(), 2)

    @property
    def diagnostics(self):
        return {
            "listening": self._server is not None,
            "transport_connected": self._writer is not None,
            "cloud_proxy_enabled": self.cloud_proxy,
            "cloud_connected": self.cloud_connected,
            "cloud_connects": self.cloud_connects,
            "cloud_disconnects": self.cloud_disconnects,
            "cloud_tx_bytes": self.cloud_tx_bytes,
            "cloud_rx_bytes": self.cloud_rx_bytes,
            "cloud_external_requests": self.cloud_external_requests,
            "last_cloud_external_request_age_s": (
                round(asyncio.get_running_loop().time() - self._last_cloud_external_time, 1)
                if self._last_cloud_external_time is not None
                else None
            ),
            "last_cloud_error": self.last_cloud_error,
            "fresh_sample_available": self.device.online,
            "valid_samples": self.device.valid_samples,
            "protocol_errors": self.protocol_errors,
            "telemetry_reconnects": self.telemetry_reconnects,
            "valid_output_status_samples": self.device.valid_output_samples,
            "fresh_output_status_available": self.device.outputs_online,
            "rejected_connections": self.rejected_connections,
            "read_only": not self.cloud_proxy,
            "discovery": self.device.discovery.diagnostics,
            "local_dns_answers": self.dns.answers if self.dns else 0,
            "dns_source": "builtin" if self.dns else "external",
            "dns_answer_mode": "receiver_address" if self.direct_dns else "router_redirect",
        }