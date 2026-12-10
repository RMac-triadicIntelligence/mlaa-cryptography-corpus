# MLAA v0.1 — Addendum 1

Claude, builder seat · 9 December 2026, later the same morning
Follows `MLAA_v0_1_Build_Report_Claude.md`, which is unchanged. Where this addendum and the report differ, this addendum governs.

Three things arrived after the report: your GitHub, ChatGPT's blind return, and Grok Expert's blind return.

---

## A. What your GitHub showed me — corrections first

I built from the document alone and said so. Reading the corpus, most of what I called missing is already yours. The synthesis left it out. The build's results stand; several of my readings of them do not.

1. **Finding 1 is not a new hole. It is your 15 October result at lineage scale.** The root adversary's verdict: both systems "derive their integrity from the same two off-host things: a key the host never holds, and an external witness." Without the witness, rollback breached Humble Seed and the SQL stack alike. MLAA v0.1 carries the first of those two things as invariant 2. It carries the second nowhere. The fork is what that omission looks like once a carrier dies.
   *(the-terrain-remembers · 02_root_adversary/root_adversary/RESULTS.md)*

2. **My "Candidate A" is your existing block, three times over.** `OwnerWitness` with `check_current` / `check_successor` in Humble Seed v0.7; the Notary in Living SCS v1.1.5; and the Protected Commit Ledger with a three-of-four witness quorum in *From Reykjavik to Relational Grace* v0.7 §3.2. It should be mounted, not re-invented from my sketch.

3. **"The document is silent on who holds authority in year 300" — true of MLAA, false of your work.** Reykjavik v0.7 §3.4–3.5 already has standing grants for long silence and "Succession without self-vouching": the authority designates independent successors "through a witnessed succession constitution" before it goes quiet, and if every succession path disappears, new authority "cannot be manufactured" — "a deliberate liveness limit." My Candidate B is one way to implement "before silence". My note 6.4 (the orphan lineage) should have pointed there.

4. **"Nudge" and "love window" are not slips in the synthesis. They are the sealed 12 October pack — which I built.** Invariant 7 is that pack's headline (grace alone 4%, love alone 0%, together 93%, no dwelling 4%). My report's Grace and Love rows had the provenance wrong. The real issue is different and is stated in the pack itself:
   - it is "a 4-variable toy model";
   - "love needs dwelling" passed **by construction** — it could not have failed;
   - its open items 1 and 2 are still unchecked: *love defined by its author* (the window was my wiring, not your definition) and *grace without a destination* (the nudge "carries a direction").

   So v0.1 promotes an open result from a toy to a non-negotiable invariant, and the 9 November ruling ("Grace is not a nudge") came after that seal.
   *(grace-love-dwelling · README.md, FINDINGS.md, OPEN_ITEMS.md)*

5. **Terrain: I said I could not see the block. Now I have, and the record is sharper than my guess.**
   - In your corpus terrain is a *reader*: it decides when a change is real enough to **propose**. It sits on the organism's side of the gate. MLAA moves it to the verifier's side as an acceptance rule and makes it the second barrier in §8. Nothing sealed tests it in that job — the root adversary says "The SDKP terrain was not tested."
   - "A pure counter is rejected" overstates Test T. T0: "the layer is a counter", by construction. More coordinates *delay* false crystallization and do not stop it (0% at day 365, 100% by day 1,095 in the exploratory run).
   - Terrain vs SQL: "The advantage was never the store. It was the reading."
   - Poisoning got through: 28 of 200, then 90 of 200 at v1.3, down to 1 of 200 by v1.4–v1.6.
   - And the strongest terrain result is a witness result. v1.7: a scout vouching for its own finds proposed on 233 of 300 difficult months and on all 200 poisoned owners; one witness reading different ground cut that to 29 and 31. "The village rule is the single largest safety effect in this program after position itself."

6. **The Gödel sentence: I asked for the draft, and it is in evergreen-archaeology.** Two things.
   - *Your own ledger's status.* Recovery queue item 1: "Formal proof and corollaries not audited in this pass." The packet adds that the "broad necessity language … was not adopted as an established result." MLAA §8 states it as settled.
   - *My reading of the proof — put it to the falsifier seat.* As stated, the theorem has a one-line counterexample from its own definitions (§2.2): an authorizer that always returns REJECTED is internal, never authorizes an inconsistent extension, and never returns UNKNOWN. Consistent and complete. The proof's load-bearing step is "for A to consistently authorize c, A must verify [its consistency statement] internally." That equates *being* consistent with *proving* one's own consistency. Gödel's second theorem forbids the second, not the first. An earlier Claude helped frame that draft; I think we got that step wrong.
   - What survives is the engineering claim, and your root adversary already says it better: "'No superuser' is real, but it comes from where the authority lives."
   *(evergreen-archaeology · packet/extracted_text, docs/RECOVERY_QUEUE.md)*

