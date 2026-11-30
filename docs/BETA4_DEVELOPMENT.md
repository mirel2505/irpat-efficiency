# Beta 4 development

Development branch only; Beta 3 remains released.

## Increment 1 — local comfort calibration
Per-temperature-binding Celsius correction (-5 to +5, default 0), applied after
unit conversion and before both live and recorded room temperature aggregation.
Raw reading retained in live diagnostic output; no writes to HA sensor.
Replacement of sensor identity clears the correction. Topology changes restart
the existing analysis epoch, without rewriting historical readings.
Individual comfort tolerance (0.1–2°C, default 0.3°C) applies to instantaneous
comfort indication and counts; conservative hydraulic/stability thresholds
are deliberately unchanged. Home mean uses floor-area weighting only when all
rooms have complete valid readings and known positive areas; otherwise the
available complete rooms are equally weighted, with coverage shown.
