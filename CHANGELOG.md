# Changelog

## 0.1.0-beta.2 — Adaptive hydraulic analysis (2026-11-30)

Experimental pre-release; not a stable or certified commissioning tool.

### New in Beta 2
- Compare a recorded single-circuit adjustment against synchronized 24-hour before/after temperature windows, after 48 hours of settling; reject inadequate or incompatible observations.
- Normalize circuit flows to the prior manifold total and record indirect changes.
- Persist explicitly reviewed results and manual decisions (keep, consider reversal, uncertain). Use only comparable successful independent observations for quantitative trials.
- Calculate bounded manual trial changes in L/min, requiring fresh measurements, confirmed operating conditions and explicit equipment/circuit limits. No automatic adjustment or guarantee of actual source flow.
- Support conditional alternate-source analysis with separately measured source flow and reported mode, full isolation evidence and source-specific learning. Simultaneous operation, defrost/standby gaps and multi-manifold quantitative trials are not supported.
- Shared-source stabilization, suppression of premature or contradictory advice, conservative flow margin and stale/recomputed evidence safeguards.
- Preserve the existing domain, configuration identifiers and journal/history storage keys; isolated Core tests include loading legacy Beta 1 data and reloading without reset.

### Update / Actualizare
Back up Home Assistant before updating. In HACS select `0.1.0-beta.2`, restart Home Assistant, then reopen THERMELYVO. Do not delete the integration or reset configuration. If rolling back, restore a compatible backup when necessary; new reviews are not guaranteed to survive older code writing the journal.

RO: Fă un backup, actualizează prin HACS, repornește Home Assistant și verifică datele existente. Nu șterge integrarea și nu reseta configurarea.

### Validation and limitations
Release requires all three CI workflows to pass on the exact release commit: calculation/package checks, isolated HA Core 2026.10.4 and 2026.11.2, and Chromium with synthetic HA responses. No claim of live installation validation, causal calibration, certified hydraulic balance or guaranteed savings. Physical safety and manufacturer limits remain independent. Cooling curve optimization remains unsupported.

## 0.1.0-beta.1 — First public beta

**THERMELYVO — Smart Heating & Cooling Analytics**

*Simplicity. Balance. Efficiency.*

This is a pre-release for testing, feedback and validation, not a stable release.

### Included

- THERMELYVO branding and bilingual guided configuration, compact dashboard and expert mode.
- Room temperature targets, local history, thermal balance and manual circuit-flow adjustment records.
- Source-wide weather-curve gating: only after relative balance and a persistent common deviation, with a minimum 48-hour post-adjustment observation period and adequate data.
- Heat-source diagnostics, thermal/electrical energy analysis, energy costs and defrost monitoring where measurements are available.
- Cooling monitoring and condensation indicators, reviewed reports, JSON/CSV export and Home Assistant backup preparation.

### Upgrade

The internal integration domain remains `irpat_efficiency`. The intended upgrade path preserves configuration and storage identity. Back up Home Assistant first; restart if necessary after updating. Do not reset configuration solely for the rename.

### Limitations

- Advisory only: no equipment control.
- Cooling curve optimization is not supported; condensation protection remains independent.
- Manual review of operating conditions and adequate sensor data are required.
- No certified hydraulic balance, guaranteed savings, or production installation/restore certification.
- Compatibility testing targets Home Assistant Core 2026.10.4 and 2026.11.2; browser tests use mock responses.

Report issues through [GitHub Issues](https://github.com/mirel2505/irpat-efficiency/issues) with anonymized diagnostic details. No personal email or private sensor data is required.