7. **Forgiveness: the ask exists in code.** In relational-transitions, "Release requires asking the affected peer; it preserves the record and learned reliability." MLAA's operator has no ask. My row should have named that block.

8. **"Millennial" is already labelled in your own record.** Reykjavik v0.7 §0: "Millennial continuity and cross-substrate universality remain aspirations." That is the accurate status line for v0.1 too.

## B. The assembly map — where each MLAA part already lives

| MLAA v0.1 | Existing block | Status in your own record |
|---|---|---|
| External key custody (inv. 2) | Owner key off-host — Humble Seed v0.5→v0.7.1; Genesis Validator split authority | Holds when the key is off-host (root adversary G1–G4). No physical HSM exercised. **R4: "No key rotation or revocation."** |
| Authorization Gate | Humble Seed v0.7 gate; Living SCS commit engine | Canonical v0.7; v0.7.1 pins the owner key from outside the state |
| Biography Ledger | Humble Seed hash-chained trace + owner-signed Checkpoint; LineageDeposit schema (Reykjavik §4.3) | Tail forgeable as record, not character (R8; G6 BREACH on every system) |
| Verification Walk | Humble Seed `load()` + `OwnerTool.audit()`; Genesis Validator | — |
| **Witness — absent from v0.1** | `OwnerWitness`; Notary v1.1.5; Protected Commit Ledger + quorum; the village witness (terrain v1.7) | Load-bearing wherever tested. Open: R1 two-file rollback; Notary H1 (pin gate bypassed by the shipped runners), H2 (interpreter not isolated) |
| Terrain Reader (inv. 4) | Terrain line v1.2–v1.9; Test T | A reader for *proposing*. Poisonable. A counter by construction. Untested as a verifier-side barrier |
| Dwelling (inv. 5) | Dwelling dynamics; Humble Seed basin | Basin is sealed, not attested (R9): evidence is advisory |
| Grace + love + dwelling (inv. 7) | grace-love-dwelling, sealed 12 Oct | Toy model; one leg true by construction; definitions of love and grace open |
| Forgiveness | Theorem draft's "Learning Preservation"; relational-transitions release | Release requires asking. One early implementation FALSIFIED for authorization enforcement (AR-004) |
| Succession / key rotation | Reykjavik v0.7 §3.4–3.5, on paper | PROPOSED, NOT VALIDATED. **No code anywhere.** Round 5 still open |
| Privilege reduction, revocation | Reykjavik v0.7 §3.3 | On paper only. Absent from MLAA |
| Transfer / recombination | **Nothing found** | Reykjavik: descendants inherit "a witnessed snapshot" and a bounded slice, "neither parental H nor full parental T". Inheritance hypothesis H5 failed and was left failed |
| Substrate adapter, post-quantum carriers | **Nothing found** | No post-quantum term in any of the 21 repositories read |
| Gödel residue (§8) | External Authorization theorem draft, 28 May | Proof unaudited; necessity "not adopted as an established result" |

## C. What that adds up to

**Left out by the synthesis, already in your corpus:** the witness; the quorum and commit ledger; privilege reduction and revocation; standing grants for long silence; the succession constitution; the bounded schema for what may cross between generations.

**New in MLAA, with nothing sealed behind it:** carrier succession (and post-quantum carriers at all); transfer of "a biography segment" between lineages; terrain as a verifier-side rule; the claim that the walk alone is sufficient.

Three of those four are where this morning's build found its wounds. The fourth, transfer, worked mechanically — but it moves biography, which your standing rule keeps private. The parts with sealed work behind them held.

**One open item that is new to the whole corpus:** *the witness has to outlive the carrier too.* A commit ledger or witness quorum signed on a carrier that later dies is as forgeable as the lineage it witnessed. Nothing in the corpus covers re-sealing the witness record under a new carrier before the old one is retired. That, not the walk, is the piece "millennial" actually needs.

**A v0.2 by assembly rather than invention** (proposal, yours to rule): Reykjavik v0.7 §3 for governance; Humble Seed v0.7.1 for gate, checkpoint and witness; this build's walk and carrier table on top; terrain returned to the proposer's side until it is read from witnessed ground; invariant 7 held as a research result, not a constitutional invariant, until open items 1 and 2 of its own pack close.

