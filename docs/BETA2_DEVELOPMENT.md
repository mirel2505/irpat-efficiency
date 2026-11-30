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
