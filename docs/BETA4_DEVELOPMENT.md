# Beta 4 development

Technical record of Beta 4 development; publication is gated by CI on the exact main release commit.

## Increment 1 — local comfort calibration
Per-temperature-binding Celsius correction (-5 to +5, default 0), applied after
unit conversion and before both live and recorded room temperature aggregation.
Raw reading retained in live diagnostic output; no writes to HA sensor.
Replacement of sensor identity clears the correction. Topology changes restart
the existing analysis epoch, without rewriting historical readings.
Individual comfort tolerance (0.1–2°C, default 0.3°C) applies to instantaneous
comfort indication and counts; conservative hydraulic/stability thresholds
are deliberately unchanged. Home mean uses floor-area weighting only when all
rooms have complete valid readings and known positive areas; otherwise the
available complete rooms are equally weighted, with coverage shown.

## Increment 2 — long-term temperature summaries
Daily mean/min/max/count for completed UTC days, retained 365 days in the
existing transactional history store. Finalize only days wholly within a
known configuration epoch, from committed raw observations. Never overwrite
finalized days, extrapolate gaps or aggregate source-isolation evidence. Legacy
8-day samples can seed eligible completed days on the next sample. 30/365-day
chart shows observed daily means and sample coverage, including previous
configuration days explicitly labeled; no historical target reconstruction.
Detailed 5-minute history remains 8 days. Archive is in JSON export; no
Recorder backfill yet and no use of long-term aggregates for balancing advice.

## Increment 3 — help center
Dedicated fifth navigation page, searchable bilingual local tutorials covering
setup, hydraulics, weather compensation, calibration, history, energy and fuel,
COP, hybrid systems, defrost, cooling and backup. No external requests for
tutorial content. Documentation/issue links open only when selected.

## Increment 4 — existing HA Recorder history, read-only
Use HA's native history/history_during_period WebSocket query for a single
configured room temperature binding and a bounded 24/48/72-hour or seven-day
window. No synthetic start state, no minimal response, historical units
required; climate actual temperature only. Render raw recorded change points,
not a continuous series or coverage claim. No automatic queries, no storage,
no retrospective calibration or backfilling the recommendation ledger.
This is on-demand Recorder viewing, not yet a persistent import. HA History
must be enabled and Recorder retention/exclusions determine availability.
Native API reference: https://github.com/home-assistant/core/blob/dev/homeassistant/components/history/websocket_api.py

## Increment 5 — per-area observed metrics
Source served area counts unique, mapped rooms with complete positive areas;
reject unassigned loops and rooms spanning outside the source's zones. Expert
Energy page shows W/m² (measured and calculated heat separate, signed values)
and observed electric kWh/m² with coverage. Current area is the denominator,
not reconstructed historical area or design heat demand. Hybrid source areas
may overlap and must not be added.

## Increment 6 — optional local notifications
Default off, administrator-controlled independent config option (does not change
temperature epoch). Native persistent HA notifications for two consecutive
bad room sensor samples and transition from collecting/settling/insufficient
data to eligible advice. Stable notification IDs and runtime deduplication;
restart can notify again if a failure persists. No phone push, no safety
alarms, no equipment commands. User must review conditions before adjustment.

## Increment 7 — optional building description
Home setup stores optional heated area, mean ceiling height, wall/roof/floor
insulation thickness and material, wall structure, glazing, finishes and notes.
Zero thickness means uninsulated, absent means unknown. Validated metadata in
existing topology, automatically included in analysis export. No default
material conductivities, calculated heat loss, design load or insulation
rating. Existing room areas remain the denominator for mapped-source metrics.

## Increment 8 — room-specific condensation warning margin
Optional room margin 2–5°C (default 2°C), applied to synchronized measured
surface and supply-water proxy assessments. UI displays the configured
margin. No reduction below the existing conservative default; no declaration
of safe cooling, no automatic actuator or cooling-curve commands.

## Increment 9 — intervention journal and linked comparisons
Completed building works with actual start/end, category, name and notes are
stored transactionally in the existing report store, retained across reload,
included in JSON export. Explicitly linking a work to a comparison requires
both periods outside the work interval and excludes other logged interventions
inside the observation span. The existing manual-date comparison remains
available for legacy reports. The weather-normalized net-heat metric is
observational, not causal savings. Measurement signatures now include nonzero
sensor offsets; zero offsets preserve legacy signature compatibility. No
automatic changes to building metadata, no retrospective measurements.

## Increment 10 — configuration snapshot and restricted restore
Separate versioned JSON (complete topology, no history), max 256 KiB. Only
same HA entry and storage generation; require unchanged collections, IDs,
structural references, sensor bindings and other unsupported metadata. Restore
validated names, room targets/area/tolerances, local offsets, loop length,
electric tariffs and building details. Preview server-computed differences,
revision and exact-document token; explicit confirmation before applying.
No imported safety declarations or entity rewiring. Existing options and
history storage remain untouched; normal configuration epoch logic applies.
Full structural restoration, a new installation and history recovery still
require a full HA backup. This is not a full migration/import feature.

## Increment 11 — rolling weekly report
Automatically calculated when opening Energy → Weekly report, for the seven
completed local calendar days. Room means/extrema, valid sample fraction within
current mode target/tolerance, actual slot coverage and outdoor mean use only
current configuration retained history. DST-aware calendar bounds. Separate
observed electricity and fuel with coverage, current tariff estimates, matched
partial Q/E, and raw closing-report-date deltas. Manual records listed by entry
date with original periods and units, not added to meter totals. No persistent
weekly snapshots, background notifications or historical target reconstruction.

## Increment 12 — isolated interactive demonstration
A local, clearly marked fictional home with separate rendering and transient
state, independent of configured entries. Four demo pages for comfort,
manual flow entry, energy tariff calculation and static diagnostics. Target
changes affect demo comfort indicators only; no dynamic thermal simulation.
Demo mode blocks periodic refresh and calls no HA APIs; exiting discards all
demo edits and resumes live view. Chromium verifies demo interactions and
zero requests while active. No actual config, journal or meter changes.

## Increment 13 — stronger persistence and weather gates
Directional heating advice still requires the existing 48-hour, topology,
weather, manual review and prior-adjustment gates. Added synchronized six-hour
blocks with at least 90% common samples in every block; corresponding blocks
on successive days must have outdoor means within 2°C. Local suggestions need
both absolute and relative same-direction mean error >0.3°C in at least three
of four blocks on each day, with no opposite absolute/relative error >0.3°C.
Daily mean within tolerance no longer implies hold if any block exceeds it.
Common supply review additionally requires a persistent common sign across
all coupled rooms (three blocks per day, no significant reversal). These are
provisional conservative filters, not a physical model or commissioning rule.
Numerical trial limits, manual review, 48 h settling and no-control policy
remain unchanged. Existing effect review calculations remain unchanged.

## Pre-release audit — shared recommendation gates
Move six-hour common-error and weather checks into the shared curve gate so
the Expert reviewed curve workflow cannot bypass the Home page restriction.
Retain distinct status for insufficient data, weather and common persistence.
Local eligibility notifications recognize the new waiting statuses. Added
regression tests for both missing blocks and reversal in the Expert workflow.

## Pre-release audit — export and legacy archive migration
Daily temperature summaries and intervention records have independent CSV
exports in addition to JSON. Daily CSV includes UTC date, mean/min/max,
observed/expected counts, coverage and configuration hash. Same size limit
and formula escaping as existing exports. Native Core regression seeds a
Beta 3 version-1 temperature store, archives a completed day, reloads the
entry, and verifies the 30-day chart without resetting original readings.