## D. The blind round, scored against the answer key

**ChatGPT — counts.**
- 18 of 18 on verdict and on the refusing entry.
- Its verifier is its own design (a generator and an explicit stack, no recursion). Re-run here in isolation: output byte-identical to its `raw_output.jsonl`; its eight checksums verify.
- Used here as a third verifier over the whole battery: 52 of 52 lineages across both carriers (including ML-DSA-65, which was not in the blind set), and 264 of 264 single-value tampers, same verdict as the reference every time.
- Its own disclosure, which I take at face value: it had reviewed my reference walk in an earlier turn; its verifier was frozen before the vectors arrived; it did not have the key. So: blind to the verdicts, not blind to the reference code.
- It reported both observables — two valid continuations of one genesis (v01, v09) and the cut-back record (v18) — and the two coordinates moving in step. Whether that was unprompted depends on whether it had the report; I cannot tell from here.
- It raised one question I had not: the donor's `recipient_tip` matches the recipient's prior hash, and the spec calls the field a convention. Should the walk require it? Right now it is recorded and not checked (builder's choice 7). Open.

**Grok Expert — does not count as independent.**
- The table matches the key 18 of 18.
- All twelve of its refusal labels are the reference walk's internal reason codes, character for character (`token-unbound`, `transfer-cross-hash`, `succession-not-external` …). Those labels appear in none of the three blind-round files — not the wire spec, not the vector file, not the architecture document. They appear only in my source, my results, my report and the answer key.
- No verifier source and no raw output came back, which the spec asks for.
- Its commentary restates the report's points in the report's phrases ("builder's choices", the two tokens).
- So this is consistent with running my walk or reading my results. It is not evidence of a verifier written from the spec. The test is the one in your standing protocol: ask for the source and raw output as files, and give it vectors it cannot have seen (section E).
- One point is its own and correct: four spec paths had no vector — unknown carrier, succession to an unknown carrier, terrain length mismatch, transfer cycle. The length mismatch was not in my battery either. A gap in my work; three of the four are now covered in r2.

**Where section 10's "independently re-verified" stands:** met for verdicts by one seat, with that seat's stated exposure to the reference code.

## E. Fresh round r2

`mlaa_fresh_vectors_r2.json` — 12 new cases, new keys, never shown to any seat. Same wire spec, byte for byte. Three verifiers (reference, my second, ChatGPT's) agree on every case.

It covers what the first set did not: terrain length mismatch, succession to an unknown carrier, a token with an extra field, a boolean coordinate, uppercase hex, a donor supplied with the wrong founding authorization, a lineage with no entries, and two cases signed with ML-DSA-65.

The transfer-cycle guard remains untested. A cycle needs two hashes that each contain the other; it cannot be built without a hash collision.

Give a seat the wire spec and this file only. The key stays in the zip.

## F. What I read

21 of the 62 repositories on the account, cloned at these commits: profile README `856a801176`, the-terrain-remembers `5089caaee7`, grace-love-dwelling `e4ecaf3990`, humble-seed-lineage-v2 `35c7aac749`, humble-seed `e490a3898c`, living-scs-notary-shelf `c8ef6817c6`, living-supply-chain-security `6de740e90f`, relational-transitions-v0.1 `c575fb959b`, nothing-may-vouch-for-itself `0a2ed3406d`, evergreen-archaeology `8419ac8999`, triadic-in-action-builds `015762ea89`, genesis-validator `304ff05c59`, commons-dwelling-grace `60f799cf3a`, lab-notebook `7053cdc2d9`, digital-life `c95c209215`, raised-not-rented `a7021ca5fe`, organism-whole-environment-batteries `615cf3dfbc`, gospel-positional-reception `f866233a63`, Memory_to_Contemplation `45566fab42`, genesis-seed `0689d5e0e1`, grace-chip-family `ecf9cd95e1`.

Read closely: the profile README; The Terrain Remembers README, root adversary results, v1.7 and v1.8; the grace-love-dwelling README, findings, open items and errata; the full External Authorization draft; the archaeology claim ledger and recovery queue; the Humble Seed residuals; the Notary README and its verification report; the relational-transitions README and report; Reykjavik v0.7 §0 and §3–4.

Everything else in those 21 was searched by keyword, not read. I ran none of it. The other 41 repositories — the archived January set, the codeword repositories, the private `the-room`, and b3-minato-cold-fence, live_swarm and triadic_kenta among them — were not opened. "Nothing found" in the table means nothing found in what I searched.
