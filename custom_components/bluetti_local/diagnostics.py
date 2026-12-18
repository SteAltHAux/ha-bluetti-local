"""Diagnostics intentionally omit credentials, serials, addresses and topics."""
from homeassistant.components.diagnostics import async_redact_data
from homeassistant.loader import async_get_integration

from .const import DOMAIN


async def async_get_config_entry_diagnostics(hass, entry):
    integration = await async_get_integration(hass, DOMAIN)
    return {
        "integration_version": str(integration.version),
        "model": entry.runtime_data.device.model,
        "connection": "wifi_local",
        "config": async_redact_data({**entry.data, **entry.options},
                                    {"serial", "device_ip", "listen_host", "name", "interface"}),
        "receiver": entry.runtime_data.receiver.diagnostics,
        "network": entry.runtime_data.router.diagnostics if entry.runtime_data.router else {"mode": ({**entry.data,**entry.options}).get('network_mode','manual')},
    }
