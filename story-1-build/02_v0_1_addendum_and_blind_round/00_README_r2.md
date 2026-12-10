# MLAA v0.1 — package r2 (Claude, 9 December 2026)

**Start with `MLAA_v0_1_Addendum_1_Claude.md`.** It corrects the build report after reading the GitHub corpus, maps each MLAA part to the block that already exists, and scores the two blind-round returns.

| Path | What |
|---|---|
| `r1/` | The first package, byte for byte, with its own `MANIFEST.sha256`. Report, source, results, first vector set and its key. |
| `MLAA_v0_1_Addendum_1_Claude.md` | The addendum. Governs where it and the report differ. |
| `mlaa_fresh_vectors_r2.json` | 12 new cases, new keys, no verdicts. For a fresh blind round with the unchanged wire spec (`r1/MLAA_v0_1_Wire_Spec.md`). |
| `ANSWER_KEY_r2_keep_private.json` | Verdicts for r2. Keep back from a blind round. |
| `make_fresh_r2.py`, `check_fresh_r2.py` | How r2 was made, and how to check it. |
| `blind_round_returns/chatgpt/` | ChatGPT's return, as received (its checksums verify). |
| `blind_round_returns/grok_expert/` | Grok Expert's return, as pasted. |
| `crosscheck/` | Scoring scripts and their recorded output. |

```
sha256sum -c MANIFEST_r2.sha256
python3 check_fresh_r2.py r1 blind_round_returns/chatgpt/mlaa_wire_verify.py
(cd r1 && python3 mlaa_battery.py)
```

Do not re-run `make_fresh_r2.py` unless you mean to replace the r2 set: it makes new keys.
