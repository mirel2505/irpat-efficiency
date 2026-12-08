# Changelog

## 1.0.0 — Final stable milestone (2026-12-08)

Owner-approved 1.0.0 version designation for the completed original THERMELYVO project. Identical functional scope to 0.1.0, with updated version metadata and documentation. No changes to algorithms, storage, equipment control or installation identity. Publication requires all three CI suites on the exact main commit. Existing 0.1.0 remains available as a historical release. Back up before upgrading; real-installation validation, long-term performance and complete HAOS recovery remain unconfirmed.

## 0.1.0 — Final release (2026-12-08)

Final distribution of the original THERMELYVO Home Assistant integration, based on RC5. No functional algorithm, device-control or storage changes; version metadata and bilingual documentation refreshed. Includes all RC1–RC5 advisory features, equipment references, hydraulic learning, conditional room forecasts, building models, defrost analysis and hybrid/curve comparisons. Publication as a non-prerelease is gated on successful calculation/package, Chromium and pinned Home Assistant Core suites for the exact main commit. Back up before updating, retain the existing entry and journal. Feature development is closed by the owner; field validation, long-term performance and full HAOS recovery remain unconfirmed. No automatic equipment control, PV, certified balance or guaranteed savings. [Features](README.md) · [Română](docs/README.ro.md) · [RC5 limits](docs/RC5_DEVELOPMENT.md).

## 0.1.0-rc.5 — Adaptive evidence, room dynamics and source optimization (2026-12-08)

Experimental advisory release. Adaptive distinct-report cadence (separate from strict power/isolation gates), conditional long-lived manual flow distributions with explicit blocking reasons, three-node air/slab/wall model and neighbor exchange, observed near-steady room heat demand, optional room and environmental sensors and window contacts, hourly weather forecast archive and independently validated 1/3/6/12/24-hour conditional models, persistent supply/frequency discrepancy diagnostics, sampled binary defrost transitions with strict energy boundaries, matched curve trials, and declared thermal/economic hybrid crossing intervals. Forecasts and recommendations require eligible measured data and configured inputs. Historical spread is not a confidence interval; model parameters and gains are not inferred physical truth. No PV, equipment writes, automatic trials or guaranteed optimal curve. Backup before updating; retain existing installation and journal. Publication gated by all three CI suites on main. [RC5 technical notes](docs/RC5_DEVELOPMENT.md).

## 0.1.0-rc.4 — Construcție și inerție termică pe camere (2026-12-08)

Candidat experimental. Configurare opțională pe cameră a geometriei, șapei, zidăriei, izolației, finisajelor, tâmplăriei și ventilației. Inventar de capacitate termică a maselor declarate și bilanț aproximativ al anvelopei, nu calcul certificat. Model fizic 1R1C calibrat și validat cronologic; aportul individual poate fi estimat numai cu proprietăți agent, încălzire izolată și debite manuale complete, recente și comparabile, cu ipoteze acceptate explicit. Indicator de răcire naturală și scări teoretice de difuzie; nu confunda cu inerția fizică măsurată. Predicții condiționate de date și validare, fără comenzi. Jurnalul se păstrează; sintezele se calculează în executor. Backup înainte de actualizare. Publicare doar după aprobare și CI pe main. [Detalii RC4](docs/RC4_DEVELOPMENT.md).

## 0.1.0-rc.3 — Documented equipment and thermal learning (2026-12-08)

Experimental candidate: synchronized operating-state observations, sensor report cadence, Hyundai low/high heating curves 1–8 and declared curve 9, optional local capacity-grid import, documented AHS/controller references, optional SHIMGE PWM1 reference and paired PWM/flow observations, exact-model Ariston G20 reference (not LPG), per-room lag selection and independently tested conditional one-hour predictions, daylight associations. No equipment writes, automatic tuning, PV, or field certification. No prediction without eligible new observations and temporal validation. Restricted engineering tables must be imported locally by the owner; they are not shipped. Backup before update; retain existing integration and journal. Publication requires owner approval and all three CI suites on main. [Technical notes](docs/RC3_DEVELOPMENT.md).

