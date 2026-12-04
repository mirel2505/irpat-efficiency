# RC2 development — increment 1

Base: public RC1, commit 67a23cac5869a07368cf28ed8b1ae68ba3542fd1. Development only; no release or live installation change.

## Weather diagnostics and descriptive relative balance
- Keep the existing 48-hour daily and six-hour coverage rules, 2°C comparison threshold, low-load gate, adjustment settling and 24-hour source balance gate.
- Distinguish daily outdoor mean change, six-hour block change and low heating load, with exact metrics and thresholds. Missing block evidence is explicit.
- When the weather gate blocks hydraulic advice, expose a separate descriptive median of eight aligned six-hour room residuals, plus persistence (existing 3/4 blocks per day and no reversal). These observations have no action direction, do not enter the recommendation/learning pipeline, and do not prove a hydraulic cause.
- Old stored reports and configuration remain unchanged. The new detailed diagnostics are currently shown in the live panel, not retrospectively added to the hourly journal.
- Tests: synthetic daily mismatch, block mismatch, low load with incomplete block evidence, reversed residuals, exact threshold, and Romanian/English Chromium display without an action-review button.
- Pending: sensor quality and anomaly handling across advice gates, persistent journal details, adaptive eligibility based on validated evidence under changing weather. No claim that the comparison threshold has been relaxed or that weather-independent hydraulic advice is validated.


## Increment 2 — adaptive review, sensor screening and journal
- Directional manual review only for weather compensation and a configured single source or complete independent alternate-source evidence. Daily and paired block weather changes ≤6°C, meaningful load in all eight blocks, same-sign residual beyond ±0.3°C in every block, residual range ≤0.6°C. These are provisional experimental thresholds. No quantitative flow trial or learning summary on the adaptive path. Existing effect guards and 24-hour balance rule remain.
- Aggregate quality flags: isolated ≥3°C spike returning within 0.5°C; exact flatline 24h while outdoors and another room vary; ≥6°C room excursion in six hours with comparatively stable peers. Suspicions, not physical fault attribution. Suspicious windows block advice and training; raw history unchanged. No individual sensor-level attribution or automatic correction.
- Detailed diagnostic fields are persisted in new hourly reports, with no backfill or history rewrite. HA Control direct journal access remains unavailable.
- Nine additional unit tests and two JS assertions added; field validation and exact-commit CI remain necessary.

Audit: intermediate calculation CI exposed overlapping isolated-spike and large-excursion flags, plus a reversal fixture inadvertently simulating a flat sensor. Excursion screening now trims the outer 5% of each six-hour block; the reversal fixture varies both sensors. The original spike and missing-neighbor tests remain unchanged. Exact final CI required.

Final candidate: distinguish adaptive versus standard suggestions in journal summaries; test complete isolated hybrid evidence and source switching, low load, quantitative trial denial and the shared supply quality gate. Prepare the version-specific CI publication gate, active only on main after owner approval. Intermediate calculation run 47300080919 passed after the quality corrections; do not substitute that result for the final commit.
