<div align="center">

# THERMELYVO

**Smart Heating & Cooling Analytics**

### Simplicity. Balance. Efficiency.

Mai puțină complexitate. Mai multă eficiență.

[English](../README.md) · [Instalare](INSTALLATION.md)

</div>

THERMELYVO este o integrare locală pentru Home Assistant, dedicată monitorizării, analizei și optimizării instalațiilor de încălzire și răcire cu agent termic.

<p align="center"><a href="images/dashboard.jpg"><img src="images/dashboard.jpg" alt="Panoul THERMELYVO" width="900"></a><br><sub>Captură dintr-o versiune anterioară, cu date demonstrative și configurare parțială. Beta 4 include cinci secțiuni și un mod demonstrativ separat.</sub></p>

## Ce face

- Monitorizează temperaturile și țintele individuale ale încăperilor.
- Identifică dezechilibrele termice și recomandă direcția de ajustare a debitelor.
- Înregistrează reglajele hidraulice, analizează efectele înainte/după și păstrează evaluările confirmate.
- Calculează propuneri de probă în l/min numai când există suficiente reglaje comparabile, citiri recente și limite verificate. Sursele alternative necesită senzori independenți de regim și debit; funcționarea simultană nu este eligibilă.
- Recomandă analiza curbei meteo numai după echilibrarea relativă a încăperilor alimentate de aceeași sursă și confirmarea unei abateri termice generale.
- Monitorizează turul, returul, puterea termică, energia, COP-ul și degivrările când există măsurători adecvate.
- Oferă un configurator grafic și cinci secțiuni compacte: Acasă, Circuite, Energie, Analiză și Ajutor, cu mod simplu/expert.
- Grafice pe camere, istoric electric pe 14 zile, evidență manuală electricitate/gaz/GPL și contoare HA opționale, inclusiv sisteme hibride.
- Calculator orientativ al costului termic, căldură extrasă la degivrare și recuperare observată a turului, numai cu măsurători adecvate.
- Calibrare senzori, toleranțe individuale, arhivă temperaturi 30/365 zile, consultare Recorder, raport săptămânal, notificări locale opționale, date despre izolație, jurnal intervenții și export/restaurare setări compatibile.
- Recomandări filtrate după persistența abaterilor în intervale de șase ore; ajutor cu căutare și demo separat, fără efect asupra instalației.
- Jurnal automat orar (90 zile), sinteze pe perioade, comparații ale debitelor manuale și evidența recomandărilor.
- Prioritate echilibrării relative ±0,3°C; după 24 h de echilibru demonstrat, evaluarea temperaturii de tur. Evaluarea reglajelor recente rămâne prioritară.
- Panou implicit în română, chiar dacă HA este în engleză; limba dialogurilor native urmează HA.
- [Limitări și detalii RC1](RC1_DEVELOPMENT.md). [Limitări și detalii Beta 4](BETA4_DEVELOPMENT.md). [Detalii Beta 3](BETA3_DEVELOPMENT.md).

<table><tr><td width="50%"><a href="images/expert.jpg"><img src="images/expert.jpg" alt="Modul Expert"></a></td><td width="50%"><a href="images/setup.jpg"><img src="images/setup.jpg" alt="Configurare ghidată"></a></td></tr><tr><td align="center"><b>Analiză Expert</b></td><td align="center"><b>Configurare ghidată</b></td></tr></table>

## Filosofie

<img src="images/system.svg" alt="Schema instalației directe" width="740">

Meteoreglare, echilibrare hidraulică și echilibrare termică. Preferăm instalații directe, fără componente și automatizări inutile, acolo unde sunt respectate cerințele tehnice ale echipamentelor. Senzorii ambientali sunt utilizați pentru monitorizare, nu pentru comanda încălzirii.

**Nu automatizăm dezechilibrul. Eliminăm cauzele acestuia.**

Integrarea oferă recomandări consultative, nu comandă echipamentele și nu garantează economii. Este necesară protecție independentă împotriva condensului în răcire.

## Instalare RC2

[![Open in HACS](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=mirel2505&repository=irpat-efficiency&category=integration)

Adaugă repository-ul ca integrare personalizată în HACS, selectează versiunea pre-release `0.1.0-rc.2` (activează afișarea versiunilor beta dacă este necesar), repornește Home Assistant dacă este necesar și caută **THERMELYVO** în Devices & services. Deschide panoul din meniul lateral pentru configurare.

Fă un backup înainte de actualizare. Domeniul tehnic vechi este păstrat pentru compatibilitate. Proiectul este în dezvoltare, fără versiune stabilă.

## Suport

[Raportează o problemă sau propune o îmbunătățire](https://github.com/mirel2505/irpat-efficiency/issues). Nu publica date personale sau tokenuri.

[Donații voluntare – Buy Me a Coffee](https://buymeacoffee.com/rmirel2505o) · [Licență GPL-3.0](../LICENSE)

RC2: [diagnostic adaptiv, calitatea datelor și limitări](RC2_DEVELOPMENT.md).
