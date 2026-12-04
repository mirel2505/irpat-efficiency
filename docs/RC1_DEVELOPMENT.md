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


## Increment 2 — relative balance before supply-temperature correction

Manual directional flow advice is based on relative room deviations within the
shared source group, not on whether each room is already above/below its
absolute target. Supply review requires 24 hours of synchronized observations:
at least 11 of 12 five-minute slots per hour, every observed room residual
within ±0.3°C, and a consistent absolute error in every hourly mean.
The older 48-hour hydraulic evidence and adjustment settling safeguards remain;
a confirmed isolated adjustment retains its separate effect-evaluation period.
Effect learning now evaluates improvement relative to the other rooms.
Quantitative trial headroom uses relative deviation. Old saved reviews are not
rewritten; incompatible recomputed evidence needs new validation.

## Increment 3 — persistent intelligence journal and Romanian-first panel

Samples of configured room temperatures, telemetry, mapped source modes,
derived source metrics and the manual hydraulic journal are summarized hourly
even with the browser closed. Completed hours remain for 90 days; 24 h, 7 d,
30 d and retained-period summaries distinguish missing hours and configuration
epochs. Recommendations are grouped by room/zone, direction and epoch, not
duplicated as independent decisions. All recorded manual flow snapshots can
be compared with the latest manual observation. An observation does not prove
that a valve was adjusted; the explicit intervention marker is authoritative.
The pending hour is stored separately so a reload can recover observed slots
without duplicating a committed report. Historical hours before installation
are not invented. Existing HA energy ledgers remain authoritative; an hourly
counter reading is an index, not an hourly consumption total.

The THERMELYVO custom panel defaults to Romanian even when HA uses English,
with a browser-local language toggle. Native HA configuration dialogs still
follow HA's language preference. The journal's new API is administrator-only;
HA Control does not yet expose it. No device writes, new automatic controls,
publication, or migration of the live installation.


## Increment 4 — after 24 hours, explain pending adjustment protection

The source-level directional candidate uses 24 hours of synchronized
relative balance and consistent hourly common error outside ±0.3°C, even
if one room is already within its absolute tolerance. A candidate is visible
after 24 h, but an active hydraulic trial is separately marked pending
(48 h settling plus 24 h observation), so it does not become an unqualified
instruction to change the supply before evaluating the earlier trial.
Changed normalized flow distribution in a subsequent ordinary manual
observation (at least 0.05 L/min) resets evidence conservatively; it is not
proof of physical valve manipulation. No unconfirmed change is used as
a successful training example. The report UI now exposes period telemetry
statistics, distinct evaluated effects, and candidate/pending directions.
Dedicated native tests verify partial-hour recovery, committed-report reload
and administrator boundary. Dedicated Chromium tests exercise the journal and
Romanian default with HA configured in English.


## Final audit — common guard, historical review compatibility, report cutoff

Home and Expert share the same pending-hydraulic-adjustment guard across
coupled zones; an Expert offset cannot contradict the current common-error
direction. A new review of the same snapshot is allowed when changing from
the previous absolute-error criterion to the relative-error criterion.
Legacy reviews are preserved, not silently rewritten or counted as relative
training examples. Hourly analysis is evaluated as of the completed hour
boundary, excluding subsequent manual observations and reviews. Sampling
uses a single timestamp for history and the hourly collector, with distinct
configuration epochs even after returning to an earlier topology.
Remaining limitations: no arbitrary source parameters beyond the configured
telemetry roles, no independent hourly fuel/electricity delta ledger (counter
statistics are indices; existing energy ledger remains authoritative), no
retroactive intelligence report creation, and no direct HA Control access.
