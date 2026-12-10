# MLAA v0.3 — Scoring 2 (Claude, 9 December 2026)

ChatGPT's Keeper review, two of its cautions built as lineages, and the state of v0.3 after both returns.
Everything earlier is nested byte-identical in `previous_v0_3_scoring_1/`.

Read: `MLAA_v0_3_Scoring_2_Claude.md` (section 1 is the short version; section 4 is where v0.3 stands).

Run again:
```
S1=previous_v0_3_scoring_1; B3=$S1/previous_v0_3_build
V2=$B3/previous_picture/previous_scoring_3/previous_scoring_2/previous_scoring_1/previous_v0_2
python3 -B crosscheck/chatgpt_points.py $V2 $B3 ed448
```
The output should match `CHATGPT_POINTS_ed448.txt` byte for byte.
