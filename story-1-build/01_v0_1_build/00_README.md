# MLAA v0.1 — first executable artifact (Claude build, 9 December 2026)

Built against *Millennial Lineage Authorization System — The Constitution as Executable Algorithm*, Architecture Document v0.1 (8 December 2026). The original document is in `source_document/`, unchanged.

**Start with `MLAA_v0_1_Build_Report_Claude.md`.** It is the whole account, with the full run and the full source in its appendices.

## Run it

Needs Python 3 and the `cryptography` package (a build with ML-DSA to run the post-quantum carrier; without it the battery runs the Ed448 half only).

```
python3 mlaa_battery.py                                    # the battery; exit code 0 = harness clean
python3 mlaa_verify_independent.py mlaa_blind_vectors.json # second verifier on the vector set
sha256sum -c MANIFEST.sha256                               # every file as shipped
```

The battery's output is the same on every run. Compare yours with `RESULTS.txt`.

Do not re-run `make_vectors.py` unless you mean to replace the vector set: it makes new keys and overwrites both vector files.

## What goes to whom

| Round | Attach | Hold back |
|---|---|---|
| Blind | the architecture document, `MLAA_v0_1_Wire_Spec.md`, `mlaa_blind_vectors.json` | everything else, above all `ANSWER_KEY_keep_private.json` and the report |
| Informed | `MLAA_v0_1_Build_Report_Claude.md` | nothing |

## Standing

Canon side: `mlaa_walk.py` — section 4 of the document, as literally as the text allows.
Not canon: `mlaa_candidates.py` — two candidate repairs, proposals only.
Nothing here is a ruling. Builder's choices are listed in section 7 of the report.
