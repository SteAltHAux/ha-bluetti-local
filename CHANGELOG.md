# Changelog

## [0.5.1-fork.1] - 2026-12-21 (Community Fork by @SteAltHAux)

Based on original **v0.5.1** (`citroale90/ha-bluetti-local`), which already integrated `PR30V2` support, the optional cloud proxy architecture, and Ukrainian localization from PR [#3](https://github.com/citroale90/ha-bluetti-local/pull/3).

### Fixed
- Hides empty cloud attributes until data is received, preventing invalid `1970` timestamps.

### Added & Changed
- **Progressive Cloud Watchdog**:
  - Fully optional. Disabled by default.
  - Configure a comma-separated reconnect backoff sequence in minutes (e.g. `0.1, 0.5, 1, 2, 5, 15, 60`). Minimum value is `0.05` (3s). Disabled when empty or `0`.
  - Repeats the last interval from the sequence until the connection is restored.
  - On cloud disconnect, restarts the local station connection so the battery reconnects and re-authenticates.
  - Resets the retry counter after successful connection.
  - Rejects invalid inputs.
  - Updated watchdog settings apply on the fly without dropping an active session.
- **Faster & Safer Cloud Bridge** *(restored from `0.4.2-fork.1`)*:
  - Disabled packet buffering (`TCP_NODELAY`) on local and cloud sockets for instant command and telemetry delivery.
  - Added write locking to prevent concurrent socket conflicts.
- **Cloud Proxy Sensor** *(diagnostic entity)*:
  - Disabled by default.
  - Replaces `last_cloud_external_request` from `0.4.2-fork.1`.
  - Reports the same proxy states as the `cloud_proxy_state` attribute in the original integration.
  - Updates immediately on proxy state changes (delay removed).
  - Exposes the remote server address, round-trip server ping (in ms), and last cloud publication time in attributes.
  - Debounces last cloud publication updates (`3s`, restored from `0.4.2-fork.1`) to avoid UI flooding during active mobile app usage.
  - Excludes fast-changing attributes (server ping and last publication) from recorder writes to keep history compact.
  - Keeps `Last valid reading` clean and strictly local, without extra cloud attributes.

### Updated
- Ukrainian documentation (`README.uk.md`).
- Ukrainian, English, and Italian translations for Watchdog and `Cloud Proxy Sensor`.

## 0.5.1 — 2026-12-18 (preview)

- Add opt-in compact history. Keep packet metadata on diagnostics and suppress repeated identical measurement events without reconnecting the station.
- Retain the current proxy setting, entity IDs and independent field expiration.

## 0.5.0 — 2026-12-18 (preview)

- Keep Wi-Fi readings local by default. Add an optional per-station app proxy with separate consent for data transmission and remote control. Traffic to BLUETTI uses TCP 18760 without TLS.
- Continue local decoding if the broker is unreachable, silent or disconnected. Never reconnect the broker halfway through a station session.
- Support PR30V2 and EL30V2, reject inconsistent models, preserve existing entity IDs and use entry-scoped Home Assistant device lookup.
- Add the US hostname to local DNS, Ukrainian translations and actual integration version in diagnostics.
- Thanks to [stone-rob in #2](https://github.com/citroale90/ha-bluetti-local/pull/2) for the US hostname and [SteAltHAux in #3](https://github.com/citroale90/ha-bluetti-local/pull/3) for the PR30V2 report, app proxy proposal and Ukrainian translation adapted here.

## [0.4.2-fork.1] - 2026-12-18 (Community Fork by @SteAltHAux)

### Added
- **Multi-Model Support (`EL30V2` & `PR30V2`)**: Automatic model detection from MQTT prelude and `SUB`/`PUB` topics with live Home Assistant device registry updates (`device_registry.async_update_device`), while preserving `MODEL = "EL30V2"` for upstream compatibility.
- **Optional Transparent Cloud MITM Bridge (`cloud_proxy`)**: Configurable boolean option (`false` by default) in both initial setup and integration options. When enabled, proxies station traffic to the BLUETTI cloud broker (`BROKER_ROUTING_ADDRESS:18760`) with thread-safe forwarding and automatic local fallback, enabling simultaneous Home Assistant monitoring and official mobile app access.
- **External Cloud Request Sensor (`last_cloud_external_request`)**: Diagnostic timestamp sensor (`SensorDeviceClass.TIMESTAMP`) recording incoming cloud `PUBLISH` packets with a `3.0s` debounce window.
- **Extended Bridge Diagnostics**: Added `cloud_proxy_enabled`, `cloud_connected`, `cloud_connects`, `cloud_disconnects`, `cloud_tx_bytes`, `cloud_rx_bytes`, `cloud_external_requests`, `last_cloud_external_request_age_s`, and `last_cloud_error` to receiver diagnostics.
- **Documentation**: Added trilingual fork overview (`README.md` in Ukrainian, English, and Italian) with a *Use at your own risk* disclaimer, preserved Italian upstream docs as `README.it.md`, and added Ukrainian translation `README.uk.md`.

## 0.4.2 - 2026-12-16 (preview)

- Handle the low-byte rollover of EL30V2 0x01xx report cycles for numeric telemetry, AC/DC indicators and discovered fields.
- Keep the 90-second freshness rule and reject duplicate, late, mixed and ambiguous reports.
- Add regression tests for two consecutive rollovers, lost packets and delayed fragments.

## 0.4.1 — 2026-11-03 (preview)

- Localize all 23 entity names in English and Italian using Home Assistant's translation catalogs.
- Preserve existing entity IDs, user names, and charging mode state values.

## 0.4.0 — 2026-11-03 (preview)

- Discover all 19 known readable EL30V2 fields from fresh reports, for up to 23 entities including totals and diagnostics.
- Discover new fields after setup and restore known entities through the Home Assistant registry.
- Track freshness per field and count service messages separately from malformed reports.

## 0.3.1 — 2026-11-03 (preview)

- Restore read-only AC/DC enabled indicators from explicit registers 2011/2012. Zero watts does not imply an output is disabled.
- Separate status freshness, CRC/cycle validation and reconnect invalidation; output reports never renew numeric or watchdog freshness.
- Retain all existing numeric entity identifiers and automatic networking behavior. No control commands added.
- 95 isolated tests; five recorded frames compared with the existing BLE decoder, plus all four synthetic on/off combinations. Physical output switching was not performed.

## 0.3.0 — 2026-11-03 (preview)

- Close accepted MQTT/DNS clients before waiting for listeners, preventing reload/shutdown stalls with an active connection.
- Direct DNS mode for a separate HA host, using an existing resolver or an UPS-only built-in DNS listener on port 53.
- Guided DNS setup without router privileges; MQTT remains embedded in the integration.
- No additional Internet filter or permanent firewall/DNS changes.
- Runtime-only lifecycle: stop/reload/disable/remove cleans up routing tables, with serialized removal and cancellation handling. No startup rules or external runtime service.
- 82 isolated tests and real kernel tests of separate-host DNS/MQTT and scoped router redirects; physical-device Direct DNS validation remains pending.


## 0.2.1 — 2026-11-03 (preview)

- Explicit Home Assistant stop cleanup also covers setup cancelled before its background verification starts.
- Direct cancellation rolls back newly created, unverified rules. Confirmed rules still survive a full Home Assistant restart.
- 75 isolated tests, including actual Home Assistant stop-event handling.


## 0.2.0 — 2026-11-03 (preview)

- Optional automatic network setup inside the integration for a supported Linux router.
- Native configuration/options flow with capability checks, interface selection and explicit scope confirmation.
- Embedded nfnetlink routing: no external helper, command, service, broker or new package.
- Dedicated, owned UPS-only rules with atomic creation, idempotence, ownership checks and removal.
- Verification of two new reports, rollback of unverified changes and scoped data-connection recovery.
- Native 30-second rule reconciliation and redacted routing diagnostics.
- Close and reconnect stale data sessions even when MQTT keepalives continue; valid new reports renew the deadline.
- Existing entries retain Manual mode and unchanged telemetry identifiers.
- 73 isolated tests plus real synthetic DNS/MQTT routing checks in isolated Linux namespaces.
- Live automatic-mode migration verified after removal of the previous manual rules and integration reload; existing monitoring entity identifiers retained.


## 0.1.1 — 2026-11-03 (preview)

First public preview for EL30V2 with IoT firmware 8024.14.

- Read-only local MQTT telemetry, CRC validation and coherent report cycles.
- Eight measurement sensors, last-valid-sample timestamp and connection sensor.
- Freshness expiry and reconnect handling, including replacement of half-open sockets.
- Local UDP/TCP DNS for the bootstrap gateway and observed European broker names.
- Vendor bootstrap timestamp format, independently checked with a synthetic identifier.
- Separate integration domain, Italian/English configuration strings and bundled brand icons.
- HACS custom-repository metadata, setup instructions and reproducible isolated tests.

Validated with Home Assistant 2026.10.4: 53 isolated integration tests and real readings after restart and config-entry reload. Other device models, firmware versions, regions and long-term operation remain unverified.
