# Exclusions

What was left out of this repository and why. Filenames of scope-excluded items are described generically; no excluded file contents were read or are reproduced here.

## 1. Blind answer keys, pre-registration and score files (excluded by owner decision)

Excluded so the blind-test material stays intact for any future blind seat:

- `05_v0_2_scoring_2/SCORE_BLIND_3.txt` — blind answer key / prereg / blind-score file
- `05_v0_2_scoring_2/crosscheck/score_blind.py` — blind answer key / prereg / blind-score file
- `08_v0_3_build/PREREG_v0_3.sha256` — blind answer key / prereg / blind-score file
- `08_v0_3_build/PREREG_v0_3.json` — blind answer key / prereg / blind-score file
- `02_v0_1_addendum_and_blind_round/ANSWER_KEY_r2_keep_private.json` — blind answer key / prereg / blind-score file
- `01_v0_1_build/ANSWER_KEY_keep_private.json` — blind answer key / prereg / blind-score file
- `03_v0_2_assembly/ANSWER_KEY_v0_2_keep_private.json` — blind answer key / prereg / blind-score file
- `11_v0_4_build/PREREG_v0_4.sha256` — blind answer key / prereg / blind-score file
- `11_v0_4_build/PREREG_v0_4.json` — blind answer key / prereg / blind-score file
- `12_v0_5_build/PREREG_v0_5.sha256` — blind answer key / prereg / blind-score file
- `12_v0_5_build/PREREG_v0_5.json` — blind answer key / prereg / blind-score file

Nested "as received" zips left out whole because a member inside matches the rule (listing only; never opened):

- `10_v0_3_scoring_2/returns/chatgpt/MLAA_v03_Keeper_Review_as_received.zip`
- `09_v0_3_scoring_1/returns/grok_expert/MLAA_v0_3_Grok_Response_as_received.zip`

## 2. Unrelated design-pack files (excluded under repository scope rules)

- 4 review zips from the v0.5 `pieces_received/` folder and 1 handoff file for the same design pack (plus their nested copies). Names withheld from this public list by design; the owner has the full list.

## 3. Redundant copies (layout rule: no zips-of-zips)

- `wrap::as_delivered/MLAA_v0_6_Claude_Build.zip` — redundant zip-of-zips duplicating folders 01-15 (layout rule)
- `previous_v0_4_build|MLAA_v0_5_Claude_Build.zip` — redundant nested copy of earlier folders (layout rule)
- `previous_v0_5_build|MLAA_v0_5_Claude_Build_r2.zip` — redundant nested copy of earlier folders (layout rule)

## 4. Source note: v0.5 and v0.5-r2 folders

The `12_v0_5_build/` and `13_v0_5_r2/` folders were populated from the delivered v0.5 and v0.5-r2 packages (outer folder only) rather than from the same-named folders of the later thread wrap. Their file names are the same.

## 5. Consequences

- Each build folder's original `MANIFEST.sha256` still lists the excluded files, so it will not fully verify. This is expected. Use `verification/SHA256SUMS`.
- Blind-score scripts whose names match `score_blind*` are excluded with the scores they read.
- Nested "as received" zips that contain a prediction or prereg file were left out whole (never opened), so those two seat returns are not present as zips; any unpacked copies the builder supplied remain in their folders.
