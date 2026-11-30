# Beta 2 – development checkpoint 1

The first increment adds a derived review of the latest isolated heating adjustment.
It uses committed manual journal records and retained five-minute samples. It does
not modify equipment or train a persistent model.

- Single explicitly adjusted loop; full before/after readings of the same manifold.
- Normalize against the prior manifold total, never the source flow.
- Compare 24 h before the reference against 24 h after 48 h of settling.
- Reject overlapping interventions in coupled source zones, topology epochs,
  inadequate matched sample coverage, and dissimilar outdoor temperatures.
- Compare the adjusted room against other rooms, reducing common-mode bias.
- Suppress repeat/reverse advice when the last observed response is not favorable
  or the effect is pending/unknown due to missing history or incomparable weather.
- Display observations as unconfirmed; user review of both windows is necessary.

Provisional thresholds: 90% aligned samples per six-hour block; weather mean
difference at most 1.5 C and block differences at most 2 C; minimum observed
effect 0.2 C; minimum normalized flow change 0.05 L/min. These are engineering
heuristics, not verified commissioning limits. No exact flow increment or automatic
reversal is prescribed.

Remaining: persistent reviewed outcomes, explicit keep/revert workflow, multiple
historical adjustments and quantitative adaptive proposals subject to validation,
longer history, actual HA/browser and field testing. This branch is not a release.

## Checkpoint 2 – durable review memory
Administrator-only review endpoint recomputes the effect under the existing
journal lock and validates the observed-effect token and configuration revision.
A review stores evidence, epoch and a manual decision (keep, consider manual
reversal, uncertain) in the same journal file, using save-before-publish.
Existing journal files without reviews load unchanged; JSON export includes reviews.
Only an explicitly kept, improved outcome permits repeating the same direction.
Previously reviewed comparable steps are summarized descriptively, not prescribed.
The UI shows up to 30 saved reviews; the journal retains all committed reviews.
No device calls or automatic reversal. Further work: validated quantitative
proposal and operating/minimum-flow limits, dedicated real Core and browser tests.

## Checkpoint 3 – quantitative manual trial
Single direct source, manifold and heating zone only. No hybrid/coupled circuit
proposal. Requires explicit user-confirmed equipment/circuit min and max flow,
a complete fresh manual observation (15 minutes) and synchronized source-flow
telemetry (within five minutes). Two independent kept improved reviews in same
configuration epoch and direction, comparable weather and flow are required;
conflicting comparable reviews block. Trial uses the smallest observed effective
step, capped at 0.2 L/min, 10% of current loop flow and half the remaining
error above 0.3 C using the largest observed relative response/flow. Round down
to 0.05 L/min. Source scenario assumes unchanged other loops, uses reserve
max(0.5 L/min, 10% of minimum source flow); it is not a hydraulic prediction or
guarantee. No exact advice for cold start, multiple sources, missing limits or
unconfirmed conditions. All thresholds are provisional. The admin-only endpoint
is read-only. Remeasure actual flows immediately, log before/after, then settle.

## Checkpoint 4 – alternate heat sources
Only separate direct sources connected to one zone and one manifold, operated
alternately, are eligible. Independent mapped operating mode and flow sensors
are mandatory for each source. Every retained five-minute observation must show
one source heating with positive flow, all other sources off with zero flow.
Unknown, stale, shared or simultaneous evidence blocks; no inference from source
selection or equipment commands. The entire before/settling/after interval and
latest 48 hours must agree, and historical reviews must identify that same
source. The user selects which source limits apply; the live backend verifies
the selection. This intentionally excludes simultaneous circulation, standby
and defrost observations, sensor gaps, multi-manifold/multi-zone networks and
unproven isolation. Five-minute snapshots cannot establish physical continuity
or valve isolation; manual direct-pipe and operating review is still mandatory.
Evidence is retained in the existing history store with reserved keys; JSON
export separates it from temperatures. No existing history is synthesized.

## Audit fixes
- Source-coupled zones share the settling gate. While an intervention is within
  its 48 h settling + 24 h observation interval, local advice in affected zones
  is suppressed. Curve advice is suppressed while adjustment review blocks it.
- If fresh recomputation disagrees with saved review evidence, do not silently
  use the old observation. Quantitative trials remain blocked.
- Quantitative evidence must contain distinct, nonoverlapping observation
  windows, consistent direction and source. Reserve calculations use the
  conservative low/high of measured source and summed manifold flow.