## 0.1.0-rc.2 — Diagnostic adaptiv și calitatea datelor (2026-12-04)

Candidat experimental. Explicații numerice pentru blocajele meteo, observații relative și analiză direcțională adaptivă în condiții stricte. Semnale de verificare a temperaturilor suspecte și diagnostic detaliat în rapoartele orare noi. Fără reglaje automate, propuneri cantitative adaptive sau certificare. Vezi [detalii RC2](docs/RC2_DEVELOPMENT.md). Backup complet înainte de actualizare fără resetare. Publicarea necesită aprobarea proprietarului și trei suite CI pe main.

## 0.1.0-rc.1 — Echilibrare adaptivă și jurnal inteligent (2026-12-04)

Versiune candidat, pre-release. Nu este versiunea stabilă și nu constituie o certificare a instalației.

### Noutăți
- Echilibrarea debitelor după abaterea relativă față de celelalte încăperi alimentate de aceeași sursă, indiferent dacă ținta absolută este atinsă.
- Verificarea echilibrului relativ în baremul ±0,3°C timp de 24 h, cu cel puțin 11 din 12 eșantioane comune în fiecare oră și fără dezechilibre observate. Recomandarea direcției turului după abaterea comună persistentă; evaluarea unui reglaj recent rămâne prioritară.
- Învățare din efectele relative ale reglajelor confirmate; evaluările vechi sunt păstrate, dar nu sunt considerate automat dovezi pentru noua metodă.
- Jurnal automat orar (90 zile), colectare la 5 minute, recuperarea orei parțiale după restart, sinteze 24 h / 7 zile / 30 zile / istoric păstrat. Comparație a observațiilor manuale de debit.
- Rapoarte de confort, telemetrie configurată, regimuri, indicatori termici și recomandări grupate; datele lipsă rămân necunoscute. Un index de contor nu reprezintă consumul orar.
- Panoul în limba română implicit; engleză opțional. Dialogurile native respectă limba Home Assistant. Diagnostic nativ de suport cu date agregate, fără identificatori sau valori private.

### Actualizare
Fă un backup complet Home Assistant. Actualizează integrarea existentă prin HACS la `0.1.0-rc.1`, repornește HA și verifică datele păstrate. Nu șterge integrarea și nu reseta configurarea. Pentru revenire păstrează backupul compatibil cu versiunea anterioară.

### Limitări și validare
Publicarea este condiționată de testele de calcul, Chromium și Core pe commitul exact de lansare. Validarea pe instalație reală și utilizarea resurselor pe termen lung rămân de efectuat. Nu sunt emise comenzi către echipamente. Direcțiile propuse nu sunt reglaje certificate. Nu există import retrospectiv al jurnalului inteligent, acces direct prin HA Control, consum orar separat validat, import Recorder permanent ori restaurare structurală completă. [Detalii RC1](docs/RC1_DEVELOPMENT.md).

## 0.1.0-beta.4 — Comfort, reporting and guided optimization (2026-12-01)

Experimental pre-release; not a stable or certified commissioning tool.

### New in Beta 4
- Individual room comfort tolerances, local temperature sensor calibration and area-weighted comfort preview with complete room areas/readings.
- Daily temperature archive retained for 365 completed UTC days; 30/365-day charts, observed coverage, separate CSV export. Existing detailed history retains eight days.
- On-demand read-only HA Recorder history for configured room sensors, bounded to seven days; raw observations, no persistent backfill or retrospective calibration.
- Searchable bilingual help, isolated interactive fictional demo, and optional native HA informational notifications (off by default).
- Observed energy and power normalized by currently mapped room area; optional building and insulation description; dated intervention journal and compatible before/after comparisons.
- Room-specific condensation warning margin (2–5°C); physical protection remains independent.
- Versioned configuration snapshot and reviewed same-installation settings restore. No structural migration, sensor rewiring, or history restoration.
- Rolling report of the seven completed local calendar dates: comfort, coverage, separate electricity/fuel and manual entries, current tariff estimates, partial matched energy ratio.
- Conservative 48-hour heating advice: minimum 90% common samples in every six-hour block, comparable outdoor profiles, persistent absolute and relative error, no significant reversal. Shared gate also applies in Expert curve review. Existing 48-hour settling, prior-effect safeguards, quantitative trial limits and manual review remain.

