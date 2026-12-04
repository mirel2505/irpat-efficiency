# RC2 development — increment 1

Base: public RC1, commit 67a23cac5869a07368cf28ed8b1ae68ba3542fd1. Development only; no release or live installation change.

## Weather diagnostics and descriptive relative balance
- Keep the existing 48-hour daily and six-hour coverage rules, 2°C comparison threshold, low-load gate, adjustment settling and 24-hour source balance gate.
- Distinguish daily outdoor mean change, six-hour block change and low heating load, with exact metrics and thresholds. Missing block evidence is explicit.
- When the weather gate blocks hydraulic advice, expose a separate descriptive median of eight aligned six-hour room residuals, plus persistence (existing 3/4 blocks per day and no reversal). These observations have no action direction, do not enter the recommendation/learning pipeline, and do not prove a hydraulic cause.
- Old stored reports and configuration remain unchanged. The new detailed diagnostics are currently shown in the live panel, not retrospectively added to the hourly journal.
- Tests: synthetic daily mismatch, block mismatch, low load with incomplete block evidence, reversed residuals, exact threshold, and Romanian/English Chromium display without an action-review button.
- Pending: sensor quality and anomaly handling across advice gates, persistent journal details, adaptive eligibility based on validated evidence under changing weather. No claim that the comparison threshold has been relaxed or that weather-independent hydraulic advice is validated.
