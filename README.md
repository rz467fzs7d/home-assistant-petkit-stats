# Petkit Litter Statistics

An optional, read-only companion for Jezza34000's Petkit integration and
Home Assistant Device Cards. It reuses the existing coordinator: no credentials,
second cloud login, network polling, device commands, or third-party source patches.

Install as a HACS custom **Integration** repository, then add **Petkit Litter
Statistics** in Devices & Services and select the already configured litter box.
The Today visits sensor attaches to the same physical device. Its allowlisted
attributes expose `date`, `source_date`, `time_zone`, `total`, `unidentified`,
`pets` (ID, name, count), and `complete`. No device keys, account data, or raw
diagnostics are exposed to dashboard cards. Requires Petkit's `device_stats`
format, currently used by Pura X / Pura MAX / MAX 2 (T3/T4).

When the existing coordinator also includes `device_records`, the
`visit_records` attribute exposes a compact, allowlisted batch for native
calendar automations: timestamp, pet identity, measured weight and duration.
Unidentified visits are included. The batch is excluded from Recorder; no
credentials, camera media, or raw diagnostic payloads are exposed.

Counts use the source integration's timezone. All registered pets are included,
including zero-count pets when the source's current-day statistics are complete.
Nonpositive/unresolved IDs are unidentified. Counts must reconcile with the
reported total. Missing/inconsistent/stale statistics show unknown, not invented
zeroes; a clock callback invalidates yesterday's totals at local midnight.
The adapter reconnects its listener if the upstream config entry reloads.

Run `python -m pytest tests` for pure summary tests. The integration's native
config flow, device attachment, availability and live attributes must also be
verified in HA; unit tests alone do not prove deployment.

License: MIT.
