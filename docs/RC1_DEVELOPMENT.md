# RC1 development

Separate branch from public Beta 4 (394eea4). No RC release or live HA modifications.

## Increment 1 — native support diagnostics

Home Assistant configuration-entry diagnostics exports only fixed aggregate
counts, known sensor statuses, component presence, saved sample counts,
configuration-match and storage-health indicators, plus the integration version.
No entity IDs, entry IDs, room names, addresses, temperatures, timestamps,
credentials, hashes, notes or raw energy readings. No external transmission.
The enclosing HA diagnostics file may contain HA's own metadata; review before sharing.
No new public endpoint, no additional permissions and no device commands.
Tests cover the aggregate allowlist and the native callback in isolated Core.
Core 2026.12.0b3 was observed loading the public Beta 4 on the owner's system;
the matching isolated test harness still needs verification before adding a
third pinned compatibility matrix entry. No claim of full live panel validation.
