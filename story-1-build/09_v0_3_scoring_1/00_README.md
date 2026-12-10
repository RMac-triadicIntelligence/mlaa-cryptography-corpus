# MLAA v0.3 — Scoring 1 (Claude, 9 December 2026)

Grok Expert's return on the Keeper build, and three holes in v0.3 found by the builder afterwards.
v0.3 is unchanged and nested byte-identical in `previous_v0_3_build/` (which nests everything earlier).

Read: `MLAA_v0_3_Scoring_1_Claude.md` (section 1 is the short version).

Run again:
```
B3=previous_v0_3_build
V2=$B3/previous_picture/previous_scoring_3/previous_scoring_2/previous_scoring_1/previous_v0_2
python3 -B crosscheck/unwitness.py $V2 $B3 ed448
```
The output should match `UNWITNESS_ed448.txt` byte for byte.
