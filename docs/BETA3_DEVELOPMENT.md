# Beta 3 development

Development branch only. Beta 2 remains the public release.

## Increment 1 – truthful version and daily energy
- The admin overview reports the installed manifest version, read once at panel registration; the header no longer hardcodes a version.
- Expert electricity history includes an expandable 14-local-calendar-day bar series from the existing committed energy ledger. No new store, interpolation, or migration. Zero consumption differs from missing data; partial coverage is visible. Shared meters and old meter segments are not combined.
- Today's coverage is against elapsed time, not 24 hours. Costs remain at current tariff; daily bars show observed kWh, not extrapolated daily totals.
- Separate adjacent metric captions to avoid concatenation on small screens.

Further planned: room temperature charts, defrost loss/recovery, matched energy coverage and hybrid diagnostics. No hardware commands. All results remain provisional until CI and real-installation validation.

## Increment 2 – optional manual consumption and expense ledger
Electricity (kWh), natural gas (kWh, m³), LPG (kWh, m³, L, kg). Enter quantity,
total cost (RON/EUR), or both, on any past/current date, with optional consumption
period and note. Purchase/refill is separate from consumption; no automatic
unit/currency conversion, daily interpolation, sensor aggregation or COP use.
Add/edit/delete with explicit confirmation of deletion and optimistic revision
checking. Exact duplicates rejected. Overlapping bills remain the user's
responsibility; totals are grouped by entry date and never prorated. Stored in
existing report store as an optional field; JSON and CSV export included.
No smart meter or daily recording required. Limit: 5,000 records.

## Increment 3 – hybrid accounting and HA meters
Manual records may reference a specific heat source or remain unassigned; old
records remain valid. Filter by source and month. Electric HA meters use the
existing source sensor binding. Gas/LPG can use either the existing calibrated
fuel meter or a raw cumulative HA meter (kWh, m³, L, kg as appropriate) without
tariff or calorific value. Raw observations use isolated signature segments in
the existing fuel ledger, never treated as kWh unless explicitly in that unit.
No automatic combining of manual/automatic totals, no inference across gaps,
no assignment of a shared meter to two sources. Configuration changes may
restart the thermal analysis epoch. Raw meters must report frequently enough for
the existing five-minute sampling policy (fresh within 60 seconds); sparse
counters may show low coverage. No recorder backfill yet.

## Increment 4 – slow raw fuel counters
For raw gas/LPG counters only, use a separate report-dated delta segment. Keep
the last accepted report in memory across unchanged polls for up to 24 h; accept
new reports only within 5 minutes of their timestamp. Discard gaps over 24 h,
resets, invalid readings and restart boundaries. Attribute a delta to the closing
report's local date, with an explicit cross-midnight count; no interpolation,
calendar coverage or COP. The previously experimental strict raw segment remains
separate. Electricity and calibrated fuel keep existing strict sampling. Polling
cannot detect transient resets or outages between polls; no historical backfill.

## Increment 5 – room temperature charts
Lazy, administrator-only room chart endpoint with revision check. Select 24/48/72
hours or seven days. Five-minute completed slots, current configuration epoch
only; no gap filling. Current target is a reference line, not reconstructed past
targets. Separate indoor/outdoor scales avoid flattening indoor fluctuations.
Coverage and min/max displayed; timestamps use browser timezone. No new storage,
no change to retention or sampling, no HA Recorder backfill.

## Increment 6 – defrost thermal loss and observed supply recovery
Keep legacy defrost history and persist completed cycles immediately. Integrate
the negative part of signed thermal power by linear interpolation at sampled
endpoints, only with explicitly confirmed signed source sensor and compatible
power boundary. Missing data invalidates the loss; electrical counter energy
remains independent. Observe supply recovery relative to the last off sample
before defrost (within 0.3°C, up to 60 minutes), stopping on invalid data,
next defrost, restart or configuration change. Recovery electricity is observed
counter consumption, not excess consumption. Other heat sources can affect
supply recovery; no causal claims or whole-house energy recovery claim.
Recovery amendments persist transactionally by event ID. Today's metrics group
cycles by local end date, showing measurement counts; no missing data as zero.

## Increment 7 – hybrid cost scenario calculator
A read-only calculator for a configured heat pump and gas/LPG boiler sharing
a heating zone. Explicit common currency, electricity tariff, COP, fuel
tariff/unit, calorific conversion, consistent HHV/LHV efficiency and auxiliary
electricity assumption. Outputs variable cost per useful kWh and break-even
COP. No automatic tariff inference, FX, thermostat changes or outdoor switching
temperature. Scenario inputs are transient and separate from bills and observed
meter energy. Auxiliary electricity uses the declared common electricity tariff.

## Increment 8 – compact dashboard navigation
Four mutually exclusive pages: Home (comfort, recommendations, rooms and
temperature charts), Circuits (distributors and manual observations), Energy
(meter history, bills, hybrid scenario), Analysis (equipment readings,
defrost, operating modes). Expert adds reference profiles, thermal review,
weather/inertia, building reports and export. Preserve the active page through
refresh and setup; only render the selected section. Four touch-sized buttons,
no horizontal scrolling for navigation. Prompt when leaving a page containing
an edited, unsubmitted form. Existing Simple/Expert and heating/cooling
display toggles remain; none issue hardware commands. UI-only change.

## Pre-release audit, part 1
Prevent new conflicting fuel/electric/thermal meter assignments in either
configuration direction, including the older native options flow. A raw fuel
meter must be removed explicitly before configuring a calibrated fuel meter;
tariff-only settings remain possible. Revoking power-boundary confirmation
also revokes the signed defrost power confirmation. Existing records and IDs
are retained; no migration or hardware service calls.

## Pre-release audit, part 2
Guard explicit dashboard navigation, refresh, setup entry and display-mode
changes against discarding edited forms. Quiet refresh skips dirty forms;
manual ledger remains dirty until confirmed save or explicit cancellation.
Browser tests check that canceling navigation/refresh preserves the entry.
This is in-session protection, not persistent unsaved-draft storage or an
operating-system/browser close guard.
