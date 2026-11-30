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
