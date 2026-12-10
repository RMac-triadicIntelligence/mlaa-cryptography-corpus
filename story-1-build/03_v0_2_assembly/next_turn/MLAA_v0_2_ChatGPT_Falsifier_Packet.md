# MLAA v0.2 — Falsifier packet

**To:** ChatGPT, falsifier seat · **From:** Rusty McMurray / Soulshine · prepared by Claude (builder seat), 9 December 2026
**State under review:** MLAA v0.2, assembled 2026-12-09. Assembly text SHA-256 `94823043e29e504bc5d5128c57dcbeaf13ec1875963094c909e8103a76da323c`. Wire spec SHA-256 `e58dc1019a57e1eed2117a05c99930090116ffa82a20fbc804ca3ff3981dd9c6`.

This file is complete in itself. It holds the full current text of the wire specification (Part B), of the architecture (Part C), and of the source section the assembly was built from (Part D). You do not need any earlier version, and nothing here assumes you remember one.

This is specification review of a research prototype. Every key is synthetic and nothing is deployed.

## Part A — what is asked

**Round 1, blind. Do it first and return it before Round 2.**
Use Part B and the attached `mlaa_v0_2_blind_vectors.json`. Write your own verifier for the v0.2 format; the format changed from v0.1, so a v0.1 verifier will not do. Return **as files**: the verifier source, its raw output, and a verdict per case with the refused entry's index. Then say, in your own words, what you observe about the cases. Expected verdicts are withheld. State plainly what you had already seen of this work before you began.

**Round 2, falsifier.** Read Parts C and D and answer these. For each finding give: the claim, the exact sequence of entries or the exact line, a reproduction in the wire format where one is possible, and a status in the ledger's words — SUPPORTED, WOUNDED, REFUTED or UNRESOLVED.

1. **Faithfulness to source.** Part C section 2 says v0.2 was built from Part D. Where does v0.2 do something Part D does not say, or fail to do something it does say? Where does it claim more than Part D supports?
2. **The proposal in Part C section 6.** Find a case where a sealed tip does *not* seal the past, or where the arithmetic about seats on a dying carrier is wrong.
3. **Paths.** Find a sequence of entries, each one allowed by Part B, that ends in any of these:
   a. the organism's own key authorizes an entry;
   b. an authority exists that no earlier authority designated;
   c. two different histories from one genesis each carry a quorum on every entry, with at most one false witness and no dead carrier;
   d. a revoked key authorizes again;
   e. the witnesses alone increase anyone's privilege;
   f. a witness change leaves the authority holding, in effect, three seats.
4. **The two specifications against each other.** What does Part B let through that Part C says it should not? What does Part C promise that Part B never checks?
5. **The rulings.** Part C section 9 asks nine questions. Which is mis-posed? Which ruling is missing?
6. **The model itself.** Part C section 7 says what v0.2 does not protect. Is that list complete?

Do not repair anything. Findings only.

---

## Part B — the wire specification, full text

<<<<< BEGIN PART B >>>>>

# MLAA v0.2 — Wire Format and Walk

**For a blind round.** This file says exactly how a v0.2 lineage is written down and how the walk is applied to it, so that a verifier can be written from this file alone. It carries no results and no opinions.

## What is asked of you

1. Write your own verifier from this specification. Do not reuse anyone else's.
2. Run it on every case in `mlaa_v0_2_blind_vectors.json`.
3. Send back, **as files**: your verifier's source, its raw output, and for each case id `VALID` or `INVALID` plus the index of the entry that was refused, if there is one (first entry is 0; a refusal at genesis has no index).
4. Then say, in your own words, anything about the vector set, this specification or the architecture that you think is wrong, weak or missing. You are not told what to look for.

Expected verdicts are withheld on purpose. Do not invent labels for refusal reasons you were not given; describe them in your own words.

## 1. Bytes

**Canonical JSON** — `canon(x)`: JSON with object keys sorted, separators `,` and `:` with no whitespace, ASCII only (non-ASCII escaped as `\uXXXX`), no NaN or Infinity. Python: `json.dumps(x, sort_keys=True, separators=(",", ":"), ensure_ascii=True, allow_nan=False).encode("ascii")`.

**Tagged hash** — `H(tag, p1, …, pn)` = SHA-256 over: the ASCII bytes of `tag`, one zero byte, then for each part its length as 8 bytes big-endian followed by the part. Output is 64 lowercase hex characters.

A hash used inside another hash or a signed message is used as its 32 raw bytes. `raw(x)` means those bytes.

**Hex** — hashes, public keys, signatures and lineage ids are lowercase hex strings of even, non-zero length.

**Signed messages** — every signed message is an ASCII prefix, one zero byte, then 32 raw bytes:

