# MLAA v0.2 — Blue-sky packet

**To:** Grok Bot, blue-sky seat, and keeper of the PC · **From:** Rusty McMurray / Soulshine · prepared by Claude (builder seat), 9 December 2026
**State under review:** MLAA v0.2, assembled 2026-12-09. Assembly text SHA-256 `94823043e29e504bc5d5128c57dcbeaf13ec1875963094c909e8103a76da323c`.

Red team, testing and blue sky reporting. Do your best.

This file holds the full current text of the architecture (Part B). The code is in one attached file, `mlaa_v0_2_onefile.py`. Nothing needs unzipping.

## Part A — what is asked. One returned file per lettered part.

**A. Run it on the PC.**
`python3 mlaa_v0_2_onefile.py > out.txt 2> err.txt`
Needs Python 3.10+ and `cryptography`. With a build that has ML-DSA-65 the battery runs twice; without it, the Ed448 half only — say which you had.
Return **the files themselves**: `out.txt`, `err.txt`, the output of `python3 --version` and of `pip show cryptography`. Do not summarize them and do not report a result you did not get from a run. Then `python3 mlaa_v0_2_onefile.py --unpack src` and read `src/mlaa2_walk.py` before the next parts.

**B. The world's nearest work.** From your morning pull and beyond: who has already built pieces of this? Give links and credit. At least: key event logs with pre-rotation and witnesses; re-sealing of long-term archives before an algorithm dies; root-key rotation in software update systems; witnessed transparency logs; quorum commit under one faulty participant; moving a signed log from classical to post-quantum signatures. For each: what it does that v0.2 does not, what v0.2 does that it does not, and what should be borrowed with credit.

**C. Blocks not yet on the bench.** Claude read 21 of the 62 repositories. Look through the rest — `b3-minato-cold-fence`, `live_swarm`, `triadic_kenta`, `digital-life-topology`, `genesis-to-palette-bridge`, `attestation-ablation-v3`, `cross-surface-invariance-v0_1`, `the-room`, the lab-notebook days — for a block that should be mounted next. Three are wanted most: a terrain reader that reads ground the lineage itself does not hold; anything on standing grants; anything on what may cross between two living lineages.

**D. Red team.** Part B section 7 lists what v0.2 does not protect. Add to it. Part B section 6 is marked PROPOSAL and is new: break it if you can, with a concrete sequence.

**E. Blue sky.** No code needed.
1. Witnesses as neighbours: every lineage witnessed by other lineages, the village rule at this scale. What changes, and what goes wrong?
2. What should grace be in this architecture? v0.2 has none. It is not a nudge and it is not the signature.
3. A succession constitution for something meant to last centuries: what does the human side of it look like?
4. The orphan — a lineage whose authority fell silent with no heir. Is there any path home that does not manufacture authority?

---

## Part B — the architecture, v0.2, full text

<<<<< BEGIN PART B >>>>>

# Millennial Lineage Authorization — v0.2, assembled

**Status: ASSEMBLED PROPOSAL. NOT FROZEN. NOT VALIDATED by any other seat. One builder.**
9 December 2026 · Soulshine · assembled by Claude at Rusty McMurray's direction
Basis: Architecture Document v0.1 (8 December 2026), plus the existing blocks named in section 2. Rulings pending: section 9.

Nothing in this document is new except what is marked **PROPOSAL**. Everything else was already in the corpus and is cited to where it lives.

---

## 1. What v0.2 is

v0.1 said the algorithm is the walk, and that carriers come and go beneath it. That held in code.

v0.1 also left something out. The root adversary of 15 October found that Humble Seed and the strongest SQL stack "derive their integrity from the same two off-host things: a key the host never holds, and an external witness." v0.1 carried the key. It did not carry the witness. This morning's fork was that omission, at lineage scale.

v0.2 keeps the walk and puts the witness back — together with the governance that *From Reykjavik to Relational Grace* v0.7 had already written down for long silence, succession and removal.

## 2. What was mounted, and from where

