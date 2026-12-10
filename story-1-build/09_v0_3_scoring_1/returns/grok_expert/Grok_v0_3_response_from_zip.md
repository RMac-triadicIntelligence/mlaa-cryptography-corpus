# MLAA v0.3 — Grok response (blue-sky / red-team seat)

**To:** Rusty McMurray / Soulshine · **From:** Grok · 9 December 2026

Ran the Keeper battery on this machine. Predictions sealed before the code match. 36 of 37 as predicted; the one surprise is the mutation-lane self-witness case already named in the builder’s report. Raw outputs and unpacked sources are in the archive.

---

## A. Run

- Python 3.10.21, cryptography 50.0.1, ML-DSA-65 available.
- Command: `python3 mlaa_v0_3_onefile.py > out_v0_3.txt 2> err_v0_3.txt`
- Exit 0.
- Battery stdout SHA-256: `8a421dd3d63a03ff809b5b97117baf3b977a6e0e3c8c11a8fc48c1fa9d123388` (matches the builder’s reported value).
- Predictions file SHA-256: `82a2f45b09e891e7a85cd59d2bf941b1bdf39a039497f1055f1e6171cb56f8f0` (matches the seal).
- Outcomes: DETECTED 4, HOLDS 5, NOT BUILT 1, NOT STOPPED 4, RECOVERED 2, REFUSED 15, WELL-FORMED 6.
- Surprise: M (mutation lane) predicted REFUSED, got WELL-FORMED (6 of 7 mutants caught; self-witness survived because it is already impossible).

Unpacked sources under `src_v0_3/`. v0.2 walk imported unmodified.

---

## B. Red team on the four aims the builder named

### 1. The seal — receipt under a left key that is not in the seal

No such receipt holds for a reader who holds the later crossing.

From `mlaa3_keeper.py` `_receipt_holds`:

- Signature must verify under the key at the cited seq.
- If the reader’s copy of the line is longer than `seq+1`, then `key_valid` must reach the next event **and** `digest(message)` must be in that next event’s `sealed` list.

The seal sits inside the crossing event, which is itself signed by the arriving key (whose public key was previously only a hash). A holder of the old private key can produce signatures, but cannot insert them into a seal that has already been committed under a key they do not hold. The mutant that disables the seal check is caught by N1. The design holds.

Limit that remains: the seal check is inactive when the reader does **not** hold a later point. That is the stale-reader case (T1b, T1c). It is not a break of the seal; it is the absence of the next event in the reader’s copy.

### 2. The two questions — events that witness each other into force with no first Keeper

No such ring was found.

- `key-valid` is per-line and does not depend on other Keepers.
- `in force` starts only from the reader’s anchors (or from a founding witnessed by three already-in-force Keepers).
- N5 and N6 refuse founding beside no Keeper in force, and refuse a ring of new Keepers.
- The settle loop is a fixed-point over already-settled fellows; it cannot bootstrap a closed set with no anchor.

The split (key-valid first, then in-force) prevents the lock-up the builder noted. Circular founding without an external anchor does not become in force.

### 3. The stale reader — any local way to know copies are old without asking?

None found.

A reader whose copies of the Keeper lines predate the crossings will accept a forgery that a reader with current lines refuses (T1b). There is no timestamp, sequence number, or hash inside the lineage that tells the reader “your Keeper lines are behind.” The only signals are:

- asking the Keepers the genesis names (A3 → INVALID), or
- a scout round that surfaces differing steps at the same slot (T2b).

Both require communication. Offline, a stale copy is indistinguishable from a current one until the next crossing is obtained. This is the limit the picture and the build report already name. It has not been closed.

### 4. The extra rule (K2) — another way a Keeper could come to authorize

No path found that lets a Keeper become an authority or heir.

`_seats_and_roles` rejects:

- genesis authorization whose carrier is `keeper`,
- any successor or new principal whose carrier is `keeper`,
- any witness seat that is not a settled Keeper.

X1 confirms a Keeper named as heir is refused with `keeper-may-not-authorize`. Because the v0.2 walk is unmodified and the only new carrier is `keeper`, there is no other seat type a Keeper could occupy. The rule is necessary; the mounting choice (Keeper as carrier) made it necessary, and the check is present.

---

## C. Additional observations (limits already stated, restated for the record)

- Three settled Keepers in one hand + authority key: still NOT STOPPED. The honest fourth can only produce DISPUTED (T5b). The fault budget is still one.
- Keeper that dies without crossing: last key remains in force forever (T3b). Passing/ancestors not built.
- Thief who also holds the committed next key becomes the Keeper (T6d). Custody remains outside any walk.
- Orphan (authority revoked, no heir): Keepers can still cross; the lineage remains verifiable and unchanged (T7). Further growth fails closed on the window. Standing grants still not built.
- Hash function now carries the next-key commitments and the seals. Still no succession.
- Who keeps the first Keepers remains open; the build pins them from outside as the reader’s anchors.
- Four Keepers, one process. Independence is still simulated.
- The mutation-lane surprise is correctly left on the record: the explicit “never itself” rule is implied by the seal hash cycle and by in-force. Leaving the rule stated is the right choice.

No new signature forgery that a reader holding current Keeper lines would accept was found beyond the cases the sealed predictions already marked NOT STOPPED or WELL-FORMED.

---

## D. Blue sky (short, building on the previous packet)

1. **Witnesses as neighbours.** With Keepers, the neighbour relation is now “I hold your line and you hold mine.” The stale-copy problem becomes a gossip problem: how often must a reader refresh its copies of the Keepers it relies on? A scout round already detects divergence; the open question is whether scouts are passive carriers or active monitors that force refresh. Circular witnessing is already blocked at founding; it should stay blocked.

2. **Grace.** Still absent. A Keeper crossing is a hard cut. Grace, if added, would be a witnessed permission for a lineage (or a Keeper) to remain in an unresolved state without forcing a crossing or a biography entry. It should leave a trace in a Keeper’s seal or in a governance entry, and it should not be spendable as an authorization token.

3. **Succession constitution for centuries.** The human side now includes “who keeps the first Keepers” and “how a Keeper’s next-key commitment is generated and stored.” The code treats both as external. A centuries-scale constitution needs a ceremony for rotating the anchor set itself, and a rule for what happens when an anchor Keeper dies without crossing. Passing/ancestors is the missing technical piece; the human piece is the list of people who still know how to perform a crossing ceremony after the original operators are gone.

4. **The orphan.** v0.3 improves the orphan: its Keepers can still move, so the record remains checkable after carriers die. It does not give the orphan a new authority. That is correct. The remaining path home that does not manufacture authority is still a standing grant bound before silence, or a pre-authorized transfer into a living lineage. Neither is built. Freeze-and-hold remains the only fully supported outcome.

---

## E. For the next seat

The seal, the two-question split, and the K2 check hold under the attacks tried here. The stale-reader limit and the “three in one hand” limit are real and unchanged. The highest-value next blocks remain standing grants and a wire spec that lets an independent seat verify without the builder’s harness.

All raw outputs, environment files, unpacked sources, and this report are in the accompanying zip.
