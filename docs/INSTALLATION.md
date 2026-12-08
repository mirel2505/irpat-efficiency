# THERMELYVO — Installation and technical reference

**Asistență locală pentru echilibrarea hidraulică și termică a încălzirii și răcirii prin pardoseală cu agent termic.**

Local, advisory-only Home Assistant integration for hydronic radiant floor heating and cooling.

[![Buy Me a Coffee](https://img.shields.io/badge/Buy%20Me%20a%20Coffee-Support%20development-FFDD00?logo=buymeacoffee&logoColor=black)](https://buymeacoffee.com/rmirel2505o)

## Stadiu / Status

**0.1.0 — versiunea finală a proiectului original (după publicare).** Release publication requires isolated Core, Chromium and calculation tests on the exact release commit. Installation on the owner's Home Assistant requires explicit approval. See [implementation scope and release gates](../IMPLEMENTATION_STATUS.md) for the distinction between implemented functionality and the full product specification.

## Funcționalități / Implemented in source

- Configurare nativă HA, fără YAML obligatoriu: niveluri, camere, zone hidraulice, distribuitoare, circuite, surse și senzori. Editare cu identificatori stabili și eliminare confirmată fără ștergerea în cascadă. / Native configuration and safe identity-preserving editing.
- Panou local în sidebar, administrator-only, română/engleză, mod simplu/expert, teme HA, afișare adaptivă. / Local bilingual panel with simple and expert views.
- Monitorizare instantanee a temperaturilor și țintelor de încălzire/răcire; statistici 24/48/72/168 h și comparație cu ieri la aceeași oră. Istoricul local păstrează 8 zile; golurile rămân vizibile. / Room temperature monitoring and bounded local history.
- Jurnal manual de debite, observații înainte/după, profiluri și comparații brute pe circuit. Ultima observație afișată nu reprezintă debit live. / Manual hydraulic observations and reference profiles.
- Diagnostic termic pe zone, abatere comună și diferențe între camere, stabilitate observată, analiză climatică și răcire naturală cu confirmarea condițiilor de către utilizator. / Thermal balance, reviewed climate and natural cooling observations.
- Puteri, diferență tur-retur, energie electrică, cost orientativ și raport energetic pe intervalele cu măsurători compatibile; jurnale de degivrare și regim. / Energy monitoring with measurement boundaries and coverage.
- Punct de rouă și indicator de risc de condens, cu distincția dintre temperatura măsurată a suprafeței și temperatura apei. / Condensation review; independent physical protection remains necessary.
- Rapoarte comparative ale clădirii, export JSON versionat și douăsprezece categorii CSV; pregătirea jurnalelor pentru backupul nativ HA. / Reviewed building reports, data export and native backup preparation.

No external AI or telemetry service is required. No service calls to physical heating/cooling equipment. A selected display mode does not change the equipment mode. Advice remains conditional on measurement coverage, accuracy, comparability and configured operating assumptions.

## Configurare / First setup

After a validated installation, add the integration from Settings → Devices & services. Create a named installation, then open Configure and add floors and hydraulic zones before rooms, sources, manifolds, circuits and bindings. Select sensors using the native entity selectors; thermostats supply current_temperature, not setpoints. Set heating and cooling targets separately. Open the THERMELYVO sidebar and select Set up home for graphical guided configuration, automatic temperature suggestions, room editing and loop mapping. Confirmed changes are applied automatically. Advanced settings remain in the native Configure menu. The comfort dashboard exposes outdoor reference and quick room/all-room analysis targets. Hydraulic advice uses two synchronized 24 h windows, ≥90% shared coverage in each six-hour block, comparable outdoor profiles and persistent errors, and explicit user review of operating conditions; directions are hypotheses, not certified setpoints. Supply review uses 24 hours of synchronized relative balance within ±0.3°C and a persistent common offset; recent hydraulic trials retain their own settling and review gates. Beta 2 additionally offers bounded manual flow trials when eligible; read the [technical limitations](BETA2_DEVELOPMENT.md). Floors can be merged and imported selectively. The frontend asset URL is content-versioned to avoid stale browser modules; after updating, restart Home Assistant and reopen the sidebar. Open the THERMELYVO sidebar panel.

Use Home for room charts and comfort, Circuits for manual readings, Energy for optional HA meters, manual records and hybrid cost scenarios, and Analysis for live diagnostics and defrost recovery. Select Expert for profiles, weather/inertia, building reports and export. See [Beta 3 measurement limitations](BETA3_DEVELOPMENT.md). Record physical flow readings manually. Leave unavailable values empty. Do not confirm measurement boundaries, continuous operation or comparable conditions without evidence.

Temperature history samples every five minutes while HA is running; reports older than the provisional two-hour limit and future timestamps are excluded. Configuration edits restart eligible comparison history conservatively. A retained sample is not proof of a fresh physical sensor measurement. Do not interpret stability as certified hydraulic balance.

## Backup and recovery / Backup și restaurare

Use **Settings → System → Backups** and include Home Assistant settings. Keep the backup and emergency kit outside the HA device. The integration retries pending defrost/mode journal saves before native backup. This is not an atomic snapshot across all stores; unsaved records may be lost. Restoring HA settings may replace other system configuration. Keep a current backup before restoring. CSV/JSON analysis exports are not directly restorable backups. The separate configuration JSON permits previewed, confirmed restoration of compatible settings only, within the same entry and storage generation; full recovery still requires native HA backup. See [official HA backup guidance](https://www.home-assistant.io/common-tasks/general/backups/).

## Instalare finală / Final installation

**Final advisory-only distribution, subject to exact-commit CI.** The repository is public, with the owner's approval. Direct installation through a custom repository is available to try; this is not a listing in the default catalog or a claim of successful installation on a production system.

[![Open in HACS](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=mirel2505&repository=irpat-efficiency&category=integration)

**HACS:** Open the button above, add the custom repository as an Integration and choose Download. If needed, use HACS → three-dot menu → Custom repositories and add `https://github.com/mirel2505/irpat-efficiency`, category Integration. Select the published final release `0.1.0`. See [HACS custom repositories](https://hacs.dev/docs/faq/custom_repositories/).

**Home Assistant Marketplace (2026.11 onwards):** Settings → Marketplace → Add from link → enter the same repository URL, select Integration if prompted. See [official Marketplace documentation](https://www.home-assistant.io/integrations/marketplace/#custom-repositories). A downloadable version must be available; actual Marketplace installation remains unverified.

Existing Beta 1, Beta 2 and Beta 3 users: make a current backup, update the existing HACS integration and restart Core; do not remove or reset the entry. Legacy journal/history loading was tested in isolated Core, not in a live HAOS migration. Rolling back may require restoring a compatible backup; old code can overwrite new review or ledger fields.

Make a current backup before installation. After download, restart Core if required, then add the integration under Settings → Devices & services → Add integration.

[![Configure THERMELYVO after installation](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=irpat_efficiency)

**The configuration shortcut does not install code.** Use it only after downloading the integration and restarting if required.

Manual fallback: use an installation candidate from a successful [GitHub Actions run](https://github.com/mirel2505/irpat-efficiency/actions/workflows/tests.yml) for the intended commit, verify its SHA256SUMS.txt, and copy the entire `custom_components/irpat_efficiency` directory to the HA configuration directory. Artifacts expire after 14 days. Use the final version only after it appears in Releases.

**RO:** Apasă butonul HACS, adaugă repository-ul ca Integration, descarcă integrarea, repornește Core dacă este necesar și apoi configureaz-o din Devices & services. Fă un backup înainte. Integrarea rămâne consultativă, fără comenzi asupra instalației.

## Development and verification

Run from the repository root:

```sh
python -m unittest discover -s tests -v
python -m compileall -q custom_components
node --check custom_components/irpat_efficiency/frontend/panel.js
node scripts/check_ui_contracts.mjs
node scripts/test_panel_behavior.mjs
```

Verified baseline commit [1079177](https://github.com/mirel2505/irpat-efficiency/commit/107917792cdccb3e0ffcd843385ed97a21050073), 2026-11-27: 306 Python tests, 17 static contracts, 7 JavaScript class tests, 7 real Core tests on each of 2026.10.4 and 2026.11.2, 2 Chromium scenarios with synthetic HA responses, and package validation. Native encrypted and unencrypted archive recovery passed on synthetic files in isolated directories; this is not an HAOS restart/restore test. Full integrated browser session and real installation validation remain open. See the Actions runs and ROADMAP.md. This is a historical test baseline, not the final release validation.

- [SPECIFICATION.md](../SPECIFICATION.md) — original full product requirements
- [IMPLEMENTATION_STATUS.md](../IMPLEMENTATION_STATUS.md) — current scope, gaps, release gates
- [ARCHITECTURE.md](../ARCHITECTURE.md) — architecture
- [ALGORITHMS.md](../ALGORITHMS.md) — algorithms
- [ROADMAP.md](../ROADMAP.md) — chronological development and verification record

## Susținere / Support

Donațiile sunt voluntare și susțin timpul investit în dezvoltare, mentenanța și costurile instrumentelor și abonamentelor AI folosite în proiect. Funcționalitățile integrării nu sunt condiționate de donații.

Voluntary donations support development, maintenance and AI tool subscription costs. No features are paywalled.

[Buy Me a Coffee](https://buymeacoffee.com/rmirel2505o)

## License

GNU General Public License v3.0. See [LICENSE](../LICENSE).

## RC1 features

Jurnal inteligent la fiecare oră, cu date observate și recomandări consultative; sinteze pe 24 h, 7/30 zile și istoricul păstrat (90 zile). Panou în română implicit. Vezi [detalii și limitări RC1](RC1_DEVELOPMENT.md).

## Beta 4 features

See [Beta 4 technical notes](BETA4_DEVELOPMENT.md) for daily UTC archives, read-only Recorder queries, rolling weekly reports, local alerts, demo isolation, building details and interventions, calibration, condensation margin and the new six-hour advice checks. The demo has fictional readings and does not simulate physical temperature changes. Weekly reports are on-demand. No full structural restore or Recorder backfill.

RC2: [detalii și limitări](RC2_DEVELOPMENT.md). Actualizează fără resetarea integrării, numai după publicare și backup complet.

## Final release scope

Final planned release of the original THERMELYVO project; feature development is closed by the owner. Version 0.1.0 preserves the RC5 functionality and is published as the final non-prerelease only after all three CI suites pass on the exact commit. This distribution status is not a claim of field validation, certified hydraulic balance, guaranteed savings or complete original specification delivery. Live HAOS recovery, long-term resource performance and real-installation model validation have not been independently confirmed.

The complete feature overview is in [README](../README.md) and [Romanian README](README.ro.md). Advanced configuration and measurement constraints: [RC3](RC3_DEVELOPMENT.md), [RC4](RC4_DEVELOPMENT.md), [RC5](RC5_DEVELOPMENT.md).