### Update / Actualizare
Make a current full Home Assistant backup, update the existing HACS integration to `0.1.0-beta.4`, restart Home Assistant, and reopen the sidebar. Do not remove the integration or reset configuration. Keep a compatible backup for rollback: older code may overwrite new archive, intervention or other store fields. Domain and existing storage identities remain unchanged.

RO: Fă un backup complet, actualizează integrarea existentă prin HACS, repornește Home Assistant și verifică datele păstrate. Nu șterge integrarea și nu reseta configurarea.

### Validation and limitations
The pre-release audit baseline [22993f4](https://github.com/mirel2505/irpat-efficiency/commit/22993f4d5941f52beb812ce0f9ef3465382f2315) passed 459 unit tests, 17 static UI contracts, Chromium and isolated HA Core compatibility workflows, including a seeded Beta 3 temperature store and reload. Publication requires all three workflows on the exact release commit. Live HAOS update/rollback, long-term resource use and field validation remain open. No guaranteed savings, certified balance, physical equipment control, full Recorder import, structural restore, dynamic thermal simulation or cooling-curve optimization. Weekly reports are generated on demand, not automatically delivered. See [technical notes](docs/BETA4_DEVELOPMENT.md).

## 0.1.0-beta.3 — Energy, hybrid analytics and compact dashboard (2026-11-30)

Experimental pre-release; not a stable or certified commissioning tool.

### New in Beta 3
- Four compact dashboard sections: Home, Circuits, Energy and Analysis. Simple and Expert views retained.
- Room temperature charts with current target, separate outdoor history, coverage and missing-data gaps (24/48/72 hours or seven days); 14-day observed electricity history.
- Optional manual consumption and expense ledger for electricity, natural gas and LPG, with source attribution, quantities, RON/EUR, optional bill period, editing, deletion and CSV/JSON export. Refills and consumption remain distinct; no mandatory daily entries or smart meter.
- Optional cumulative gas/LPG sensors from Home Assistant without mandatory calorific conversion; report-dated differences for slow counters, not exact daily consumption.
- Hybrid cost scenario calculator with explicit fuel conversion, efficiency, COP, tariff and auxiliary consumption; separate observed partial heat/electricity ratio and estimated cost.
- Defrost heat extraction from explicitly confirmed signed thermal power, plus observed supply-temperature recovery and electricity used during recovery. Missing measurements are not zero.
- Guards against conflicting meter configuration, stale signed-power confirmation and unsaved manual records during dashboard navigation.
- Header version taken from the installed manifest.

### Update / Actualizare
Make a current Home Assistant backup, update the existing HACS integration to `0.1.0-beta.3`, restart Home Assistant and reopen the sidebar. Do not remove the integration or reset configuration. Keep a compatible backup for rollback: older code may overwrite new ledger or review fields. The domain, entry identifiers and existing storage keys remain unchanged.

RO: Fă un backup, actualizează integrarea existentă prin HACS, repornește Home Assistant și verifică datele păstrate. Nu șterge integrarea și nu reseta configurarea.

### Validation and limitations
The pre-release audit baseline 3bda70f passed 425 unit tests, 17 static UI contracts, Chromium and isolated HA Core compatibility workflows. Publication is gated on all three workflows passing on the exact release commit. Real HAOS update, field measurements and long-term operation still need validation. Slow raw counters use a provisional maximum 24-hour gap and closing-report date; no historical backfill or interpolation. Recovery uses a provisional 0.3°C tolerance and 60-minute limit, not whole-home recovery or proven extra consumption. Manual and automatic ledgers are not summed; no FX, automatic switching, whole-period COP guarantee or physical equipment commands. See [technical notes](docs/BETA3_DEVELOPMENT.md).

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
