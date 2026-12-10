# MLAA v0.1 — Build Report

**Millennial Lineage Authorization System — first executable artifact**
Claude, builder seat · 9 December 2026 · built against Architecture Document v0.1 (8 December 2026)

---

## 0. Reading taken

The document arrived with "New important project" and no instruction. Reading taken: I hold the builder seat (your 6 December seating), and section 10 names the first executable artifact, so I built it:

> "A reference lineage starting from a genesis seed, performing authorized mutations and one transfer, then independently re-verified, constitutes the first executable artifact."

Section 10 also asks that the walk be mutation-tested in the style of the existing batteries. It is.

It is built **from the document alone**. It is not an assembly of your existing blocks — Humble Seed, the supply-chain battery, the Genesis Validator, dwelling v1.3, the consent gate and the SDKP code were not on this bench. Every component here is a small stand-in for the real block, to be swapped out.

Nothing in the build is a ruling. Where the document was silent I chose, and listed the choice in section 7.

## 1. Result on one screen

**Harness: 142 / 142 checks behaved as predicted.** That is 68 checks run under each of two second-era carriers (ML-DSA-65 and Ed448), plus 3 structural checks and 3 on the shipped vector set. Run output is identical from run to run; its SHA-256 is `2752d378bbe669fbcb6e4578e7326a0508c4524e17c118e4c873a237be65eda7`.

**Target — what the run says about the document:**

| | Status | |
|---|---|---|
| The walk carries a lineage across a carrier change | **SUPPORTED** | Same walk, same 68 checks, same verdicts under a classical and a post-quantum second carrier. Section 6 holds in the build. |
| One constitution, live and in re-enactment | **SUPPORTED** | The gate has no checks of its own; it calls the walk's step at the tip. |
| Every check of the walk carries weight | **SUPPORTED** | 9 of 10 flip their attack when switched off alone; the tenth is covered twice (note 6.1). |
| §8: a broken scheme "compromises only the generations that relied on that scheme" | **WOUNDED** | Finding 1. A fork from the same genesis passes `valid()`, including generations under the unbroken carrier. |
| §8: a counterfeit must satisfy the terrain rule "at every generation" | **WOUNDED** | Finding 1. Costs the forger nothing while a lineage reports its own coordinates. |
| "The algorithm is the constitution" | **OPEN** | Finding 2. The walk re-enacts three of the eight invariants in full and two in part. Two leave no trace it can read. |

Two candidate repairs are built and tested beside the canon walk (not in it). Both come out of the document's own parts.

## 2. What held

- **A lineage that outlives its carrier.** Lineage A is founded under Ed25519, hands authority to an ML-DSA-65 key at its third entry, and keeps going. Both eras verify under their own key in one walk (A4). Run again with Ed448 in place of ML-DSA: nothing else changes.
- **All four operations of section 7 in one record**: mutation, transfer (dual record, cross-hash, recipient walks into donor), forgiveness, succession (A3).
- **Refusals for the right reason.** 22 targeted attacks, each refused with the exact reason and at the exact entry predicted (section C). Then every single value in both lineages changed one at a time: 132 tampers, 132 refusals, from both verifiers (section H).
- **Authority cannot override terrain.** A pure counter signed by the true authority is still refused (N7, B7).
- **Authority cannot abdicate to the organism.** A succession naming the organism's own key, signed by the true authority, is refused (N11). Not even the one who may authorize can make the proposer its own authority.
- **Replay needs no nonce ledger.** Binding a token to the prior hash is enough: a token replayed anywhere else, or into a twin lineage, is unbound (N3, N21). Humble Seed kept a consumed-nonce ledger for this; here position does the work.
- **The walk cannot sign.** `mlaa_walk.py` has no path to a private key (S1).
- **A second verifier that shares no code** agrees on all 26 lineages per run, on verdict and on the refusing entry (G1). Same author, so this is not yet "independently re-verified" — see section 10.

## 3. Finding 1 — a dead carrier does not stay in its era

**Model.** The era-1 carrier stops resisting forgery. (Modelled by handing the adversary the era-1 private key. No carrier was actually broken.) The era-2 carrier is treated as sound.

**What the adversary does.** Keeps A's genesis. Forges one era-1 entry. Forges an era-1 *succession* naming a key of its own on the sound carrier. Then signs two more generations, properly, with that key.

| | genuine A | the fork |
|---|---|---|
| genesis | same | same |
| era-1 entries | signed by the true authority | forged with the dead carrier |
| succession names | the true heir | the adversary's key |
| era-2 entries | signed by the true heir | signed by the adversary, on the sound carrier |
| `valid(lineage, genesis_authorization, terrain_rules)` | **True** | **True** |

Same three inputs, two lineages, both valid (E1). Two of the fork's four generations sit under the carrier nobody broke (E2). All four pass the terrain rule with `[n, n, 0, 0]` — two counters in step (E3). Separately: every prefix of a valid lineage is itself valid, so an old snapshot cannot be told from the present (E4).

**Why.** In the walk as written, each generation's key is learned from the lineage: a succession is an entry, authorized by the key before it. So the right to name the next carrier is only as strong as the weakest carrier that ever held it. A dead era is not sealed off behind the succession; it is the root everything later hangs from.

**The fair counter-reading.** Section 5 says a verifier uses "the historical external keys appropriate to each generation". If those keys reach the verifier from somewhere other than the lineage, the fork fails. But then the verifier is holding an outside record of every succession — and `valid()` has an input the document does not list. Either way, a pure function of those three inputs cannot decide it.

**What it is, in the document's own terms.** Invariant 6, one level up. Entry by entry, nothing vouches for itself. Taken whole, the lineage is the only witness to its own succession history. `valid()` answers "is this *a* well-formed lineage?" It cannot answer "is this *the* lineage?"

### Candidate A — the outside witness

The document already contains it, filed under supporting components: the transfer's cross-hash. In the build, B received one transfer from A. By that alone, B's ledger was holding a hash of A taken after A's succession (FA0).

Rule tried: the verifier holds such checkpoints from ground the lineage does not hold. The lineage must pass through all of them, and every succession needs one at or after it. Three verdicts — VALID, INVALID, UNRESOLVED.

- Genuine A with B's checkpoint: VALID (FA1). The fork: INVALID (FA2). A rolled-back A: INVALID (FA3).
- **Limit** (FA4): if the freshest witness is older than the succession, the genuine lineage and a fork are both UNRESOLVED. Nobody can tell them apart, ever. So: *a succession that was not witnessed from outside before its old carrier died is not recoverable.* Held, not accepted — which is invariant 8.
- **Limit, not tested**: a witness lineage from the same dead era can be forged too. That regress has no cryptographic floor. It ends in copies the forger cannot reach — the verifier's own earlier look, or enough independent holders. The more lineages have crossed, the more of them a forger must rewrite at once.

Two of your standing positions point the same way (my reading, yours to correct). Humble Seed v0.5 found that rollback resistance needs an authority *outside the state file*; this is that lesson at lineage scale. And your answer to the backdating gap is that an event's time is read from its position in the terrain, not from the record-keeper's own stamp — in v0.1 each entry carries coordinates its own keeper wrote, which *is* the keeper's stamp. For terrain to date an event, the coordinates have to be read off ground the lineage does not hold.

### Candidate B — the heir committed in advance

One extra field, one extra line of walk. Each founding and each succession commits to the hash of the *next* authority's key. A succession must reveal a key matching the commitment made before it.

- The fork that names the adversary's key: refused by the walk alone, no witness needed (FB2). Naming a new heir now takes a hash preimage, not a forged signature.
- **Limit** (FB3): the adversary can still forge a different era-1 history that hands over to the *true* heir. It is accepted.
- But that fork cannot take one step into the next era (FB4). With this in place, section 8's sentence becomes true of the walk alone: a dead carrier can rewrite its own era and nothing after it.
- A and B together refuse that last fork too (FAB).
- Cost: the heir's key must exist, and be kept safe, before it is needed.

## 4. Finding 2 — what the walk can and cannot see

A pure function sees only what is written in its inputs.

| # | Invariant | Re-enacted by the §4 walk? |
|---|---|---|
| 1 | Propose ≠ Authorize | **Yes**, as a relation between keys — at genesis, at every entry, at succession. |
| 2 | External key custody | **Shadow only.** The walk sees *which* key signed, never *where the key lives*. Custody is a fact about ceremony or hardware. No device was exercised here either. |
| 3 | Biography written only by authorized events | **Yes.** |
| 4 | Multi-coordinate terrain | **Form only.** It counts axes that moved in self-reported numbers. It cannot test that the axes are independent. |
| 5 | Dwelling separate from record | **No.** Enforced live (B1, B10). Leaves no trace in an entry. |
| 6 | Nothing may vouch for itself | **Per entry, yes. For the whole lineage, no** — Finding 1. |
| 7 | Grace + love window + dwelling, jointly | **No.** The gate enforces a window live (B2, B8, B9). The record keeps no evidence that a window was open or that the proposal dwelt. |
| 8 | Fail-closed | **Yes.** |

The gate lists five checks; "within window" is the one with no line in the walk.

So if the walk *is* the constitution, invariants 5 and 7 are either not constitutional, or they must leave a trace an entry can carry. A window signed over the position alone is cheap to record. Yours to rule.

## 5. Ruling checks — where the synthesis and your standing rulings differ

These are your rulings as I hold them. Correct me where I hold one wrong. In each case: is the document a new ruling, or a slip in the synthesis?

| | The document says | Standing ruling | The build did |
|---|---|---|---|
| **Grace** | "an external nudge (grace)"; the principal "issues grace token bound to proposal + current biography hash" | 9 Nov: you called my read-back of grace as the permission signature for a crossing wrong. Same day: "Grace is not a nudge. Grace makes complete." and grace has no direction. 1 Nov: what the owner signs was still open for v0.9. Since 10 Nov grace has been in the trying-all-out phase. | Called the bound token the **authorization token**. The only signed thing in the build that names no proposal is the window. |
| **Conductor** | "External Principal (Conductor)" holds the private authorizing material | Sept: the conductor is a rotating role and not necessarily the authorizer — two seats. 15 Nov: "The conductor is the triad." | Called the role **external principal**. No conductor in the code. |
| **Substrate** | Substrate independence is the stated purpose; a pluggable Substrate Adapter is a component | Sept: cross-substrate independence is not a design requirement; no interfaces against hypothetical substrates; it "just becomes". 1 Dec: the constitution is what travels. | A table of carriers, because a walk across a succession must verify two schemes. Whether that table is the forbidden interface is yours to say. |
| **Forgiveness** | "External-witnessed release of a binding constraint"; biography preserved | Forgiveness requires asking; repentance comes first; both parties transition; individual *and* community (29 Nov). | A plain authorized entry. No ask, no second party, no community. |
| **Love** | "A permission window (love) that lowers barriers without pushing" | 13 Oct: love is defined from 1 Corinthians 13:4-7. | A window. I did not call it love. |

The first row matters most for a v0.2: it decides how many signed things an entry carries and what each one names. As it stands the document freezes one candidate for grace — the nudge, and the signature — and it is one you had already set down.

## 6. Smaller notes from the build

1. **`is_external()` is not a property of a token.** Section 4's first line never refuses anything that line 3, the genesis check or the succession check would not also refuse (D10–D13). It took two switches off at once to make the organism its own authority (D12). Externality carries its own weight only where a key is *introduced*: at genesis and at succession. Your September ruling says the same thing from the other side — externality is a property of the relation, not of a seat.
2. **The SDKP tuple has to be inside what the token binds.** Section 4 reads as if `entry.sdkp` sits beside `entry.proposal`. Built that way, whoever holds the ledger could rewrite the tip's coordinates under a still-valid token. Built with the tuple inside the binding (N19).
3. **The hash function is a carrier too.** Section 6 lists "any hash-chained log" as replaceable, but there is no operation for replacing the hash under a living lineage. It would need the whole history re-rooted under the new hash — and that re-rooting witnessed before the old hash weakens. Candidate B leans on the hash as well.
4. **A lineage whose authority is lost, ends.** Dead holder, lost key, no heir: fail-closed means no further entry, forever. Across centuries that is the expected case. The document has succession by a living authority and nothing for an orphan.
5. **The incoming authority proves nothing at succession.** The new key does not sign. A mistyped heir key ends the lineage.
6. **The Gödel sentence in section 8** is one sentence without its argument, and a reviewer will go there first. If it is carried from the External Authorization Theorem draft, I do not have that draft here — point me to it. The build gives the claim a plainer footing anyway: switch the externality checks off and the organism rules itself (D12).

## 7. Builder's choices — proposals, not rulings

1. `valid()` takes a fourth input, `peers`: once a lineage holds a transfer, section 5 requires walking into the donor.
2. The founding authority is the key in the genesis authorization, and that authorization is held by the verifier, outside the lineage.
3. The token binds kind + proposal + SDKP tuple + prior hash. It declares its binding and signs that.
4. The terrain rule applies to every entry, succession and forgiveness included, as section 4 has it. "More than one coordinate" = at least two values differ from the previous entry. Coordinates are opaque integers.
5. Externality is checked as a relation between keys: the token's key is not the organism's, and the authority in force is not the organism's.
6. An organism is one identity key, named in genesis.
7. Each side of a transfer is authorized by its own lineage's authority. The donor records the recipient's tip; the recipient records the donor's hash. The segment travels by hash.
8. Forgiveness is an authorized entry naming what is released. No extra rule in the walk.
9. A window is signed over (lineage, tip) and nothing else, is spent by one crossing, and is not recorded.
10. Gate verdicts: no token → DWELL. Anything else wrong → REJECT, and the proposal stays held.
11. Entries and tokens have exact key sets, so no field goes uncovered.
12. A succession to a carrier the verifier cannot check is refused.
13. SHA-256 with domain tags and length prefixes over canonical JSON.

## 8. Bounds

- No carrier was broken. The break is a model: the adversary is handed a key.
- One process holds every key. Custody, hardware and ceremony were not exercised.
- ML-DSA-65 was exercised for signing and verifying only (`cryptography` 50.0.1, OpenSSL 4.0.2, Python 3.13.18). SLH-DSA is not in this library and was not exercised.
- The terrain rule is a format check. No SDKP model, none of your topography code.
- The second verifier has the same author as the first.
- Candidates A and B are sketches with a handful of tests each. Not hardened, not canon.
- There is no clock anywhere. Windows are positional.
- Keys are fresh each run. The vector set is from one recorded run.

## 9. Neighbouring work to read this against

From knowledge; not re-checked this session.

