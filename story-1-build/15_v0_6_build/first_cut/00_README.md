# The first cut of v0.6, kept

Two outputs from before the fixes. They are why the fixes exist.

| File | From | What to look at |
|---|---|---|
| `FIRST_CUT_battery_ed448.txt` | The first build of `mlaa6.py`, before the gate took in the holders' record first | D14 to D16: the gate's copy falls behind, and a reader reads it QUARANTINE |
| `FIRST_CUT_schedules_ed448.txt` | The second build, before a pass named its slot | S3 is 1: one schedule in 300 ended with all four holders stopped |

The line tags in the first-cut battery are not all the same as in the final one; cases were added after.

Both states can be made again from the final module: `crosscheck/one_rule_at_a_time.py` takes out the rule called `prefix-first`, and the rule called `slot`.
