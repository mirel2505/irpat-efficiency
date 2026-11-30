# Beta 3 development

Development branch only. Beta 2 remains the public release.

## Increment 1 – truthful version and daily energy
- The admin overview reports the installed manifest version, read once at panel registration; the header no longer hardcodes a version.
- Expert electricity history includes an expandable 14-local-calendar-day bar series from the existing committed energy ledger. No new store, interpolation, or migration. Zero consumption differs from missing data; partial coverage is visible. Shared meters and old meter segments are not combined.
- Today's coverage is against elapsed time, not 24 hours. Costs remain at current tariff; daily bars show observed kWh, not extrapolated daily totals.
- Separate adjacent metric captions to avoid concatenation on small screens.

Further planned: room temperature charts, defrost loss/recovery, matched energy coverage and hybrid diagnostics. No hardware commands. All results remain provisional until CI and real-installation validation.
