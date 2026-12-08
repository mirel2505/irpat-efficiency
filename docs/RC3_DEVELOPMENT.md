# RC3 development — observational thermal/hydraulic learning

Base: RC2 `1af1a0a262e9b0335504b8fa58240896d1d0343b`. Development branch only; no release or live installation change.

## Increment 1
- Add per-slot source regime classification and synchronized heating-only supply/return/flow metrics to new hourly reports. Use explicitly mapped operating states and defrost evidence; distinguish unknown and heating with unverified defrost. Source-specific water properties and controller limits are not assumed. No Hyundai-specific PWM or 5°C target hard-coded.
- Record observed room sensor report timestamps, deduplicate repeated timestamps, report observed median gaps only after five intervals. Observed gaps are not a physical sensor sampling specification. No automatic change to RC2 freshness limits.
- For each room with complete topology, fresh reports, adequate coverage and a single isolated heating source (or reported off and zero flow), compare non-overlapping changes between four consecutive hourly means (three hours). Require stable outdoor, supply and flow exposure; no mixing configuration epochs, gaps, flagged rooms, source switches or logged events. Summaries grouped into outdoor/supply/flow bands. Six windows is a provisional minimum for an observed pattern, not a validated predictive model. Raw data preserved and no old journal backfill.
- Integrate with existing hourly journal and its period summaries, bilingual panel. No new control operations or changes to RC2 hydraulic recommendations. Tests for alignment, modes, missing reports, cadence, non-overlap, epochs and adjustments.
- Limitation: room responses are associations, not inertia constants, heat-loss coefficients or causal effects. No forecast, automatic solar attribution, lag identification, actual pump PWM interpretation or equipment-specific profile. Requires separate verified manufacturer documentation and field validation. Source telemetry and state mappings must be configured; insufficient evidence is expected when absent.

Timestamp audit: persist the actual ISO report time, not an approximation from sample age, and the real capture instant separately from the five-minute slot. Old pending rows without capture provenance are excluded from new learning. A capture crossing its slot is not eligible. Added regression tests for exact deduplication and post-slot-start valid telemetry.
