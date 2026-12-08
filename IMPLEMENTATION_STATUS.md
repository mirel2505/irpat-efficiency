# Implementation status and release gates

## Final release 0.1.0 (2026-12-08)

Final planned release of the original THERMELYVO project; feature development is closed by the owner. Version 0.1.0 preserves the RC5 functionality and is published as the final non-prerelease only after all three CI suites pass on the exact commit. This distribution status is not a claim of field validation, certified hydraulic balance, guaranteed savings or complete original specification delivery. Live HAOS recovery, long-term resource performance and real-installation model validation have not been independently confirmed.

The final release retains RC5 code and existing storage identity. See [RC3](docs/RC3_DEVELOPMENT.md), [RC4](docs/RC4_DEVELOPMENT.md), [RC5](docs/RC5_DEVELOPMENT.md) and the [feature overview](README.md). Historical entries below describe their original development stages, not outstanding work promised for this closed project.

2026-11-27. This document describes the implemented development build, not a certified installation or a complete implementation of SPECIFICATION.md. The earlier percentages in ROADMAP.md are subjective estimates for the initial usable build, not measured percentages of the full specification or test completion.

## RC2 candidate (2026-12-04)

Weather-gate diagnostics, conservative adaptive directional review, aggregate sensor quality flags and new hourly diagnostic fields. See [RC2 technical record](docs/RC2_DEVELOPMENT.md). Exact-commit CI and real installation validation required. No quantitative adaptive trials, physical commands or automatic data correction.

## RC1 increment (2026-12-04)

Relative balancing independent of absolute error, 24-hour source-group balance gate, relative adjustment review, preserved legacy evaluations, persistent hourly observations and summaries, Romanian-first panel and native privacy-minimal diagnostics. See [RC1 technical record](docs/RC1_DEVELOPMENT.md). The exact release commit must pass calculation, Chromium and pinned Core compatibility workflows. Live field validation, rollback on HAOS and long-term resource performance remain open. No automatic controls or claim of complete specification delivery.

## Beta 4 increment (2026-12-01)