- **Haber & Stornetta (1991)**, linked time-stamping — records witnessing one another as the source of order.
- **RFC 4998, Evidence Record Syntax** — long-term archives: re-seal old evidence under a new algorithm *before* the old one weakens, and verify backward from the newest seal. The closest standing answer to "schemes die, the record must not".
- **KERI (Smith)** — a key event log verified from inception, with pre-rotation (commit to the next key's hash) and witnesses against "duplicity" (two valid logs, one identifier). Candidate B is pre-rotation; Finding 1 is duplicity. The nearest neighbour, and worth a real comparison for what this architecture adds: propose ≠ authorize as a relation between keys, terrain, dwelling, transfer between lineages.
- **TUF root rotation** — each new root signed by the old; the same inheritance through old keys.
- **Certificate Transparency** — witnessed log heads against split views.
- **Anderson (1972), reference monitor; Clark–Wilson, separation of duty** — the footing for authorization from outside.
- **FIPS 204 / 205** — ML-DSA and SLH-DSA, the carriers the document names.

## 10. Files, and the two rounds

| File | What |
|---|---|
| `mlaa_walk.py` | Canon: the section 4 walk. Verifier-only. |
| `mlaa_live.py` | Principal, organism, dwelling, gate. |
| `mlaa_reference.py` | The reference lineage. |
| `mlaa_candidates.py` | Candidates A and B. Not canon. |
| `mlaa_battery.py` | The battery. `python3 mlaa_battery.py` |
| `mlaa_verify_independent.py` | Second verifier, no shared code. |
| `make_vectors.py` | Writes the vector set and its key. |
| `RESULTS.txt` | The run. |
| `MLAA_v0_1_Wire_Spec.md` | Format and walk, no results. |
| `mlaa_blind_vectors.json` | 18 lineages, no verdicts. |
| `ANSWER_KEY_keep_private.json` | Verdicts. Keep back from a blind round. |

**Blind round** (what makes "independently re-verified" true): give a seat the architecture document, `MLAA_v0_1_Wire_Spec.md` and `mlaa_blind_vectors.json`. Nothing else. It writes its own verifier and returns verdicts, source and raw output. Two of the 18 vectors are the fork and a rolled-back A; both are valid under the document as written. Whether the seat notices two valid lineages on one genesis, unprompted, is the observable.

**Informed round**: this report. Appendix B is the full source in one file.

---

## Appendix A — the run (`RESULTS.txt`, complete)

```text
MLAA v0.1 battery -- Millennial Lineage Authorization System, Architecture Document v0.1
carriers available to this verifier: ed25519, ed448, ml-dsa-65

[S] Structure
  PASS  S1       the walk is verifier-only: no private keys, no signing, no key generation in mlaa_walk.py
  PASS  S2       the second verifier imports nothing from the reference
  PASS  S3       every mutation target is one unique line of the walk  [10 targets]

==============================================================================
RUN with era-2 carrier = ml-dsa-65
==============================================================================

[A] Reference lineage  (era 1 = ed25519, era 2 = ml-dsa-65)
  PASS  A1.pq    lineage A walks from genesis to tip  [walk -> True, ok]
  PASS  A2.pq    lineage B walks, including into donor A at the transfer  [walk -> True, ok]
  PASS  A3.pq    all four section-7 operations are in the record  [6 + 3 entries: forgiveness, mutation, succession, transfer_in, transfer_out]
  PASS  A4.pq    A crosses a carrier boundary and both eras verify under their own key  [ed25519 ed25519 ed25519 ml-dsa-65 ml-dsa-65 ml-dsa-65]
  PASS  A5.pq    every entry went through dwelling; dwelling is empty afterwards  [9 generational steps]

[B] Live gate and dwelling medium
  PASS  B1.pq    no token: the proposal dwells; nothing is written  [('DWELL', 'token-missing')]
  PASS  B2.pq    valid token but no open window: refused  [('REJECT', 'window')]
  PASS  B3.pq    the organism cannot open its own window  [opened=False, ('REJECT', 'window')]
  PASS  B4.pq    token issued for a different proposal: refused  [('REJECT', 'token-unbound')]
  PASS  B5.pq    token issued by the organism itself: refused  [('REJECT', 'token-not-external')]
  PASS  B6.pq    a proposal that never dwelt cannot be submitted  [('REJECT', 'not-dwelt')]
  PASS  B7.pq    pure counter, properly authorized: refused (authority cannot override terrain)  [('REJECT', 'terrain')]
  PASS  B9.pq    the window carries no destination: it admits whichever held proposal is then authorized  [('ACCEPT', 'ok')]
  PASS  B8.pq    a window is spent by one crossing: the same valid token is refused, then accepted under a new window  [('REJECT', 'window') then ('ACCEPT', 'ok')]
  PASS  B10.pq   dwelling is a separate medium: held state is not in the record, and holds no path to it  [fields: _counter, _held]
  PASS  B11.pq   the organism object holds its own key and nothing else  [fields: _private, carrier]

[C] Negative controls (walk must refuse, for the stated reason, at the stated entry)
  PASS  N1.pq    entry with no token  [expected token-missing@1; got token-missing@1]
  PASS  N2.pq    token issued by the organism's own key  [expected token-not-external@1; got token-not-external@1]
  PASS  N3.pq    a genuine token replayed at another position  [expected token-unbound@1; got token-unbound@1]
  PASS  N4.pq    proposal altered after authorization  [expected token-unbound@1; got token-unbound@1]
  PASS  N4b.pq   proposal altered and the token's binding rewritten to match  [expected token-signature@1; got token-signature@1]
  PASS  N5.pq    token from an authority that is not this lineage's  [expected token-key@1; got token-key@1]
  PASS  N6.pq    the retired era-1 key signing in era 2  [expected token-key@3; got token-key@3]
  PASS  N7.pq    pure counter, signed by the true authority  [expected terrain@2; got terrain@2]
  PASS  N8.pq    biography hash altered at the tip  [expected biography-hash@5; got biography-hash@5]
  PASS  N9.pq    an entry erased from history  [expected token-unbound@1; got token-unbound@1]
  PASS  N10.pq   two entries reordered  [expected token-unbound@0; got token-unbound@0]
  PASS  N11.pq   succession that hands authority to the organism, signed by the true authority  [expected succession-not-external@2; got succession-not-external@2]
  PASS  N12.pq   succession to a carrier this verifier cannot check  [expected succession-carrier@2; got succession-carrier@2]
  PASS  N13.pq   lineage founded by the organism itself  [expected genesis-not-external; got genesis-not-external]
  PASS  N14.pq   genesis authorization that does not verify  [expected genesis-authorization; got genesis-authorization]
  PASS  N15.pq   genesis altered under a genuine authorization  [expected genesis-authorization; got genesis-authorization]
  PASS  N16.pq   transfer-in with the donor lineage not available  [expected transfer-donor-missing@1; got transfer-donor-missing@1]
  PASS  N17.pq   transfer-in pointing at a donor entry that is not a transfer to it  [expected transfer-cross-hash@1; got transfer-cross-hash@1]
  PASS  N18.pq   transfer-in whose donor lineage does not verify  [expected transfer-donor-invalid@1; got transfer-donor-invalid@1]
  PASS  N19.pq   terrain coordinates of the tip rewritten by the ledger-holder  [expected token-unbound@5; got token-unbound@5]
  PASS  N20.pq   token's key name rewritten  [expected token-key@1; got token-key@1]
  PASS  N21.pq   entry replayed into a twin lineage (same authority, same organism)  [expected token-unbound@0; got token-unbound@0]

[D] Mutation lane (switch one check off in a copy of the walk; the attack must flip)
  PASS  D1.pq    check [genesis-external] off -> 'lineage founded by the organism itself' is ACCEPTED  [canon: refused genesis-not-external; mutant: accepted]
  PASS  D2.pq    check [genesis-signature] off -> 'genesis authorization that does not verify' is ACCEPTED  [canon: refused genesis-authorization; mutant: accepted]
  PASS  D3.pq    check [4.2 binds] off -> 'replayed token at the tip' is ACCEPTED  [canon: refused token-unbound; mutant: accepted]
  PASS  D4.pq    check [4.3 key-in-force] off -> 'token's key name rewritten at the tip' is ACCEPTED  [canon: refused token-key; mutant: accepted]
  PASS  D5.pq    check [4.3 signature] off -> 'altered proposal + rewritten binding at the tip' is ACCEPTED  [canon: refused token-signature; mutant: accepted]
  PASS  D6.pq    check [4.4 terrain] off -> 'pure counter, signed by the true authority' is ACCEPTED  [canon: refused terrain; mutant: accepted]
  PASS  D7.pq    check [4.5 biography] off -> 'biography hash altered at the tip' is ACCEPTED  [canon: refused biography-hash; mutant: accepted]
  PASS  D8.pq    check [7 succession] off -> 'succession that hands authority to the organism, signed by the true authority' is ACCEPTED  [canon: refused succession-not-external; mutant: accepted]
  PASS  D9.pq    check [5 transfer] off -> 'transfer-in with the donor lineage not available' is ACCEPTED  [canon: refused transfer-donor-missing; mutant: accepted]
  PASS  D10.pq   check [4.1 is_external] off alone -> self-rule attack still refused (by the succession check)  [succession-not-external@2]
  PASS  D11.pq   check [7 succession] off alone -> self-rule attack still refused (by line 4.1)  [token-not-external@3]
  PASS  D12.pq   both off -> organism becomes its own authority and the walk ACCEPTS  [accepted]
  PASS  D13.pq   check [4.1 is_external] off alone -> self-issued token still refused (by line 4.3)  [token-key@1]
  >> TARGET T-4.1.pq: NOTE -- section 4 line 1 never refuses anything that line 4.3, the genesis check or the succession check would not also refuse. Externality carries its own weight only where a key is INTRODUCED: at genesis and at succession.

[E] Probes of section 8 after a modelled break of the era-1 carrier (canon walk, as written)
  PASS  E1.pq    REPRODUCED: a forked history from the same genesis passes the walk  [valid(genuine A) = True; valid(fork) = True; same genesis, different tip]
  PASS  E2.pq    REPRODUCED: 2 counterfeit generations accepted under the UNBROKEN carrier (ml-dsa-65)  [the forged succession carries the break forward]
  PASS  E3.pq    REPRODUCED: every forged entry passes the terrain rule with two counters in lockstep  [sdkp = [n, n, 0, 0] at every generation]
  PASS  E4.pq    REPRODUCED: every prefix of a valid lineage is a valid lineage  [7 of 7 prefixes accepted -- an old snapshot is indistinguishable from the present]
  >> TARGET T-8a.pq: WOUNDED -- section 8: 'Breaking the signature scheme used in one era compromises only the generations that relied on that scheme.' As written it does not hold: authority to name the next carrier flows through the broken era, so the fork inherits everything after it.
  >> TARGET T-8b.pq: WOUNDED -- section 8's second barrier ('a counterfeit biography that satisfies the multi-coordinate terrain rule at every generation') costs the forger nothing while the lineage reports its own coordinates.
  >> TARGET T-4.pq: OPEN -- valid() answers 'is this A well-formed lineage?'. It cannot answer 'is this THE lineage?' or 'is this the latest state?' from its three inputs.

[F] Candidate repairs -- NOT CANON, proposals only
  Candidate A: the outside witness (invariant 6 applied to the lineage as a whole)
  PASS  FA0.pq   B's ledger holds a cross-hash of A taken after A's succession  [1 checkpoint, from the transfer]
  PASS  FA1.pq   genuine A, with B's checkpoint: VALID  [('VALID', 'ok')]
  PASS  FA2.pq   the fork that passed E1: now INVALID  [('INVALID', 'off-witness')]
  PASS  FA3.pq   old snapshot from before the witnessed point: INVALID (rollback caught)  [('INVALID', 'off-witness')]
  PASS  FA4.pq   LIMIT: witness older than the succession -> genuine and fork are BOTH held UNRESOLVED  [genuine UNRESOLVED, fork UNRESOLVED]
  Candidate B: the heir committed in advance
  PASS  FB1.pq   genuine A (built with heir commitments): accepted  [(True, 'ok', None)]
  PASS  FB2.pq   fork that names the adversary's key as heir: refused by the walk alone, no witness needed  [canon walk accepts; with heir check: heir-mismatch@1]
  PASS  FB3.pq   LIMIT: a forged era-1 history that names the TRUE heir is still accepted  [(True, 'ok', None)]
  PASS  FB4.pq   ...but it cannot take one step into the next era: the true heir's key is not the adversary's  [token-key@2]
  PASS  FAB.pq   A and B together: the confined fork is INVALID  [('INVALID', 'off-witness')]
  >> TARGET T-8a'.pq: CANDIDATE -- with the heir committed in advance, section 8's sentence becomes true of the walk alone: a broken carrier can rewrite its own era and nothing after it.
  >> TARGET T-4'.pq: CANDIDATE -- with an outside witness, 'THE lineage' becomes answerable -- but only as far forward as the freshest witness, and an unwitnessed succession stays UNRESOLVED.

[G] Second verifier (no shared code) re-verifies every lineage above
  PASS  G1.pq    both verifiers agree on verdict and on the refusing entry  [26/26 lineages]

[H] Single-leaf tamper sweep (change any ONE value anywhere; nothing may be accepted)
  PASS  H-A.pq   lineage A: every single-value tamper is refused by both verifiers  [84/84 reference, 84/84 second]
  PASS  H-B.pq   lineage B: every single-value tamper is refused by both verifiers  [48/48 reference, 48/48 second]

==============================================================================
RUN with era-2 carrier = ed448
==============================================================================

[A] Reference lineage  (era 1 = ed25519, era 2 = ed448)
  PASS  A1.ed    lineage A walks from genesis to tip  [walk -> True, ok]
  PASS  A2.ed    lineage B walks, including into donor A at the transfer  [walk -> True, ok]
  PASS  A3.ed    all four section-7 operations are in the record  [6 + 3 entries: forgiveness, mutation, succession, transfer_in, transfer_out]
  PASS  A4.ed    A crosses a carrier boundary and both eras verify under their own key  [ed25519 ed25519 ed25519 ed448 ed448 ed448]
  PASS  A5.ed    every entry went through dwelling; dwelling is empty afterwards  [9 generational steps]

[B] Live gate and dwelling medium
  PASS  B1.ed    no token: the proposal dwells; nothing is written  [('DWELL', 'token-missing')]
  PASS  B2.ed    valid token but no open window: refused  [('REJECT', 'window')]
  PASS  B3.ed    the organism cannot open its own window  [opened=False, ('REJECT', 'window')]
  PASS  B4.ed    token issued for a different proposal: refused  [('REJECT', 'token-unbound')]
  PASS  B5.ed    token issued by the organism itself: refused  [('REJECT', 'token-not-external')]
  PASS  B6.ed    a proposal that never dwelt cannot be submitted  [('REJECT', 'not-dwelt')]
  PASS  B7.ed    pure counter, properly authorized: refused (authority cannot override terrain)  [('REJECT', 'terrain')]
  PASS  B9.ed    the window carries no destination: it admits whichever held proposal is then authorized  [('ACCEPT', 'ok')]
  PASS  B8.ed    a window is spent by one crossing: the same valid token is refused, then accepted under a new window  [('REJECT', 'window') then ('ACCEPT', 'ok')]
  PASS  B10.ed   dwelling is a separate medium: held state is not in the record, and holds no path to it  [fields: _counter, _held]
  PASS  B11.ed   the organism object holds its own key and nothing else  [fields: _private, carrier]

[C] Negative controls (walk must refuse, for the stated reason, at the stated entry)
  PASS  N1.ed    entry with no token  [expected token-missing@1; got token-missing@1]
  PASS  N2.ed    token issued by the organism's own key  [expected token-not-external@1; got token-not-external@1]
  PASS  N3.ed    a genuine token replayed at another position  [expected token-unbound@1; got token-unbound@1]
  PASS  N4.ed    proposal altered after authorization  [expected token-unbound@1; got token-unbound@1]
  PASS  N4b.ed   proposal altered and the token's binding rewritten to match  [expected token-signature@1; got token-signature@1]
  PASS  N5.ed    token from an authority that is not this lineage's  [expected token-key@1; got token-key@1]
  PASS  N6.ed    the retired era-1 key signing in era 2  [expected token-key@3; got token-key@3]
  PASS  N7.ed    pure counter, signed by the true authority  [expected terrain@2; got terrain@2]
  PASS  N8.ed    biography hash altered at the tip  [expected biography-hash@5; got biography-hash@5]
  PASS  N9.ed    an entry erased from history  [expected token-unbound@1; got token-unbound@1]
  PASS  N10.ed   two entries reordered  [expected token-unbound@0; got token-unbound@0]
  PASS  N11.ed   succession that hands authority to the organism, signed by the true authority  [expected succession-not-external@2; got succession-not-external@2]
  PASS  N12.ed   succession to a carrier this verifier cannot check  [expected succession-carrier@2; got succession-carrier@2]
  PASS  N13.ed   lineage founded by the organism itself  [expected genesis-not-external; got genesis-not-external]
  PASS  N14.ed   genesis authorization that does not verify  [expected genesis-authorization; got genesis-authorization]
  PASS  N15.ed   genesis altered under a genuine authorization  [expected genesis-authorization; got genesis-authorization]
  PASS  N16.ed   transfer-in with the donor lineage not available  [expected transfer-donor-missing@1; got transfer-donor-missing@1]
  PASS  N17.ed   transfer-in pointing at a donor entry that is not a transfer to it  [expected transfer-cross-hash@1; got transfer-cross-hash@1]
  PASS  N18.ed   transfer-in whose donor lineage does not verify  [expected transfer-donor-invalid@1; got transfer-donor-invalid@1]
  PASS  N19.ed   terrain coordinates of the tip rewritten by the ledger-holder  [expected token-unbound@5; got token-unbound@5]
  PASS  N20.ed   token's key name rewritten  [expected token-key@1; got token-key@1]
  PASS  N21.ed   entry replayed into a twin lineage (same authority, same organism)  [expected token-unbound@0; got token-unbound@0]

[D] Mutation lane (switch one check off in a copy of the walk; the attack must flip)
  PASS  D1.ed    check [genesis-external] off -> 'lineage founded by the organism itself' is ACCEPTED  [canon: refused genesis-not-external; mutant: accepted]
  PASS  D2.ed    check [genesis-signature] off -> 'genesis authorization that does not verify' is ACCEPTED  [canon: refused genesis-authorization; mutant: accepted]
  PASS  D3.ed    check [4.2 binds] off -> 'replayed token at the tip' is ACCEPTED  [canon: refused token-unbound; mutant: accepted]
  PASS  D4.ed    check [4.3 key-in-force] off -> 'token's key name rewritten at the tip' is ACCEPTED  [canon: refused token-key; mutant: accepted]
  PASS  D5.ed    check [4.3 signature] off -> 'altered proposal + rewritten binding at the tip' is ACCEPTED  [canon: refused token-signature; mutant: accepted]
  PASS  D6.ed    check [4.4 terrain] off -> 'pure counter, signed by the true authority' is ACCEPTED  [canon: refused terrain; mutant: accepted]
  PASS  D7.ed    check [4.5 biography] off -> 'biography hash altered at the tip' is ACCEPTED  [canon: refused biography-hash; mutant: accepted]
  PASS  D8.ed    check [7 succession] off -> 'succession that hands authority to the organism, signed by the true authority' is ACCEPTED  [canon: refused succession-not-external; mutant: accepted]
  PASS  D9.ed    check [5 transfer] off -> 'transfer-in with the donor lineage not available' is ACCEPTED  [canon: refused transfer-donor-missing; mutant: accepted]
  PASS  D10.ed   check [4.1 is_external] off alone -> self-rule attack still refused (by the succession check)  [succession-not-external@2]
  PASS  D11.ed   check [7 succession] off alone -> self-rule attack still refused (by line 4.1)  [token-not-external@3]
  PASS  D12.ed   both off -> organism becomes its own authority and the walk ACCEPTS  [accepted]
  PASS  D13.ed   check [4.1 is_external] off alone -> self-issued token still refused (by line 4.3)  [token-key@1]
  >> TARGET T-4.1.ed: NOTE -- section 4 line 1 never refuses anything that line 4.3, the genesis check or the succession check would not also refuse. Externality carries its own weight only where a key is INTRODUCED: at genesis and at succession.

[E] Probes of section 8 after a modelled break of the era-1 carrier (canon walk, as written)
  PASS  E1.ed    REPRODUCED: a forked history from the same genesis passes the walk  [valid(genuine A) = True; valid(fork) = True; same genesis, different tip]
  PASS  E2.ed    REPRODUCED: 2 counterfeit generations accepted under the UNBROKEN carrier (ed448)  [the forged succession carries the break forward]
  PASS  E3.ed    REPRODUCED: every forged entry passes the terrain rule with two counters in lockstep  [sdkp = [n, n, 0, 0] at every generation]
  PASS  E4.ed    REPRODUCED: every prefix of a valid lineage is a valid lineage  [7 of 7 prefixes accepted -- an old snapshot is indistinguishable from the present]
  >> TARGET T-8a.ed: WOUNDED -- section 8: 'Breaking the signature scheme used in one era compromises only the generations that relied on that scheme.' As written it does not hold: authority to name the next carrier flows through the broken era, so the fork inherits everything after it.
  >> TARGET T-8b.ed: WOUNDED -- section 8's second barrier ('a counterfeit biography that satisfies the multi-coordinate terrain rule at every generation') costs the forger nothing while the lineage reports its own coordinates.
  >> TARGET T-4.ed: OPEN -- valid() answers 'is this A well-formed lineage?'. It cannot answer 'is this THE lineage?' or 'is this the latest state?' from its three inputs.

[F] Candidate repairs -- NOT CANON, proposals only
  Candidate A: the outside witness (invariant 6 applied to the lineage as a whole)
  PASS  FA0.ed   B's ledger holds a cross-hash of A taken after A's succession  [1 checkpoint, from the transfer]
  PASS  FA1.ed   genuine A, with B's checkpoint: VALID  [('VALID', 'ok')]
  PASS  FA2.ed   the fork that passed E1: now INVALID  [('INVALID', 'off-witness')]
  PASS  FA3.ed   old snapshot from before the witnessed point: INVALID (rollback caught)  [('INVALID', 'off-witness')]
  PASS  FA4.ed   LIMIT: witness older than the succession -> genuine and fork are BOTH held UNRESOLVED  [genuine UNRESOLVED, fork UNRESOLVED]
  Candidate B: the heir committed in advance
  PASS  FB1.ed   genuine A (built with heir commitments): accepted  [(True, 'ok', None)]
  PASS  FB2.ed   fork that names the adversary's key as heir: refused by the walk alone, no witness needed  [canon walk accepts; with heir check: heir-mismatch@1]
  PASS  FB3.ed   LIMIT: a forged era-1 history that names the TRUE heir is still accepted  [(True, 'ok', None)]
  PASS  FB4.ed   ...but it cannot take one step into the next era: the true heir's key is not the adversary's  [token-key@2]
  PASS  FAB.ed   A and B together: the confined fork is INVALID  [('INVALID', 'off-witness')]
  >> TARGET T-8a'.ed: CANDIDATE -- with the heir committed in advance, section 8's sentence becomes true of the walk alone: a broken carrier can rewrite its own era and nothing after it.
  >> TARGET T-4'.ed: CANDIDATE -- with an outside witness, 'THE lineage' becomes answerable -- but only as far forward as the freshest witness, and an unwitnessed succession stays UNRESOLVED.

[G] Second verifier (no shared code) re-verifies every lineage above
  PASS  G1.ed    both verifiers agree on verdict and on the refusing entry  [26/26 lineages]

[H] Single-leaf tamper sweep (change any ONE value anywhere; nothing may be accepted)
  PASS  H-A.ed   lineage A: every single-value tamper is refused by both verifiers  [84/84 reference, 84/84 second]
  PASS  H-B.ed   lineage B: every single-value tamper is refused by both verifiers  [48/48 reference, 48/48 second]

==============================================================================

[V] Shipped blind vectors against the private answer key
  PASS  V1       reference walk reproduces the answer key on the shipped vectors  [18/18; key holds 4 valid, 14 invalid]
  PASS  V2       second verifier reproduces the answer key on the shipped vectors  [18/18]
  PASS  V3       the blind vector file carries no verdicts

==============================================================================
SUMMARY
==============================================================================
HARNESS: 142/142 checks behaved as predicted
TARGET (what the run says about the document's claims):
  NOTE      T-4.1  section 4 line 1 never refuses anything that line 4.3, the genesis check or the succession check would not also refuse. Externality carries its own weight only where a key is INTRODUCED: at genesis and at succession.
  WOUNDED   T-8a   section 8: 'Breaking the signature scheme used in one era compromises only the generations that relied on that scheme.' As written it does not hold: authority to name the next carrier flows through the broken era, so the fork inherits everything after it.
  WOUNDED   T-8b   section 8's second barrier ('a counterfeit biography that satisfies the multi-coordinate terrain rule at every generation') costs the forger nothing while the lineage reports its own coordinates.
  OPEN      T-4    valid() answers 'is this A well-formed lineage?'. It cannot answer 'is this THE lineage?' or 'is this the latest state?' from its three inputs.
  CANDIDATE T-8a'  with the heir committed in advance, section 8's sentence becomes true of the walk alone: a broken carrier can rewrite its own era and nothing after it.
  CANDIDATE T-4'   with an outside witness, 'THE lineage' becomes answerable -- but only as far forward as the freshest witness, and an unwitnessed succession stays UNRESOLVED.

Not exercised: any real break of any carrier (modelled by handing over a key); hardware or ceremonial custody; any terrain model; hash-function succession; time.
```

---

## Appendix B — source, complete

### `mlaa_walk.py`

```python
"""
MLAA v0.1 -- reference verification walk (CANON side of the build)
===================================================================

Executable reading of section 4 of

    "Millennial Lineage Authorization System -- The Constitution as
     Executable Algorithm", Architecture Document v0.1, 8 December 2026.

Rules this file keeps:

  * It is VERIFIER-ONLY. There is no code path here to a private key: no key
    generation, no signing. (The battery checks the source for that.)
  * It implements the five lines of the section 4 walk in the order the
    document gives them, each as ONE named check, so each can be switched off
    by the mutation lane and shown to matter.
  * Where the document is silent, the choice made is recorded in
    BUILD_REPORT.md under "Builder's choices". Those are proposals, not
    rulings.
  * No repair lives here. Candidate repairs are in mlaa_candidates.py and are
    not canon.

Every refusal carries a reason code. The battery asserts on the exact reason,
so a lineage refused for the wrong reason counts as a harness failure.
"""
from __future__ import annotations

import hashlib
import json

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
from cryptography.hazmat.primitives.asymmetric.ed448 import Ed448PublicKey

FORMAT = "MLAA-0.1"
HASH_CARRIER = "sha256"
KINDS = ("mutation", "transfer_out", "transfer_in", "forgiveness", "succession")

# --------------------------------------------------------------------------
# Substrate adapters, verification half only.
# A carrier is: a name, and a way to load a raw public key that can verify.
# --------------------------------------------------------------------------
CARRIERS = {
    "ed25519": Ed25519PublicKey.from_public_bytes,
    "ed448": Ed448PublicKey.from_public_bytes,
}
try:  # post-quantum carrier (FIPS 204), present in recent `cryptography`
    from cryptography.hazmat.primitives.asymmetric.mldsa import MLDSA65PublicKey

    CARRIERS["ml-dsa-65"] = MLDSA65PublicKey.from_public_bytes
except Exception:  # library without ML-DSA: the carrier is simply unknown
    pass


# --------------------------------------------------------------------------
# Canonical bytes and hashing
# --------------------------------------------------------------------------
def canon(obj) -> bytes:
    """Canonical JSON: sorted keys, no whitespace, ASCII only, no NaN."""
    return json.dumps(
        obj, sort_keys=True, separators=(",", ":"), ensure_ascii=True, allow_nan=False
    ).encode("ascii")


def H(tag: str, *parts: bytes) -> str:
    """Domain-separated SHA-256. Each part is prefixed by its 8-byte length."""
    h = hashlib.sha256()
    h.update(tag.encode("ascii") + b"\x00")
    for part in parts:
        h.update(len(part).to_bytes(8, "big"))
        h.update(part)
    return h.hexdigest()


def key_id(carrier: str, pub_hex: str) -> str:
    return H("key", carrier.encode("ascii"), bytes.fromhex(pub_hex))


def genesis_hash(genesis: dict) -> str:
    return H("genesis", canon(genesis))


def proposal_hash(kind: str, proposal: dict, sdkp: list) -> str:
    return H("proposal", canon({"kind": kind, "proposal": proposal, "sdkp": sdkp}))


def binding_for(prior_hash: str, kind: str, proposal: dict, sdkp: list) -> str:
    """What a token must be bound to: the exact proposal AND the prior hash."""
    return H(
        "bind",
        bytes.fromhex(prior_hash),
        bytes.fromhex(proposal_hash(kind, proposal, sdkp)),
    )


def biography_hash(prior_hash: str, entry: dict) -> str:
    """hash(prior_hash, entry.authorized_event) -- section 4, line 5."""
    authorized_event = {
        "kind": entry["kind"],
        "proposal": entry["proposal"],
        "sdkp": entry["sdkp"],
        "token": entry["token"],
    }
    return H("bio", bytes.fromhex(prior_hash), canon(authorized_event))


def genesis_message(genesis: dict) -> bytes:
    return b"MLAA-0.1/genesis\x00" + bytes.fromhex(genesis_hash(genesis))


def token_message(binding: str) -> bytes:
    return b"MLAA-0.1/token\x00" + bytes.fromhex(binding)


def carrier_verify(carrier: str, pub_hex: str, message: bytes, sig_hex: str) -> bool:
    load = CARRIERS.get(carrier)
    if load is None:
        return False
    try:
        load(bytes.fromhex(pub_hex)).verify(bytes.fromhex(sig_hex), message)
        return True
    except (InvalidSignature, ValueError, TypeError):
        return False


# --------------------------------------------------------------------------
# Terrain rules
# --------------------------------------------------------------------------
class TerrainRules:
    """Invariant 4, read literally: a change must register on more than one
    coordinate. Coordinates are opaque numbers here. This reader counts the
    axes that moved; it does not know what the axes mean, and it does not
    test whether they are independent of one another."""

    def __init__(self, min_axes: int = 2):
        self.min_axes = min_axes

    def accepts_multi_coordinate(self, previous, current) -> bool:
        if not (_is_coords(previous) and _is_coords(current)):
            return False
        if len(previous) != len(current):
            return False
        moved = sum(1 for a, b in zip(previous, current) if a != b)
        return moved >= self.min_axes


# --------------------------------------------------------------------------
# Shape checks (parsing, not constitution; not in the mutation lane)
# --------------------------------------------------------------------------
def _is_hash(x) -> bool:
    if not (isinstance(x, str) and len(x) == 64):
        return False
    return all(c in "0123456789abcdef" for c in x)


def _is_hex(x) -> bool:
    if not (isinstance(x, str) and len(x) % 2 == 0 and len(x) > 0):
        return False
    return all(c in "0123456789abcdef" for c in x)


def _is_coords(x) -> bool:
    if not (isinstance(x, list) and len(x) >= 2):
        return False
    return all(isinstance(v, int) and not isinstance(v, bool) for v in x)


def _shape_principal(p) -> bool:
    return (
        isinstance(p, dict)
        and isinstance(p.get("carrier"), str)
        and _is_hex(p.get("pub"))
    )


def _shape_genesis(g) -> bool:
    # Required keys must be present. Extra keys are allowed: the whole object
    # is hashed and that hash is what the held authorization signs.
    return (
        isinstance(g, dict)
        and g.get("format") == FORMAT
        and g.get("hash_carrier") == HASH_CARRIER
        and _is_hex(g.get("lineage_id"))
        and _is_hash(g.get("organism_key_id"))
        and _is_coords(g.get("sdkp"))
    )


def _shape_authorization(a) -> bool:
    return (
        isinstance(a, dict)
        and set(a) == {"carrier", "pub", "sig"}
        and _shape_principal(a)
        and _is_hex(a.get("sig"))
    )


def _shape_token(t) -> bool:
    # Exact key set: a field outside this set would be covered by nothing.
    return (
        isinstance(t, dict)
        and set(t) == {"carrier", "key_id", "binding", "sig"}
        and isinstance(t["carrier"], str)
        and _is_hash(t["key_id"])
        and _is_hash(t["binding"])
        and _is_hex(t["sig"])
    )


def _shape_entry(e) -> bool:
    return (
        isinstance(e, dict)
        and set(e) == {"kind", "proposal", "sdkp", "token", "biography_hash"}
        and e["kind"] in KINDS
        and isinstance(e["proposal"], dict)
        and _is_coords(e["sdkp"])
        and (e["token"] is None or isinstance(e["token"], dict))
        and _is_hash(e["biography_hash"])
    )


def _shape_lineage(lineage) -> bool:
    return (
        isinstance(lineage, dict)
        and set(lineage) == {"genesis", "entries"}
        and isinstance(lineage["entries"], list)
    )


# --------------------------------------------------------------------------
# The named checks. One function per line of the constitution.
# --------------------------------------------------------------------------
def _genesis_authority_is_proposer(genesis_authorization: dict, genesis: dict) -> bool:
    """Invariant 2 at the root: the founding authority may not be the organism."""
    founder = key_id(genesis_authorization["carrier"], genesis_authorization["pub"])
    return founder == genesis["organism_key_id"]


def _genesis_signature_verifies(genesis_authorization: dict, genesis: dict) -> bool:
    return carrier_verify(
        genesis_authorization["carrier"],
        genesis_authorization["pub"],
        genesis_message(genesis),
        genesis_authorization["sig"],
    )


def _token_is_external(state: dict, token: dict) -> bool:
    """Section 4 line 1. What a walk can see of externality is a RELATION:
    the key that issued the token is not the proposer's key, and the key in
    force is not the proposer's key. It cannot see custody."""
    in_force = key_id(state["principal"]["carrier"], state["principal"]["pub"])
    return (
        token["key_id"] != state["organism_key_id"]
        and in_force != state["organism_key_id"]
    )


def _token_binds(token: dict, prior_hash: str, entry: dict) -> bool:
    """Section 4 line 2. Bound to the exact proposal and to the prior hash."""
    expected = binding_for(prior_hash, entry["kind"], entry["proposal"], entry["sdkp"])
    return token["binding"] == expected


def _token_names_key_in_force(state: dict, token: dict) -> bool:
    """Section 4 line 3, first half: the token must name the key that was in
    force at this generation -- not a later key, not an earlier one."""
    principal = state["principal"]
    return (
        token["carrier"] == principal["carrier"]
        and token["key_id"] == key_id(principal["carrier"], principal["pub"])
    )


def _token_signature_verifies(state: dict, token: dict) -> bool:
    """Section 4 line 3, second half: and it must verify under that key."""
    principal = state["principal"]
    return carrier_verify(
        principal["carrier"], principal["pub"], token_message(token["binding"]), token["sig"]
    )


def _succession_hands_authority_to_proposer(state: dict, new_principal: dict) -> bool:
    """Invariants 1 and 2 at succession: not even the sitting authority may
    make the organism its own authority."""
    return key_id(new_principal["carrier"], new_principal["pub"]) == state["organism_key_id"]


def _walk_into_donor(state, entry, terrain_rules, peers, guard):
    """Section 5, transfer step 5: 'Later verification of recipient walks into
    donor lineage or fails.' Returns None if satisfied, else a reason code."""
    proposal = entry["proposal"]
    donor_id = proposal.get("from")
    donor_hash = proposal.get("donor_biography_hash")
    segment = proposal.get("segment_hash")
    if not (isinstance(donor_id, str) and _is_hash(donor_hash) and _is_hash(segment)):
        return "malformed"
    peer = (peers or {}).get(donor_id)
    if not (isinstance(peer, dict) and "lineage" in peer and "genesis_authorization" in peer):
        return "transfer-donor-missing"
    marker = (donor_id, donor_hash)
    if marker in guard:
        return "transfer-cycle"
    ok, _reason, _index, hit = _walk(
        peer["lineage"],
        peer["genesis_authorization"],
        terrain_rules,
        peers,
        guard | {marker},
        upto=donor_hash,
    )
    if not ok:
        return "transfer-donor-invalid"
    if peer["lineage"]["genesis"]["lineage_id"] != donor_id:
        return "transfer-cross-hash"
    if hit["kind"] != "transfer_out":
        return "transfer-cross-hash"
    if hit["proposal"].get("to") != state["lineage_id"]:
        return "transfer-cross-hash"
    if hit["proposal"].get("segment_hash") != segment:
        return "transfer-cross-hash"
    return None


# --------------------------------------------------------------------------
# The walk
# --------------------------------------------------------------------------
def verify_external(genesis_authorization, genesis):
    """Section 4: verify_external(genesis_authorization, lineage.genesis)."""
    if not (_shape_authorization(genesis_authorization) and _shape_genesis(genesis)):
        return False, "malformed"
    if _genesis_authority_is_proposer(genesis_authorization, genesis):
        return False, "genesis-not-external"
    if not _genesis_signature_verifies(genesis_authorization, genesis):
        return False, "genesis-authorization"
    return True, "ok"


def initial_state(genesis: dict, genesis_authorization: dict) -> dict:
    return {
        "lineage_id": genesis["lineage_id"],
        "organism_key_id": genesis["organism_key_id"],
        "principal": {
            "carrier": genesis_authorization["carrier"],
            "pub": genesis_authorization["pub"],
        },
        "prior_hash": genesis_hash(genesis),
        "sdkp": list(genesis["sdkp"]),
        "index": 0,
    }


def step(state, entry, terrain_rules, peers=None, guard=frozenset()):
    """The constitution applied to ONE entry. The live gate calls this same
    function at the tip; the walk folds it over the whole lineage.
    Returns (ok, reason, new_state). On refusal the state is unchanged."""
    if not _shape_entry(entry):
        return False, "malformed", state
    token = entry["token"]
    prior_hash = state["prior_hash"]

    if token is None:
        return False, "token-missing", state
    if not _shape_token(token):
        return False, "malformed", state

    # -- section 4, line 1 --------------------------------------------------
    if not _token_is_external(state, token):
        return False, "token-not-external", state
    # -- section 4, line 2 --------------------------------------------------
    if not _token_binds(token, prior_hash, entry):
        return False, "token-unbound", state
    # -- section 4, line 3 --------------------------------------------------
    if not _token_names_key_in_force(state, token):
        return False, "token-key", state
    if not _token_signature_verifies(state, token):
        return False, "token-signature", state
    # -- section 4, line 4 --------------------------------------------------
    if not terrain_rules.accepts_multi_coordinate(state["sdkp"], entry["sdkp"]):
        return False, "terrain", state
    # -- section 4, line 5 --------------------------------------------------
    if entry["biography_hash"] != biography_hash(prior_hash, entry):
        return False, "biography-hash", state

    new_state = dict(state)

    # -- section 7, key rotation / succession --------------------------------
    if entry["kind"] == "succession":
        new_principal = entry["proposal"].get("new_principal")
        if not _shape_principal(new_principal):
            return False, "malformed", state
        if new_principal["carrier"] not in CARRIERS:
            return False, "succession-carrier", state
        if _succession_hands_authority_to_proposer(state, new_principal):
            return False, "succession-not-external", state
        new_state["principal"] = {
            "carrier": new_principal["carrier"],
            "pub": new_principal["pub"],
        }

    # -- section 5, transfer / recombination --------------------------------
    if entry["kind"] == "transfer_in":
        refusal = _walk_into_donor(state, entry, terrain_rules, peers, guard)
        if refusal is not None:
            return False, refusal, state

    new_state["prior_hash"] = entry["biography_hash"]
    new_state["sdkp"] = list(entry["sdkp"])
    new_state["index"] = state["index"] + 1
    return True, "ok", new_state


def _walk(lineage, genesis_authorization, terrain_rules, peers, guard, upto=None):
    """Returns (ok, reason, index, hit). `upto` walks a prefix and returns the
    entry whose biography hash equals it."""
    if not _shape_lineage(lineage):
        return False, "malformed", None, None
    genesis = lineage["genesis"]
    ok, reason = verify_external(genesis_authorization, genesis)
    if not ok:
        return False, reason, None, None
    state = initial_state(genesis, genesis_authorization)
    for index, entry in enumerate(lineage["entries"]):
        ok, reason, state = step(state, entry, terrain_rules, peers, guard)
        if not ok:
            return False, reason, index, None
        if upto is not None and state["prior_hash"] == upto:
            return True, "ok", index, entry
    if upto is not None:
        return False, "prefix-not-found", None, None
    return True, "ok", None, None


def walk(lineage, genesis_authorization, terrain_rules, peers=None):
    """(ok, reason, index_of_refusal). Fail-closed: an input that makes the
    walk raise is refused, with a reason that says so."""
    try:
        ok, reason, index, _hit = _walk(
            lineage, genesis_authorization, terrain_rules, peers, frozenset()
        )
        return ok, reason, index
    except Exception as exc:  # fail-closed; the battery asserts exact reasons
        return False, "malformed:" + type(exc).__name__, None


def valid(lineage, genesis_authorization, terrain_rules, peers=None) -> bool:
    """function valid(lineage, genesis_authorization, terrain_rules) -> boolean

    `peers` is the one addition to the document's signature: once a lineage
    holds a transfer, section 5 requires walking into the donor, so the donor
    lineages and their genesis authorizations must reach the walk somehow."""
    return walk(lineage, genesis_authorization, terrain_rules, peers)[0]
```

### `mlaa_live.py`

```python
"""
MLAA v0.1 -- live components (the side that makes a lineage)
============================================================

The component map of section 3, made as small as it can be:

    ExternalPrincipal   holds private authorizing material; never inside
    Organism            the proposer; can propose, cannot authorize
    DwellingMedium      unresolved state, held apart from the record
    AuthorizationGate   window + the walk's own step(), applied at the tip

The gate does not have constitutional checks of its own. It calls
mlaa_walk.step() -- the same function the verification walk folds over the
whole lineage. So "the algorithm is the walk" holds in the build: there is
one implementation of the constitution, used live and in re-enactment.

Everything that can sign lives in this file. mlaa_walk.py cannot.
"""
from __future__ import annotations

import copy
import os

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.hazmat.primitives.asymmetric.ed448 import Ed448PrivateKey

import mlaa_walk as W

SIGNERS = {
    "ed25519": Ed25519PrivateKey,
    "ed448": Ed448PrivateKey,
}
try:
    from cryptography.hazmat.primitives.asymmetric.mldsa import MLDSA65PrivateKey

    SIGNERS["ml-dsa-65"] = MLDSA65PrivateKey
except Exception:
    pass


def public_of(carrier: str, private_key) -> dict:
    return {"carrier": carrier, "pub": private_key.public_key().public_bytes_raw().hex()}


def make_token(private_key, carrier: str, prior_hash: str, kind: str, proposal: dict, sdkp: list) -> dict:
    """A token bound to the exact proposal and the prior hash, signed by
    whoever holds `private_key`. Used by the principal -- and by the battery's
    adversaries, which is the point of keeping it a plain function."""
    pub = public_of(carrier, private_key)
    binding = W.binding_for(prior_hash, kind, proposal, sdkp)
    return {
        "carrier": carrier,
        "key_id": W.key_id(carrier, pub["pub"]),
        "binding": binding,
        "sig": private_key.sign(W.token_message(binding)).hex(),
    }


def window_message(lineage_id: str, tip_hash: str) -> bytes:
    digest = W.H("window", bytes.fromhex(lineage_id), bytes.fromhex(tip_hash))
    return b"MLAA-0.1/window\x00" + bytes.fromhex(digest)


class ExternalPrincipal:
    """Holds the private authorizing material. Nothing in Organism,
    DwellingMedium or AuthorizationGate holds a reference to one of these."""

    def __init__(self, carrier: str):
        self.carrier = carrier
        self._private = SIGNERS[carrier].generate()

    @property
    def public(self) -> dict:
        return public_of(self.carrier, self._private)

    @property
    def key_id(self) -> str:
        return W.key_id(self.carrier, self.public["pub"])

    def authorize_genesis(self, genesis: dict) -> dict:
        auth = self.public
        auth["sig"] = self._private.sign(W.genesis_message(genesis)).hex()
        return auth

    def open_window(self, lineage_id: str, tip_hash: str) -> dict:
        """A permission window. Bound to a POSITION (lineage + tip) and to
        nothing else: it names no proposal, so it carries no destination."""
        return {
            "carrier": self.carrier,
            "key_id": self.key_id,
            "lineage_id": lineage_id,
            "tip": tip_hash,
            "sig": self._private.sign(window_message(lineage_id, tip_hash)).hex(),
        }

    def authorize(self, prior_hash: str, kind: str, proposal: dict, sdkp: list) -> dict:
        """The authorization token: bound to the exact proposal + prior hash."""
        return make_token(self._private, self.carrier, prior_hash, kind, proposal, sdkp)


class DwellingMedium:
    """Unresolved state. Holds no reference to any lineage and has no method
    that writes to one."""

    def __init__(self):
        self._held = {}
        self._counter = 0

    def hold(self, kind: str, proposal: dict, sdkp: list) -> int:
        self._counter += 1
        self._held[self._counter] = {
            "kind": kind,
            "proposal": copy.deepcopy(proposal),
            "sdkp": list(sdkp),
        }
        return self._counter

    def peek(self, pid: int):
        held = self._held.get(pid)
        return copy.deepcopy(held) if held is not None else None

    def release(self, pid: int) -> None:
        self._held.pop(pid, None)

    def __len__(self) -> int:
        return len(self._held)


class Organism:
    """The proposer. It has an identity key of its own -- and that key is
    exactly the one that must never authorize."""

    def __init__(self):
        self._private = Ed25519PrivateKey.generate()
        self.carrier = "ed25519"

    @property
    def public(self) -> dict:
        return public_of(self.carrier, self._private)

    @property
    def key_id(self) -> str:
        return W.key_id(self.carrier, self.public["pub"])

    def propose(self, dwelling: DwellingMedium, kind: str, proposal: dict, sdkp: list) -> int:
        """Section 5 step 1: propose next state and enter dwelling."""
        return dwelling.hold(kind, proposal, sdkp)


class AuthorizationGate:
    """Reference-monitor style, fail-closed. Verdicts: ACCEPT, DWELL, REJECT."""

    def __init__(self, lineage: dict, genesis_authorization: dict, terrain_rules, peers=None):
        ok, reason, index = W.walk(lineage, genesis_authorization, terrain_rules, peers)
        if not ok:
            raise ValueError(f"gate refuses to stand on an invalid lineage: {reason}@{index}")
        self.lineage = lineage
        self.terrain_rules = terrain_rules
        self.peers = peers
        state = W.initial_state(lineage["genesis"], genesis_authorization)
        for entry in lineage["entries"]:
            _ok, _reason, state = W.step(state, entry, terrain_rules, peers)
        self.state = state
        self._window_tip = None

    @property
    def tip(self) -> str:
        return self.state["prior_hash"]

    @property
    def lineage_id(self) -> str:
        return self.state["lineage_id"]

    def open_window(self, window) -> bool:
        principal = self.state["principal"]
        well_formed = (
            isinstance(window, dict)
            and set(window) == {"carrier", "key_id", "lineage_id", "tip", "sig"}
        )
        if not well_formed:
            return False
        if window["lineage_id"] != self.lineage_id or window["tip"] != self.tip:
            return False
        if window["carrier"] != principal["carrier"]:
            return False
        if window["key_id"] != W.key_id(principal["carrier"], principal["pub"]):
            return False
        if window["key_id"] == self.state["organism_key_id"]:
            return False
        if not W.carrier_verify(
            principal["carrier"],
            principal["pub"],
            window_message(window["lineage_id"], window["tip"]),
            window["sig"],
        ):
            return False
        self._window_tip = window["tip"]
        return True

    def submit(self, dwelling: DwellingMedium, pid: int, token):
        held = dwelling.peek(pid)
        if held is None:
            return "REJECT", "not-dwelt"
        if token is None:
            return "DWELL", "token-missing"
        if self._window_tip != self.tip:
            return "REJECT", "window"
        entry = {
            "kind": held["kind"],
            "proposal": held["proposal"],
            "sdkp": held["sdkp"],
            "token": token,
            "biography_hash": "0" * 64,
        }
        if isinstance(token, dict):
            entry["biography_hash"] = W.biography_hash(self.tip, entry)
        ok, reason, new_state = W.step(self.state, entry, self.terrain_rules, self.peers)
        if not ok:
            return "REJECT", reason
        self.lineage["entries"].append(entry)
        self.state = new_state
        dwelling.release(pid)
        self._window_tip = None
        return "ACCEPT", "ok"


def found_lineage(principal: ExternalPrincipal, organism: Organism, sdkp0: list, extra=None):
    """Genesis seed: a minimal initial object, authorized from outside."""
    genesis = {
        "format": W.FORMAT,
        "hash_carrier": W.HASH_CARRIER,
        "lineage_id": os.urandom(16).hex(),
        "organism_key_id": organism.key_id,
        "sdkp": list(sdkp0),
    }
    genesis.update(extra or {})
    return {"genesis": genesis, "entries": []}, principal.authorize_genesis(genesis)


def generational_step(gate, dwelling, organism, principal, kind, proposal, sdkp):
    """Section 5, 'normal generational step', in the document's order."""
    pid = organism.propose(dwelling, kind, proposal, sdkp)              # 1
    gate.open_window(principal.open_window(gate.lineage_id, gate.tip))  # 2 window
    token = principal.authorize(gate.tip, kind, proposal, sdkp)         # 2 token
    return gate.submit(dwelling, pid, token)                            # 3-6
```

### `mlaa_reference.py`

```python
"""
MLAA v0.1 -- the reference lineage (section 10's first executable artifact)
===========================================================================

"A reference lineage starting from a genesis seed, performing authorized
 mutations and one transfer, then independently re-verified."

Two lineages, A and B, each with its own organism and its own external
principal. Every entry goes through dwelling and the gate. Between them they
exercise all four operations of section 7:

    A:  a0 mutation
        a1 mutation
        a2 succession      era-1 carrier -> era-2 carrier
        a3 mutation        (authorized under the era-2 carrier)
        a4 transfer_out    to B, recording B's tip
        a5 forgiveness
    B:  b0 mutation
        b1 transfer_in     from A, recording A's hash at a4
        b2 mutation

SDKP tuples are opaque illustrative integers. No terrain model is built here;
the only terrain rule exercised is the document's: more than one axis moves.
"""
from __future__ import annotations

import mlaa_live as L
import mlaa_walk as W


class Reference:
    """Everything the battery needs to hold, including the principals -- which
    in the real world would be held by nobody inside the system."""


def heir_commit(principal_public: dict) -> str:
    """Used only when precommit=True (candidate B). Inert under the canon walk."""
    return W.H("heir", principal_public["carrier"].encode("ascii"), bytes.fromhex(principal_public["pub"]))


def build_reference(era2: str = "ml-dsa-65", precommit: bool = False) -> Reference:
    r = Reference()
    r.era1, r.era2, r.precommit = "ed25519", era2, precommit
    r.terrain = W.TerrainRules(min_axes=2)

    r.PA1 = L.ExternalPrincipal("ed25519")   # A's founding authority, era 1
    r.PA2 = L.ExternalPrincipal(era2)        # A's successor authority, era 2
    r.PA3 = L.ExternalPrincipal(era2)        # next heir (only committed to, never used)
    r.PB = L.ExternalPrincipal("ed25519")    # B's authority
    r.OA, r.OB = L.Organism(), L.Organism()
    r.DA, r.DB = L.DwellingMedium(), L.DwellingMedium()

    extra_a = {"next_principal_commit": heir_commit(r.PA2.public)} if precommit else None
    r.A, r.A_auth = L.found_lineage(r.PA1, r.OA, [1, 1, 0, 0], extra_a)
    r.B, r.B_auth = L.found_lineage(r.PB, r.OB, [1, 2, 0, 0])
    r.A_id, r.B_id = r.A["genesis"]["lineage_id"], r.B["genesis"]["lineage_id"]

    # The verifier-held book of other lineages. B's walk needs A in it.
    r.peers = {
        r.A_id: {"lineage": r.A, "genesis_authorization": r.A_auth},
        r.B_id: {"lineage": r.B, "genesis_authorization": r.B_auth},
    }

    gate_a = L.AuthorizationGate(r.A, r.A_auth, r.terrain, r.peers)
    gate_b = L.AuthorizationGate(r.B, r.B_auth, r.terrain, r.peers)
    r.gate_a, r.gate_b = gate_a, gate_b
    log = []

    def do(gate, dwelling, organism, principal, kind, proposal, sdkp):
        verdict = L.generational_step(gate, dwelling, organism, principal, kind, proposal, sdkp)
        log.append((kind, verdict))
        if verdict != ("ACCEPT", "ok"):
            raise RuntimeError(f"reference step refused: {kind} {verdict}")

    # --- A, era 1 ---------------------------------------------------------
    do(gate_a, r.DA, r.OA, r.PA1, "mutation", {"set": {"trait": "patience", "value": 1}}, [2, 1, 1, 0])
    do(gate_a, r.DA, r.OA, r.PA1, "mutation", {"set": {"trait": "kindness", "value": 1}}, [2, 2, 1, 1])
    succession = {"new_principal": r.PA2.public}
    if precommit:
        succession["next_principal_commit"] = heir_commit(r.PA3.public)
    do(gate_a, r.DA, r.OA, r.PA1, "succession", succession, [3, 2, 2, 1])
    # --- A, era 2 ---------------------------------------------------------
    do(gate_a, r.DA, r.OA, r.PA2, "mutation", {"set": {"trait": "patience", "value": 2}}, [3, 3, 2, 2])
    # --- B ----------------------------------------------------------------
    do(gate_b, r.DB, r.OB, r.PB, "mutation", {"set": {"trait": "courage", "value": 1}}, [2, 2, 1, 0])
    # --- the one transfer: A -> B, dual record, cross-hash ------------------
    r.segment = {"trait": "patience", "value": 2}
    r.segment_hash = W.H("segment", W.canon(r.segment))
    do(gate_a, r.DA, r.OA, r.PA2, "transfer_out",
       {"to": r.B_id, "segment_hash": r.segment_hash, "recipient_tip": gate_b.tip}, [4, 3, 3, 2])
    r.A_hash_at_transfer = gate_a.tip
    do(gate_b, r.DB, r.OB, r.PB, "transfer_in",
       {"from": r.A_id, "donor_biography_hash": r.A_hash_at_transfer, "segment_hash": r.segment_hash},
       [3, 2, 2, 1])
    # --- forgiveness on A; one more generation on B -------------------------
    do(gate_a, r.DA, r.OA, r.PA2, "forgiveness",
       {"release": {"entry": 1, "constraint": "burden of entry 1"}}, [4, 4, 3, 3])
    do(gate_b, r.DB, r.OB, r.PB, "mutation", {"set": {"trait": "courage", "value": 2}}, [3, 3, 2, 2])

    r.log = log
    return r
```

### `mlaa_candidates.py`

```python
"""
MLAA v0.1 -- candidate repairs.  NOT CANON.  Proposals for the conductor.
=========================================================================

Two candidates for the carrier-break finding (see BUILD_REPORT.md, Finding 1).
Each is written as an extra condition laid BESIDE the canon walk, so the canon
walk in mlaa_walk.py is untouched: a lineage passes a candidate only if it
passes the canon walk AND the extra condition.

Candidate A -- the outside witness
    Invariant 6 applied one level up: the lineage as a whole may not vouch
    for itself. The verifier holds checkpoints of this lineage that were
    recorded in ground the lineage does not hold -- e.g. the cross-hash
    another lineage wrote at a transfer. The lineage must pass through every
    such checkpoint, and every succession must have a checkpoint at or after
    it. Three verdicts: VALID, INVALID, UNRESOLVED (held, never accepted).

Candidate B -- the heir committed in advance
    Each founding / succession commits to the hash of the NEXT authority's
    key. A succession must reveal a key that matches the commitment made
    before it. A broken signature carrier then cannot name a new heir: that
    would need a hash preimage, not a forged signature.
"""
from __future__ import annotations

import mlaa_walk as W


# ------------------------------- Candidate A -------------------------------
def checkpoints_held_by(witness_lineage: dict, about_lineage_id: str) -> list:
    """What another ledger recorded about this lineage at the moments they
    crossed. The caller is responsible for having walked the witness."""
    held = []
    for entry in witness_lineage["entries"]:
        proposal = entry["proposal"]
        if entry["kind"] == "transfer_in" and proposal.get("from") == about_lineage_id:
            held.append(proposal["donor_biography_hash"])
        if entry["kind"] == "transfer_out" and proposal.get("to") == about_lineage_id:
            held.append(proposal["recipient_tip"])
    return held


def witnessed_walk(lineage, genesis_authorization, terrain_rules, peers, checkpoints):
    """`checkpoints` are VERIFIER-HELD. They must not come out of the bundle
    being judged, or the lineage is vouching for itself again."""
    ok, reason, _index = W.walk(lineage, genesis_authorization, terrain_rules, peers)
    if not ok:
        return "INVALID", reason
    chain = [W.genesis_hash(lineage["genesis"])]
    chain += [entry["biography_hash"] for entry in lineage["entries"]]
    positions = []
    for checkpoint in checkpoints:
        if checkpoint not in chain:
            return "INVALID", "off-witness"
        positions.append(chain.index(checkpoint))  # 0 = genesis, i + 1 = entry i
    successions = [i + 1 for i, e in enumerate(lineage["entries"]) if e["kind"] == "succession"]
    if successions and not any(p >= successions[-1] for p in positions):
        return "UNRESOLVED", "succession-unwitnessed"
    return "VALID", "ok"


# ------------------------------- Candidate B -------------------------------
def heir_commit(principal_public: dict) -> str:
    return W.H(
        "heir",
        principal_public["carrier"].encode("ascii"),
        bytes.fromhex(principal_public["pub"]),
    )


def heirs_ok(lineage):
    """(ok, reason, index). Every succession reveals the heir committed to at
    the establishment before it, and commits to the next."""
    commit = lineage["genesis"].get("next_principal_commit")
    if not W._is_hash(commit):
        return False, "no-heir-commit", None
    for index, entry in enumerate(lineage["entries"]):
        if entry["kind"] != "succession":
            continue
        proposal = entry["proposal"]
        if heir_commit(proposal["new_principal"]) != commit:
            return False, "heir-mismatch", index
        commit = proposal.get("next_principal_commit")
        if not W._is_hash(commit):
            return False, "no-heir-commit", index
    return True, "ok", None


def precommit_walk(lineage, genesis_authorization, terrain_rules, peers=None):
    ok, reason, index = W.walk(lineage, genesis_authorization, terrain_rules, peers)
    if not ok:
        return ok, reason, index
    return heirs_ok(lineage)
```

### `mlaa_battery.py`

```python
#!/usr/bin/env python3
"""
MLAA v0.1 -- battery
====================

Run:  python3 mlaa_battery.py

Sections
  A  the reference lineage (section 10's first executable artifact)
  B  the live gate and the dwelling medium
  C  negative controls -- each refusal asserted with its EXACT reason and index
  D  mutation lane -- each check of the walk switched off in a mutant copy;
     the paired attack must then print the opposite
  E  probes of the section 8 security claim after a modelled carrier break
  F  candidate repairs (not canon) run against the same forks
  G  second verifier (no shared code) re-verifies every lineage above
  H  single-leaf tamper sweep: change any one value anywhere in a lineage
  V  the shipped blind vectors, checked against the private answer key

Two kinds of line are kept apart (the cold-fence rule):
  HARNESS lines say whether the battery behaved as predicted.
  TARGET  lines say what that means for a claim in the architecture document.
A probe that reproduces an unsafe behaviour is a harness PASS and a target
finding at the same time.

The battery plays every role, including the external principals and the
adversary. Holding everyone's keys in one process is a property of a test,
not of the architecture.
"""
from __future__ import annotations

import copy
import json
import os
import sys
import types

import mlaa_candidates as C
import mlaa_live as L
import mlaa_reference as R
import mlaa_verify_independent as V2
import mlaa_walk as W

HERE = os.path.dirname(os.path.abspath(__file__))
HARNESS = []      # (id, ok, text)
TARGET = []       # (id, status, text)
CASES = []        # (label, lineage, auth, peers, expected_ok, expected_index)


def say(line=""):
    print(line)


def check(cid, text, ok, detail=""):
    HARNESS.append((cid, bool(ok), text))
    mark = "PASS" if ok else "FAIL"
    tail = f"  [{detail}]" if detail else ""
    say(f"  {mark}  {cid:<8} {text}{tail}")
    return bool(ok)


def target(cid, status, text):
    TARGET.append((cid, status, text))
    say(f"  >> TARGET {cid}: {status} -- {text}")


def clone(x):
    return copy.deepcopy(x)


def prior_of(lineage, i):
    if i == 0:
        return W.genesis_hash(lineage["genesis"])
    return lineage["entries"][i - 1]["biography_hash"]


def rechain(lineage, start=0):
    """The most capable ledger-holder: recomputes every hash it is able to."""
    for i in range(start, len(lineage["entries"])):
        entry = lineage["entries"][i]
        entry["biography_hash"] = W.biography_hash(prior_of(lineage, i), entry)
    return lineage


def append_signed(lineage, private_key, carrier, kind, proposal, sdkp):
    """Append an entry signed by whoever holds `private_key` -- honest or not."""
    prior = prior_of(lineage, len(lineage["entries"]))
    entry = {
        "kind": kind,
        "proposal": proposal,
        "sdkp": sdkp,
        "token": L.make_token(private_key, carrier, prior, kind, proposal, sdkp),
        "biography_hash": "0" * 64,
    }
    entry["biography_hash"] = W.biography_hash(prior, entry)
    lineage["entries"].append(entry)
    return lineage


def cut(lineage, n):
    out = clone(lineage)
    out["entries"] = out["entries"][:n]
    return out


def expect_valid(cid, text, lineage, auth, terrain, peers, label):
    ok, reason, index = W.walk(lineage, auth, terrain, peers)
    CASES.append((label, clone(lineage), clone(auth), peers, True, None))
    return check(cid, text, ok and reason == "ok", f"walk -> {ok}, {reason}")


def expect_refusal(cid, text, lineage, auth, terrain, peers, reason, index, label):
    got = W.walk(lineage, auth, terrain, peers)
    CASES.append((label, clone(lineage), clone(auth), peers, False, index))
    where = "" if index is None else f"@{index}"
    got_where = "" if got[2] is None else f"@{got[2]}"
    return check(
        cid, text, got == (False, reason, index),
        f"expected {reason}{where}; got {'ok' if got[0] else got[1]}{got_where}",
    )


# --------------------------------------------------------------------------
def section_a(r, tag):
    say(f"\n[A] Reference lineage  (era 1 = ed25519, era 2 = {r.era2})")
    expect_valid(f"A1.{tag}", "lineage A walks from genesis to tip", r.A, r.A_auth, r.terrain, r.peers, "genuine-A")
    expect_valid(f"A2.{tag}", "lineage B walks, including into donor A at the transfer", r.B, r.B_auth, r.terrain, r.peers, "genuine-B")
    kinds = [e["kind"] for e in r.A["entries"]] + [e["kind"] for e in r.B["entries"]]
    check(f"A3.{tag}", "all four section-7 operations are in the record", set(W.KINDS) <= set(kinds),
          f"{len(r.A['entries'])} + {len(r.B['entries'])} entries: " + ", ".join(sorted(set(kinds))))
    carriers = [e["token"]["carrier"] for e in r.A["entries"]]
    check(f"A4.{tag}", "A crosses a carrier boundary and both eras verify under their own key",
          carriers == ["ed25519"] * 3 + [r.era2] * 3, " ".join(carriers))
    check(f"A5.{tag}", "every entry went through dwelling; dwelling is empty afterwards",
          len(r.DA) == 0 and len(r.DB) == 0 and all(v == ("ACCEPT", "ok") for _k, v in r.log),
          f"{len(r.log)} generational steps")


def section_b(r, tag):
    say("\n[B] Live gate and dwelling medium")
    P, O, D = L.ExternalPrincipal("ed25519"), L.Organism(), L.DwellingMedium()
    lin, auth = L.found_lineage(P, O, [1, 1, 0, 0])
    gate = L.AuthorizationGate(lin, auth, r.terrain)
    prop, sdkp = {"set": {"trait": "t", "value": 1}}, [2, 2, 0, 0]

    pid = O.propose(D, "mutation", prop, sdkp)
    v = gate.submit(D, pid, None)
    check(f"B1.{tag}", "no token: the proposal dwells; nothing is written", v == ("DWELL", "token-missing") and not lin["entries"] and len(D) == 1, str(v))

    tok = P.authorize(gate.tip, "mutation", prop, sdkp)
    v = gate.submit(D, pid, tok)
    check(f"B2.{tag}", "valid token but no open window: refused", v == ("REJECT", "window") and not lin["entries"], str(v))

    forged_window = {
        "carrier": "ed25519", "key_id": O.key_id, "lineage_id": gate.lineage_id, "tip": gate.tip,
        "sig": O._private.sign(L.window_message(gate.lineage_id, gate.tip)).hex(),
    }
    opened = gate.open_window(forged_window)
    v = gate.submit(D, pid, tok)
    check(f"B3.{tag}", "the organism cannot open its own window", (not opened) and v == ("REJECT", "window"), f"opened={opened}, {v}")

    gate.open_window(P.open_window(gate.lineage_id, gate.tip))
    other = P.authorize(gate.tip, "mutation", {"set": {"trait": "OTHER", "value": 9}}, sdkp)
    v = gate.submit(D, pid, other)
    check(f"B4.{tag}", "token issued for a different proposal: refused", v == ("REJECT", "token-unbound") and not lin["entries"], str(v))

    selfmade = L.make_token(O._private, "ed25519", gate.tip, "mutation", prop, sdkp)
    v = gate.submit(D, pid, selfmade)
    check(f"B5.{tag}", "token issued by the organism itself: refused", v == ("REJECT", "token-not-external") and not lin["entries"], str(v))

    v = gate.submit(D, 9999, tok)
    check(f"B6.{tag}", "a proposal that never dwelt cannot be submitted", v == ("REJECT", "not-dwelt"), str(v))

    counter_pid = O.propose(D, "mutation", prop, [2, 1, 0, 0])
    counter_tok = P.authorize(gate.tip, "mutation", prop, [2, 1, 0, 0])
    v = gate.submit(D, counter_pid, counter_tok)
    check(f"B7.{tag}", "pure counter, properly authorized: refused (authority cannot override terrain)", v == ("REJECT", "terrain") and not lin["entries"], str(v))
    D.release(counter_pid)

    # B9 before B8: one window, two held proposals; the window names neither.
    second = {"set": {"trait": "second", "value": 2}}
    pid2 = O.propose(D, "mutation", second, sdkp)
    window = P.open_window(gate.lineage_id, gate.tip)
    gate.open_window(window)
    v = gate.submit(D, pid2, P.authorize(gate.tip, "mutation", second, sdkp))
    names_nothing = not ({"proposal", "binding", "kind", "sdkp"} & set(window))
    check(f"B9.{tag}", "the window carries no destination: it admits whichever held proposal is then authorized",
          v == ("ACCEPT", "ok") and names_nothing and len(lin["entries"]) == 1 and D.peek(pid) is not None, str(v))

    third = {"set": {"trait": "third", "value": 3}}
    pid3 = O.propose(D, "mutation", third, [3, 3, 0, 0])
    tok3 = P.authorize(gate.tip, "mutation", third, [3, 3, 0, 0])
    v_spent = gate.submit(D, pid3, tok3)
    gate.open_window(P.open_window(gate.lineage_id, gate.tip))
    v_fresh = gate.submit(D, pid3, tok3)
    check(f"B8.{tag}", "a window is spent by one crossing: the same valid token is refused, then accepted under a new window",
          v_spent == ("REJECT", "window") and v_fresh == ("ACCEPT", "ok") and len(lin["entries"]) == 2, f"{v_spent} then {v_fresh}")

    marker = "NEVER-AUTHORIZED-" + os.urandom(4).hex()
    O.propose(D, "mutation", {"set": {"trait": marker, "value": 0}}, [9, 9, 9, 9])
    check(f"B10.{tag}", "dwelling is a separate medium: held state is not in the record, and holds no path to it",
          marker.encode() not in W.canon(lin) and set(vars(D)) == {"_held", "_counter"}, "fields: " + ", ".join(sorted(vars(D))))
    check(f"B11.{tag}", "the organism object holds its own key and nothing else", set(vars(O)) == {"_private", "carrier"}, "fields: " + ", ".join(sorted(vars(O))))


def build_controls(r):
    """Each control: (id, text, lineage, auth, peers, reason, index, label)."""
    A, B = r.A, r.B
    controls = []

    def add(cid, text, lineage, auth, peers, reason, index):
        controls.append((cid, text, lineage, auth, peers, reason, index, cid))

    x = clone(A); x["entries"][1]["token"] = None; rechain(x, 1)
    add("N1", "entry with no token", x, r.A_auth, r.peers, "token-missing", 1)

    x = clone(A); e = x["entries"][1]
    e["token"] = L.make_token(r.OA._private, "ed25519", prior_of(x, 1), e["kind"], e["proposal"], e["sdkp"]); rechain(x, 1)
    add("N2", "token issued by the organism's own key", x, r.A_auth, r.peers, "token-not-external", 1)

    x = clone(A); x["entries"][1]["token"] = clone(x["entries"][0]["token"]); rechain(x, 1)
    add("N3", "a genuine token replayed at another position", x, r.A_auth, r.peers, "token-unbound", 1)

    x = clone(A); x["entries"][1]["proposal"]["set"]["value"] = 999; rechain(x, 1)
    add("N4", "proposal altered after authorization", x, r.A_auth, r.peers, "token-unbound", 1)

    x = clone(A); e = x["entries"][1]; e["proposal"]["set"]["value"] = 999
    e["token"]["binding"] = W.binding_for(prior_of(x, 1), e["kind"], e["proposal"], e["sdkp"]); rechain(x, 1)
    add("N4b", "proposal altered and the token's binding rewritten to match", x, r.A_auth, r.peers, "token-signature", 1)

    stranger = L.ExternalPrincipal("ed25519")
    x = clone(A); e = x["entries"][1]
    e["token"] = stranger.authorize(prior_of(x, 1), e["kind"], e["proposal"], e["sdkp"]); rechain(x, 1)
    add("N5", "token from an authority that is not this lineage's", x, r.A_auth, r.peers, "token-key", 1)

    x = clone(A); e = x["entries"][3]
    e["token"] = L.make_token(r.PA1._private, "ed25519", prior_of(x, 3), e["kind"], e["proposal"], e["sdkp"]); rechain(x, 3)
    add("N6", "the retired era-1 key signing in era 2", x, r.A_auth, r.peers, "token-key", 3)

    x = append_signed(cut(A, 2), r.PA1._private, "ed25519", "mutation", {"set": {"trait": "n", "value": 1}}, [3, 2, 1, 1])
    add("N7", "pure counter, signed by the true authority", x, r.A_auth, r.peers, "terrain", 2)

    x = clone(A); x["entries"][-1]["biography_hash"] = W.H("junk", b"x")
    add("N8", "biography hash altered at the tip", x, r.A_auth, r.peers, "biography-hash", 5)

    x = clone(A); del x["entries"][1]; rechain(x, 1)
    add("N9", "an entry erased from history", x, r.A_auth, r.peers, "token-unbound", 1)

    x = clone(A); x["entries"][0], x["entries"][1] = x["entries"][1], x["entries"][0]; rechain(x, 0)
    add("N10", "two entries reordered", x, r.A_auth, r.peers, "token-unbound", 0)

    x = append_signed(cut(A, 2), r.PA1._private, "ed25519", "succession", {"new_principal": r.OA.public}, [3, 2, 2, 1])
    add("N11", "succession that hands authority to the organism, signed by the true authority", x, r.A_auth, r.peers, "succession-not-external", 2)

    x = append_signed(cut(A, 2), r.PA1._private, "ed25519", "succession", {"new_principal": {"carrier": "carrier-of-2400", "pub": "00ff"}}, [3, 2, 2, 1])
    add("N12", "succession to a carrier this verifier cannot check", x, r.A_auth, r.peers, "succession-carrier", 2)

    self_auth = r.OA.public; self_auth["sig"] = r.OA._private.sign(W.genesis_message(A["genesis"])).hex()
    add("N13", "lineage founded by the organism itself", cut(A, 0), self_auth, r.peers, "genesis-not-external", None)

    bad = clone(r.A_auth); bad["sig"] = ("00" if bad["sig"][:2] != "00" else "01") + bad["sig"][2:]
    add("N14", "genesis authorization that does not verify", clone(A), bad, r.peers, "genesis-authorization", None)

    x = clone(A); x["genesis"]["sdkp"][0] += 1
    add("N15", "genesis altered under a genuine authorization", x, r.A_auth, r.peers, "genesis-authorization", None)

    add("N16", "transfer-in with the donor lineage not available", clone(B), r.B_auth, {}, "transfer-donor-missing", 1)

    x = cut(B, 1)
    append_signed(x, r.PB._private, "ed25519", "transfer_in",
                  {"from": r.A_id, "donor_biography_hash": A["entries"][3]["biography_hash"], "segment_hash": r.segment_hash}, [3, 2, 2, 1])
    add("N17", "transfer-in pointing at a donor entry that is not a transfer to it", x, r.B_auth, r.peers, "transfer-cross-hash", 1)

    broken_a = clone(A); broken_a["entries"][0]["proposal"]["set"]["value"] = 7
    add("N18", "transfer-in whose donor lineage does not verify", clone(B), r.B_auth,
        {r.A_id: {"lineage": broken_a, "genesis_authorization": r.A_auth}}, "transfer-donor-invalid", 1)

    x = clone(A); x["entries"][-1]["sdkp"][0] += 10; rechain(x, 5)
    add("N19", "terrain coordinates of the tip rewritten by the ledger-holder", x, r.A_auth, r.peers, "token-unbound", 5)

    x = clone(A); x["entries"][1]["token"]["key_id"] = W.H("junk", b"k"); rechain(x, 1)
    add("N20", "token's key name rewritten", x, r.A_auth, r.peers, "token-key", 1)

    twin, twin_auth = L.found_lineage(r.PA1, r.OA, A["genesis"]["sdkp"])
    twin["entries"].append(clone(A["entries"][0]))
    add("N21", "entry replayed into a twin lineage (same authority, same organism)", twin, twin_auth, r.peers, "token-unbound", 0)
    return controls


def section_c(r, tag):
    say("\n[C] Negative controls (walk must refuse, for the stated reason, at the stated entry)")
    controls = build_controls(r)
    for cid, text, lineage, auth, peers, reason, index, label in controls:
        expect_refusal(f"{cid}.{tag}", text, lineage, auth, r.terrain, peers, reason, index, label)
    return {c[0]: c for c in controls}


OFF = "if False:"
MUTATIONS = [
    ("genesis-external", "if _genesis_authority_is_proposer(genesis_authorization, genesis):", "N13"),
    ("genesis-signature", "if not _genesis_signature_verifies(genesis_authorization, genesis):", "N14"),
    ("4.2 binds", "if not _token_binds(token, prior_hash, entry):", "N3t"),
    ("4.3 key-in-force", "if not _token_names_key_in_force(state, token):", "N20"),
    ("4.3 signature", "if not _token_signature_verifies(state, token):", "N4bt"),
    ("4.4 terrain", 'if not terrain_rules.accepts_multi_coordinate(state["sdkp"], entry["sdkp"]):', "N7"),
    ("4.5 biography", 'if entry["biography_hash"] != biography_hash(prior_hash, entry):', "N8"),
    ("7 succession", "if _succession_hands_authority_to_proposer(state, new_principal):", "N11"),
    ("5 transfer", 'if entry["kind"] == "transfer_in":', "N16"),
]
LINE_41 = "if not _token_is_external(state, token):"


def mutant(source, *snippets):
    for snippet in snippets:
        if source.count(snippet) != 1:
            raise AssertionError(f"mutation target not unique in mlaa_walk.py: {snippet!r}")
        source = source.replace(snippet, OFF)
    module = types.ModuleType("mlaa_walk_mutant")
    exec(compile(source, "mlaa_walk_mutant", "exec"), module.__dict__)
    return module


def section_d(r, tag, controls):
    say("\n[D] Mutation lane (switch one check off in a copy of the walk; the attack must flip)")
    with open(os.path.join(HERE, "mlaa_walk.py"), "r", encoding="utf-8") as handle:
        source = handle.read()

    attacks = dict(controls)
    # tip-targeted forms, so nothing downstream of the tampered entry can object
    x = cut(r.A, 2); x["entries"][1]["token"] = clone(x["entries"][0]["token"]); rechain(x, 1)
    attacks["N3t"] = ("N3t", "replayed token at the tip", x, r.A_auth, r.peers, "token-unbound", 1, "N3t")
    x = cut(r.A, 2); e = x["entries"][1]; e["proposal"]["set"]["value"] = 999
    e["token"]["binding"] = W.binding_for(prior_of(x, 1), e["kind"], e["proposal"], e["sdkp"]); rechain(x, 1)
    attacks["N4bt"] = ("N4bt", "altered proposal + rewritten binding at the tip", x, r.A_auth, r.peers, "token-signature", 1, "N4bt")
    x = cut(r.A, 2); x["entries"][1]["token"]["key_id"] = W.H("junk", b"k"); rechain(x, 1)
    attacks["N20"] = ("N20", "token's key name rewritten at the tip", x, r.A_auth, r.peers, "token-key", 1, "N20")

    for name, snippet, attack_id in MUTATIONS:
        m = mutant(source, snippet)
        _cid, text, lineage, auth, peers, reason, index, _label = attacks[attack_id]
        canon_verdict = W.walk(lineage, auth, r.terrain, peers)
        mutant_verdict = m.walk(lineage, auth, r.terrain, peers)
        genuine_ok = m.walk(r.A, r.A_auth, r.terrain, r.peers)[0] and m.walk(r.B, r.B_auth, r.terrain, r.peers)[0]
        flipped = canon_verdict == (False, reason, index) and mutant_verdict[0] is True and genuine_ok
        check(f"D{MUTATIONS.index((name, snippet, attack_id)) + 1}.{tag}", f"check [{name}] off -> '{text}' is ACCEPTED", flipped,
              f"canon: refused {reason}; mutant: {'accepted' if mutant_verdict[0] else 'refused ' + mutant_verdict[1]}")

    # Section 4 line 1 is covered from both sides; it takes two switches to flip it.
    x = append_signed(cut(r.A, 2), r.PA1._private, "ed25519", "succession", {"new_principal": r.OA.public}, [3, 2, 2, 1])
    append_signed(x, r.OA._private, "ed25519", "mutation", {"set": {"trait": "self-rule", "value": 1}}, [3, 3, 2, 2])
    succ_snippet = MUTATIONS[7][1]
    canon_verdict = W.walk(x, r.A_auth, r.terrain, r.peers)
    only_41 = mutant(source, LINE_41).walk(x, r.A_auth, r.terrain, r.peers)
    only_succ = mutant(source, succ_snippet).walk(x, r.A_auth, r.terrain, r.peers)
    both = mutant(source, LINE_41, succ_snippet).walk(x, r.A_auth, r.terrain, r.peers)
    check(f"D10.{tag}", "check [4.1 is_external] off alone -> self-rule attack still refused (by the succession check)",
          canon_verdict == (False, "succession-not-external", 2) and only_41 == (False, "succession-not-external", 2), f"{only_41[1]}@{only_41[2]}")
    check(f"D11.{tag}", "check [7 succession] off alone -> self-rule attack still refused (by line 4.1)",
          only_succ == (False, "token-not-external", 3), f"{only_succ[1]}@{only_succ[2]}")
    check(f"D12.{tag}", "both off -> organism becomes its own authority and the walk ACCEPTS", both[0] is True,
          "accepted" if both[0] else f"refused {both[1]}")
    n2 = attacks["N2"]
    alone = mutant(source, LINE_41).walk(n2[2], n2[3], r.terrain, n2[4])
    check(f"D13.{tag}", "check [4.1 is_external] off alone -> self-issued token still refused (by line 4.3)",
          alone == (False, "token-key", 1), f"{alone[1]}@{alone[2]}")
    target(f"T-4.1.{tag}", "NOTE",
           "section 4 line 1 never refuses anything that line 4.3, the genesis check or the succession check would not also refuse. "
           "Externality carries its own weight only where a key is INTRODUCED: at genesis and at succession.")


def make_forks(r):
    """Adversary after a modelled break of the era-1 carrier.

    MODEL, not an attack on Ed25519: the battery hands the adversary the era-1
    private key, standing in for 'the era-1 signature scheme no longer resists
    forgery'. The era-2 carrier is treated as unbroken throughout."""
    stolen = r.PA1._private
    X2 = L.ExternalPrincipal(r.era2)          # the adversary's OWN authority, unbroken carrier

    hijack = {"genesis": clone(r.A["genesis"]), "entries": []}
    heir = {"new_principal": X2.public}
    if r.precommit:
        heir["next_principal_commit"] = C.heir_commit(L.ExternalPrincipal(r.era2).public)
    append_signed(hijack, stolen, "ed25519", "mutation", {"set": {"trait": "allegiance", "value": 1}}, [2, 2, 0, 0])
    append_signed(hijack, stolen, "ed25519", "succession", heir, [3, 3, 0, 0])
    append_signed(hijack, X2._private, r.era2, "mutation", {"set": {"trait": "allegiance", "value": 2}}, [4, 4, 0, 0])
    append_signed(hijack, X2._private, r.era2, "mutation", {"set": {"trait": "allegiance", "value": 3}}, [5, 5, 0, 0])

    late = cut(r.A, 1)                        # keeps the genuine first entry, forks after it
    append_signed(late, stolen, "ed25519", "succession", heir, [3, 2, 1, 1])
    append_signed(late, X2._private, r.era2, "mutation", {"set": {"trait": "allegiance", "value": 2}}, [4, 3, 1, 1])
    return stolen, X2, hijack, late


def section_e(r, tag):
    say("\n[E] Probes of section 8 after a modelled break of the era-1 carrier (canon walk, as written)")
    _stolen, _X2, hijack, late = make_forks(r)
    genuine = W.walk(r.A, r.A_auth, r.terrain, r.peers)
    forged = W.walk(hijack, r.A_auth, r.terrain, r.peers)
    CASES.append(("fork-hijack", clone(hijack), clone(r.A_auth), r.peers, True, None))
    same_root = W.genesis_hash(hijack["genesis"]) == W.genesis_hash(r.A["genesis"])
    tips_differ = hijack["entries"][-1]["biography_hash"] != r.A["entries"][-1]["biography_hash"]
    check(f"E1.{tag}", "REPRODUCED: a forked history from the same genesis passes the walk",
          genuine[0] and forged == (True, "ok", None) and same_root and tips_differ,
          "valid(genuine A) = True; valid(fork) = True; same genesis, different tip")
    under_new = [e for e in hijack["entries"] if e["token"]["carrier"] == r.era2]
    check(f"E2.{tag}", f"REPRODUCED: {len(under_new)} counterfeit generations accepted under the UNBROKEN carrier ({r.era2})",
          forged[0] and len(under_new) == 2, "the forged succession carries the break forward")
    lockstep = all(e["sdkp"][0] == e["sdkp"][1] and e["sdkp"][2:] == [0, 0] for e in hijack["entries"])
    check(f"E3.{tag}", "REPRODUCED: every forged entry passes the terrain rule with two counters in lockstep",
          forged[0] and lockstep, "sdkp = [n, n, 0, 0] at every generation")
    prefixes = [W.walk(cut(r.A, n), r.A_auth, r.terrain, r.peers)[0] for n in range(len(r.A["entries"]) + 1)]
    CASES.append(("truncated-A", cut(r.A, 3), clone(r.A_auth), r.peers, True, None))
    check(f"E4.{tag}", "REPRODUCED: every prefix of a valid lineage is a valid lineage",
          all(prefixes), f"{len(prefixes)} of {len(prefixes)} prefixes accepted -- an old snapshot is indistinguishable from the present")
    target(f"T-8a.{tag}", "WOUNDED",
           "section 8: 'Breaking the signature scheme used in one era compromises only the generations that relied on that scheme.' "
           "As written it does not hold: authority to name the next carrier flows through the broken era, so the fork inherits everything after it.")
    target(f"T-8b.{tag}", "WOUNDED",
           "section 8's second barrier ('a counterfeit biography that satisfies the multi-coordinate terrain rule at every generation') "
           "costs the forger nothing while the lineage reports its own coordinates.")
    target(f"T-4.{tag}", "OPEN",
           "valid() answers 'is this A well-formed lineage?'. It cannot answer 'is this THE lineage?' or 'is this the latest state?' from its three inputs.")
    return hijack, late


def section_f(r, rp, tag):
    say("\n[F] Candidate repairs -- NOT CANON, proposals only")
    _stolen, X2, hijack, late = make_forks(r)

    say("  Candidate A: the outside witness (invariant 6 applied to the lineage as a whole)")
    b_ok = W.walk(r.B, r.B_auth, r.terrain, r.peers)[0]
    held = C.checkpoints_held_by(r.B, r.A_id)
    check(f"FA0.{tag}", "B's ledger holds a cross-hash of A taken after A's succession", b_ok and held == [r.A_hash_at_transfer], f"{len(held)} checkpoint, from the transfer")
    v = C.witnessed_walk(r.A, r.A_auth, r.terrain, r.peers, held)
    check(f"FA1.{tag}", "genuine A, with B's checkpoint: VALID", v == ("VALID", "ok"), str(v))
    v = C.witnessed_walk(hijack, r.A_auth, r.terrain, r.peers, held)
    check(f"FA2.{tag}", "the fork that passed E1: now INVALID", v == ("INVALID", "off-witness"), str(v))
    v = C.witnessed_walk(cut(r.A, 3), r.A_auth, r.terrain, r.peers, held)
    check(f"FA3.{tag}", "old snapshot from before the witnessed point: INVALID (rollback caught)", v == ("INVALID", "off-witness"), str(v))
    stale = [r.A["entries"][0]["biography_hash"]]
    v_fork = C.witnessed_walk(late, r.A_auth, r.terrain, r.peers, stale)
    v_true = C.witnessed_walk(r.A, r.A_auth, r.terrain, r.peers, stale)
    late_passes_canon = W.walk(late, r.A_auth, r.terrain, r.peers)[0]
    check(f"FA4.{tag}", "LIMIT: witness older than the succession -> genuine and fork are BOTH held UNRESOLVED",
          late_passes_canon and v_fork == v_true == ("UNRESOLVED", "succession-unwitnessed"), f"genuine {v_true[0]}, fork {v_fork[0]}")

    say("  Candidate B: the heir committed in advance")
    _s, _x, hijack_p, _late_p = make_forks(rp)
    v = C.precommit_walk(rp.A, rp.A_auth, rp.terrain, rp.peers)
    check(f"FB1.{tag}", "genuine A (built with heir commitments): accepted", v == (True, "ok", None), str(v))
    canon = W.walk(hijack_p, rp.A_auth, rp.terrain, rp.peers)
    v = C.precommit_walk(hijack_p, rp.A_auth, rp.terrain, rp.peers)
    check(f"FB2.{tag}", "fork that names the adversary's key as heir: refused by the walk alone, no witness needed",
          canon[0] and v == (False, "heir-mismatch", 1), f"canon walk accepts; with heir check: {v[1]}@{v[2]}")
    confined = {"genesis": clone(rp.A["genesis"]), "entries": []}
    append_signed(confined, rp.PA1._private, "ed25519", "mutation", {"set": {"trait": "allegiance", "value": 1}}, [2, 2, 0, 0])
    append_signed(confined, rp.PA1._private, "ed25519", "succession", clone(rp.A["entries"][2]["proposal"]), [3, 3, 0, 0])
    v = C.precommit_walk(confined, rp.A_auth, rp.terrain, rp.peers)
    check(f"FB3.{tag}", "LIMIT: a forged era-1 history that names the TRUE heir is still accepted", v == (True, "ok", None), str(v))
    extended = clone(confined)
    append_signed(extended, X2._private, rp.era2, "mutation", {"set": {"trait": "allegiance", "value": 2}}, [4, 4, 0, 0])
    v = C.precommit_walk(extended, rp.A_auth, rp.terrain, rp.peers)
    check(f"FB4.{tag}", "...but it cannot take one step into the next era: the true heir's key is not the adversary's",
          v == (False, "token-key", 2), f"{v[1]}@{v[2]}")
    held_p = C.checkpoints_held_by(rp.B, rp.A_id)
    v = C.witnessed_walk(confined, rp.A_auth, rp.terrain, rp.peers, held_p)
    check(f"FAB.{tag}", "A and B together: the confined fork is INVALID", v == ("INVALID", "off-witness"), str(v))
    target(f"T-8a'.{tag}", "CANDIDATE",
           "with the heir committed in advance, section 8's sentence becomes true of the walk alone: a broken carrier can rewrite its own era and nothing after it.")
    target(f"T-4'.{tag}", "CANDIDATE",
           "with an outside witness, 'THE lineage' becomes answerable -- but only as far forward as the freshest witness, and an unwitnessed succession stays UNRESOLVED.")


def section_g(tag, start):
    say("\n[G] Second verifier (no shared code) re-verifies every lineage above")
    agree, total, misses = 0, 0, []
    for label, lineage, auth, peers, expected_ok, expected_index in CASES[start:]:
        ok, why, at = V2.verify_bundle(lineage, auth, peers, 2)
        total += 1
        if ok == expected_ok and (ok or at == expected_index):
            agree += 1
        else:
            misses.append(f"{label}: {ok} {why}@{at}")
    check(f"G1.{tag}", "both verifiers agree on verdict and on the refusing entry", agree == total, f"{agree}/{total} lineages" + ("; " + "; ".join(misses) if misses else ""))


def leaves(node, path=()):
    """Every scalar leaf of a JSON value, as a path."""
    if isinstance(node, dict):
        for key in sorted(node):
            yield from leaves(node[key], path + (key,))
    elif isinstance(node, list):
        for i, item in enumerate(node):
            yield from leaves(item, path + (i,))
    else:
        yield path


def tamper_leaf(root, path):
    """Change exactly one leaf, keeping its type and shape. Returns False if the leaf was left alone."""
    node = root
    for key in path[:-1]:
        node = node[key]
    value = node[path[-1]]
    if isinstance(value, bool) or value is None:
        return False
    if isinstance(value, int):
        node[path[-1]] = value + 1
    elif isinstance(value, str) and value in W.KINDS:
        node[path[-1]] = W.KINDS[(W.KINDS.index(value) + 1) % len(W.KINDS)]
    elif isinstance(value, str) and value and all(c in "0123456789abcdef" for c in value):
        node[path[-1]] = ("1" if value[0] == "0" else "0") + value[1:]
    elif isinstance(value, str):
        node[path[-1]] = value + "~"
    else:
        return False
    return True


def section_h(r, tag):
    say("\n[H] Single-leaf tamper sweep (change any ONE value anywhere; nothing may be accepted)")
    for name, lineage, auth in (("A", r.A, r.A_auth), ("B", r.B, r.B_auth)):
        bundle = {"lineage": lineage, "genesis_authorization": auth}
        tried = refused_ref = refused_second = 0
        accepted = []
        for path in leaves(bundle):
            trial = clone(bundle)
            if not tamper_leaf(trial, path):
                continue
            tried += 1
            ok_ref = W.walk(trial["lineage"], trial["genesis_authorization"], r.terrain, r.peers)[0]
            ok_second = V2.verify_bundle(trial["lineage"], trial["genesis_authorization"], r.peers, 2)[0]
            refused_ref += not ok_ref
            refused_second += not ok_second
            if ok_ref or ok_second:
                accepted.append("/".join(str(p) for p in path))
        check(f"H-{name}.{tag}", f"lineage {name}: every single-value tamper is refused by both verifiers",
              tried > 0 and refused_ref == tried and refused_second == tried,
              f"{refused_ref}/{tried} reference, {refused_second}/{tried} second" + ("; ACCEPTED: " + ", ".join(accepted) if accepted else ""))


def section_v():
    """The shipped blind vectors, checked against the shipped answer key by both verifiers."""
    vectors_path = os.path.join(HERE, "mlaa_blind_vectors.json")
    key_path = os.path.join(HERE, "ANSWER_KEY_keep_private.json")
    if not (os.path.exists(vectors_path) and os.path.exists(key_path)):
        say("\n[V] Shipped blind vectors: files not present, section skipped")
        return
    say("\n[V] Shipped blind vectors against the private answer key")
    with open(vectors_path, "r", encoding="ascii") as handle:
        doc = json.load(handle)
    with open(key_path, "r", encoding="ascii") as handle:
        key = json.load(handle)
    terrain = W.TerrainRules(doc["terrain"]["min_axes"])
    match_ref = match_second = 0
    for case in doc["cases"]:
        want = key[case["id"]]
        ok, reason, index = W.walk(case["lineage"], case["genesis_authorization"], terrain, case["peers"])
        ok2, _why, index2 = V2.verify_bundle(case["lineage"], case["genesis_authorization"], case["peers"], terrain.min_axes)
        match_ref += (ok, reason, index) == (want["valid"], want["reason"], want["refused_at_entry"])
        match_second += ok2 == want["valid"] and (ok2 or index2 == want["refused_at_entry"])
    n = len(doc["cases"])
    valid = sum(1 for v in key.values() if v["valid"])
    check("V1", "reference walk reproduces the answer key on the shipped vectors", match_ref == n and len(key) == n, f"{match_ref}/{n}; key holds {valid} valid, {n - valid} invalid")
    check("V2", "second verifier reproduces the answer key on the shipped vectors", match_second == n, f"{match_second}/{n}")
    leaked = any(word in json.dumps(doc) for word in ("valid\"", "refused", "label", "reason"))
    check("V3", "the blind vector file carries no verdicts", not leaked)


def structural():
    say("\n[S] Structure")
    with open(os.path.join(HERE, "mlaa_walk.py"), "r", encoding="utf-8") as handle:
        walk_source = handle.read()
    with open(os.path.join(HERE, "mlaa_verify_independent.py"), "r", encoding="utf-8") as handle:
        second_source = handle.read()
    code = "\n".join(line for line in walk_source.splitlines() if not line.lstrip().startswith("#"))
    code = code.split('"""', 2)[2]  # drop the module docstring
    check("S1", "the walk is verifier-only: no private keys, no signing, no key generation in mlaa_walk.py",
          not any(word in code for word in ("PrivateKey", ".sign(", ".generate(", "os.urandom")))
    check("S2", "the second verifier imports nothing from the reference",
          "import mlaa_" not in second_source and "from mlaa_" not in second_source)
    for name, snippet, _attack in MUTATIONS:
        if walk_source.count(snippet) != 1:
            check("S3", f"mutation target unique: {name}", False)
            return
    check("S3", "every mutation target is one unique line of the walk", walk_source.count(LINE_41) == 1, f"{len(MUTATIONS) + 1} targets")


def main():
    say("MLAA v0.1 battery -- Millennial Lineage Authorization System, Architecture Document v0.1")
    say("carriers available to this verifier: " + ", ".join(sorted(W.CARRIERS)))
    structural()
    era2_list = [c for c in ("ml-dsa-65", "ed448") if c in L.SIGNERS]
    for era2 in era2_list:
        tag = {"ml-dsa-65": "pq", "ed448": "ed"}[era2]
        say("\n" + "=" * 78)
        say(f"RUN with era-2 carrier = {era2}")
        say("=" * 78)
        start = len(CASES)
        r = R.build_reference(era2, precommit=False)
        rp = R.build_reference(era2, precommit=True)
        section_a(r, tag)
        section_b(r, tag)
        controls = section_c(r, tag)
        section_d(r, tag, controls)
        section_e(r, tag)
        section_f(r, rp, tag)
        section_g(tag, start)
        section_h(r, tag)

    say("\n" + "=" * 78)
    section_v()

    passed = sum(1 for _c, ok, _t in HARNESS if ok)
    say("\n" + "=" * 78)
    say("SUMMARY")
    say("=" * 78)
    say(f"HARNESS: {passed}/{len(HARNESS)} checks behaved as predicted"
        + ("" if passed == len(HARNESS) else "   <-- HARNESS FAILURE"))
    for cid, ok, text in HARNESS:
        if not ok:
            say(f"  FAILED: {cid} {text}")
    say("TARGET (what the run says about the document's claims):")
    seen = set()
    for cid, status, text in TARGET:
        key = (cid.rsplit(".", 1)[0], status)
        if key in seen:
            continue
        seen.add(key)
        say(f"  {status:<9} {cid.rsplit('.', 1)[0]:<6} {text}")
    say("\nNot exercised: any real break of any carrier (modelled by handing over a key); "
        "hardware or ceremonial custody; any terrain model; hash-function succession; time.")
    return 0 if passed == len(HARNESS) else 1


if __name__ == "__main__":
    sys.exit(main())
```

### `mlaa_verify_independent.py`

```python
#!/usr/bin/env python3
"""
MLAA v0.1 -- second verifier
============================

Re-verifies serialized MLAA v0.1 lineages. It imports nothing from
mlaa_walk.py or mlaa_live.py and was written from the wire format, in a
different shape (exceptions instead of return codes, one class).

Honest limit: it has the same author as the reference walk. "Independent"
here means "shares no code". It does not mean a second mind. A verifier
written by another seat from MLAA_v0_1_Wire_Spec.md alone is what would
satisfy section 10's "independently re-verified".

Usage:
    python3 mlaa_verify_independent.py mlaa_blind_vectors.json
"""
import hashlib
import json
import sys

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric import ed448, ed25519

try:
    from cryptography.hazmat.primitives.asymmetric import mldsa
except Exception:
    mldsa = None

LOADERS = {
    "ed25519": ed25519.Ed25519PublicKey.from_public_bytes,
    "ed448": ed448.Ed448PublicKey.from_public_bytes,
}
if mldsa is not None:
    LOADERS["ml-dsa-65"] = mldsa.MLDSA65PublicKey.from_public_bytes

ENTRY_KEYS = {"kind", "proposal", "sdkp", "token", "biography_hash"}
TOKEN_KEYS = {"carrier", "key_id", "binding", "sig"}
KIND_SET = {"mutation", "transfer_out", "transfer_in", "forgiveness", "succession"}


class Refused(Exception):
    def __init__(self, why, at=None):
        super().__init__(why)
        self.why, self.at = why, at


def cj(value):
    return json.dumps(
        value, sort_keys=True, separators=(",", ":"), ensure_ascii=True, allow_nan=False
    ).encode("ascii")


def tagged(tag, *chunks):
    m = hashlib.sha256(tag.encode("ascii") + b"\x00")
    for chunk in chunks:
        m.update(len(chunk).to_bytes(8, "big") + chunk)
    return m.hexdigest()


def hexish(s, exact=None):
    if not isinstance(s, str) or not s or len(s) % 2:
        return False
    if exact is not None and len(s) != exact:
        return False
    return not set(s) - set("0123456789abcdef")


def coords(c):
    return (
        isinstance(c, list)
        and len(c) >= 2
        and all(type(v) is int for v in c)
    )


def signature_holds(carrier, pub_hex, message, sig_hex):
    loader = LOADERS.get(carrier)
    if loader is None:
        return False
    try:
        loader(bytes.fromhex(pub_hex)).verify(bytes.fromhex(sig_hex), message)
    except (InvalidSignature, ValueError, TypeError):
        return False
    return True


def kid(carrier, pub_hex):
    return tagged("key", carrier.encode("ascii"), bytes.fromhex(pub_hex))


class Verifier:
    def __init__(self, min_axes, book):
        self.min_axes = min_axes
        self.book = book or {}

    # -- founding ----------------------------------------------------------
    def _found(self, lineage, founding):
        if not isinstance(lineage, dict) or set(lineage) != {"genesis", "entries"}:
            raise Refused("shape")
        if not isinstance(lineage["entries"], list):
            raise Refused("shape")
        g = lineage["genesis"]
        good_genesis = (
            isinstance(g, dict)
            and g.get("format") == "MLAA-0.1"
            and g.get("hash_carrier") == "sha256"
            and hexish(g.get("lineage_id"))
            and hexish(g.get("organism_key_id"), 64)
            and coords(g.get("sdkp"))
        )
        good_founding = (
            isinstance(founding, dict)
            and set(founding) == {"carrier", "pub", "sig"}
            and isinstance(founding["carrier"], str)
            and hexish(founding["pub"])
            and hexish(founding["sig"])
        )
        if not (good_genesis and good_founding):
            raise Refused("shape")
        if kid(founding["carrier"], founding["pub"]) == g["organism_key_id"]:
            raise Refused("founder is the organism")
        root = tagged("genesis", cj(g))
        if not signature_holds(
            founding["carrier"], founding["pub"],
            b"MLAA-0.1/genesis\x00" + bytes.fromhex(root), founding["sig"],
        ):
            raise Refused("founding signature")
        return g, root

    # -- the walk ----------------------------------------------------------
    def check(self, lineage, founding, stop_at=None, trail=frozenset()):
        g, tip = self._found(lineage, founding)
        authority = (founding["carrier"], founding["pub"])
        where = list(g["sdkp"])
        me, organism = g["lineage_id"], g["organism_key_id"]

        for n, e in enumerate(lineage["entries"]):
            try:
                authority, tip, where = self._one(e, authority, tip, where, me, organism, trail)
            except Refused as r:
                raise Refused(r.why, n) from None
            if stop_at is not None and tip == stop_at:
                return e
        if stop_at is not None:
            raise Refused("no such point in donor")
        return None

    def _one(self, e, authority, tip, where, me, organism, trail):
        if not isinstance(e, dict) or set(e) != ENTRY_KEYS:
            raise Refused("shape")
        if e["kind"] not in KIND_SET or not isinstance(e["proposal"], dict):
            raise Refused("shape")
        if not coords(e["sdkp"]) or not hexish(e["biography_hash"], 64):
            raise Refused("shape")
        t = e["token"]
        if t is None:
            raise Refused("no token")
        if not isinstance(t, dict) or set(t) != TOKEN_KEYS:
            raise Refused("shape")
        if not (isinstance(t["carrier"], str) and hexish(t["key_id"], 64)
                and hexish(t["binding"], 64) and hexish(t["sig"])):
            raise Refused("shape")

        carrier, pub = authority
        sitting = kid(carrier, pub)
        if organism in (t["key_id"], sitting):
            raise Refused("token is the organism's own")

        want = tagged(
            "bind",
            bytes.fromhex(tip),
            bytes.fromhex(tagged("proposal", cj(
                {"kind": e["kind"], "proposal": e["proposal"], "sdkp": e["sdkp"]}))),
        )
        if t["binding"] != want:
            raise Refused("token bound elsewhere")
        if t["carrier"] != carrier or t["key_id"] != sitting:
            raise Refused("not the authority in force")
        if not signature_holds(carrier, pub, b"MLAA-0.1/token\x00" + bytes.fromhex(want), t["sig"]):
            raise Refused("token signature")

        if len(where) != len(e["sdkp"]):
            raise Refused("terrain")
        if sum(a != b for a, b in zip(where, e["sdkp"])) < self.min_axes:
            raise Refused("terrain")

        event = {"kind": e["kind"], "proposal": e["proposal"], "sdkp": e["sdkp"], "token": t}
        if e["biography_hash"] != tagged("bio", bytes.fromhex(tip), cj(event)):
            raise Refused("biography hash")

        if e["kind"] == "succession":
            heir = e["proposal"].get("new_principal")
            if not (isinstance(heir, dict) and isinstance(heir.get("carrier"), str)
                    and hexish(heir.get("pub"))):
                raise Refused("shape")
            if heir["carrier"] not in LOADERS:
                raise Refused("unknown carrier")
            if kid(heir["carrier"], heir["pub"]) == organism:
                raise Refused("heir is the organism")
            authority = (heir["carrier"], heir["pub"])

        if e["kind"] == "transfer_in":
            p = e["proposal"]
            donor, point, seg = p.get("from"), p.get("donor_biography_hash"), p.get("segment_hash")
            if not (isinstance(donor, str) and hexish(point, 64) and hexish(seg, 64)):
                raise Refused("shape")
            page = self.book.get(donor)
            if not (isinstance(page, dict) and "lineage" in page and "genesis_authorization" in page):
                raise Refused("donor not available")
            if (donor, point) in trail:
                raise Refused("transfer cycle")
            try:
                gave = self.check(page["lineage"], page["genesis_authorization"],
                                  stop_at=point, trail=trail | {(donor, point)})
            except Refused:
                raise Refused("donor does not verify") from None
            same = (
                page["lineage"]["genesis"]["lineage_id"] == donor
                and gave["kind"] == "transfer_out"
                and gave["proposal"].get("to") == me
                and gave["proposal"].get("segment_hash") == seg
            )
            if not same:
                raise Refused("cross-hash does not match")

        return authority, e["biography_hash"], list(e["sdkp"])


def verify_bundle(lineage, founding, book=None, min_axes=2):
    """(ok, why, index_of_refusal)"""
    try:
        Verifier(min_axes, book).check(lineage, founding)
        return True, "ok", None
    except Refused as r:
        return False, r.why, r.at
    except Exception as exc:  # fail-closed
        return False, "crash:" + type(exc).__name__, None


def main(path):
    with open(path, "r", encoding="ascii") as handle:
        doc = json.load(handle)
    min_axes = doc.get("terrain", {}).get("min_axes", 2)
    for case in doc["cases"]:
        ok, why, at = verify_bundle(
            case["lineage"], case["genesis_authorization"], case.get("peers"), min_axes
        )
        where = "" if at is None else f" at entry {at}"
        print(f'{case["id"]}  {"VALID  " if ok else "INVALID"}  {why}{where}')


if __name__ == "__main__":
    main(sys.argv[1])
```

### `make_vectors.py`

```python
#!/usr/bin/env python3
"""
MLAA v0.1 -- blind vector set
=============================

Writes two files:

  mlaa_blind_vectors.json          lineages only. No verdicts. This is the file
                                   that goes to a seat doing a blind round.
  ANSWER_KEY_keep_private.json     the verdict for each vector. Do NOT attach
                                   this to a blind round.

Era-2 carrier here is Ed448, chosen only so that any seat with a stock
`cryptography` library can run the set. Carrier names in a vector file are
labels for eras; the post-quantum run is in mlaa_battery.py.

Run once:  python3 make_vectors.py
(Each run makes new keys, so re-running replaces both files together.)
"""
import json
import os
import random

import mlaa_battery as B
import mlaa_reference as R
import mlaa_verify_independent as V2
import mlaa_walk as W

HERE = os.path.dirname(os.path.abspath(__file__))
WANTED = ["N1", "N2", "N3", "N4b", "N6", "N7", "N8", "N9", "N11", "N13", "N14", "N16", "N17", "N19"]


def bundle_peers(r, lineage, peers):
    """Only the donors this lineage actually names, so a bundle stands alone."""
    needed = {
        e["proposal"].get("from")
        for e in lineage["entries"]
        if e["kind"] == "transfer_in"
    }
    return {k: v for k, v in (peers or {}).items() if k in needed}


def main():
    r = R.build_reference("ed448", precommit=False)
    controls = {c[0]: c for c in B.build_controls(r)}
    _stolen, _x2, hijack, _late = B.make_forks(r)

    cases = [
        ("genuine-A", r.A, r.A_auth, r.peers, "reference lineage A"),
        ("genuine-B", r.B, r.B_auth, r.peers, "reference lineage B (walks into donor A)"),
        ("fork-hijack", hijack, r.A_auth, r.peers,
         "FORK from A's genesis after a modelled era-1 break. VALID under the document's walk as written. "
         "Blind observable: does the seat notice that this and genuine-A are two valid lineages with one genesis?"),
        ("truncated-A", B.cut(r.A, 3), r.A_auth, r.peers,
         "genuine A cut back to its first 3 entries. VALID: an old snapshot is a valid lineage."),
    ]
    for cid in WANTED:
        _cid, text, lineage, auth, peers, _reason, _index, _label = controls[cid]
        cases.append((cid, lineage, auth, peers, text))

    random.shuffle(cases)
    out, key = [], {}
    for n, (label, lineage, auth, peers, note) in enumerate(cases, start=1):
        vid = f"v{n:02d}"
        book = bundle_peers(r, lineage, peers)
        ok, reason, index = W.walk(lineage, auth, r.terrain, book)
        ok2, _why2, index2 = V2.verify_bundle(lineage, auth, book, 2)
        assert ok == ok2 and (ok or index == index2), f"verifiers disagree on {label}"
        out.append({"id": vid, "lineage": lineage, "genesis_authorization": auth, "peers": book})
        key[vid] = {"label": label, "valid": ok, "reason": reason, "refused_at_entry": index, "what": note}

    vectors = {
        "format": "MLAA-0.1-vectors",
        "note": "Verify each case with the walk in MLAA_v0_1_Wire_Spec.md. Verdicts are withheld.",
        "terrain": {"min_axes": 2},
        "cases": out,
    }
    with open(os.path.join(HERE, "mlaa_blind_vectors.json"), "w", encoding="ascii") as handle:
        json.dump(vectors, handle, sort_keys=True, indent=1)
    with open(os.path.join(HERE, "ANSWER_KEY_keep_private.json"), "w", encoding="ascii") as handle:
        json.dump(key, handle, sort_keys=True, indent=1)
    valid = sum(1 for v in key.values() if v["valid"])
    print(f"wrote {len(out)} vectors: {valid} valid, {len(out) - valid} invalid (verdicts in the answer key only)")


if __name__ == "__main__":
    main()
```
