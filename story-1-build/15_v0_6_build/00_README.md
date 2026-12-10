# MLAA v0.6 (Claude, builder seat)

9 December 2026. v0.5 with four rulings applied. **No predictions were sealed for this run, at Rusty's word.** v0.5 is unchanged in its own files, nested here.

Read first: `MLAA_v0_6_Build_Report_Claude.md`, then `MLAA_v0_6_Rulings_Note_Claude.md`.

| Path | What it is |
|---|---|
| `MLAA_v0_6_Build_Report_Claude.md` | What was built, what happened, what surprised the builder, the holes. |
| `MLAA_v0_6_Rulings_Note_Claude.md` | The four rulings, noted, with the piece each stands on. |
| `mlaa_v0_6_onefile.py` | The handoff file. Attach as it is. |
| `ONEFILE_SHAS.txt` | sha256 of each part the one-file printed on the builder's run. |
| `mlaa6.py` | The v0.6 module. |
| `mlaa5_to_mlaa6.diff` | Every line that differs from the frozen v0.5 module. |
| `mlaa6_battery.py` | What happens: 66 lines, no expected labels. |
| `RESULTS_v0_6_ed448.txt`, `RESULTS_v0_6_ml-dsa-65.txt` | Its output on each carrier. |
| `crosscheck/schedules6.py` + `SCHEDULES6_*.txt` | 300 random schedules with refusals mixed in. |
| `crosscheck/v0_5_battery_on_v0_6.py` + `V0_5_BATTERY_ON_V0_6_*.txt` | The v0.5 battery, unchanged, run against the v0.6 module. |
| `crosscheck/one_rule_at_a_time.py` + `ONE_RULE_AT_A_TIME_*.txt` | Each new rule removed in turn. |
| `first_cut/` | The two outputs from before the fixes: the gate falling behind, and the schedule that forked. |
| `make_onefile6.py`, `derive_mlaa6.py` | How the one-file was packed, and how `mlaa6.py` was derived from `mlaa5.py`. |
| `previous_v0_5_scoring_1/` | The scoring package, byte for byte, with r2, v0.5 and everything before nested inside. |
| `MANIFEST.sha256` | sha256 of every file here except itself. |