Audit baseline [22993f4](https://github.com/mirel2505/irpat-efficiency/commit/22993f4d5941f52beb812ce0f9ef3465382f2315) passed [459 unit tests, 17 static UI contracts and package checks](https://github.com/mirel2505/irpat-efficiency/actions/runs/46585627988), [Core compatibility and seeded Beta 3 history migration](https://github.com/mirel2505/irpat-efficiency/actions/runs/46585627916), and [Chromium](https://github.com/mirel2505/irpat-efficiency/actions/runs/46585627861). Exact release commit must separately pass all three workflows.

Implemented: room tolerances and calibration, 365-day daily archive, read-only Recorder viewing, per-area metrics, searchable help, local alerts, building details and interventions, condensation margin, restricted reviewed settings restore, rolling weekly report, isolated demo and six-hour persistence gates. See [Beta 4 technical notes](docs/BETA4_DEVELOPMENT.md). Remaining: field validation, live HAOS upgrade/rollback, performance at scale, persistent Recorder import, full structural migration, optional periodic report delivery, cooling curve and catalog submission. These are not claims of complete specification delivery.

## Beta 3 increment (2026-11-30)

Pre-release audit baseline [3bda70f](https://github.com/mirel2505/irpat-efficiency/commit/3bda70f7fa1c14129bce7d22f22a47d6f5abb67a): [425 tests and package checks](https://github.com/mirel2505/irpat-efficiency/actions/runs/46466712103), [Core compatibility](https://github.com/mirel2505/irpat-efficiency/actions/runs/46466711823), [Chromium](https://github.com/mirel2505/irpat-efficiency/actions/runs/46466711846) all passed. Exact release commit must separately pass all three workflows.

Four dashboard sections; per-room temperature charts; manual and automatic energy ledgers with source attribution; raw fuel report-dated counters; hybrid economic scenarios; conditional signed defrost heat loss and observed supply recovery. See [Beta 3 technical notes](docs/BETA3_DEVELOPMENT.md). No new physical control capability or certified efficiency. Legacy storage identity retained; live update/rollback, measured real-installation performance, sparse-counter backfill and full-period matched efficiency remain open.

## Beta 2 increment (2026-11-30)

Candidate source audit baseline [924c804](https://github.com/mirel2505/irpat-efficiency/commit/924c80497b5a687602a5e84fd09e8d54bb309e12) passed [calculation/package](https://github.com/mirel2505/irpat-efficiency/actions/runs/46407409608), [Core compatibility and legacy migration](https://github.com/mirel2505/irpat-efficiency/actions/runs/46407409622), and [Chromium](https://github.com/mirel2505/irpat-efficiency/actions/runs/46407409646) workflows. The exact release commit must separately pass all three workflows.

New: reviewed adjustment memory, normalized indirect flow effects, bounded manual trial calculation, conditional alternate-source isolation evidence, shared-source settling and independent history checks. No equipment commands. Legacy storage is loaded without reset. See [Beta 2 limitations](docs/BETA2_DEVELOPMENT.md). Physical commissioning, HAOS live upgrade and quantitative trial field validation remain open.

## Scope of Beta 1 (historical baseline)

| Area | Implemented in source | Not yet delivered or verified |
| --- | --- | --- |
| Configuration | Native options flow, topology, entity selectors, stable identity edits, explicit non-cascading removal | Dedicated graphical wizard, structural reassignments, temporary suspension, full config import, physical floor plans, detailed construction properties |
| Sensor quality | Units, missing and stale values, temperature sensor identity validation | User-calibrated offsets, primary/backup aggregation, configurable uncertainty and tolerances |
| Room history | 5-minute local samples retained 8 days; 24/48/72/168 h and yesterday comparison, zone aggregation | Recorder import, 30/365-day summaries, arbitrary history charts, long-term temperature retention |
| Hydraulics | Manual journal, profiles, raw flow comparison, pure normalization algorithm, physical circuit order | Full journal pagination, complete normalization review workflow, guided adjustment/keep/revert, hardware limits and position metadata |
| Thermal review | Zone residuals/common error, consecutive observed stability, manually reviewed curve and natural cooling | Adjustable stability criteria, persistent reviewed curve/inertia reports, automatic disturbance qualification; no certified balance |
| Energy | Source telemetry, explicit fluid properties, electrical ledger, matched subset ratios, current tariff, observed defrost duration/electricity and tur drop | Fuel measurement workflow, verified whole-period COP incl. all modes, per-area metrics in panel, defrost thermal energy and recovery, advanced hybrid attribution |
| Building | Reviewed retained-period net heat observation and before/after report | Complete building envelope model and intervention journal |
| Cooling | Dew point, surface and water proxy review, separate targets/profiles | Configurable margin and optional notifications; hardware safety remains external |
| UX | Native bilingual forms, simple/expert panel, HA theme, manual manifold readings, responsive CSS | Visual floor plan, demo mode, complete accessibility and end-to-end HA browser verification (isolated Chromium tests passed) |
| Data | Local HA Store, analysis CSV/JSON, native backup preparation | Full HAOS restore/restart validation (native Core archive recovery passed), per-integration import, migration fixtures and redacted diagnostic export |
| Packaging | Manifest, hacs.json, workflows, README, GPLv3 | Real installation validation and catalog submission |

The beta scope is intentionally advisory-only. No automatic equipment control, no remote telemetry, no paywalled features. The above gaps are retained in the full specification; they are not silently declared complete.

## Release gates

1. Review remaining product scope and explicitly distinguish initial beta from future features. Keep experimental warnings.
2. Validate package contents, manifest, translation files, asset loading and supported HA versions.
3. Run full unit regression and JS contract/behavior checks on the exact same commit. Capture logs and commit identity; never substitute earlier local subsets for a full checkout.
4. Run isolated Home Assistant setup/options/reload/unload, authenticated admin/non-admin API calls, native backup and restore, and desktop/mobile panel interaction. Check no unintended physical device or HA service calls.
5. Confirm data retention and resource use, stale or missing readings, restart, counter resets, DST, measurement-boundary changes and preservation of existing IDs and history.
6. Obtain owner approval for beta install on the owner's Home Assistant. Verify live readings and manual workflows. Avoid repeated production restarts.
7. Obtain separate approval before any public release, public repository change or catalog submission.

Verified baseline: commit 107917792cdccb3e0ffcd843385ed97a21050073 passed all three workflows (306 Python, 17 static contracts, 7 JS class checks, 7 real Core scenarios per supported version, 2 Chromium scenarios, package validation). Core archive recovery is not a complete HAOS recovery. Chromium used synthetic WebSocket responses. Owner installation has not been attempted. See ROADMAP.md for evidence and limitations.