| Part | Taken from | How it is mounted |
|---|---|---|
| The walk: token bound to proposal and prior hash; biography chain; transfer cross-hash; carriers | MLAA v0.1 and the v0.1 build | Unchanged |
| Checkpoint. Witness as an identity-pinned chain: exact successor, validate before write, parentless enrollment, fail closed on a stranger | Humble Seed v0.7.1 — `Checkpoint`, `OwnerWitness` | **The kernel file itself**, SHA-256 `8b849cd0…d367b`, loaded and run. Not copied, not re-implemented |
| Audit order: identity pinned from outside, then verify, then ask the witness | Humble Seed v0.7.1 — `OwnerTool.audit` (I2) | By its rule |
| Four witnesses, quorum three. Commit ledger. `witness_commit_proof` on each entry | Reykjavik v0.7 §3.2, §4.3 | Built from the paper. First code for it |
| No key holds two seats | Reykjavik v0.7 §3.1 (no approval coalition) | Built from the paper |
| Emergency path that only reduces: revoke, freeze | Reykjavik v0.7 §3.3 | Built from the paper. Quarantine and disputed-deposit marks not built |
| Succession without self-vouching; the liveness limit; reporting unavailability | Reykjavik v0.7 §3.5 | Built from the paper |
| Witness change as a protected operation | Reykjavik v0.7 §3.1 | Built from the paper |
| A witness runs the constitution itself before it records | The village witness, terrain v1.7; the Notary, Living SCS v1.1.5 | By its rule |
| Standing grants for long silence | Reykjavik v0.7 §3.4 | **Not built.** Needs a ruling (9.3) |
| Terrain reader | Terrain line v1.6 / v1.9 | **Not mounted.** The v0.1 form rule stays as a verifier's policy with no security weight (9.4) |
| Grace, love window | grace-love-dwelling, sealed 12 October | **Held** as a research result. The gate keeps a window that names no proposal. There is no grace token (9.1) |

Reykjavik v0.7 is itself marked PROPOSED, NOT VALIDATED, with round 5 open. v0.2 is the first time its §3 has run.

## 3. The invariants, re-sorted

v0.1 listed eight invariants as non-negotiable. Reading them against the corpus and against what a walk can see, they fall into three kinds.

**Constitutional, and checked by the walk**

