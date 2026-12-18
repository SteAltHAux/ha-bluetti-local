"""Diagnostics intentionally omit credentials, serials, addresses and topics."""
from homeassistant.components.diagnostics import async_redact_data

from .const import SUPPORTED_MODELS


async def async_get_config_entry_diagnostics(hass, entry):
    obs = entry.runtime_data.device.discovery.observations.get("reported_model")
    model = obs.value if obs and obs.value else " / ".join(SUPPORTED_MODELS)
    return {
        "integration_version": "0.4.1",
        "model": model,
        "connection": "wifi_local",
        "config": async_redact_data({**entry.data, **entry.options},
                                    {"serial", "device_ip", "listen_host", "name", "interface"}),
        "receiver": entry.runtime_data.receiver.diagnostics,
        "network": entry.runtime_data.router.diagnostics if entry.runtime_data.router else {"mode": ({**entry.data,**entry.options}).get('network_mode','manual')},
    }
