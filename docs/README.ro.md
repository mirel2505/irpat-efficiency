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

## Inteligență termică adaptivă (RC2–RC5, inclusă în 1.0.0)

- **Calitatea datelor:** ritm adaptiv al raportărilor distincte ale senzorilor, verificarea prospețimii și conflictelor, diagnosticarea blocajelor meteo, observații sincronizate orar, asocierea întârzierilor termice și a efectelor luminii naturale. Senzorii lenți nu relaxează criteriile stricte de putere, izolare și degivrare.
- **Referințe echipamente:** profil opțional Hyundai 6 kW pentru modelul exact, curbe de încălzire joasă/înaltă 1–8 și curba 9 declarată, import local opțional al grilei de capacitate, parametri AHS și controler, referință opțională SHIMGE PWM1. Referința Ariston GENUS ONE+ WI-FI 24 este pentru G20, nu GPL. Tabelele tehnice cu acces restricționat nu sunt distribuite.
- **Construcție și inerție:** geometrie, șapă, zidărie, izolație, finisaje, tâmplărie, ventilație și proprietăți termice declarate pe camere. Estimarea capacității straturilor și a conductanței anvelopei, răcire naturală observată, model condiționat 1R1C și model opțional cu trei noduri aer/șapă/perete, inclusiv schimb termic declarat între camere. Nu sunt calcule certificate sau măsurători directe ale inerției.
- **Context ambiental:** senzori opționali de temperatură a șapei/peretelui, contacte ferestre, umiditate, aporturi interne și solare, vânt, temperatură sol și iradianță. Arhivarea orară a prognozelor HA selectate, cu momentul emiterii.
- **Predicții:** estimări condiționate la 1, 3, 6, 12 și 24 ore, numai cu date eligibile suficiente și validare cronologică față de persistență și tendință. Fără extrapolare sau prognoze istorice inventate; nu simulează modificări ale comenzilor.
- **Învățare hidraulică:** distribuții de debit manuale revizuite, motive explicite ale blocajelor, echilibrare relativă independentă de ținta absolută; verificare ±0,3°C timp de 24 ore înainte de analiza turului. Reglajele recente au prioritate. Probele de debit sunt manuale și condiționate; distribuțiile istorice nu reprezintă măsurători live.
- **Diagnostic surse:** deficit persistent față de turul cerut, diferențe între frecvența reală și cerută, comparații cu capacitatea documentată, tranziții de degivrare eșantionate și bilanț energetic/recuperare când măsurătorile permit.
- **Optimizarea surselor:** potrivire istorică a curbelor meteo, comparații între curbe testate manual în condiții comparabile, necesar termic observat în regim aproape staționar și intervale orientative de intersecție termică/economică pentru sisteme hibride. Fără comutare, reglaj sau probe automate.

[Detalii RC2](RC2_DEVELOPMENT.md) · [RC3](RC3_DEVELOPMENT.md) · [RC4](RC4_DEVELOPMENT.md) · [RC5](RC5_DEVELOPMENT.md). Rezultatele rămân consultative și depind de datele și configurația instalației.

## Filosofie

<img src="images/system.svg" alt="Schema instalației directe" width="740">

Meteoreglare, echilibrare hidraulică și echilibrare termică. Preferăm instalații directe, fără componente și automatizări inutile, acolo unde sunt respectate cerințele tehnice ale echipamentelor. Senzorii ambientali sunt utilizați pentru monitorizare, nu pentru comanda încălzirii.

**Nu automatizăm dezechilibrul. Eliminăm cauzele acestuia.**

Integrarea oferă recomandări consultative, nu comandă echipamentele și nu garantează economii. Este necesară protecție independentă împotriva condensului în răcire.

## Instalare — versiunea finală 1.0.0

[![Open in HACS](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=mirel2505&repository=irpat-efficiency&category=integration)

Adaugă repository-ul ca integrare personalizată în HACS, selectează versiunea publicată `1.0.0` (după apariția în Releases), repornește Home Assistant dacă este necesar și caută **THERMELYVO** în Devices & services. Deschide panoul din meniul lateral pentru configurare.

Fă un backup înainte de actualizare. Domeniul tehnic vechi este păstrat pentru compatibilitate. Dezvoltarea funcțională a proiectului original este încheiată prin decizia proprietarului. Versiunea finală 1.0.0 păstrează funcțiile RC5 și se publică drept release final, non-pre-release, numai după trecerea celor trei suite CI pe commitul exact. Statutul de distribuție nu reprezintă certificarea instalației sau validarea completă în exploatare reală. Validarea pe instalații reale și performanța pe termen lung nu sunt confirmate independent. Nu sunt implementate comenzi către echipamente, optimizarea curbei de răcire, fotovoltaice, probe cantitative cu surse simultane ori certificarea echilibrării.

## Suport

[Raportează o problemă](https://github.com/mirel2505/irpat-efficiency/issues). Nu publica date personale sau tokenuri.

[Donații voluntare – Buy Me a Coffee](https://buymeacoffee.com/rmirel2505o) · [Licență GPL-3.0](../LICENSE)

RC2: [diagnostic adaptiv, calitatea datelor și limitări](RC2_DEVELOPMENT.md).
