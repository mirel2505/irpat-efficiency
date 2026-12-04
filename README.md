<div align="center">

<img src="custom_components/irpat_efficiency/brand/icon@2x.png" alt="" width="84">

# THERMELYVO

**Smart Heating & Cooling Analytics**

### Simplicity. Balance. Efficiency.

Local, read-only thermal and energy analytics for Home Assistant.

[![Release candidate 2](https://img.shields.io/badge/THERMELYVO-0.1.0--rc.2-8b5cf6?style=flat-square)](https://github.com/mirel2505/irpat-efficiency/releases)
[![Calculation tests](https://github.com/mirel2505/irpat-efficiency/actions/workflows/tests.yml/badge.svg?branch=main)](https://github.com/mirel2505/irpat-efficiency/actions/workflows/tests.yml)
[![Browser validation](https://github.com/mirel2505/irpat-efficiency/actions/workflows/browser.yml/badge.svg?branch=main)](https://github.com/mirel2505/irpat-efficiency/actions/workflows/browser.yml)
[![GPL-3.0](https://img.shields.io/badge/license-GPL--3.0-2563eb?style=flat-square)](LICENSE)

[Overview](#what-it-does) · [How it works](#how-it-works) · [Install](#installation) · [Support](#support) · [Română](docs/README.ro.md)

</div>

---

<p align="center">
  <a href="docs/images/dashboard.jpg"><img src="docs/images/dashboard.jpg" width="900" alt="THERMELYVO comfort dashboard showing room temperatures, targets and manual manifold flow readings"></a>
  <br><sub>Actual integration UI · demonstration home with synthetic, partially configured sensor data</sub>
</p>

## What it does

THERMELYVO helps you understand, balance and optimize a hydronic heating or cooling system using your own Home Assistant sensors and manual flow readings.

| Understand | Balance | Optimize |
| :--- | :--- | :--- |
| Room temperatures and individual targets | Identify persistent room-to-room temperature differences | Review the weather-compensation curve only after relative thermal balance |
| Supply, return, flow and energy measurements | Record circuit flow adjustments and compare their effects | Track heat-pump performance, energy use and operating costs |

**It monitors, analyzes and recommends. You remain in control.** No equipment control commands, external AI service or mandatory cloud connection.

## How it works

<p align="center"><img src="docs/images/system.svg" alt="Direct hydronic system: outdoor temperature informs weather compensation; source supply and return connect directly to a manifold and room circuits. THERMELYVO observes and recommends." width="760"></p>

Our focus is on simple, well-designed hydronic systems: weather compensation, direct supply and return, manually balanced circuits, and room temperature sensors for monitoring rather than on/off control.

Where the equipment and installation allow, avoid unnecessary buffer tanks, mixing groups, secondary pumps and room actuators. Always follow the manufacturer's requirements for minimum flow, water volume, safety devices and condensation protection.

### Balance first. Then optimize.

1. **Hydraulic balance** — record circuit flows and adjust the distribution manually.
2. **Thermal balance** — compare each room against its own target and allow the building to settle.
3. **Weather compensation** — review the curve only when all rooms served by the source are relatively balanced and the building is consistently too warm or too cold.

A warm room and a cold room are not a reason to raise or lower the entire heating curve. A shared temperature offset across balanced rooms may be.

## Inside THERMELYVO

The bilingual panel includes five compact dashboard sections (Home, Circuits, Energy, Analysis, Help), guided configuration, room charts and an expert analysis mode.

<table>
<tr>
<td width="50%"><a href="docs/images/expert.jpg"><img src="docs/images/expert.jpg" alt="Expert view showing heat-source diagnostics"></a></td>
<td width="50%"><a href="docs/images/setup.jpg"><img src="docs/images/setup.jpg" alt="Guided setup of floors, rooms, sensors, circuits and heating"></a></td>
</tr>
<tr><td align="center"><b>Expert analytics</b><br>Heat-source and energy diagnostics</td><td align="center"><b>Guided setup</b><br>Configure your home step by step</td></tr>
</table>

<sub>Earlier development UI screenshots captured in Chromium with fictional measurements and mocked Home Assistant responses; Beta 4 includes five sections and a separate interactive demo. Click an image to enlarge.</sub>

- **Comfort:** room targets, temperature deviations and local history.
- **Hydraulics:** manifolds, circuit flow records, adjustments and reference profiles; reviewed adjustment memory, weather-qualified effect analysis and conditional manual flow trials.
- **Energy:** optional HA counters, manual electricity/gas/LPG records, 14-day electricity history, hybrid cost scenarios and conditional measured heat/electricity ratios.
- **Defrost:** sampled duration, electrical consumption, signed heat extraction and observed supply recovery when supported by the sensors.
- **Cooling:** temperature monitoring and dew-point/condensation indicators. Independent physical safeguards are still required.
- **Data:** 30/365-day charts, read-only Recorder viewing, rolling weekly report, intervention journal, CSV/JSON export and reviewed same-installation configuration restore.
- **RC1:** Romanian-first panel, persistent hourly intelligence journal and period summaries, relative flow learning and 24-hour balance before supply-temperature review. No automatic equipment control.
- **Beta 4:** sensor offsets, individual comfort tolerances, building details, per-area metrics, configurable condensation warnings, optional local notifications and a searchable help center. Heating advice checks six-hour persistence and weather comparability.

## Installation

> **RC2 — not a stable release.** Install on a test system first and make a current Home Assistant backup.

[![Open in HACS](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=mirel2505&repository=irpat-efficiency&category=integration)

1. Add this repository as a custom **Integration** in HACS and select `0.1.0-rc.2` from the available pre-release versions (enable beta versions if needed).
2. Restart Home Assistant if required.
3. Go to **Settings → Devices & services → Add integration**, search for **THERMELYVO**, and add it.
4. Open **THERMELYVO** in the sidebar and select **Set up home** to configure your rooms, circuits, heat sources and sensors.

[![Add THERMELYVO](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=irpat_efficiency)

The configuration shortcut is not an installer. [Detailed installation, upgrade and backup instructions](docs/INSTALLATION.md).

**Existing users:** THERMELYVO is the new name of irPaT & Eficiență. The internal integration domain and storage identity remain unchanged to preserve configuration, history and compatibility. No fresh install or reset is intended.

## Project status

Active development. [Release notes](CHANGELOG.md) · [Releases](https://github.com/mirel2505/irpat-efficiency/releases). Heating recommendations require adequate aligned history, comparable operating conditions and review by the user. The project does not certify hydraulic balance or guarantee savings. Cooling curve optimization is not currently supported. Beta 2 quantitative trials require independent reviewed evidence, fresh flow readings and user-verified limits. Alternate-source systems require separate source mode and flow sensors and confirmed isolation; simultaneous operation and multi-manifold quantitative trials remain unsupported. See [Beta 2 technical notes](docs/BETA2_DEVELOPMENT.md).

[Implementation status](IMPLEMENTATION_STATUS.md) · [Algorithms](ALGORITHMS.md) · [Architecture](ARCHITECTURE.md) · [Roadmap](ROADMAP.md) · [Test runs](https://github.com/mirel2505/irpat-efficiency/actions)

## Support

Report a bug or suggest an improvement through [GitHub Issues](https://github.com/mirel2505/irpat-efficiency/issues). Include your Home Assistant version, THERMELYVO version and relevant anonymized screenshots or logs. Do not share access tokens, private URLs or personal information.

If this project helps you, voluntary contributions support development and maintenance. No features are paywalled.

[![Buy Me a Coffee](https://img.shields.io/badge/Buy%20Me%20a%20Coffee-Support%20development-FFDD00?style=flat-square&logo=buymeacoffee&logoColor=black)](https://buymeacoffee.com/rmirel2505o)

---

<div align="center">

**THERMELYVO** · Simplicity. Balance. Efficiency.

Open source under the [GNU GPL v3.0](LICENSE).

</div>

Beta 3 energy and interface changes, measurement limits and audit notes: [technical notes](docs/BETA3_DEVELOPMENT.md). Existing Beta 2 hydraulic restrictions still apply.

RC1 scope and limits: [technical notes](docs/RC1_DEVELOPMENT.md). Beta 4 background: [technical notes](docs/BETA4_DEVELOPMENT.md). Recorder viewing is not persistent import; configuration restore is restricted to compatible settings of the same installation. A full HA backup is required for structural recovery.

RC2 candidate: [adaptive review and quality screening limits](docs/RC2_DEVELOPMENT.md). Release only after approval and exact-main CI.