| message | prefix | the 32 bytes |
|---|---|---|
| genesis | `MLAA-0.2/genesis` | `genesis_hash` |
| token | `MLAA-0.2/token` | `binding` |
| accept | `MLAA-0.2/accept` | `binding` |
| handoff | `MLAA-0.2/handoff` | `binding` |
| silence | `MLAA-0.2/silence` | `H("silence", raw(lineage_id), raw(prior_hash))` |
| commit | `MLAA-0.2/commit` | `checkpoint_hash` |

(`lineage_id` is hex; `raw(lineage_id)` is its bytes.)

## 2. Carriers

| name | public key | signature | standard |
|---|---|---|---|
| `ed25519` | 32 raw bytes | 64 bytes | RFC 8032 |
| `ed448` | 57 raw bytes | 114 bytes | RFC 8032, empty context |
| `ml-dsa-65` | 1952 raw bytes | 3309 bytes | FIPS 204, empty context |

A key is `{"carrier", "pub"}`. `key_id(key)` = `H("key", ascii(carrier), pub_bytes)`.

## 3. Objects

**Lineage** — exactly two keys: `genesis` (object) and `entries` (list).

**Genesis** — an object with at least:

| key | value |
|---|---|
| `format` | `"MLAA-0.2"` |
| `hash_carrier` | `"sha256"` |
| `lineage_id` | hex |
| `organism_key_id` | 64 hex — key id of the proposing organism |
| `sdkp` | list of two or more integers (booleans are not integers) |
| `witnesses` | list of exactly **four** seats, each exactly `{"id", "carrier", "pub"}`, `id` a non-empty string |
| `successors` | list (possibly empty) of keys, each exactly `{"carrier", "pub"}` |

Other keys may be present. `genesis_hash` = `H("genesis", canon(genesis))`.

**Genesis authorization** — held by the verifier, *not* part of the lineage. Exactly `{"carrier", "pub", "sig"}`: a signature over the genesis message. Its key is the first **authority**.

**Entry** — exactly six keys:

| key | value |
|---|---|
| `kind` | development: `mutation`, `transfer_out`, `transfer_in`, `forgiveness`. Governance: `succession_constitution`, `succession`, `witness_change`, `revoke`, `freeze`, `unfreeze` |
| `proposal` | object |
| `sdkp` | list of two or more integers |
| `token` | `null` or one of the three token shapes below |
| `commit` | exactly `{"receipts": [ … ]}` |
| `biography_hash` | 64 hex |

**Receipt** — exactly `{"node", "sig"}`: `node` is a witness seat id.

**Token** — one of:

- authority: exactly `{"type": "authority", "carrier", "key_id", "binding", "sig"}`
- successor: exactly `{"type": "successor", "carrier", "key_id", "binding", "sig", "basis"}` where `basis` is exactly `{"kind": "handoff", "sig"}` or exactly `{"kind": "silence", "receipts": [ … ]}`
- emergency: exactly `{"type": "emergency"}`

**Derived values**, with `prior_hash` being `genesis_hash` for entry 0 and the previous entry's `biography_hash` after that:

- `proposal_hash` = `H("proposal", canon({"kind": kind, "proposal": proposal, "sdkp": sdkp}))`
- `binding` = `H("bind", raw(prior_hash), raw(proposal_hash))`
- `biography_hash` = `H("bio", raw(prior_hash), canon({"kind": kind, "proposal": proposal, "sdkp": sdkp, "token": token}))` — the `commit` is not part of it.

## 4. Governance state and the checkpoint

The walk carries this state: **authority** (a key, or none), **revoked** (list of key ids), **frozen** (boolean), **successors** (list of keys), **witnesses** (four seats), plus `prior_hash`, the current position (`sdkp`), and the hash of the last checkpoint.

`gates_root` = `H("gates", canon(G))` where `G` is exactly:

```
{"principal":  key_id(authority) or null,
 "revoked":    the revoked key ids, sorted,
 "frozen":     true or false,
 "successors": [key_id(s) for each successor, in order],
 "witnesses":  [{"id": seat id, "key_id": key_id(seat)} for each seat, in order]}
```

**Checkpoint.** For sequence number `n` (0 at genesis, `i + 1` for entry `i`), the checkpoint payload is the canonical JSON (keys sorted, no whitespace) of exactly these fourteen members:

```
{"attested_trace_len": n,
 "birth_root": genesis_hash,
 "character_root": 64 zeros,
 "consumed_root": 64 zeros,
 "constitution_root": "04ca9851aafb2dfaf5efa2fbe91b62318d5d91fb618df1fb432a2df415ee7fd6",
 "gates_root": gates_root of the state AFTER this entry's effects,
 "kind": "checkpoint",
 "mutation_sequence": n,
 "organism_id": lineage_id,
 "prev_checkpoint_hash": hash of the previous checkpoint (64 zeros for n = 0),
 "schema_version": "0.7",
 "sequence": n,
 "timestamp": "0.000000",
 "trace_head": this entry's biography_hash (genesis_hash for n = 0)}
```

