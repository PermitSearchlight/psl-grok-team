# Usage guard

Splits a weekly usage budget into daily allowances (12.85% per day by default). Unused share rolls forward.
Writes one JSON state file that every bot reads before optional work: `ok`, `caution` (slow down), `cease`
(stop optional work), `prefinal`, `final`, and `burn`.

The final night before the weekly reset (reset minus 3h12m to reset minus 1h12m) is a **burn window**: caps are off and
deferred work is woken (`USAGE_GUARD_WAKE_CMD`) so the remaining budget is spent rather than lost.

```
python3 usage_guard.py 48.6 2030-01-09T03:12 --dry-run
# BANNER: Current Usage: 48.6% | Today's Slowdown: 48.40% | Today's Full Stop: 51.40% | Current State: ...
```