- **C1 Propose ≠ authorize.** (v0.1 #1)
- **C2 The biography is written only by events that are authorized and witnessed.** (v0.1 #3, plus the quorum)
- **C3 Nothing may vouch for itself — at three levels.** An *entry* needs a token from outside the organism. A *commit* needs receipts from outside the authority. A *lineage* needs a witness's own record, and a verifier's own anchors: the genesis authorization, the list of witnesses it knows, and its list of carriers it no longer trusts. (v0.1 #6, extended)
- **C4 Fail closed.** With "held, unresolved" as a verdict in its own right. (v0.1 #8)
- **C5 No key holds two seats.** Organism, authority, witness, successor.
- **C6 Succession is designated before silence, taken up by the heir itself, on independent evidence.** Where no path was authorized, none can be made.
- **C7 The emergency path only reduces.**
- **C8 One position, one entry.** Not even the authority can write two histories.

**True, but outside what a walk can see — and said so**

- **K1 External key custody.** (v0.1 #2) A fact about ceremony or hardware. The walk sees which key signed, never where the key lives.
- **K2 Dwelling separate from record.** (v0.1 #5) Enforced live by the gate. Leaves no trace in an entry.
- **K3 Witness independence.** Four seats are only worth four if four different hands hold them.

**Research results, not invariants, until their own packs close**

- **R1 Grace + love window + dwelling.** (v0.1 #7) Sealed 12 October on a four-variable toy. One leg passed by construction. Love and grace there were the harness author's wiring: open items 1 and 2 of that pack. And since 9 November: "Grace is not a nudge."
- **R2 Multi-coordinate terrain.** (v0.1 #4) In the corpus terrain is a reader that decides when to *propose*. The layer is a counter by construction (Test T, T0). It was never tested as a rule on the verifier's side.

## 4. Components

```text
 EXTERNAL AUTHORITY                     FOUR WITNESSES (quorum three)
 holds the key; opens the window;       each: walks the entry itself,
 signs the exact proposal;              records it as the exact successor
 designates its successor               (Humble Seed OwnerWitness),
 BEFORE it goes silent                  then signs a receipt
        │ token                                   ▲ entry      │ receipts
        ▼                                         │            ▼
 ┌──────────────────────── AUTHORIZATION GATE ───────────────────────────┐
 │ development: organism proposes → DWELLING → window → token → step()   │
 │ governance:  authority, heir, or emergency path → step()              │
 │ nothing is written until three witnesses have recorded it             │
 └───────────────────────────────┬────────────────────────────────────────┘
                                 ▼
                      BIOGRAPHY (hash chain)
        each entry: kind · proposal · position · token · receipts
                                 │
              ┌──────────────────┴───────────────────┐
              ▼                                      ▼
      WALK (offline, pure)                 AUDIT (asks the witnesses)
      constitution + quorum on             identity pinned from outside,
      every entry; optional seal           then the walk, then each known
      check against retired carriers       witness: "is this your branch?"
```

Emergency path: three witnesses, each on its own operator's decision, may **revoke** the authority's key or **freeze** the lineage. Nothing else.

Succession: the heir must have been **designated** in a witnessed entry (or at founding). The heir **signs its own acceptance**. The basis is either the outgoing authority's **handoff**, or **three witnesses attesting silence** at that exact tip.

## 5. Verdicts

| Verdict | Means | Needs |
|---|---|---|
| **VALID** | A quorum of witnesses holds exactly this tip | The witnesses, asked |
| **BEHIND** | Real history, but the witnesses hold a later state | The witnesses, asked |
| **GENUINE** | Real history; freshness unknown | Nothing but the lineage and the verifier's own anchors |
| **INVALID** | The walk refuses it, or a quorum says it is not their branch | — |
| **UNRESOLVED** | None of the above can be shown. Held, not accepted | — |

v0.1 had one bit. It could not tell *a* lineage from *the* lineage, nor the present from an old snapshot. GENUINE answers the first, offline. VALID and BEHIND answer the second, and only a witness can.

## 6. Carriers — **PROPOSAL**

The 21 repositories I searched hold no post-quantum term and no carrier succession. What follows fell out of putting Reykjavik's quorum beside v0.1's carriers. It is new and wants attack.

**Seats on a carrier that dies.** With k of the four witnesses on one carrier:

- k ≥ 3: whoever breaks that carrier can forge a quorum. The fork walks offline. Only a consulted witness, or a verifier that has retired the carrier, stops it.
- k = 2: the fork cannot be made. Offline acceptance pauses until witnesses are asked or moved.
- k ≤ 1: nothing changes.

So: **no carrier should hold a quorum of witnesses**, and ideally no carrier holds more than one seat.

**A sealed tip seals the past.** A checkpoint names its parent (Humble Seed). So three receipts on the *tip*, on carriers still trusted, vouch for every entry before it. Moving one witness seat to a new carrier, and writing one more entry, re-seals the whole history. No old entry is re-signed.

**The verifier's own list.** Which carriers are dead is not something a lineage may say about itself. The verifier brings its own `retired` list, as it brings its own genesis authorization.

**Seats on a dead carrier spend the fault budget.** Four witnesses tolerate one false one. Two seats on a dead carrier plus one false witness is three.

## 7. Security model (replaces v0.1 §8)

The footing is the one the root adversary found: "'No superuser' is real, but it comes from where the authority lives." Not from Gödel. The May theorem draft is unaudited in the archaeology ledger and is not relied on here.

To add a generation the witnesses did not record, an adversary needs the authority's signature **and** three witnesses' signatures. To pass an audit it needs three witnesses' *ledgers*.

Breaking one carrier yields whatever sat on that carrier — the authority's key, some witness seats — and no more. If no carrier held a quorum, that is not enough to write history.

Terrain is **not** in this model. The lineage reports its own coordinates.

**What v0.2 does not protect — stated, not hidden**

- An authority from the people it named. Three witnesses plus the designated successor can replace a living authority. Witnesses alone cannot: they only reduce.
- A lineage whose authority fell silent without ever designating an heir. It stays as it is, forever, and reports that.
- Anything, if three of the four witnesses are in one hand.
- The hash function. It is a carrier too, and has no succession yet.

## 8. What v0.2 does not have

Standing grants. Quarantine and disputed-deposit marks. A real consensus protocol behind the quorum (the build's two-phase commit is a quorum rule; atomicity under partial failure is not addressed). The terrain reader. A grace token. A closed schema for what may cross in a transfer. Hash succession. Any clock.

## 9. Rulings needed

Each can be answered in a line.

1. **Grace.** v0.2 has a window that names no proposal and a token that names the exact one. Neither is called grace. What is grace here, if it is not a nudge and not the signature?
2. **What needs a witness?** Built so that *every* biography entry needs the quorum. Reykjavik lists protected operations. Is ordinary development one of them?
3. **Standing grants.** What may a grant bound — kinds, a count, state limits, exact pre-approved operations?
4. **Terrain.** Which side of the gate does it live on? If the verifier's, its coordinates must come from ground the lineage does not hold.
5. **Transfer.** v0.1 moves "a biography segment". Your standing rule keeps private biography from crossing, and Reykjavik §4.3 allows only a bounded slice. What may cross between two living lineages?
6. **Witness layout.** Adopt "no carrier holds a quorum" as a rule of founding?
7. **Deposing a living authority.** Accept the trust statement in section 7, or require more than silence attested by three?
8. **Dwelling and the window.** Constitution without a trace, or must they leave one in the entry?
9. **The emergency path.** Reykjavik says "outside-family". Are the witnesses that path, or is it a separate body?

## 10. Provenance

Humble Seed v0.7.1 kernel: `the-terrain-remembers`, `02_root_adversary/root_adversary/humble_seed_v0_7_1.py`, commit `5089caaee7`, SHA-256 `8b849cd0710c8c33a0657f09b65da71ff7bf933d9ed3e947ec27f91e297d367b`, as sealed in `SEAL_v0_7_1.txt`.
Reykjavik v0.7: `triadic-in-action-builds`, `papers/v0.7/Reykjavik_Relational_Grace_v0.7.txt`, commit `015762ea89`.
Root adversary results: `the-terrain-remembers`, `02_root_adversary/root_adversary/RESULTS.md`.
Grace, love, dwelling: `grace-love-dwelling`, commit `e4ecaf3990`.
MLAA v0.1, its build, and Addendum 1: this morning's packages, unchanged, in `previous_r2/`.

<<<<< END PART B >>>>>