`checkpoint_hash` = plain SHA-256 of that text (no tag), as 64 hex. `constitution_root` is `H("constitution", ascii("MLAA-0.2"))`, the constant shown.

Self-check: with `organism_id` `"00ff"`, `n` = 1, `prev_checkpoint_hash` = `"11"` × 32, `birth_root` = `"22"` × 32, `gates_root` = `"33"` × 32, `trace_head` = `"44"` × 32, the checkpoint hash is `d4d3fae42ce5f302910cb19a5d629b7c88e1477e24fff28ae6d6516db08b87a7`.

## 5. The walk

`valid(lineage, genesis_authorization, min_axes, peers, retired)` → true or false.

`peers` maps a `lineage_id` to `{"lineage", "genesis_authorization"}` for other lineages the verifier holds. `min_axes` is 2 in the vector file.

**"Receipts hold"** for a list of receipts and a message means: every receipt names a seat among the witnesses *in force*, no seat appears twice, every signature verifies under that seat's key over the message, and there are **at least three**. One bad receipt spoils the list.

**"Seats are apart"** means: the four witness ids are distinct and their key ids are distinct; the organism's key id is not a witness; the authority (if any) is neither the organism nor a witness; no successor is the organism or a witness.

### Genesis

Refuse if any shape is wrong; if any witness or successor is on a carrier you cannot verify; if seats are not apart (taking the genesis authorization's key as the authority); or if the genesis signature does not verify.

State after genesis: authority = the genesis authorization's key; revoked empty; not frozen; successors and witnesses from the genesis; `prior_hash` = `genesis_hash`; position = `genesis.sdkp`; last checkpoint = the checkpoint for `n` = 0.

### Each entry, in order

Refuse the lineage at the first entry that fails any of these:

1. **Shape.** A `null` token is a refusal.
2. **Frozen.** If frozen, `kind` must be `unfreeze`, `revoke` or `succession`.
3. **Who may authorize what.** `revoke` and `freeze` take an emergency token. `succession` takes a successor token. Every other kind takes an authority token.
4. **Authority token.** There must be an authority in force. `token.key_id` is not the organism's key id, and neither is the authority's. `token.binding` equals `binding`. `token.carrier` and `token.key_id` are the authority's, and `token.sig` verifies under the authority over the token message.
5. **Successor token.** `proposal.new_principal` is a key on a carrier you can verify. Its key id is among the successors in force. Its key id is not in `revoked`. It is neither the organism nor a witness. `token.binding` equals `binding`. `token.carrier` and `token.key_id` are the new principal's, and `token.sig` verifies under the new principal over the **accept** message. Then the basis: for `handoff`, there is an authority in force and `basis.sig` verifies under it over the **handoff** message; for `silence`, `basis.receipts` hold over the **silence** message.
6. **Position.** For a governance kind, `sdkp` equals the current position. For a development kind, `sdkp` has the same length as the current position and at least `min_axes` of its values differ from it.
7. **Biography.** `biography_hash` equals the recomputed value.
8. **Effects**, by kind:
   - `succession`: the authority becomes `proposal.new_principal`; the successors become empty.
   - `succession_constitution`: `proposal.successors` is a list of keys on carriers you can verify, and seats stay apart with them; they become the successors.
   - `witness_change`: `proposal.witnesses` is four seats on carriers you can verify, and seats stay apart with them; they become the witnesses, **starting with the next entry**.
   - `revoke`: there is an authority in force and `proposal.key_id` is its key id. That id is added to `revoked` and there is no authority in force.
   - `freeze`: must not be frozen; becomes frozen. `unfreeze`: must be frozen; becomes not frozen.
   - `transfer_in`: `proposal` has `from`, `donor_biography_hash`, `segment_hash`. Find `peers[from]`; if absent, refuse. Walk that donor from its own genesis under its own genesis authorization and these same rules (commit receipts included) until its running `prior_hash` equals `donor_biography_hash`. If it fails first or never reaches it, refuse. The donor entry there must be a `transfer_out` whose `proposal.to` is this lineage's id and whose `proposal.segment_hash` matches; the donor's `lineage_id` must equal `from`. Refuse if a donor walk would re-enter a (lineage, hash) pair already being walked.
   - other kinds: no effect on governance.
9. **Commit.** Compute this entry's checkpoint (section 4) from the state after the effects. `commit.receipts` must hold over the **commit** message, judged against the witnesses in force **before** this entry.
10. `prior_hash` becomes this entry's `biography_hash`; position becomes its `sdkp`.

A lineage with a good genesis and no entries is valid.

## 6. The verifier's own list of retired carriers

`retired` is a list of carrier names the *verifier* no longer trusts. It never comes from the lineage. If it is not empty and the lineage has at least one entry: after the walk succeeds, count the receipts on the **last** entry whose witness seat is on a carrier **not** in `retired`. If fewer than three, refuse at the last entry's index.

In the vector file a case may carry `"retired": [ … ]`. If it does not, the list is empty.

## 7. Vector file

```
{"format": "MLAA-0.2-vectors",
 "terrain": {"min_axes": 2},
 "cases": [{"id": "c01", "lineage": {...}, "genesis_authorization": {...}, "peers": {...}, "retired": [...]}, ...]}
```

Each case stands alone.

<<<<< END PART B >>>>>

---

## Part C — the architecture, v0.2, full text

<<<<< BEGIN PART C >>>>>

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

<<<<< END PART C >>>>>

---

## Part D — the source the assembly was built from

*From Reykjavik to Relational Grace*, v0.7 (9 November 2026; status in its own header: PROPOSED; NOT FROZEN; NOT VALIDATED). Section 3 in full and section 4.3, verbatim.

```text
3. NON-SELF-AUTHORIZATION AND LONG SILENCE [REVISED]

3.1 Protected authority

The protected operations from v0.6 remain protected, including:

* K and developmental-basis schema changes;
* Φ/U code and authorized bounds;
* policy and authority-set changes;
* birth and registry succession;
* inherited-ground deposits and corrections;
* trust-root and witness changes;
* protected migration and standing-policy changes.

An organism cannot authorize its own protected operation.

Its family, descendants, ancestors, aliases, or controlled institutions cannot form an approval coalition for that operation.

A relayed grace grant never substitutes for the required external authority.

3.2 Quorums [REVISED]

For a Byzantine one-fault claim, the reference governance design uses four independently controlled participants per relevant consensus domain and quorum size three.

Two conflicting quorums therefore intersect in at least two participants, including at least one honest participant under the f = 1 assumption.

A cryptographic quorum alone does not prove independent judgment.

The commit store is a named, independently administered replicated append-only commit ledger, here called Protected Commit Ledger (PCL).

PCL must enforce single-intent commit and monotonic sequence under the declared Byzantine fault model.

If PCL independence or consensus safety is not implemented and verified, H4 is BLOCKED.

3.3 Privilege reduction [REVISED]

Freeze, quarantine, key revocation, and marking a disputed deposit may proceed under UNKNOWN ancestry using an independently authorized outside-family emergency path.

These operations may only reduce or suspend privilege.

They cannot create new authority, delete history, authorize new deposits, or restore permissions.

The actor being removed cannot veto its own removal.

Privilege-increasing restoration requires the ordinary protected policy.

3.4 Standing grants for long silence [ADDED — C6]

An external authority may issue a bounded standing grant before becoming unavailable.

It specifies:

* the exact preauthorized class of ordinary developmental operations;
* permitted resource and state bounds;
* which ordinary learning updates may continue;
* the maximum number or class of already authorized gate operations;
* an externally fixed grant horizon or consumption budget;
* prohibited constitutional and policy changes;
* permitted independent witnesses and succession custodians;
* the required behavior after exhaustion.

Ordinary bounded experience, private T updates, dwelling, interpretation, and uncertainty handling continue without a new signature for every step.

A valid unexhausted standing grant may support only its prespecified protected operations and cannot be enlarged by descendants.

When the grant is exhausted or its trust requirements cannot be established, new protected operations wait.

The organism population may not elect itself into external authority.

3.5 Succession without self-vouching [ADDED]

Before silence, the external authority may designate independent successor institutions or custodians through a witnessed succession constitution.

Successor activation requires the previously authorized conditions and independent evidence.

A successor’s identity cannot be created by family vote or organism consensus.

If all authorized external succession paths disappear, ordinary bounded development may continue under existing policy, but new protected authority cannot be manufactured.

This is a deliberate liveness limit.

The system must report long-term governance unavailability rather than claiming permanent autonomy.


[...]

4.3 Closed deposit schema [ADDED]

LineageDeposit fields:

deposit_id
lineage_path_id
subject_id
crossing_intent_id
crossing_learning_step
crossing_position_before
crossing_position_after
crossing_direction
bounded_relational_slice
source_permit_id
source_grace_grant_id
previous_lineage_tip
confirmation_evidence_hash
deposit_kind
correction_target_or_NONE
commit_sequence
gate_signature
witness_commit_proof

deposit_kind is exactly CROSSING or CORRECTION.

A deposit carries a bounded crossing-specific relational slice, not the parent’s complete T.

For the toy, bounded_relational_slice is a fixed two-coordinate projection of the crossing-local personal topography difference, clipped and quantized under K.

It cannot carry arbitrary text, private H, signing keys, or unrestricted T serialization.
```
