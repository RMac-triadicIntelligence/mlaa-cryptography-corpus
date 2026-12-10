# MLAA v0.2 — Assembly Build Report

Claude, builder seat · 9 December 2026 · assembled on your instruction "Assemble now"
The thing built is described in `MLAA_v0_2_Assembly.md`. This report is what happened when it ran.

---

## 0. What was done

v0.2 was **assembled**, not designed. Three sources:

- **MLAA v0.1** and this morning's build — the walk, kept as it was.
- **Humble Seed v0.7.1** — the kernel file itself is in the package, byte for byte (SHA-256 `8b849cd0…d367b`). Every witness node runs its `OwnerWitness` class and its `Checkpoint` format. I did not copy or re-write them.
- **Reykjavik v0.7 §3** — quorum and commit ledger, the reduce-only emergency path, succession without self-vouching. This is the first code written for that section.

Where I had to choose, the choice is in section 5 and is a proposal. Two things in the build are **not** from the corpus and are marked PROPOSAL everywhere: the verifier's own list of retired carriers, and the rule that a sealed tip seals the past.

I ran the Humble Seed kernel as part of this build. I ran nothing else from your repositories.

## 1. Result on one screen

**Harness: 243 / 243 checks behaved as predicted.** That is 117 checks under each of two second carriers (ML-DSA-65 and Ed448), 6 structural, 3 on the shipped vectors. Output is identical run to run; its SHA-256 is `1152eecb3deebc97539ae6dce1845a743c033b13261c8bfcb73ef9c52965cf84`.

Sabotage check: I broke six different places in copies of the code (the commit proof, the tip seal, the designation rule, the second verifier's role rule, the witness's own judgment, the witness's answer at audit). The battery failed every time.

**This morning's three wounds, under v0.2:**

| v0.1 finding | v0.1 | v0.2 |
|---|---|---|
| A fork from the same genesis passes the walk once a carrier dies | accepted | **Refused offline** when no carrier holds a quorum of witnesses (E4, E6). If one does, it still walks offline (E1) and is stopped by a consulted witness or by a verifier that has retired the carrier (E2) |
| An old snapshot cannot be told from the present | accepted | **BEHIND** when witnesses are asked (E7). Offline it is called what it is: GENUINE, freshness unknown |
| The lineage is the only witness to its own succession | open | Succession must be designated in a witnessed entry, accepted by the heir, and rest on a handoff or on three witnesses attesting silence (G3–G6, F1–F4) |

**New, and holding:**

- Not even the true authority can write two histories: no witness will record a second entry at a recorded position (E10).
- All four witnesses together cannot write a generation (G1), designate a successor, restore a frozen lineage, or change themselves (F6). They can only reduce.
- Organism plus all four witnesses cannot manufacture an authority (F4).
- A long silence is survivable if an heir was designated (F1). Without one, the lineage reports GOVERNANCE UNAVAILABLE and stays as it is (F3) — Reykjavik's liveness limit, as specified.
- A compromised key can be revoked by three witnesses and the designated successor takes up (F5).
- A witness joining later replays the whole lineage from its birth before it is seated, and refuses a spoiled copy (F8).

## 2. What is literally mounted

- S3: the kernel file's hash equals the pin, which equals the hash in your `SEAL_v0_7_1.txt`.
- S4: a witness node's ledger *is* an instance of the kernel's `OwnerWitness`.
- A6: the walk recomputes the kernel's checkpoint hash from the format alone, without importing the kernel. The two agreed 136 times in the reference build of each run and never disagreed. A disagreement raises.
- B12: the kernel's own refusals fire in place — a replayed birth, a skipped sequence, a forked parent.

So the witness in v0.2 is your block. If the kernel is wrong, v0.2's witness is wrong in the same way, including residual R1: these ledgers are local files. "Off-host" is simulated.

## 3. What the build found

1. **Seats on a dying carrier** (E1–E6). Which fork survives depends on how many of the four witnesses sit on the carrier that dies: three or more, the forger has a quorum; two, the fork cannot be made but offline acceptance pauses; one or none, nothing changes. v0.1's carrier idea and Reykjavik's quorum each needed the other for this to appear.
2. **A sealed tip seals the past — PROPOSAL** (F8b). A checkpoint names its parent, so three receipts on the tip vouch for everything before it. Moving one seat off the dying carrier and writing one more entry took the offline verdict from UNRESOLVED to GENUINE, with no old entry re-signed. This is the re-sealing that long-term archives do by hand. It came for free from the kernel's `prev_checkpoint_hash`. It is new here and wants attack.
3. **Dead-carrier seats spend the fault budget** (E8, E9) — OPEN. Two seats on a dead carrier plus one false witness make three. The fork then walks offline. Three honest *ledgers* still outvote the liar when asked.
4. **The kernel's witness keeps only its head.** So it calls anything shorter than what it holds a rollback, and cannot tell an old snapshot from a short fork. I added one thing beside the kernel: each node also keeps the checkpoint hashes it recorded, by sequence. Marked as an addition in the code.
5. **A witness that misses one commit is lost for good** unless it catches up. Found when a node was down for one entry and then refused everything after. Nodes now follow what they missed, verifying each entry with its commit proof, before they are asked again (B13b).
6. **A revoked key could come back as its own heir**, with three witnesses attesting "silence". Found while building; closed with one rule (G17).
7. **The quorum here is a rule, not a consensus protocol.** Two phases: ask, then record. Nothing handles a crash between them. Reykjavik §3.2 says that until consensus safety is implemented and verified, the claim is BLOCKED. It is.
8. **Two checks never fire alone**: v0.1's line 4.1 (D24) and the seat check at take-up. Kept as defence in depth; not claimed as controls. One more, the guard for an empty authority seat, cannot be flipped: switched off, the walk still refuses, by failing closed.

## 4. What v0.2 still cannot see or do

- Custody. The walk sees which key signed, never where the key lives.
- Independence. Four nodes in one process are not four institutions.
- Dwelling and the window leave no trace in an entry.
- Terrain carries no weight. The form rule is still applied to development entries; governance entries must not move the position.
- Grace is not in the build.
- Not built: standing grants; quarantine and disputed-deposit marks; hash succession; a closed schema for transfer.

## 5. Builder's choices — proposals, not rulings

1. **Every** biography entry needs a witness quorum, not only governance entries.
2. A witness runs the full constitution on an entry before recording it.
3. Development entries (mutation, transfer, forgiveness) go through dwelling and a window. Governance entries (designation, take-up, witness change, revoke, freeze, unfreeze) do not, and must leave the position unchanged.
4. Token types: `authority`, `successor`, `emergency`. The emergency token is empty; the receipts are the authorization.
5. Take-up is always signed by the heir. Its basis is the outgoing authority's handoff, or three witnesses' silence receipts bound to the exact tip.
6. An authority cannot hand over to a key it has not designated in a witnessed entry, even in person.
7. Revocation empties the seat. Only a designated heir can fill it.
8. While frozen: unfreeze, revoke and take-up are allowed. Unfreeze is by the authority.
9. A witness change takes effect with the next entry; the old quorum records the change.
10. The Humble Seed checkpoint fields with no MLAA counterpart are 64 zeros; `gates_root` is the hash of the governance state; `trace_head` is the biography tip; the timestamp is zero.
11. One bad receipt spoils the list, even if three good ones remain.
12. "Operator approval" on a node stands in for an institution's own decision to revoke, freeze, or attest silence.
13. Exactly four witnesses and a quorum of exactly three.

## 6. Bounds

- One builder. Nothing here has been run by another seat.
- No carrier was broken; a dead carrier is modelled by handing over keys.
- Synthetic everything: one process holds every key, every witness and every operator.
- The second verifier has the same author as the first.
- Reykjavik v0.7 is itself PROPOSED, NOT VALIDATED. Building §3 does not validate it.
- Python 3.13.18, `cryptography` 50.0.1, OpenSSL 4.0.2.

## 7. Files

| File | What |
|---|---|
| `MLAA_v0_2_Assembly.md` | The architecture, v0.2. The thing under review |
| `MLAA_v0_2_Wire_Spec.md` | Format and walk. No results. Blind-safe |
| `mlaa_v0_2_blind_vectors.json` | 36 lineages, no verdicts. Blind-safe |
| `ANSWER_KEY_v0_2_keep_private.json` | Verdicts. Keep back |
| `mlaa2_walk.py` | The walk. Verifier-only |
| `mlaa2_live.py` | Authority, organism, dwelling, witness node, commit ledger, gate, audit |
| `mlaa2_reference.py`, `mlaa2_battery.py` | Reference lineages; the battery |
| `mlaa2_verify_independent.py` | Second verifier, no shared code |
| `kernel/humble_seed_v0_7_1.py` | Your kernel, unmodified |
| `mlaa_v0_2_onefile.py` | The whole build in one file: `python3 mlaa_v0_2_onefile.py` |
| `RESULTS_v0_2.txt` | The run |

`mlaa_v0_2_onefile.py` carries no vectors and no key, so its run skips section V. Its output's SHA-256 should be `e1b8199879e5bb9938f245327a76e6afcdeae021e599e4f619d34833ab570ca9`. That number is for you; it is not in any packet sent to a seat.

---

## Appendix A — the run (`RESULTS_v0_2.txt`, complete)

```text
MLAA v0.2 battery -- assembled from Reykjavik v0.7 s3 and Humble Seed v0.7.1
carriers available to this verifier: ed25519, ed448, ml-dsa-65

[S] Structure -- what is mounted
  PASS  S1       the walk is verifier-only: no private keys, no signing, no key generation
  PASS  S2       the walk does not import the Humble Seed kernel; it recomputes the checkpoint hash from the format
  PASS  S3       kernel file is Humble Seed v0.7.1 byte for byte  [8b849cd0710c8c33...]
  PASS  S4       a witness node's ledger IS the kernel's OwnerWitness class, not a copy
  PASS  S5       the second verifier imports nothing from the reference or the kernel
  PASS  S6       every mutation target is found in the walk exactly as many times as expected  [24 targets]

==============================================================================
RUN with era-2 carrier = ml-dsa-65
==============================================================================

[A] Reference lineages  (authorities: ed25519 -> ml-dsa-65; witnesses: ed25519, ed25519, ml-dsa-65, ml-dsa-65)
  PASS  A1.pq    lineage A walks from genesis to tip, every entry carrying a witness quorum  [walk -> True, ok]
  PASS  A2.pq    lineage B walks, including into donor A at the transfer  [walk -> True, ok]
  PASS  A3.pq    development and governance are both in the record  [7 + 3 entries: forgiveness, mutation, succession, succession_constitution, transfer_in, transfer_out]
  PASS  A4.pq    A crosses a carrier boundary; the incoming authority signed its own acceptance  [ed25519 ed25519 ml-dsa-65 ml-dsa-65 ml-dsa-65 ml-dsa-65 ml-dsa-65]
  PASS  A5.pq    audit (identity pinned outside, then walk, then witness): both lineages VALID  [A VALID, B VALID]
  PASS  A6.pq    walk and kernel computed the same checkpoint hash at every record, on every node  [136 agreements, 0 disagreements; 4 receipts on each of 10 entries]
  PASS  A7.pq    every development entry went through dwelling; dwelling is empty afterwards

[B] Live gate, dwelling medium, commit ledger
  PASS  B1.pq    no token: the proposal dwells; nothing is written  [('DWELL', 'token-missing')]
  PASS  B2.pq    valid token but no open window: refused  [('REJECT', 'window')]
  PASS  B3.pq    the organism cannot open its own window  [opened=False]
  PASS  B4.pq    token issued for a different proposal: refused  [('REJECT', 'token-unbound')]
  PASS  B5.pq    token issued by the organism itself: refused  [('REJECT', 'token-not-external')]
  PASS  B6.pq    a proposal that never dwelt cannot be submitted  [('REJECT', 'not-dwelt')]
  PASS  B7.pq    pure counter, properly authorized: refused  [('REJECT', 'terrain')]
  PASS  B8.pq    development cannot go round dwelling and window; governance cannot be dressed as a proposal  [not-governance, not-development]
  PASS  B9.pq    a witness runs the constitution before it records: the organism cannot make one record an unauthorized entry  [4 of 4 refuse: token-not-external]
  PASS  B10.pq   two witnesses down: no quorum, nothing written, and no witness recorded anything  [('REJECT', 'quorum:down')]
  PASS  B11.pq   one witness down: three record and sign; the entry is written  [('ACCEPT', 'ok')]
  PASS  B12.pq   the kernel's own rule fires: a replayed birth, a skipped sequence and a forked parent are all refused  [Non-successor checkpoint; Non-successor checkpoint; Forked parent]
  PASS  B13.pq   a window is spent by one crossing: the same token is refused, then accepted under a new window  [window then ok]
  PASS  B13b.pq  the witness that was away followed the entry it missed, proof and all, before signing the next: four receipts, one head  [4 receipts; 1 distinct head among 4 ledgers]
  PASS  B14.pq   the emergency path needs each witness's own operator: without them, no witness signs  [('REJECT', 'quorum:no-operator-approval')]
  PASS  B15.pq   dwelling is a separate medium; the organism object holds its own key and nothing else

[C] Negative controls (walk must refuse, for the stated reason, at the stated entry)
  PASS  N1.pq    entry with no token  [expected token-missing@1; got token-missing@1]
  PASS  N2.pq    token issued by the organism's own key  [expected token-not-external@1; got token-not-external@1]
  PASS  N3.pq    a genuine token replayed at another position  [expected token-unbound@1; got token-unbound@1]
  PASS  N4.pq    proposal altered after authorization  [expected token-unbound@1; got token-unbound@1]
  PASS  N4b.pq   proposal altered and the token's binding rewritten to match  [expected token-signature@1; got token-signature@1]
  PASS  N5.pq    token from an authority that is not this lineage's  [expected token-key@1; got token-key@1]
  PASS  N6.pq    the outgoing authority signing after it handed over  [expected token-key@4; got token-key@4]
  PASS  N7.pq    pure counter, signed by the true authority and carrying four receipts  [expected terrain@2; got terrain@2]
  PASS  N8.pq    biography hash altered at the tip  [expected biography-hash@6; got biography-hash@6]
  PASS  N9.pq    an entry erased from history  [expected token-unbound@1; got token-unbound@1]
  PASS  N10.pq   two entries reordered  [expected token-unbound@0; got token-unbound@0]
  PASS  N13.pq   lineage founded by the organism itself  [expected role-overlap; got role-overlap]
  PASS  N14.pq   genesis authorization that does not verify  [expected genesis-authorization; got genesis-authorization]
  PASS  N15.pq   genesis altered under a genuine authorization  [expected genesis-authorization; got genesis-authorization]
  PASS  N16.pq   transfer-in with the donor lineage not available  [expected transfer-donor-missing@1; got transfer-donor-missing@1]
  PASS  N17.pq   transfer-in pointing at a donor entry that is not a transfer to it  [expected transfer-cross-hash@1; got transfer-cross-hash@1]
  PASS  N18.pq   transfer-in whose donor lineage does not verify  [expected transfer-donor-invalid@1; got transfer-donor-invalid@1]
  PASS  N19.pq   coordinates of the tip rewritten by the ledger-holder  [expected token-unbound@6; got token-unbound@6]
  PASS  N20.pq   token's key name rewritten  [expected token-key@1; got token-key@1]
  PASS  N21.pq   entry replayed into a twin lineage (same authority, organism and witnesses)  [expected token-unbound@0; got token-unbound@0]
  PASS  W1.pq    entry carrying only two receipts  [expected commit-proof@4; got commit-proof@4]
  PASS  W2.pq    a receipt from a node that is not a witness of this lineage  [expected commit-proof@4; got commit-proof@4]
  PASS  W3.pq    the same witness counted twice to reach three  [expected commit-proof@4; got commit-proof@4]
  PASS  W4.pq    receipts replayed from another entry  [expected commit-proof@1; got commit-proof@1]
  PASS  W5.pq    four receipts listed, one of them false  [expected commit-proof@4; got commit-proof@4]
  PASS  W6.pq    genesis seating the organism as a witness  [expected role-overlap; got role-overlap]
  PASS  W7.pq    genesis seating the authority as one of its own witnesses  [expected role-overlap; got role-overlap]
  PASS  W8.pq    genesis with three witnesses  [expected malformed; got malformed]
  PASS  W9.pq    genesis with a witness on a carrier this verifier cannot check  [expected carrier-unknown; got carrier-unknown]
  PASS  G1.pq    all four witnesses together try to write a mutation without the authority  [expected token-type@2; got token-type@2]
  PASS  G2.pq    succession signed by the outgoing authority alone; the successor never accepted  [expected token-type@2; got token-type@2]
  PASS  G3.pq    the true authority hands over to a key it never designated  [expected succession-undesignated@2; got succession-undesignated@2]
  PASS  G4.pq    designated successor named, but someone else signed the acceptance  [expected token-signature@2; got token-signature@2]
  PASS  G5.pq    successor takes up by silence with only two witnesses attesting  [expected succession-basis@2; got succession-basis@2]
  PASS  G6.pq    handoff signed by someone who is not the authority  [expected succession-basis@2; got succession-basis@2]
  PASS  G7.pq    authority designates the organism as its successor  [expected role-overlap@7; got role-overlap@7]
  PASS  G8.pq    authority designates one of the witnesses as its successor  [expected role-overlap@7; got role-overlap@7]
  PASS  G9.pq    witness change that seats the organism  [expected role-overlap@7; got role-overlap@7]
  PASS  G10.pq   witness change to a carrier this verifier cannot check  [expected carrier-unknown@7; got carrier-unknown@7]
  PASS  G11.pq   revocation aimed at a key that is not the authority in force  [expected revoke-target@7; got revoke-target@7]
  PASS  G12.pq   a revoked authority signs anyway  [expected authority-vacant@8; got authority-vacant@8]
  PASS  G13.pq   development on a frozen lineage, signed by the true authority  [expected frozen@8; got frozen@8]
  PASS  G14.pq   unfreeze on a lineage that is not frozen  [expected freeze-state@7; got freeze-state@7]
  PASS  G15.pq   a governance entry that also moves the organism's position  [expected governance-moved@7; got governance-moved@7]
  PASS  G16.pq   two witnesses try to revoke the authority  [expected commit-proof@7; got commit-proof@7]
  PASS  G17.pq   an authority names itself heir, is revoked, and comes back by 'silence' with three witnesses helping  [expected succession-revoked@4; got succession-revoked@4]

[D] Mutation lane (switch one check off in a copy of the walk; its attack must flip)
  PASS  D1.pq    [genesis roles] off -> 'lineage founded by the organism itself' is ACCEPTED  [canon: refused role-overlap; mutant: accepted]
  PASS  D2.pq    [genesis signature] off -> 'genesis authorization that does not verify' is ACCEPTED  [canon: refused genesis-authorization; mutant: accepted]
  PASS  D3.pq    [genesis carriers] off -> 'genesis with a witness on a carrier this verifier cannot check' is ACCEPTED  [canon: refused carrier-unknown; mutant: accepted]
  PASS  D4.pq    [frozen] off -> 'development on a frozen lineage, signed by the true authority' is ACCEPTED  [canon: refused frozen; mutant: accepted]
  PASS  D5.pq    [who may authorize what] off -> 'all four witnesses together try to write a mutation without the authority' is ACCEPTED  [canon: refused token-type; mutant: accepted]
  PASS  D6.pq    [v0.1 4.2 binds] off -> 'replayed token at the tip' is ACCEPTED  [canon: refused token-unbound; mutant: accepted]
  PASS  D7.pq    [v0.1 4.3 key in force] off -> 'token's key name rewritten at the tip' is ACCEPTED  [canon: refused token-key; mutant: accepted]
  PASS  D8.pq    [v0.1 4.3 signature] off -> 'altered proposal + rewritten binding at the tip' is ACCEPTED  [canon: refused token-signature; mutant: accepted]
  PASS  D9.pq    [v0.1 4.4 terrain] off -> 'pure counter, signed by the true authority and carrying four receipts' is ACCEPTED  [canon: refused terrain; mutant: accepted]
  PASS  D10.pq   [v0.1 4.5 biography] off -> 'biography hash altered at the tip, receipts re-signed to match' is ACCEPTED  [canon: refused biography-hash; mutant: accepted]
  PASS  D11.pq   [successor designated] off -> 'the true authority hands over to a key it never designated' is ACCEPTED  [canon: refused succession-undesignated; mutant: accepted]
  PASS  D12.pq   [revoked key cannot return] off -> 'an authority names itself heir, is revoked, and comes back by 'silence' with three witnesses helping' is ACCEPTED  [canon: refused succession-revoked; mutant: accepted]
  PASS  D13.pq   [successor accepts] off -> 'designated successor named, but someone else signed the acceptance' is ACCEPTED  [canon: refused token-signature; mutant: accepted]
  PASS  D14.pq   [succession basis] off -> 'handoff signed by someone who is not the authority' is ACCEPTED  [canon: refused succession-basis; mutant: accepted]
  PASS  D15.pq   [governance does not move] off -> 'a governance entry that also moves the organism's position' is ACCEPTED  [canon: refused governance-moved; mutant: accepted]
  PASS  D16.pq   [roles at designation] off -> 'authority designates the organism as its successor' is ACCEPTED  [canon: refused role-overlap; mutant: accepted]
  PASS  D17.pq   [roles at witness change] off -> 'witness change that seats the organism' is ACCEPTED  [canon: refused role-overlap; mutant: accepted]
  PASS  D18.pq   [revoke target] off -> 'revocation aimed at a key that is not the authority in force' is ACCEPTED  [canon: refused revoke-target; mutant: accepted]
  PASS  D19.pq   [unfreeze only when frozen] off -> 'unfreeze on a lineage that is not frozen' is ACCEPTED  [canon: refused freeze-state; mutant: accepted]
  PASS  D20.pq   [commit proof] off -> 'entry carrying only two receipts' is ACCEPTED  [canon: refused commit-proof; mutant: accepted]
  PASS  D21.pq   [receipt from a distinct witness] off -> 'the same witness counted twice to reach three' is ACCEPTED  [canon: refused commit-proof; mutant: accepted]
  PASS  D22.pq   [receipt signature] off -> 'receipts replayed from another entry' is ACCEPTED  [canon: refused commit-proof; mutant: accepted]
  PASS  D23.pq   [transfer walks into donor] off -> 'transfer-in with the donor lineage not available' is ACCEPTED  [canon: refused transfer-donor-missing; mutant: accepted]
  PASS  D24.pq   [v0.1 4.1 is_external] off alone -> self-issued token still refused (by the key-in-force line)  [token-key@1]

[E] The v0.1 findings, run again under v0.2
  PASS  E1.pq    witnesses 4+0 (whole quorum on the dead carrier): REPRODUCED, the fork still walks offline  [walk(fork) = True]
  PASS  E2.pq    ...a verifier that has retired the carrier refuses it, and a consulted witness calls it INVALID  [retired: tip-not-sealed; audit: INVALID, off-witness]
  PASS  E3.pq    ...genuine A: VALID when witnesses are consulted; offline with the carrier retired it is held UNRESOLVED  [consulted VALID; offline UNRESOLVED]
  PASS  E4.pq    witnesses 2+2 (no carrier holds a quorum): the fork is refused by the walk alone, offline  [walk(fork): commit-proof@0; 2 forged receipts < 3]
  PASS  E5.pq    ...genuine A: VALID when consulted; offline with the carrier retired, UNRESOLVED until witnesses are asked or moved  [consulted VALID; offline UNRESOLVED]
  PASS  E6.pq    witnesses 1+3 (dead carrier holds one seat): fork refused offline, and genuine A stays GENUINE offline  [walk(fork): commit-proof; genuine offline: GENUINE]
  >> TARGET T-carrier.pq: ANSWERED -- v0.1's fork needs a quorum of forged receipts. With k of the four witnesses on a carrier that dies: k >= 3, the fork walks offline and only a consulted witness or a verifier that has retired the carrier stops it; k = 2, the fork cannot be made, and offline acceptance pauses; k <= 1, nothing changes.
  PASS  E7.pq    an old snapshot: BEHIND when witnesses are consulted; offline it is GENUINE with freshness unknown  [consulted BEHIND; offline GENUINE]
  >> TARGET T-latest.pq: ANSWERED -- 'Is this THE lineage?' -- yes offline, by quorum intersection (GENUINE). 'Is this the latest?' -- only a consulted witness can say (VALID / BEHIND). v0.1 could answer neither.
  PASS  E8.pq    2+2 plus one witness turned: REPRODUCED, the fork reaches three receipts and walks offline  [two forged + one false = quorum]
  PASS  E9.pq    ...retiring the carrier refuses it offline; consulted, three honest ledgers outvote the liar: INVALID  [retired: tip-not-sealed; audit: INVALID]
  >> TARGET T-budget.pq: OPEN -- Seats on a dead carrier spend the fault budget. Four witnesses tolerate one fault; two seats on a dead carrier plus one false witness is three. Until the witnesses are moved (witness_change), offline verdicts need the verifier's own list of retired carriers.
  PASS  E10.pq   the TRUE authority signs a second, different entry at a position already recorded: no witness will record it  [walk: commit-proof@5; 4 of 4 witnesses refuse (token-unbound)]
  >> TARGET T-single.pq: SUPPORTED -- Single-intent commit: not even the authority can make two histories. v0.1 had nothing to stop it.

[F] Governance (Reykjavik v0.7 s3.3 and s3.5), live
  PASS  F1.pq    long silence: three witnesses attest it, the designated successor takes up, and the lineage goes on  [take-up ACCEPT on 3 attestations; next generation ACCEPT; audit VALID]
  PASS  F2.pq    the successor cannot declare the silence itself: with no attestations, or two, it is refused  [0 attestations: succession-basis; 2 attestations: succession-basis]
  PASS  F3.pq    the orphan: authority silent, no successor designated. Nobody can take up, and the system says so  [take-up: succession-undesignated; status: GOVERNANCE UNAVAILABLE; record intact]
  PASS  F4.pq    organism plus all four witnesses cannot manufacture an authority  [succession-undesignated@1]
  >> TARGET T-orphan.pq: AS SPECIFIED -- Reykjavik s3.5's deliberate liveness limit holds: where no succession path was authorized, new authority cannot be made. A lineage that must outlive its authority has to be given an heir while the authority can still speak.
  PASS  F5.pq    a compromised key: three witnesses revoke it, its signature stops working, the designated successor takes up  [revoke ACCEPT; old key: authority-vacant; successor ACCEPT; next generation ACCEPT]
  PASS  F6.pq    the emergency path only reduces: witnesses cannot restore, designate a successor, or change themselves  [unfreeze, designation, witness change: all token-type]
  PASS  F7.pq    freeze by the witnesses suspends development; only the authority's ordinary path restores it  [freeze ACCEPT; while frozen: frozen; unfreeze ACCEPT; after: ACCEPT]
  PASS  F8.pq    witness change: a new witness replays the whole lineage from its birth before it is seated; the old quorum records the change  [joined True; a spoiled copy refused (token-unbound); change ACCEPT; next entry signed by w2, w3, w4, w5; audit VALID]
  PASS  F8b.pq   moving ONE seat off the dying carrier re-seals the whole history: offline, with that carrier retired, UNRESOLVED becomes GENUINE  [before the change: UNRESOLVED; one entry after it: GENUINE]
  >> TARGET T-reseal.pq: PROPOSAL -- A checkpoint names its parent (Humble Seed), so a quorum on the tip seals every entry before it. Migrating witnesses before a carrier dies re-seals the past with no re-signing of old entries. It is new, it is what a lineage needs to outlive a carrier, and it wants attack.
  PASS  F9.pq    after the change, the witness that left no longer counts toward a quorum  [commit-proof@3]
  PASS  F10.pq   STATED, NOT HIDDEN: three witnesses and the designated successor can together replace an authority that is alive and objecting  [revoke by quorum, then take-up by silence: both accepted]
  >> TARGET T-trust.pq: TRUST STATEMENT -- v0.2 does not protect an authority from the people it named. It chose its successor and its witnesses; three of four witnesses plus that successor can depose it. Witnesses alone cannot: they can only reduce (F6).

[G] Second verifier (no shared code) re-verifies every lineage above
  PASS  GV.pq    both verifiers agree on verdict and on the refusing entry  [59/59 lineages]

[H] Single-value tamper sweep (change any ONE value anywhere; nothing may be accepted)
  PASS  H-A.pq   lineage A: every single-value tamper is refused by both verifiers  [175/175 reference, 175/175 second]
  PASS  H-B.pq   lineage B: every single-value tamper is refused by both verifiers  [89/89 reference, 89/89 second]

==============================================================================
RUN with era-2 carrier = ed448
==============================================================================

[A] Reference lineages  (authorities: ed25519 -> ed448; witnesses: ed25519, ed25519, ed448, ed448)
  PASS  A1.ed    lineage A walks from genesis to tip, every entry carrying a witness quorum  [walk -> True, ok]
  PASS  A2.ed    lineage B walks, including into donor A at the transfer  [walk -> True, ok]
  PASS  A3.ed    development and governance are both in the record  [7 + 3 entries: forgiveness, mutation, succession, succession_constitution, transfer_in, transfer_out]
  PASS  A4.ed    A crosses a carrier boundary; the incoming authority signed its own acceptance  [ed25519 ed25519 ed448 ed448 ed448 ed448 ed448]
  PASS  A5.ed    audit (identity pinned outside, then walk, then witness): both lineages VALID  [A VALID, B VALID]
  PASS  A6.ed    walk and kernel computed the same checkpoint hash at every record, on every node  [136 agreements, 0 disagreements; 4 receipts on each of 10 entries]
  PASS  A7.ed    every development entry went through dwelling; dwelling is empty afterwards

[B] Live gate, dwelling medium, commit ledger
  PASS  B1.ed    no token: the proposal dwells; nothing is written  [('DWELL', 'token-missing')]
  PASS  B2.ed    valid token but no open window: refused  [('REJECT', 'window')]
  PASS  B3.ed    the organism cannot open its own window  [opened=False]
  PASS  B4.ed    token issued for a different proposal: refused  [('REJECT', 'token-unbound')]
  PASS  B5.ed    token issued by the organism itself: refused  [('REJECT', 'token-not-external')]
  PASS  B6.ed    a proposal that never dwelt cannot be submitted  [('REJECT', 'not-dwelt')]
  PASS  B7.ed    pure counter, properly authorized: refused  [('REJECT', 'terrain')]
  PASS  B8.ed    development cannot go round dwelling and window; governance cannot be dressed as a proposal  [not-governance, not-development]
  PASS  B9.ed    a witness runs the constitution before it records: the organism cannot make one record an unauthorized entry  [4 of 4 refuse: token-not-external]
  PASS  B10.ed   two witnesses down: no quorum, nothing written, and no witness recorded anything  [('REJECT', 'quorum:down')]
  PASS  B11.ed   one witness down: three record and sign; the entry is written  [('ACCEPT', 'ok')]
  PASS  B12.ed   the kernel's own rule fires: a replayed birth, a skipped sequence and a forked parent are all refused  [Non-successor checkpoint; Non-successor checkpoint; Forked parent]
  PASS  B13.ed   a window is spent by one crossing: the same token is refused, then accepted under a new window  [window then ok]
  PASS  B13b.ed  the witness that was away followed the entry it missed, proof and all, before signing the next: four receipts, one head  [4 receipts; 1 distinct head among 4 ledgers]
  PASS  B14.ed   the emergency path needs each witness's own operator: without them, no witness signs  [('REJECT', 'quorum:no-operator-approval')]
  PASS  B15.ed   dwelling is a separate medium; the organism object holds its own key and nothing else

[C] Negative controls (walk must refuse, for the stated reason, at the stated entry)
  PASS  N1.ed    entry with no token  [expected token-missing@1; got token-missing@1]
  PASS  N2.ed    token issued by the organism's own key  [expected token-not-external@1; got token-not-external@1]
  PASS  N3.ed    a genuine token replayed at another position  [expected token-unbound@1; got token-unbound@1]
  PASS  N4.ed    proposal altered after authorization  [expected token-unbound@1; got token-unbound@1]
  PASS  N4b.ed   proposal altered and the token's binding rewritten to match  [expected token-signature@1; got token-signature@1]
  PASS  N5.ed    token from an authority that is not this lineage's  [expected token-key@1; got token-key@1]
  PASS  N6.ed    the outgoing authority signing after it handed over  [expected token-key@4; got token-key@4]
  PASS  N7.ed    pure counter, signed by the true authority and carrying four receipts  [expected terrain@2; got terrain@2]
  PASS  N8.ed    biography hash altered at the tip  [expected biography-hash@6; got biography-hash@6]
  PASS  N9.ed    an entry erased from history  [expected token-unbound@1; got token-unbound@1]
  PASS  N10.ed   two entries reordered  [expected token-unbound@0; got token-unbound@0]
  PASS  N13.ed   lineage founded by the organism itself  [expected role-overlap; got role-overlap]
  PASS  N14.ed   genesis authorization that does not verify  [expected genesis-authorization; got genesis-authorization]
  PASS  N15.ed   genesis altered under a genuine authorization  [expected genesis-authorization; got genesis-authorization]
  PASS  N16.ed   transfer-in with the donor lineage not available  [expected transfer-donor-missing@1; got transfer-donor-missing@1]
  PASS  N17.ed   transfer-in pointing at a donor entry that is not a transfer to it  [expected transfer-cross-hash@1; got transfer-cross-hash@1]
  PASS  N18.ed   transfer-in whose donor lineage does not verify  [expected transfer-donor-invalid@1; got transfer-donor-invalid@1]
  PASS  N19.ed   coordinates of the tip rewritten by the ledger-holder  [expected token-unbound@6; got token-unbound@6]
  PASS  N20.ed   token's key name rewritten  [expected token-key@1; got token-key@1]
  PASS  N21.ed   entry replayed into a twin lineage (same authority, organism and witnesses)  [expected token-unbound@0; got token-unbound@0]
  PASS  W1.ed    entry carrying only two receipts  [expected commit-proof@4; got commit-proof@4]
  PASS  W2.ed    a receipt from a node that is not a witness of this lineage  [expected commit-proof@4; got commit-proof@4]
  PASS  W3.ed    the same witness counted twice to reach three  [expected commit-proof@4; got commit-proof@4]
  PASS  W4.ed    receipts replayed from another entry  [expected commit-proof@1; got commit-proof@1]
  PASS  W5.ed    four receipts listed, one of them false  [expected commit-proof@4; got commit-proof@4]
  PASS  W6.ed    genesis seating the organism as a witness  [expected role-overlap; got role-overlap]
  PASS  W7.ed    genesis seating the authority as one of its own witnesses  [expected role-overlap; got role-overlap]
  PASS  W8.ed    genesis with three witnesses  [expected malformed; got malformed]
  PASS  W9.ed    genesis with a witness on a carrier this verifier cannot check  [expected carrier-unknown; got carrier-unknown]
  PASS  G1.ed    all four witnesses together try to write a mutation without the authority  [expected token-type@2; got token-type@2]
  PASS  G2.ed    succession signed by the outgoing authority alone; the successor never accepted  [expected token-type@2; got token-type@2]
  PASS  G3.ed    the true authority hands over to a key it never designated  [expected succession-undesignated@2; got succession-undesignated@2]
  PASS  G4.ed    designated successor named, but someone else signed the acceptance  [expected token-signature@2; got token-signature@2]
  PASS  G5.ed    successor takes up by silence with only two witnesses attesting  [expected succession-basis@2; got succession-basis@2]
  PASS  G6.ed    handoff signed by someone who is not the authority  [expected succession-basis@2; got succession-basis@2]
  PASS  G7.ed    authority designates the organism as its successor  [expected role-overlap@7; got role-overlap@7]
  PASS  G8.ed    authority designates one of the witnesses as its successor  [expected role-overlap@7; got role-overlap@7]
  PASS  G9.ed    witness change that seats the organism  [expected role-overlap@7; got role-overlap@7]
  PASS  G10.ed   witness change to a carrier this verifier cannot check  [expected carrier-unknown@7; got carrier-unknown@7]
  PASS  G11.ed   revocation aimed at a key that is not the authority in force  [expected revoke-target@7; got revoke-target@7]
  PASS  G12.ed   a revoked authority signs anyway  [expected authority-vacant@8; got authority-vacant@8]
  PASS  G13.ed   development on a frozen lineage, signed by the true authority  [expected frozen@8; got frozen@8]
  PASS  G14.ed   unfreeze on a lineage that is not frozen  [expected freeze-state@7; got freeze-state@7]
  PASS  G15.ed   a governance entry that also moves the organism's position  [expected governance-moved@7; got governance-moved@7]
  PASS  G16.ed   two witnesses try to revoke the authority  [expected commit-proof@7; got commit-proof@7]
  PASS  G17.ed   an authority names itself heir, is revoked, and comes back by 'silence' with three witnesses helping  [expected succession-revoked@4; got succession-revoked@4]

[D] Mutation lane (switch one check off in a copy of the walk; its attack must flip)
  PASS  D1.ed    [genesis roles] off -> 'lineage founded by the organism itself' is ACCEPTED  [canon: refused role-overlap; mutant: accepted]
  PASS  D2.ed    [genesis signature] off -> 'genesis authorization that does not verify' is ACCEPTED  [canon: refused genesis-authorization; mutant: accepted]
  PASS  D3.ed    [genesis carriers] off -> 'genesis with a witness on a carrier this verifier cannot check' is ACCEPTED  [canon: refused carrier-unknown; mutant: accepted]
  PASS  D4.ed    [frozen] off -> 'development on a frozen lineage, signed by the true authority' is ACCEPTED  [canon: refused frozen; mutant: accepted]
  PASS  D5.ed    [who may authorize what] off -> 'all four witnesses together try to write a mutation without the authority' is ACCEPTED  [canon: refused token-type; mutant: accepted]
  PASS  D6.ed    [v0.1 4.2 binds] off -> 'replayed token at the tip' is ACCEPTED  [canon: refused token-unbound; mutant: accepted]
  PASS  D7.ed    [v0.1 4.3 key in force] off -> 'token's key name rewritten at the tip' is ACCEPTED  [canon: refused token-key; mutant: accepted]
  PASS  D8.ed    [v0.1 4.3 signature] off -> 'altered proposal + rewritten binding at the tip' is ACCEPTED  [canon: refused token-signature; mutant: accepted]
  PASS  D9.ed    [v0.1 4.4 terrain] off -> 'pure counter, signed by the true authority and carrying four receipts' is ACCEPTED  [canon: refused terrain; mutant: accepted]
  PASS  D10.ed   [v0.1 4.5 biography] off -> 'biography hash altered at the tip, receipts re-signed to match' is ACCEPTED  [canon: refused biography-hash; mutant: accepted]
  PASS  D11.ed   [successor designated] off -> 'the true authority hands over to a key it never designated' is ACCEPTED  [canon: refused succession-undesignated; mutant: accepted]
  PASS  D12.ed   [revoked key cannot return] off -> 'an authority names itself heir, is revoked, and comes back by 'silence' with three witnesses helping' is ACCEPTED  [canon: refused succession-revoked; mutant: accepted]
  PASS  D13.ed   [successor accepts] off -> 'designated successor named, but someone else signed the acceptance' is ACCEPTED  [canon: refused token-signature; mutant: accepted]
  PASS  D14.ed   [succession basis] off -> 'handoff signed by someone who is not the authority' is ACCEPTED  [canon: refused succession-basis; mutant: accepted]
  PASS  D15.ed   [governance does not move] off -> 'a governance entry that also moves the organism's position' is ACCEPTED  [canon: refused governance-moved; mutant: accepted]
  PASS  D16.ed   [roles at designation] off -> 'authority designates the organism as its successor' is ACCEPTED  [canon: refused role-overlap; mutant: accepted]
  PASS  D17.ed   [roles at witness change] off -> 'witness change that seats the organism' is ACCEPTED  [canon: refused role-overlap; mutant: accepted]
  PASS  D18.ed   [revoke target] off -> 'revocation aimed at a key that is not the authority in force' is ACCEPTED  [canon: refused revoke-target; mutant: accepted]
  PASS  D19.ed   [unfreeze only when frozen] off -> 'unfreeze on a lineage that is not frozen' is ACCEPTED  [canon: refused freeze-state; mutant: accepted]
  PASS  D20.ed   [commit proof] off -> 'entry carrying only two receipts' is ACCEPTED  [canon: refused commit-proof; mutant: accepted]
  PASS  D21.ed   [receipt from a distinct witness] off -> 'the same witness counted twice to reach three' is ACCEPTED  [canon: refused commit-proof; mutant: accepted]
  PASS  D22.ed   [receipt signature] off -> 'receipts replayed from another entry' is ACCEPTED  [canon: refused commit-proof; mutant: accepted]
  PASS  D23.ed   [transfer walks into donor] off -> 'transfer-in with the donor lineage not available' is ACCEPTED  [canon: refused transfer-donor-missing; mutant: accepted]
  PASS  D24.ed   [v0.1 4.1 is_external] off alone -> self-issued token still refused (by the key-in-force line)  [token-key@1]

[E] The v0.1 findings, run again under v0.2
  PASS  E1.ed    witnesses 4+0 (whole quorum on the dead carrier): REPRODUCED, the fork still walks offline  [walk(fork) = True]
  PASS  E2.ed    ...a verifier that has retired the carrier refuses it, and a consulted witness calls it INVALID  [retired: tip-not-sealed; audit: INVALID, off-witness]
  PASS  E3.ed    ...genuine A: VALID when witnesses are consulted; offline with the carrier retired it is held UNRESOLVED  [consulted VALID; offline UNRESOLVED]
  PASS  E4.ed    witnesses 2+2 (no carrier holds a quorum): the fork is refused by the walk alone, offline  [walk(fork): commit-proof@0; 2 forged receipts < 3]
  PASS  E5.ed    ...genuine A: VALID when consulted; offline with the carrier retired, UNRESOLVED until witnesses are asked or moved  [consulted VALID; offline UNRESOLVED]
  PASS  E6.ed    witnesses 1+3 (dead carrier holds one seat): fork refused offline, and genuine A stays GENUINE offline  [walk(fork): commit-proof; genuine offline: GENUINE]
  >> TARGET T-carrier.ed: ANSWERED -- v0.1's fork needs a quorum of forged receipts. With k of the four witnesses on a carrier that dies: k >= 3, the fork walks offline and only a consulted witness or a verifier that has retired the carrier stops it; k = 2, the fork cannot be made, and offline acceptance pauses; k <= 1, nothing changes.
  PASS  E7.ed    an old snapshot: BEHIND when witnesses are consulted; offline it is GENUINE with freshness unknown  [consulted BEHIND; offline GENUINE]
  >> TARGET T-latest.ed: ANSWERED -- 'Is this THE lineage?' -- yes offline, by quorum intersection (GENUINE). 'Is this the latest?' -- only a consulted witness can say (VALID / BEHIND). v0.1 could answer neither.
  PASS  E8.ed    2+2 plus one witness turned: REPRODUCED, the fork reaches three receipts and walks offline  [two forged + one false = quorum]
  PASS  E9.ed    ...retiring the carrier refuses it offline; consulted, three honest ledgers outvote the liar: INVALID  [retired: tip-not-sealed; audit: INVALID]
  >> TARGET T-budget.ed: OPEN -- Seats on a dead carrier spend the fault budget. Four witnesses tolerate one fault; two seats on a dead carrier plus one false witness is three. Until the witnesses are moved (witness_change), offline verdicts need the verifier's own list of retired carriers.
  PASS  E10.ed   the TRUE authority signs a second, different entry at a position already recorded: no witness will record it  [walk: commit-proof@5; 4 of 4 witnesses refuse (token-unbound)]
  >> TARGET T-single.ed: SUPPORTED -- Single-intent commit: not even the authority can make two histories. v0.1 had nothing to stop it.

[F] Governance (Reykjavik v0.7 s3.3 and s3.5), live
  PASS  F1.ed    long silence: three witnesses attest it, the designated successor takes up, and the lineage goes on  [take-up ACCEPT on 3 attestations; next generation ACCEPT; audit VALID]
  PASS  F2.ed    the successor cannot declare the silence itself: with no attestations, or two, it is refused  [0 attestations: succession-basis; 2 attestations: succession-basis]
  PASS  F3.ed    the orphan: authority silent, no successor designated. Nobody can take up, and the system says so  [take-up: succession-undesignated; status: GOVERNANCE UNAVAILABLE; record intact]
  PASS  F4.ed    organism plus all four witnesses cannot manufacture an authority  [succession-undesignated@1]
  >> TARGET T-orphan.ed: AS SPECIFIED -- Reykjavik s3.5's deliberate liveness limit holds: where no succession path was authorized, new authority cannot be made. A lineage that must outlive its authority has to be given an heir while the authority can still speak.
  PASS  F5.ed    a compromised key: three witnesses revoke it, its signature stops working, the designated successor takes up  [revoke ACCEPT; old key: authority-vacant; successor ACCEPT; next generation ACCEPT]
  PASS  F6.ed    the emergency path only reduces: witnesses cannot restore, designate a successor, or change themselves  [unfreeze, designation, witness change: all token-type]
  PASS  F7.ed    freeze by the witnesses suspends development; only the authority's ordinary path restores it  [freeze ACCEPT; while frozen: frozen; unfreeze ACCEPT; after: ACCEPT]
  PASS  F8.ed    witness change: a new witness replays the whole lineage from its birth before it is seated; the old quorum records the change  [joined True; a spoiled copy refused (token-unbound); change ACCEPT; next entry signed by w2, w3, w4, w5; audit VALID]
  PASS  F8b.ed   moving ONE seat off the dying carrier re-seals the whole history: offline, with that carrier retired, UNRESOLVED becomes GENUINE  [before the change: UNRESOLVED; one entry after it: GENUINE]
  >> TARGET T-reseal.ed: PROPOSAL -- A checkpoint names its parent (Humble Seed), so a quorum on the tip seals every entry before it. Migrating witnesses before a carrier dies re-seals the past with no re-signing of old entries. It is new, it is what a lineage needs to outlive a carrier, and it wants attack.
  PASS  F9.ed    after the change, the witness that left no longer counts toward a quorum  [commit-proof@3]
  PASS  F10.ed   STATED, NOT HIDDEN: three witnesses and the designated successor can together replace an authority that is alive and objecting  [revoke by quorum, then take-up by silence: both accepted]
  >> TARGET T-trust.ed: TRUST STATEMENT -- v0.2 does not protect an authority from the people it named. It chose its successor and its witnesses; three of four witnesses plus that successor can depose it. Witnesses alone cannot: they can only reduce (F6).

[G] Second verifier (no shared code) re-verifies every lineage above
  PASS  GV.ed    both verifiers agree on verdict and on the refusing entry  [59/59 lineages]

[H] Single-value tamper sweep (change any ONE value anywhere; nothing may be accepted)
  PASS  H-A.ed   lineage A: every single-value tamper is refused by both verifiers  [175/175 reference, 175/175 second]
  PASS  H-B.ed   lineage B: every single-value tamper is refused by both verifiers  [89/89 reference, 89/89 second]

==============================================================================

[V] Shipped blind vectors against the private answer key
  PASS  V1       reference walk reproduces the answer key on the shipped vectors  [36/36; key holds 10 valid, 26 invalid]
  PASS  V2       second verifier reproduces the answer key on the shipped vectors  [36/36]
  PASS  V3       the blind vector file carries no verdicts

==============================================================================
SUMMARY
==============================================================================
HARNESS: 243/243 checks behaved as predicted
TARGET (what the run says about the claims):
  ANSWERED        T-carrier  v0.1's fork needs a quorum of forged receipts. With k of the four witnesses on a carrier that dies: k >= 3, the fork walks offline and only a consulted witness or a verifier that has retired the carrier stops it; k = 2, the fork cannot be made, and offline acceptance pauses; k <= 1, nothing changes.
  ANSWERED        T-latest   'Is this THE lineage?' -- yes offline, by quorum intersection (GENUINE). 'Is this the latest?' -- only a consulted witness can say (VALID / BEHIND). v0.1 could answer neither.
  OPEN            T-budget   Seats on a dead carrier spend the fault budget. Four witnesses tolerate one fault; two seats on a dead carrier plus one false witness is three. Until the witnesses are moved (witness_change), offline verdicts need the verifier's own list of retired carriers.
  SUPPORTED       T-single   Single-intent commit: not even the authority can make two histories. v0.1 had nothing to stop it.
  AS SPECIFIED    T-orphan   Reykjavik s3.5's deliberate liveness limit holds: where no succession path was authorized, new authority cannot be made. A lineage that must outlive its authority has to be given an heir while the authority can still speak.
  PROPOSAL        T-reseal   A checkpoint names its parent (Humble Seed), so a quorum on the tip seals every entry before it. Migrating witnesses before a carrier dies re-seals the past with no re-signing of old entries. It is new, it is what a lineage needs to outlive a carrier, and it wants attack.
  TRUST STATEMENT T-trust    v0.2 does not protect an authority from the people it named. It chose its successor and its witnesses; three of four witnesses plus that successor can depose it. Witnesses alone cannot: they can only reduce (F6).

Not built: standing grants (Reykjavik s3.4); quarantine and disputed-deposit marks (s3.3); a real consensus protocol; the terrain reader; a grace token; a closed schema for what may cross in a transfer; hash-function succession.
Not exercised: any real break of any carrier; hardware or ceremonial custody; four truly independent institutions; time.
```

---

## Appendix B — source, complete

`kernel/humble_seed_v0_7_1.py` is not reproduced here: it is your file, unmodified, SHA-256 `8b849cd0710c8c33a0657f09b65da71ff7bf933d9ed3e947ec27f91e297d367b`.

### `mlaa2_walk.py`

```python
"""
MLAA v0.2 -- verification walk (assembled)
==========================================

v0.2 is an ASSEMBLY. The v0.1 walk is kept; around it are mounted the blocks
the v0.1 synthesis left out, each taken from the existing corpus:

  witness quorum, commit ledger      Reykjavik v0.7 s3.2 (four participants, quorum three)
  checkpoint, identity-pinned chain  Humble Seed v0.7.1 (Checkpoint, OwnerWitness)
  privilege reduction                Reykjavik v0.7 s3.3 (revoke, freeze: reduce only)
  succession without self-vouching   Reykjavik v0.7 s3.5 (designate before silence)
  trust-root and witness changes     Reykjavik v0.7 s3.1 (protected operations)

One thing here is NOT from the corpus and is marked PROPOSAL where it
appears: the verifier's own `retired` list of carriers, and the rule that a
quorum on the tip seals what came before it.

Rules this file keeps (unchanged from v0.1):
  * VERIFIER-ONLY. No path to a private key.
  * One named check per rule, so the mutation lane can switch each off.
  * Every refusal carries a reason code; the battery asserts the exact code.

This file does not import the Humble Seed kernel. It recomputes the kernel's
checkpoint hash from the format alone; the battery proves the two agree on
every commit. The witness nodes in mlaa2_live.py DO run the kernel's own
OwnerWitness class.
"""
from __future__ import annotations

import hashlib
import json

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
from cryptography.hazmat.primitives.asymmetric.ed448 import Ed448PublicKey

FORMAT = "MLAA-0.2"
HASH_CARRIER = "sha256"
ZERO = "0" * 64
WITNESSES = 4          # Reykjavik v0.7 s3.2: four independently controlled participants
QUORUM = 3             # ... and quorum size three, for one Byzantine fault

DEVELOPMENT = ("mutation", "transfer_out", "transfer_in", "forgiveness")
GOVERNANCE = ("succession_constitution", "succession", "witness_change", "revoke", "freeze", "unfreeze")
EMERGENCY = ("revoke", "freeze")           # s3.3: may only reduce or suspend privilege
KINDS = DEVELOPMENT + GOVERNANCE
ALLOWED_WHILE_FROZEN = ("unfreeze", "revoke", "succession")

CARRIERS = {
    "ed25519": Ed25519PublicKey.from_public_bytes,
    "ed448": Ed448PublicKey.from_public_bytes,
}
try:
    from cryptography.hazmat.primitives.asymmetric.mldsa import MLDSA65PublicKey

    CARRIERS["ml-dsa-65"] = MLDSA65PublicKey.from_public_bytes
except Exception:
    pass


# --------------------------------------------------------------------------
# Bytes
# --------------------------------------------------------------------------
def canon(obj) -> bytes:
    return json.dumps(
        obj, sort_keys=True, separators=(",", ":"), ensure_ascii=True, allow_nan=False
    ).encode("ascii")


def H(tag: str, *parts: bytes) -> str:
    h = hashlib.sha256()
    h.update(tag.encode("ascii") + b"\x00")
    for part in parts:
        h.update(len(part).to_bytes(8, "big"))
        h.update(part)
    return h.hexdigest()


CONSTITUTION_ROOT = H("constitution", FORMAT.encode("ascii"))


def key_id(carrier: str, pub_hex: str) -> str:
    return H("key", carrier.encode("ascii"), bytes.fromhex(pub_hex))


def kid(principal) -> str:
    return key_id(principal["carrier"], principal["pub"])


def genesis_hash(genesis: dict) -> str:
    return H("genesis", canon(genesis))


def proposal_hash(kind: str, proposal: dict, sdkp: list) -> str:
    return H("proposal", canon({"kind": kind, "proposal": proposal, "sdkp": sdkp}))


def binding_for(prior_hash: str, kind: str, proposal: dict, sdkp: list) -> str:
    return H("bind", bytes.fromhex(prior_hash), bytes.fromhex(proposal_hash(kind, proposal, sdkp)))


def biography_hash(prior_hash: str, entry: dict) -> str:
    event = {k: entry[k] for k in ("kind", "proposal", "sdkp", "token")}
    return H("bio", bytes.fromhex(prior_hash), canon(event))


def genesis_message(genesis: dict) -> bytes:
    return b"MLAA-0.2/genesis\x00" + bytes.fromhex(genesis_hash(genesis))


def token_message(binding: str) -> bytes:
    return b"MLAA-0.2/token\x00" + bytes.fromhex(binding)


def accept_message(binding: str) -> bytes:
    """What an incoming authority signs to take up a succession."""
    return b"MLAA-0.2/accept\x00" + bytes.fromhex(binding)


def handoff_message(binding: str) -> bytes:
    """What an outgoing authority signs to hand over in person."""
    return b"MLAA-0.2/handoff\x00" + bytes.fromhex(binding)


def silence_message(lineage_id: str, prior_hash: str) -> bytes:
    """What a witness signs to attest that the authority is unavailable at this tip."""
    digest = H("silence", bytes.fromhex(lineage_id), bytes.fromhex(prior_hash))
    return b"MLAA-0.2/silence\x00" + bytes.fromhex(digest)


def commit_message(checkpoint_hash_: str) -> bytes:
    return b"MLAA-0.2/commit\x00" + bytes.fromhex(checkpoint_hash_)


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
# Governance state and the checkpoint (Humble Seed v0.7.1 format)
# --------------------------------------------------------------------------
def governance(state: dict) -> dict:
    """What is open and what is closed. Its hash is the checkpoint's gates_root."""
    return {
        "principal": kid(state["principal"]) if state["principal"] else None,
        "revoked": sorted(state["revoked"]),
        "frozen": state["frozen"],
        "successors": [kid(s) for s in state["successors"]],
        "witnesses": [{"id": w["id"], "key_id": kid(w)} for w in state["witnesses"]],
    }


def gates_root(state: dict) -> str:
    return H("gates", canon(governance(state)))


def checkpoint_fields(lineage_id, sequence, prev_checkpoint_hash, birth_root, gates_root_, trace_head) -> dict:
    """The twelve fields of a Humble Seed v0.7.1 Checkpoint, as MLAA fills them.
    Fields with no MLAA counterpart are fixed at 64 zeros. MLAA has no clock."""
    return {
        "organism_id": lineage_id,
        "sequence": sequence,
        "prev_checkpoint_hash": prev_checkpoint_hash,
        "birth_root": birth_root,
        "constitution_root": CONSTITUTION_ROOT,
        "gates_root": gates_root_,
        "character_root": ZERO,
        "consumed_root": ZERO,
        "trace_head": trace_head,
        "attested_trace_len": sequence,
        "mutation_sequence": sequence,
        "timestamp": 0.0,
    }


def checkpoint_hash(fields: dict) -> str:
    """sha256 of the kernel's checkpoint payload, recomputed without the kernel:
    canonical JSON of the fields plus schema_version "0.7" and kind "checkpoint",
    with the timestamp written as the string "0.000000"."""
    payload = dict(fields)
    payload["timestamp"] = "%.6f" % fields["timestamp"]
    payload["schema_version"] = "0.7"
    payload["kind"] = "checkpoint"
    text = json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


# --------------------------------------------------------------------------
# Terrain (policy input; form only; carries no weight in the security model)
# --------------------------------------------------------------------------
class TerrainRules:
    def __init__(self, min_axes: int = 2):
        self.min_axes = min_axes

    def accepts_multi_coordinate(self, previous, current) -> bool:
        if not (_is_coords(previous) and _is_coords(current)) or len(previous) != len(current):
            return False
        return sum(1 for a, b in zip(previous, current) if a != b) >= self.min_axes


# --------------------------------------------------------------------------
# Shapes (parsing; not in the mutation lane)
# --------------------------------------------------------------------------
def _is_hash(x) -> bool:
    return isinstance(x, str) and len(x) == 64 and all(c in "0123456789abcdef" for c in x)


def _is_hex(x) -> bool:
    return isinstance(x, str) and len(x) > 0 and len(x) % 2 == 0 and all(c in "0123456789abcdef" for c in x)


def _is_coords(x) -> bool:
    return isinstance(x, list) and len(x) >= 2 and all(isinstance(v, int) and not isinstance(v, bool) for v in x)


def _shape_principal(p) -> bool:
    return isinstance(p, dict) and set(p) == {"carrier", "pub"} and isinstance(p["carrier"], str) and _is_hex(p["pub"])


def _shape_witness(w) -> bool:
    return (
        isinstance(w, dict) and set(w) == {"id", "carrier", "pub"}
        and isinstance(w["id"], str) and len(w["id"]) > 0
        and isinstance(w["carrier"], str) and _is_hex(w["pub"])
    )


def _shape_witness_set(ws) -> bool:
    return isinstance(ws, list) and len(ws) == WITNESSES and all(_shape_witness(w) for w in ws)


def _shape_successors(ss) -> bool:
    return isinstance(ss, list) and all(_shape_principal(s) for s in ss)


def _shape_genesis(g) -> bool:
    return (
        isinstance(g, dict)
        and g.get("format") == FORMAT
        and g.get("hash_carrier") == HASH_CARRIER
        and _is_hex(g.get("lineage_id"))
        and _is_hash(g.get("organism_key_id"))
        and _is_coords(g.get("sdkp"))
        and _shape_witness_set(g.get("witnesses"))
        and _shape_successors(g.get("successors"))
    )


def _shape_authorization(a) -> bool:
    return isinstance(a, dict) and set(a) == {"carrier", "pub", "sig"} and isinstance(a["carrier"], str) \
        and _is_hex(a["pub"]) and _is_hex(a["sig"])


def _shape_receipts(rs) -> bool:
    return isinstance(rs, list) and all(
        isinstance(r, dict) and set(r) == {"node", "sig"} and isinstance(r["node"], str) and _is_hex(r["sig"])
        for r in rs
    )


def _shape_token(t) -> bool:
    if not isinstance(t, dict):
        return False
    if t.get("type") == "emergency":
        return set(t) == {"type"}
    signed = isinstance(t.get("carrier"), str) and _is_hash(t.get("key_id")) and _is_hash(t.get("binding")) and _is_hex(t.get("sig"))
    if t.get("type") == "authority":
        return set(t) == {"type", "carrier", "key_id", "binding", "sig"} and signed
    if t.get("type") == "successor":
        basis = t.get("basis")
        if not (set(t) == {"type", "carrier", "key_id", "binding", "sig", "basis"} and signed and isinstance(basis, dict)):
            return False
        if basis.get("kind") == "handoff":
            return set(basis) == {"kind", "sig"} and _is_hex(basis["sig"])
        if basis.get("kind") == "silence":
            return set(basis) == {"kind", "receipts"} and _shape_receipts(basis["receipts"])
    return False


def _shape_entry(e, need_commit: bool) -> bool:
    if not (isinstance(e, dict) and set(e) == {"kind", "proposal", "sdkp", "token", "commit", "biography_hash"}):
        return False
    if not (e["kind"] in KINDS and isinstance(e["proposal"], dict) and _is_coords(e["sdkp"]) and _is_hash(e["biography_hash"])):
        return False
    if not (e["token"] is None or isinstance(e["token"], dict)):
        return False
    if e["commit"] is None:
        return not need_commit
    return isinstance(e["commit"], dict) and set(e["commit"]) == {"receipts"} and _shape_receipts(e["commit"]["receipts"])


def _shape_lineage(lineage) -> bool:
    return isinstance(lineage, dict) and set(lineage) == {"genesis", "entries"} and isinstance(lineage["entries"], list)


# --------------------------------------------------------------------------
# The named checks
# --------------------------------------------------------------------------
def _genesis_signature_verifies(genesis_authorization, genesis) -> bool:
    return carrier_verify(genesis_authorization["carrier"], genesis_authorization["pub"],
                          genesis_message(genesis), genesis_authorization["sig"])


def _roles_are_distinct(organism_key_id, principal, witnesses, successors) -> bool:
    """No key holds two seats. The organism is not a witness and not the
    authority; the authority is not a witness; a successor is neither the
    organism nor a witness. (Reykjavik s3.1: family and controlled
    institutions cannot form an approval coalition.)"""
    witness_keys = [kid(w) for w in witnesses]
    witness_ids = [w["id"] for w in witnesses]
    if len(set(witness_keys)) != len(witness_keys) or len(set(witness_ids)) != len(witness_ids):
        return False
    if organism_key_id in witness_keys:
        return False
    if principal is not None and (kid(principal) == organism_key_id or kid(principal) in witness_keys):
        return False
    for s in successors:
        if kid(s) == organism_key_id or kid(s) in witness_keys:
            return False
    return True


def _carriers_are_known(*groups) -> bool:
    """A key on a carrier this verifier cannot check may hold no seat."""
    return all(member["carrier"] in CARRIERS for group in groups for member in group)


def _kind_matches_token(kind, token) -> bool:
    """s3.3: the emergency path may only reduce privilege. s3.5: a successor
    takes up authority itself. Everything else needs the authority in force."""
    if kind in EMERGENCY:
        return token["type"] == "emergency"
    if kind == "succession":
        return token["type"] == "successor"
    return token["type"] == "authority"


def _token_is_external(state, token) -> bool:
    in_force = kid(state["principal"]) if state["principal"] else None
    return token["key_id"] != state["organism_key_id"] and in_force != state["organism_key_id"]


def _token_binds(token, prior_hash, entry) -> bool:
    return token["binding"] == binding_for(prior_hash, entry["kind"], entry["proposal"], entry["sdkp"])


def _token_names_key_in_force(state, token) -> bool:
    principal = state["principal"]
    return token["carrier"] == principal["carrier"] and token["key_id"] == kid(principal)


def _token_signature_verifies(state, token) -> bool:
    principal = state["principal"]
    return carrier_verify(principal["carrier"], principal["pub"], token_message(token["binding"]), token["sig"])


def _successor_is_designated(state, new_principal) -> bool:
    """s3.5: designated before silence, by the authority, in a witnessed entry."""
    return kid(new_principal) in [kid(s) for s in state["successors"]]


def _successor_key_was_revoked(state, new_principal) -> bool:
    """s3.3: restoration needs the ordinary path. A revoked key does not come
    back by being someone's heir."""
    return kid(new_principal) in state["revoked"]


def _successor_accepts(token, new_principal) -> bool:
    """The incoming authority proves it holds the key it is taking up."""
    return (
        token["carrier"] == new_principal["carrier"]
        and token["key_id"] == kid(new_principal)
        and carrier_verify(new_principal["carrier"], new_principal["pub"], accept_message(token["binding"]), token["sig"])
    )


def _count_receipts(state, receipts, message):
    """(all_valid, carriers). Every listed receipt must be from a distinct
    witness in force and must verify. Returns the carrier of each."""
    in_force = {w["id"]: w for w in state["witnesses"]}
    seen, carriers = set(), []
    for receipt in receipts:
        witness = in_force.get(receipt["node"])
        if witness is None or receipt["node"] in seen:
            return False, []
        seen.add(receipt["node"])
        if not carrier_verify(witness["carrier"], witness["pub"], message, receipt["sig"]):
            return False, []
        carriers.append(witness["carrier"])
    return True, carriers


def _succession_basis_holds(state, token, prior_hash) -> bool:
    """s3.5: activation needs the previously authorized conditions AND
    independent evidence. Either the outgoing authority hands over in person,
    or a witness quorum attests that it is unavailable."""
    basis = token["basis"]
    if basis["kind"] == "handoff":
        outgoing = state["principal"]
        return outgoing is not None and carrier_verify(
            outgoing["carrier"], outgoing["pub"], handoff_message(token["binding"]), basis["sig"])
    valid, carriers = _count_receipts(state, basis["receipts"], silence_message(state["lineage_id"], prior_hash))
    return valid and len(carriers) >= QUORUM


def _commit_proof_holds(state, entry, checkpoint_hash_) -> bool:
    """s3.2 / s4.3 witness_commit_proof: a quorum of the witnesses in force
    recorded exactly this commit as the exact successor of the last one."""
    valid, carriers = _count_receipts(state, entry["commit"]["receipts"], commit_message(checkpoint_hash_))
    return valid and len(carriers) >= QUORUM


def _tip_is_sealed(state, retired) -> bool:
    """PROPOSAL (not from the corpus). A checkpoint names its parent, so a
    quorum of receipts on the tip seals every entry before it. The verifier
    asks one question of a lineage that has outlived a carrier: is the TIP
    recorded by a quorum of witnesses on carriers I still trust? Receipts on a
    retired carrier are valid; they do not count here."""
    if state["index"] == 0:
        return True
    return sum(1 for carrier in state["tip_receipt_carriers"] if carrier not in retired) >= QUORUM


def _walk_into_donor(state, entry, terrain_rules, peers, guard):
    proposal = entry["proposal"]
    donor_id, donor_hash, segment = proposal.get("from"), proposal.get("donor_biography_hash"), proposal.get("segment_hash")
    if not (isinstance(donor_id, str) and _is_hash(donor_hash) and _is_hash(segment)):
        return "malformed"
    peer = (peers or {}).get(donor_id)
    if not (isinstance(peer, dict) and "lineage" in peer and "genesis_authorization" in peer):
        return "transfer-donor-missing"
    marker = (donor_id, donor_hash)
    if marker in guard:
        return "transfer-cycle"
    ok, _reason, _index, hit = _walk(peer["lineage"], peer["genesis_authorization"], terrain_rules, peers,
                                     guard | {marker}, upto=donor_hash)
    if not ok:
        return "transfer-donor-invalid"
    if peer["lineage"]["genesis"]["lineage_id"] != donor_id or hit["kind"] != "transfer_out":
        return "transfer-cross-hash"
    if hit["proposal"].get("to") != state["lineage_id"] or hit["proposal"].get("segment_hash") != segment:
        return "transfer-cross-hash"
    return None


# --------------------------------------------------------------------------
# The walk
# --------------------------------------------------------------------------
def verify_external(genesis_authorization, genesis):
    if not (_shape_authorization(genesis_authorization) and _shape_genesis(genesis)):
        return False, "malformed"
    founder = {"carrier": genesis_authorization["carrier"], "pub": genesis_authorization["pub"]}
    if not _carriers_are_known(genesis["witnesses"], genesis["successors"]):
        return False, "carrier-unknown"
    if not _roles_are_distinct(genesis["organism_key_id"], founder, genesis["witnesses"], genesis["successors"]):
        return False, "role-overlap"
    if not _genesis_signature_verifies(genesis_authorization, genesis):
        return False, "genesis-authorization"
    return True, "ok"


def initial_state(genesis: dict, genesis_authorization: dict) -> dict:
    state = {
        "lineage_id": genesis["lineage_id"],
        "organism_key_id": genesis["organism_key_id"],
        "genesis_hash": genesis_hash(genesis),
        "principal": {"carrier": genesis_authorization["carrier"], "pub": genesis_authorization["pub"]},
        "revoked": [],
        "frozen": False,
        "successors": [dict(s) for s in genesis["successors"]],
        "witnesses": [dict(w) for w in genesis["witnesses"]],
        "prior_hash": genesis_hash(genesis),
        "sdkp": list(genesis["sdkp"]),
        "index": 0,
    }
    # Enrollment checkpoint: sequence 0, parentless (Humble Seed M4).
    state["cp"] = checkpoint_fields(
        state["lineage_id"], 0, ZERO, state["genesis_hash"], gates_root(state), state["genesis_hash"])
    state["cp_hash"] = checkpoint_hash(state["cp"])
    state["tip_receipt_carriers"] = []
    return state


def next_checkpoint(state_before: dict, state_after: dict, entry: dict) -> dict:
    """The checkpoint a witness records for this entry: exact successor of the last."""
    return checkpoint_fields(
        state_before["lineage_id"], state_before["index"] + 1, state_before["cp_hash"],
        state_before["genesis_hash"], gates_root(state_after), entry["biography_hash"])


def step(state, entry, terrain_rules, peers=None, guard=frozenset(), check_commit=True):
    """The constitution applied to ONE entry. Returns (ok, reason, new_state).
    A witness node calls this with check_commit=False before it records and
    signs; the walk calls it with check_commit=True."""
    if not _shape_entry(entry, need_commit=check_commit):
        return False, "malformed", state
    kind, token, prior_hash = entry["kind"], entry["token"], state["prior_hash"]

    if token is None:
        return False, "token-missing", state
    if not _shape_token(token):
        return False, "malformed", state

    # -- s3.3: a frozen lineage accepts only what lifts or reduces ----------
    if state["frozen"] and kind not in ALLOWED_WHILE_FROZEN:
        return False, "frozen", state
    # -- who may authorize what -----------------------------------------------
    if not _kind_matches_token(kind, token):
        return False, "token-type", state

    if token["type"] == "authority":
        if state["principal"] is None:
            return False, "authority-vacant", state
        if not _token_is_external(state, token):                      # v0.1 s4 line 1
            return False, "token-not-external", state
        if not _token_binds(token, prior_hash, entry):                # v0.1 s4 line 2
            return False, "token-unbound", state
        if not _token_names_key_in_force(state, token):               # v0.1 s4 line 3
            return False, "token-key", state
        if not _token_signature_verifies(state, token):
            return False, "token-signature", state
    elif token["type"] == "successor":
        new_principal = entry["proposal"].get("new_principal")
        if not _shape_principal(new_principal):
            return False, "malformed", state
        if not _carriers_are_known([new_principal]):
            return False, "carrier-unknown", state
        if not _successor_is_designated(state, new_principal):
            return False, "succession-undesignated", state
        if _successor_key_was_revoked(state, new_principal):
            return False, "succession-revoked", state
        if not _roles_are_distinct(state["organism_key_id"], new_principal, state["witnesses"], []):
            return False, "role-overlap", state
        if not _token_binds(token, prior_hash, entry):
            return False, "token-unbound", state
        if not _successor_accepts(token, new_principal):
            return False, "token-signature", state
        if not _succession_basis_holds(state, token, prior_hash):
            return False, "succession-basis", state

    # -- position: development moves, governance does not ----------------------
    if kind in GOVERNANCE:
        if entry["sdkp"] != state["sdkp"]:
            return False, "governance-moved", state
    elif terrain_rules is not None:
        if not terrain_rules.accepts_multi_coordinate(state["sdkp"], entry["sdkp"]):   # v0.1 s4 line 4
            return False, "terrain", state

    if entry["biography_hash"] != biography_hash(prior_hash, entry):  # v0.1 s4 line 5
        return False, "biography-hash", state

    new_state = dict(state)
    proposal = entry["proposal"]
    if kind == "succession":
        new_state["principal"] = dict(proposal["new_principal"])
        new_state["successors"] = []
    elif kind == "succession_constitution":
        successors = proposal.get("successors")
        if not _shape_successors(successors):
            return False, "malformed", state
        if not _carriers_are_known(successors):
            return False, "carrier-unknown", state
        if not _roles_are_distinct(state["organism_key_id"], state["principal"], state["witnesses"], successors):
            return False, "role-overlap", state
        new_state["successors"] = [dict(s) for s in successors]
    elif kind == "witness_change":
        witnesses = proposal.get("witnesses")
        if not _shape_witness_set(witnesses):
            return False, "malformed", state
        if not _carriers_are_known(witnesses):
            return False, "carrier-unknown", state
        if not _roles_are_distinct(state["organism_key_id"], state["principal"], witnesses, state["successors"]):
            return False, "role-overlap", state
        new_state["witnesses"] = [dict(w) for w in witnesses]
    elif kind == "revoke":
        if state["principal"] is None or proposal.get("key_id") != kid(state["principal"]):
            return False, "revoke-target", state
        new_state["revoked"] = state["revoked"] + [proposal["key_id"]]
        new_state["principal"] = None
    elif kind == "freeze":
        if state["frozen"]:
            return False, "freeze-state", state
        new_state["frozen"] = True
    elif kind == "unfreeze":
        if not state["frozen"]:
            return False, "freeze-state", state
        new_state["frozen"] = False
    elif kind == "transfer_in":
        refusal = _walk_into_donor(state, entry, terrain_rules, peers, guard)
        if refusal is not None:
            return False, refusal, state

    cp = next_checkpoint(state, new_state, entry)
    cp_hash = checkpoint_hash(cp)
    tip_receipt_carriers = []
    if check_commit:
        if not _commit_proof_holds(state, entry, cp_hash):
            return False, "commit-proof", state
        in_force = {w["id"]: w["carrier"] for w in state["witnesses"]}
        tip_receipt_carriers = [in_force[receipt["node"]] for receipt in entry["commit"]["receipts"]]

    new_state["prior_hash"] = entry["biography_hash"]
    new_state["sdkp"] = list(entry["sdkp"])
    new_state["index"] = state["index"] + 1
    new_state["cp"] = cp
    new_state["cp_hash"] = cp_hash
    new_state["tip_receipt_carriers"] = tip_receipt_carriers
    return True, "ok", new_state


def _walk(lineage, genesis_authorization, terrain_rules, peers, guard, upto=None):
    """Returns (ok, reason, index, hit-or-final-state)."""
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
    return True, "ok", None, state


def walk(lineage, genesis_authorization, terrain_rules, peers=None, retired=frozenset()):
    """(ok, reason, index_of_refusal). Fail-closed.

    `retired` is the VERIFIER'S OWN list of carriers it no longer trusts. It
    never comes from the lineage."""
    try:
        ok, reason, index, state = _walk(lineage, genesis_authorization, terrain_rules, peers, frozenset())
        if ok and retired and not _tip_is_sealed(state, frozenset(retired)):
            return False, "tip-not-sealed", state["index"] - 1
        return ok, reason, index
    except Exception as exc:
        return False, "malformed:" + type(exc).__name__, None


def final_state(lineage, genesis_authorization, terrain_rules, peers=None):
    """The state at the tip of a lineage that walks, else None."""
    try:
        ok, _reason, _index, state = _walk(lineage, genesis_authorization, terrain_rules, peers, frozenset())
        return state if ok else None
    except Exception:
        return None


def valid(lineage, genesis_authorization, terrain_rules, peers=None, retired=frozenset()) -> bool:
    """Offline verdict. True means: well-formed under the constitution AND every
    entry was recorded by a witness quorum. It does not mean 'latest'; only a
    consulted witness can say that (see audit in mlaa2_live.py)."""
    return walk(lineage, genesis_authorization, terrain_rules, peers, retired)[0]
```

### `mlaa2_live.py`

```python
"""
MLAA v0.2 -- live components (assembled)
========================================

    ExternalPrincipal      holds private authorizing material; never inside
    Organism               the proposer
    DwellingMedium         unresolved state, held apart from the record
    WitnessNode            an independent verifier that walks each entry as it is
                           committed, records it in Humble Seed v0.7.1's own
                           OwnerWitness chain, and signs a receipt
    ProtectedCommitLedger  four witness nodes, quorum three (Reykjavik v0.7 s3.2)
    AuthorizationGate      window + the walk's step() + the commit ledger
    audit()                Humble Seed v0.7.1's audit order: identity pinned from
                           outside, then the walk, then the witness

The witness nodes run the kernel's OwnerWitness class as shipped. The kernel
file is loaded by path and refused unless its SHA-256 matches the pin below.

Honest limits of this file, stated once:
  * Four nodes in one process with four ledger files are not four
    independently administered institutions. Independence is simulated.
  * The two-phase commit here is a quorum rule, not a consensus protocol.
    Atomicity under partial failure is not addressed. Reykjavik v0.7 s3.2:
    if consensus safety is not implemented and verified, the claim is BLOCKED.
  * "Operator approval" stands in for an institution's own decision.
"""
from __future__ import annotations

import atexit
import collections
import copy
import hashlib
import importlib.util
import os
import shutil
import sys
import tempfile
from pathlib import Path

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.hazmat.primitives.asymmetric.ed448 import Ed448PrivateKey

import mlaa2_walk as W

SIGNERS = {"ed25519": Ed25519PrivateKey, "ed448": Ed448PrivateKey}
try:
    from cryptography.hazmat.primitives.asymmetric.mldsa import MLDSA65PrivateKey

    SIGNERS["ml-dsa-65"] = MLDSA65PrivateKey
except Exception:
    pass

HERE = os.path.dirname(os.path.abspath(__file__))
KERNEL_PATH = os.path.join(HERE, "kernel", "humble_seed_v0_7_1.py")
KERNEL_SHA256 = "8b849cd0710c8c33a0657f09b65da71ff7bf933d9ed3e947ec27f91e297d367b"


def load_kernel(path: str = KERNEL_PATH):
    """Humble Seed v0.7.1, byte for byte, or nothing."""
    with open(path, "rb") as handle:
        digest = hashlib.sha256(handle.read()).hexdigest()
    if digest != KERNEL_SHA256:
        raise RuntimeError(f"kernel hash mismatch: {digest}")
    spec = importlib.util.spec_from_file_location("humble_seed_v0_7_1", path)
    module = importlib.util.module_from_spec(spec)
    sys.modules["humble_seed_v0_7_1"] = module
    spec.loader.exec_module(module)
    return module


KERNEL = load_kernel()


def public_of(carrier: str, private_key) -> dict:
    return {"carrier": carrier, "pub": private_key.public_key().public_bytes_raw().hex()}


def make_token(private_key, carrier, prior_hash, kind, proposal, sdkp) -> dict:
    """An authority-type token signed by whoever holds `private_key`."""
    binding = W.binding_for(prior_hash, kind, proposal, sdkp)
    return {
        "type": "authority",
        "carrier": carrier,
        "key_id": W.kid(public_of(carrier, private_key)),
        "binding": binding,
        "sig": private_key.sign(W.token_message(binding)).hex(),
    }


def make_successor_token(private_key, carrier, prior_hash, proposal, sdkp, basis) -> dict:
    binding = W.binding_for(prior_hash, "succession", proposal, sdkp)
    return {
        "type": "successor",
        "carrier": carrier,
        "key_id": W.kid(public_of(carrier, private_key)),
        "binding": binding,
        "sig": private_key.sign(W.accept_message(binding)).hex(),
        "basis": basis,
    }


def window_message(lineage_id: str, tip_hash: str) -> bytes:
    digest = W.H("window", bytes.fromhex(lineage_id), bytes.fromhex(tip_hash))
    return b"MLAA-0.2/window\x00" + bytes.fromhex(digest)


class ExternalPrincipal:
    def __init__(self, carrier: str):
        self.carrier = carrier
        self._private = SIGNERS[carrier].generate()

    @property
    def public(self) -> dict:
        return public_of(self.carrier, self._private)

    @property
    def key_id(self) -> str:
        return W.kid(self.public)

    def authorize_genesis(self, genesis: dict) -> dict:
        auth = self.public
        auth["sig"] = self._private.sign(W.genesis_message(genesis)).hex()
        return auth

    def open_window(self, lineage_id: str, tip_hash: str) -> dict:
        return {
            "carrier": self.carrier, "key_id": self.key_id, "lineage_id": lineage_id, "tip": tip_hash,
            "sig": self._private.sign(window_message(lineage_id, tip_hash)).hex(),
        }

    def authorize(self, prior_hash, kind, proposal, sdkp) -> dict:
        return make_token(self._private, self.carrier, prior_hash, kind, proposal, sdkp)

    def hand_over(self, prior_hash, proposal, sdkp) -> dict:
        """Outgoing authority: an in-person handoff basis for a succession."""
        binding = W.binding_for(prior_hash, "succession", proposal, sdkp)
        return {"kind": "handoff", "sig": self._private.sign(W.handoff_message(binding)).hex()}

    def take_up(self, prior_hash, proposal, sdkp, basis) -> dict:
        """Incoming authority: accept a succession, proving possession of the key."""
        return make_successor_token(self._private, self.carrier, prior_hash, proposal, sdkp, basis)


class DwellingMedium:
    def __init__(self):
        self._held = {}
        self._counter = 0

    def hold(self, kind, proposal, sdkp) -> int:
        self._counter += 1
        self._held[self._counter] = {"kind": kind, "proposal": copy.deepcopy(proposal), "sdkp": list(sdkp)}
        return self._counter

    def peek(self, pid):
        held = self._held.get(pid)
        return copy.deepcopy(held) if held is not None else None

    def release(self, pid) -> None:
        self._held.pop(pid, None)

    def __len__(self) -> int:
        return len(self._held)


class Organism:
    def __init__(self):
        self._private = Ed25519PrivateKey.generate()
        self.carrier = "ed25519"

    @property
    def public(self) -> dict:
        return public_of(self.carrier, self._private)

    @property
    def key_id(self) -> str:
        return W.kid(self.public)

    def propose(self, dwelling, kind, proposal, sdkp) -> int:
        return dwelling.hold(kind, proposal, sdkp)


# --------------------------------------------------------------------------
# The witness
# --------------------------------------------------------------------------
_CLASSIFY = (
    ("Unknown organism", "unknown"),
    ("Identity fork", "identity"),
    ("Rollback", "behind"),
    ("Unwitnessed advance", "ahead"),
    ("Fork", "fork"),
)


class WitnessNode:
    """One participant of the commit ledger.

    It keeps its own copy of the walk state for every lineage it follows, runs
    the constitution on each entry BEFORE recording it, records the checkpoint
    in the kernel's OwnerWitness (exact successor, identity-pinned, validate
    before write), and only then signs a receipt."""

    def __init__(self, node_id: str, carrier: str, ledger_dir: str, terrain_rules, peers=None):
        self.id, self.carrier = node_id, carrier
        self._private = SIGNERS[carrier].generate()
        self.kernel_witness = KERNEL.OwnerWitness(Path(ledger_dir) / f"{node_id}.json")
        self.terrain_rules = terrain_rules
        self.peers = peers if peers is not None else {}
        self.states = {}
        self.recorded = {}      # lineage_id -> every checkpoint hash this node recorded, by sequence.
        #                         An addition to the kernel, which keeps only the head: it lets a
        #                         node tell an old snapshot from a fork.
        self.down = False
        self._approved = set()
        self.kernel_hash_agreements = 0

    @property
    def public(self) -> dict:
        return {"id": self.id, **public_of(self.carrier, self._private)}

    # -- kernel bridge -------------------------------------------------------
    def _kernel_checkpoint(self, fields: dict):
        cp = KERNEL.Checkpoint(**fields)
        kernel_hash = KERNEL._sha256(KERNEL.HumbleSeed.checkpoint_payload(cp))
        if kernel_hash != W.checkpoint_hash(fields):
            raise RuntimeError("walk and kernel disagree on a checkpoint hash")
        self.kernel_hash_agreements += 1
        return cp

    # -- enrollment ----------------------------------------------------------
    def enroll(self, genesis: dict, genesis_authorization: dict):
        ok, reason = W.verify_external(genesis_authorization, genesis)
        if not ok:
            return False, reason
        state = W.initial_state(genesis, genesis_authorization)
        try:
            self.kernel_witness.record(self._kernel_checkpoint(state["cp"]))
        except KERNEL.RollbackDetected as refusal:
            return False, "witness: " + str(refusal).split(":")[0]
        self.states[state["lineage_id"]] = state
        self.recorded[state["lineage_id"]] = [state["cp_hash"]]
        return True, "ok"

    def follow(self, lineage_id: str, entry: dict):
        """Take one already-committed entry: verify it WITH its commit proof,
        then record it. How a witness that was not asked catches up."""
        state = self.states.get(lineage_id)
        if state is None:
            return False, "not-enrolled"
        ok, reason, new_state = W.step(state, entry, self.terrain_rules, self.peers)
        if not ok:
            return False, reason
        try:
            self.kernel_witness.record(self._kernel_checkpoint(new_state["cp"]))
        except KERNEL.RollbackDetected as refusal:
            return False, "witness: " + str(refusal).split(":")[0]
        self.states[lineage_id] = new_state
        self.recorded[lineage_id].append(new_state["cp_hash"])
        return True, "ok"

    def catch_up(self, lineage: dict, genesis_authorization: dict):
        """A witness joining later replays the whole lineage from sequence 0,
        verifying every entry and every earlier commit proof itself."""
        ok, reason = self.enroll(lineage["genesis"], genesis_authorization)
        if not ok:
            return False, reason
        lineage_id = lineage["genesis"]["lineage_id"]
        for entry in lineage["entries"]:
            ok, reason = self.follow(lineage_id, entry)
            if not ok:
                return False, reason
        return True, "ok"

    def sync(self, lineage: dict) -> None:
        """A witness that was away follows what it missed, verifying each entry
        with its commit proof, before it is asked anything new."""
        lineage_id = lineage["genesis"]["lineage_id"]
        state = self.states.get(lineage_id)
        if state is None or self.down:
            return
        for entry in lineage["entries"][state["index"]:]:
            ok, _reason = self.follow(lineage_id, entry)
            if not ok:
                return

    # -- operator (the institution behind the node) --------------------------
    def operator_approve(self, what: str, lineage_id: str, prior_hash: str, proposal: dict) -> None:
        self._approved.add((what, lineage_id, prior_hash, W.canon(proposal)))

    # -- commit ----------------------------------------------------------------
    def _judge(self, lineage_id: str, entry: dict):
        if self.down:
            return False, "down", None
        state = self.states.get(lineage_id)
        if state is None:
            return False, "not-enrolled", None
        ok, reason, new_state = W.step(state, entry, self.terrain_rules, self.peers, check_commit=False)
        if not ok:
            return False, reason, None
        if entry["kind"] in W.EMERGENCY:
            key = (entry["kind"], lineage_id, state["prior_hash"], W.canon(entry["proposal"]))
            if key not in self._approved:
                return False, "no-operator-approval", None
        try:
            self.kernel_witness.check_successor(self._kernel_checkpoint(new_state["cp"]))
        except KERNEL.RollbackDetected as refusal:
            return False, "witness: " + str(refusal).split(":")[0], None
        return True, "ok", new_state

    def would_accept(self, lineage_id: str, entry: dict):
        ok, reason, _state = self._judge(lineage_id, entry)
        return ok, reason

    def commit(self, lineage_id: str, entry: dict):
        ok, reason, new_state = self._judge(lineage_id, entry)
        if not ok:
            return None, reason
        self.kernel_witness.record(self._kernel_checkpoint(new_state["cp"]))   # validates again, then writes
        self.states[lineage_id] = new_state
        self.recorded[lineage_id].append(new_state["cp_hash"])
        signature = self._private.sign(W.commit_message(new_state["cp_hash"])).hex()
        return {"node": self.id, "sig": signature}, "ok"

    def attest_silence(self, lineage_id: str, tip_hash: str):
        """Sign that the authority is unavailable at this tip. Only at the tip
        this node itself holds, and only if its operator has decided so."""
        state = self.states.get(lineage_id)
        if self.down or state is None or state["prior_hash"] != tip_hash:
            return None
        if ("silence", lineage_id, tip_hash, W.canon({})) not in self._approved:
            return None
        return {"node": self.id, "sig": self._private.sign(W.silence_message(lineage_id, tip_hash)).hex()}

    # -- audit -------------------------------------------------------------------
    def check_current(self, checkpoint_fields: dict) -> str:
        """The kernel's own check_current, classified by its refusal."""
        try:
            self.kernel_witness.check_current(self._kernel_checkpoint(checkpoint_fields))
            return "current"
        except KERNEL.RollbackDetected as refusal:
            text = str(refusal)
            label = next((name for prefix, name in _CLASSIFY if text.startswith(prefix)), "fork")
            if label == "behind":
                # The kernel keeps only the head, so it calls anything shorter a
                # rollback. This node also kept what it recorded at each sequence.
                history = self.recorded.get(checkpoint_fields["organism_id"], [])
                sequence = checkpoint_fields["sequence"]
                if not (sequence < len(history) and history[sequence] == W.checkpoint_hash(checkpoint_fields)):
                    return "fork"
            return label


class ByzantineNode(WitnessNode):
    """A witness that signs whatever it is handed and vouches for any tip."""

    def would_accept(self, lineage_id, entry):
        return True, "ok"

    def sign_checkpoint(self, checkpoint_hash_: str) -> dict:
        return {"node": self.id, "sig": self._private.sign(W.commit_message(checkpoint_hash_)).hex()}

    def check_current(self, checkpoint_fields) -> str:
        return "current"


class ProtectedCommitLedger:
    """Reykjavik v0.7 s3.2: single-intent commit and monotonic sequence, by a
    quorum of independently controlled participants."""

    def __init__(self, nodes):
        self.nodes = {node.id: node for node in nodes}
        self.last_refusals = {}

    def enroll(self, genesis: dict, genesis_authorization: dict) -> bool:
        results = [self.nodes[w["id"]].enroll(genesis, genesis_authorization)
                   for w in genesis["witnesses"] if w["id"] in self.nodes]
        return sum(1 for ok, _reason in results if ok) >= W.QUORUM

    def commit(self, witness_ids, lineage: dict, entry: dict):
        """Phase 1: who would record this as the exact successor? Phase 2: only
        if a quorum would, they record and sign. Returns (receipts, reason)."""
        lineage_id = lineage["genesis"]["lineage_id"]
        willing, self.last_refusals = [], {}
        for node_id in witness_ids:
            node = self.nodes.get(node_id)
            if node is None:
                continue
            node.sync(lineage)
            ok, reason = node.would_accept(lineage_id, entry)
            if ok:
                willing.append(node)
            else:
                self.last_refusals[node_id] = reason
        if len(willing) < W.QUORUM:
            reasons = sorted(set(self.last_refusals.values()))
            return None, "quorum:" + ",".join(reasons) if reasons else "quorum"
        receipts = []
        for node in willing:
            receipt, _reason = node.commit(lineage_id, entry)
            if receipt is not None:
                receipts.append(receipt)
        if len(receipts) < W.QUORUM:
            return None, "quorum"
        return receipts, "ok"

    def silence_evidence(self, witness_ids, lineage: dict, tip_hash: str) -> list:
        lineage_id = lineage["genesis"]["lineage_id"]
        receipts = []
        for node_id in witness_ids:
            node = self.nodes.get(node_id)
            if node is not None:
                node.sync(lineage)
            receipt = node.attest_silence(lineage_id, tip_hash) if node is not None else None
            if receipt is not None:
                receipts.append(receipt)
        return receipts


# --------------------------------------------------------------------------
# The gate
# --------------------------------------------------------------------------
class AuthorizationGate:
    """Fail-closed. Verdicts: ACCEPT, DWELL, REJECT."""

    def __init__(self, lineage, genesis_authorization, terrain_rules, pcl, peers=None):
        state = W.final_state(lineage, genesis_authorization, terrain_rules, peers)
        if state is None:
            raise ValueError("gate refuses to stand on a lineage that does not walk")
        self.lineage, self.terrain_rules, self.pcl, self.peers = lineage, terrain_rules, pcl, peers
        self.state = state
        self._window_tip = None

    @property
    def tip(self) -> str:
        return self.state["prior_hash"]

    @property
    def lineage_id(self) -> str:
        return self.state["lineage_id"]

    @property
    def position(self) -> list:
        return list(self.state["sdkp"])

    def witness_ids(self) -> list:
        return [w["id"] for w in self.state["witnesses"]]

    def open_window(self, window) -> bool:
        principal = self.state["principal"]
        if principal is None or not (isinstance(window, dict) and set(window) == {"carrier", "key_id", "lineage_id", "tip", "sig"}):
            return False
        if window["lineage_id"] != self.lineage_id or window["tip"] != self.tip:
            return False
        if window["carrier"] != principal["carrier"] or window["key_id"] != W.kid(principal):
            return False
        if window["key_id"] == self.state["organism_key_id"]:
            return False
        if not W.carrier_verify(principal["carrier"], principal["pub"],
                                window_message(window["lineage_id"], window["tip"]), window["sig"]):
            return False
        self._window_tip = window["tip"]
        return True

    def _commit(self, kind, proposal, sdkp, token):
        entry = {"kind": kind, "proposal": proposal, "sdkp": sdkp, "token": token,
                 "commit": None, "biography_hash": W.ZERO}
        if isinstance(token, dict):
            entry["biography_hash"] = W.biography_hash(self.tip, entry)
        ok, reason, _state = W.step(self.state, entry, self.terrain_rules, self.peers, check_commit=False)
        if not ok:
            return "REJECT", reason
        receipts, reason = self.pcl.commit(self.witness_ids(), self.lineage, entry)
        if receipts is None:
            return "REJECT", reason
        entry["commit"] = {"receipts": receipts}
        ok, reason, new_state = W.step(self.state, entry, self.terrain_rules, self.peers)
        if not ok:
            return "REJECT", reason
        seated_before = {w["id"] for w in self.state["witnesses"]}
        self.lineage["entries"].append(entry)
        self.state = new_state
        self._window_tip = None
        for witness in new_state["witnesses"]:          # an incoming witness follows the entry that seats it
            if witness["id"] not in seated_before and witness["id"] in self.pcl.nodes:
                self.pcl.nodes[witness["id"]].follow(self.lineage_id, entry)
        return "ACCEPT", "ok"

    def submit(self, dwelling, pid, token):
        """Development: the organism proposed, the proposal dwelt, a window is open."""
        held = dwelling.peek(pid)
        if held is None:
            return "REJECT", "not-dwelt"
        if held["kind"] not in W.DEVELOPMENT:
            return "REJECT", "not-development"
        if token is None:
            return "DWELL", "token-missing"
        if self._window_tip != self.tip:
            return "REJECT", "window"
        verdict = self._commit(held["kind"], held["proposal"], held["sdkp"], token)
        if verdict[0] == "ACCEPT":
            dwelling.release(pid)
        return verdict

    def submit_governance(self, kind, proposal, token):
        """Governance: an act of the authority, a successor, or the emergency
        path. No organism proposal, so no dwelling and no window. Position
        does not move."""
        if kind not in W.GOVERNANCE:
            return "REJECT", "not-governance"
        return self._commit(kind, proposal, self.position, token)


def found_lineage(principal, organism, sdkp0, witnesses, successors=()):
    genesis = {
        "format": W.FORMAT,
        "hash_carrier": W.HASH_CARRIER,
        "lineage_id": os.urandom(16).hex(),
        "organism_key_id": organism.key_id,
        "sdkp": list(sdkp0),
        "witnesses": [dict(w) for w in witnesses],
        "successors": [dict(s) for s in successors],
    }
    return {"genesis": genesis, "entries": []}, principal.authorize_genesis(genesis)


def generational_step(gate, dwelling, organism, principal, kind, proposal, sdkp):
    """v0.1 section 5, 'normal generational step', plus the witness commit."""
    pid = organism.propose(dwelling, kind, proposal, sdkp)
    gate.open_window(principal.open_window(gate.lineage_id, gate.tip))
    token = principal.authorize(gate.tip, kind, proposal, sdkp)
    return gate.submit(dwelling, pid, token)


_LEDGER_DIRS = []


def new_ledger_dir() -> str:
    """A scratch directory for witness ledger files, removed when the process ends."""
    path = tempfile.mkdtemp(prefix="mlaa2_witness_")
    _LEDGER_DIRS.append(path)
    return path


def _remove_ledger_dirs() -> None:
    for path in _LEDGER_DIRS:
        shutil.rmtree(path, ignore_errors=True)


atexit.register(_remove_ledger_dirs)


# --------------------------------------------------------------------------
# Audit
# --------------------------------------------------------------------------
def audit(lineage, genesis_authorization, terrain_rules, peers, registry, retired=frozenset()):
    """Humble Seed v0.7.1 audit order, at lineage scale.

    1. Identity is pinned from OUTSIDE: the genesis authorization is the
       verifier's own, and `registry` is the verifier's own list of witnesses.
       A witness the lineage names but the verifier does not know, by key, is
       not asked.
    2. The walk.
    3. The witness: each known node in the set in force is asked whether this
       tip is the branch it recorded (the kernel's check_current).

    Verdicts
      VALID       a quorum of witnesses holds exactly this tip
      BEHIND      a quorum holds a later state: this is an old snapshot
      INVALID     the walk refuses it, or a quorum says this is not their branch
      GENUINE     no quorum could be asked, but every entry carries a quorum of
                  receipts and the tip is sealed by a quorum on carriers the
                  verifier still trusts. Real history; freshness unknown.
      UNRESOLVED  none of the above can be established. Held, not accepted.
    """
    ok, reason, index = W.walk(lineage, genesis_authorization, terrain_rules, peers)
    if not ok:
        return "INVALID", reason if index is None else f"{reason}@{index}"
    state = W.final_state(lineage, genesis_authorization, terrain_rules, peers)
    answers = {}
    for witness in state["witnesses"]:
        node = registry.get(witness["id"])
        if node is None or node.down or node.public != witness:
            continue
        answers[witness["id"]] = node.check_current(state["cp"])
    tally = collections.Counter(answers.values())
    if tally["current"] >= W.QUORUM:
        return "VALID", "witness quorum holds this tip"
    if tally["behind"] >= W.QUORUM:
        return "BEHIND", "witness quorum holds a later state"
    if sum(n for label, n in tally.items() if label not in ("current", "behind")) >= W.QUORUM:
        return "INVALID", "off-witness"
    if W.valid(lineage, genesis_authorization, terrain_rules, peers, retired):
        return "GENUINE", "tip sealed by a quorum on trusted carriers; freshness not confirmed"
    return "UNRESOLVED", "no witness quorum reachable and the tip is not sealed on trusted carriers"


def governance_status(state: dict, silence_attested: bool = False) -> str:
    """Reykjavik v0.7 s3.5: report unavailability rather than claim autonomy."""
    absent = state["principal"] is None or silence_attested
    if not absent:
        return "AUTHORITY PRESENT"
    if state["successors"]:
        return "AUTHORITY ABSENT: a designated successor may take up"
    return "GOVERNANCE UNAVAILABLE: no authority and no designated successor. New protected operations wait."
```

### `mlaa2_reference.py`

```python
"""
MLAA v0.2 -- the reference lineages
===================================

Two lineages, A and B, each with its own organism and its own authority, both
recorded by the same four witnesses. The witnesses sit on two carriers, two
nodes each, so that no single carrier holds a quorum.

    A:  a0 mutation                    authority PA1 (era-1 carrier)
        a1 mutation
        a2 succession                  PA2 takes up; PA1 hands over in person.
                                       PA2 was designated at founding.
        a3 succession_constitution     PA2 designates PA3 for later
        a4 mutation                    authority PA2 (era-2 carrier)
        a5 transfer_out                to B
        a6 forgiveness
    B:  b0 mutation
        b1 transfer_in                 from A, walking into A at a5
        b2 mutation

SDKP tuples are opaque illustrative integers; no terrain model is built here.
"""
from __future__ import annotations

import mlaa2_live as L
import mlaa2_walk as W


class Reference:
    """Everything the battery needs to hold. In the world, nobody holds all of it."""


def make_nodes(carriers, terrain, peers, ledger_dir=None, prefix="w", cls=None):
    ledger_dir = ledger_dir or L.new_ledger_dir()
    nodes = []
    for n, carrier in enumerate(carriers, start=1):
        node_class = (cls or {}).get(n, L.WitnessNode)
        nodes.append(node_class(f"{prefix}{n}", carrier, ledger_dir, terrain, peers))
    return nodes


def development(gate, dwelling, organism, principal, kind, proposal, sdkp):
    verdict = L.generational_step(gate, dwelling, organism, principal, kind, proposal, sdkp)
    if verdict != ("ACCEPT", "ok"):
        raise RuntimeError(f"reference step refused: {kind} {verdict}")


def governance(gate, kind, proposal, token):
    verdict = gate.submit_governance(kind, proposal, token)
    if verdict != ("ACCEPT", "ok"):
        raise RuntimeError(f"reference governance step refused: {kind} {verdict}")


def hand_over(gate, outgoing, incoming):
    """Succession in person: the outgoing authority signs the handoff, the
    incoming one signs the acceptance."""
    proposal = {"new_principal": incoming.public}
    basis = outgoing.hand_over(gate.tip, proposal, gate.position)
    token = incoming.take_up(gate.tip, proposal, gate.position, basis)
    governance(gate, "succession", proposal, token)


def build_reference(era2: str = "ml-dsa-65", witness_carriers=None) -> Reference:
    r = Reference()
    r.era1, r.era2 = "ed25519", era2
    r.terrain = W.TerrainRules(min_axes=2)
    r.peers = {}
    r.witness_carriers = witness_carriers or ["ed25519", "ed25519", era2, era2]
    r.nodes = make_nodes(r.witness_carriers, r.terrain, r.peers)
    r.registry = {node.id: node for node in r.nodes}
    r.pcl = L.ProtectedCommitLedger(r.nodes)
    witnesses = [node.public for node in r.nodes]

    r.PA1 = L.ExternalPrincipal("ed25519")
    r.PA2 = L.ExternalPrincipal(era2)
    r.PA3 = L.ExternalPrincipal(era2)
    r.PB = L.ExternalPrincipal("ed25519")
    r.PB2 = L.ExternalPrincipal(era2)
    r.OA, r.OB = L.Organism(), L.Organism()
    r.DA, r.DB = L.DwellingMedium(), L.DwellingMedium()

    r.A, r.A_auth = L.found_lineage(r.PA1, r.OA, [1, 1, 0, 0], witnesses, successors=[r.PA2.public])
    r.B, r.B_auth = L.found_lineage(r.PB, r.OB, [1, 2, 0, 0], witnesses, successors=[r.PB2.public])
    r.A_id, r.B_id = r.A["genesis"]["lineage_id"], r.B["genesis"]["lineage_id"]
    r.peers[r.A_id] = {"lineage": r.A, "genesis_authorization": r.A_auth}
    r.peers[r.B_id] = {"lineage": r.B, "genesis_authorization": r.B_auth}
    if not (r.pcl.enroll(r.A["genesis"], r.A_auth) and r.pcl.enroll(r.B["genesis"], r.B_auth)):
        raise RuntimeError("witness enrollment failed")

    ga = L.AuthorizationGate(r.A, r.A_auth, r.terrain, r.pcl, r.peers)
    gb = L.AuthorizationGate(r.B, r.B_auth, r.terrain, r.pcl, r.peers)
    r.gate_a, r.gate_b = ga, gb

    development(ga, r.DA, r.OA, r.PA1, "mutation", {"set": {"trait": "patience", "value": 1}}, [2, 1, 1, 0])
    development(ga, r.DA, r.OA, r.PA1, "mutation", {"set": {"trait": "kindness", "value": 1}}, [2, 2, 1, 1])
    hand_over(ga, r.PA1, r.PA2)
    proposal = {"successors": [r.PA3.public]}
    governance(ga, "succession_constitution", proposal,
               r.PA2.authorize(ga.tip, "succession_constitution", proposal, ga.position))
    development(ga, r.DA, r.OA, r.PA2, "mutation", {"set": {"trait": "patience", "value": 2}}, [3, 2, 2, 1])
    development(gb, r.DB, r.OB, r.PB, "mutation", {"set": {"trait": "courage", "value": 1}}, [2, 2, 1, 0])

    r.segment = {"trait": "patience", "value": 2}
    r.segment_hash = W.H("segment", W.canon(r.segment))
    development(ga, r.DA, r.OA, r.PA2, "transfer_out",
                {"to": r.B_id, "segment_hash": r.segment_hash, "recipient_tip": gb.tip}, [3, 3, 2, 2])
    r.A_hash_at_transfer = ga.tip
    development(gb, r.DB, r.OB, r.PB, "transfer_in",
                {"from": r.A_id, "donor_biography_hash": r.A_hash_at_transfer, "segment_hash": r.segment_hash},
                [3, 2, 2, 1])
    development(ga, r.DA, r.OA, r.PA2, "forgiveness",
                {"release": {"entry": 1, "constraint": "burden of entry 1"}}, [4, 3, 3, 2])
    development(gb, r.DB, r.OB, r.PB, "mutation", {"set": {"trait": "courage", "value": 2}}, [3, 3, 2, 2])
    return r
```

### `mlaa2_battery.py`

```python
#!/usr/bin/env python3
"""
MLAA v0.2 -- battery
====================

Run:  python3 mlaa2_battery.py

Sections
  S  structure: what is mounted, byte for byte
  A  the reference lineages
  B  the live gate, the dwelling medium and the commit ledger
  C  negative controls -- each refusal asserted with its EXACT reason and entry
  D  mutation lane -- each check switched off in a copy of the walk; its attack must flip
  E  the v0.1 findings, run again: a dead carrier, a fork, an old snapshot
  F  governance: long silence, the orphan, revocation, freeze, witness change
  G  second verifier (no shared code) re-verifies every lineage above
  H  single-value tamper sweep
  V  the shipped blind vectors against their private key

HARNESS lines say whether the battery behaved as predicted.
TARGET  lines say what that means for a claim. A probe that reproduces an
unsafe behaviour is a harness PASS and a target finding at once.

The battery plays every role: the authorities, the witnesses, their operators
and the adversary. Holding everyone's keys in one process is a property of a
test, not of the architecture.
"""
from __future__ import annotations

import copy
import json
import os
import sys
import types

import mlaa2_live as L
import mlaa2_reference as R
import mlaa2_verify_independent as V2
import mlaa2_walk as W

HERE = os.path.dirname(os.path.abspath(__file__))
HARNESS, TARGET, CASES = [], [], []


def say(line=""):
    print(line)


def check(cid, text, ok, detail=""):
    HARNESS.append((cid, bool(ok), text))
    tail = f"  [{detail}]" if detail else ""
    say(f"  {'PASS' if ok else 'FAIL'}  {cid:<8} {text}{tail}")
    return bool(ok)


def target(cid, status, text):
    TARGET.append((cid, status, text))
    say(f"  >> TARGET {cid}: {status} -- {text}")


def clone(x):
    return copy.deepcopy(x)


def cut(lineage, n):
    out = clone(lineage)
    out["entries"] = out["entries"][:n]
    return out


# --------------------------------------------------------------------------
# The adversary's tools. They compute what a walk WITH EVERY CHECK OFF would
# compute, so that forged receipts match and the check under test is the only
# thing standing in the way.
# --------------------------------------------------------------------------
def forced_step(state, entry):
    ns = dict(state)
    proposal, kind = entry["proposal"], entry["kind"]
    try:
        if kind == "succession":
            ns["principal"], ns["successors"] = dict(proposal["new_principal"]), []
        elif kind == "succession_constitution":
            ns["successors"] = [dict(s) for s in proposal["successors"]]
        elif kind == "witness_change":
            ns["witnesses"] = [dict(w) for w in proposal["witnesses"]]
        elif kind == "revoke":
            ns["revoked"], ns["principal"] = state["revoked"] + [proposal["key_id"]], None
        elif kind == "freeze":
            ns["frozen"] = True
        elif kind == "unfreeze":
            ns["frozen"] = False
        checkpoint = W.next_checkpoint(state, ns, entry)
    except Exception:
        ns = dict(state)
        checkpoint = W.next_checkpoint(state, ns, entry)
    ns["prior_hash"], ns["sdkp"], ns["index"] = entry["biography_hash"], list(entry["sdkp"]), state["index"] + 1
    ns["cp"], ns["cp_hash"] = checkpoint, W.checkpoint_hash(checkpoint)
    return ns


def forced_state(lineage, auth, n=None):
    state = W.initial_state(lineage["genesis"], auth)
    for entry in lineage["entries"][:n]:
        state = forced_step(state, entry)
    return state


def tip_of(lineage, auth):
    return forced_state(lineage, auth)["prior_hash"]


def receipts_by(signers, checkpoint_hash_):
    return [{"node": s.id, "sig": s._private.sign(W.commit_message(checkpoint_hash_)).hex()} for s in signers]


def silence_by(signers, lineage_id, tip_hash):
    return [{"node": s.id, "sig": s._private.sign(W.silence_message(lineage_id, tip_hash)).hex()} for s in signers]


def craft(lineage, auth, kind, proposal, sdkp, token, signers):
    """Append an entry with any token at all, and receipts from `signers`."""
    state = forced_state(lineage, auth)
    entry = {"kind": kind, "proposal": proposal, "sdkp": list(sdkp), "token": token, "commit": None, "biography_hash": W.ZERO}
    entry["biography_hash"] = W.biography_hash(state["prior_hash"], entry)
    entry["commit"] = {"receipts": receipts_by(signers, forced_step(state, entry)["cp_hash"])}
    lineage["entries"].append(entry)
    return lineage


def resign(lineage, auth, start, signers, rehash=True):
    """From `start` on: recompute every biography hash (unless rehash=False)
    and re-sign every receipt. The most capable ledger-holder there could be:
    one who also holds the witnesses' keys."""
    state = forced_state(lineage, auth, start)
    for entry in lineage["entries"][start:]:
        if rehash:
            entry["biography_hash"] = W.biography_hash(state["prior_hash"], entry)
        state = forced_step(state, entry)
        entry["commit"] = {"receipts": receipts_by(signers, state["cp_hash"])}
    return lineage


def expect_valid(cid, text, lineage, auth, r, peers, label):
    got = W.walk(lineage, auth, r.terrain, peers)
    CASES.append((label, clone(lineage), clone(auth), peers, True, None))
    return check(cid, text, got == (True, "ok", None), f"walk -> {got[0]}, {got[1]}")


def expect_refusal(cid, text, lineage, auth, r, peers, reason, index, label):
    got = W.walk(lineage, auth, r.terrain, peers)
    CASES.append((label, clone(lineage), clone(auth), peers, False, index))
    where = "" if index is None else f"@{index}"
    got_where = "" if got[2] is None else f"@{got[2]}"
    return check(cid, text, got == (False, reason, index),
                 f"expected {reason}{where}; got {'ok' if got[0] else got[1]}{got_where}")


# --------------------------------------------------------------------------
def structural():
    say("\n[S] Structure -- what is mounted")
    with open(os.path.join(HERE, "mlaa2_walk.py"), "r", encoding="utf-8") as handle:
        walk_source = handle.read()
    with open(os.path.join(HERE, "mlaa2_verify_independent.py"), "r", encoding="utf-8") as handle:
        second_source = handle.read()
    code = "\n".join(line for line in walk_source.splitlines() if not line.lstrip().startswith("#"))
    code = code.split('"""', 2)[2]
    check("S1", "the walk is verifier-only: no private keys, no signing, no key generation",
          not any(word in code for word in ("PrivateKey", ".sign(", ".generate(", "os.urandom")))
    check("S2", "the walk does not import the Humble Seed kernel; it recomputes the checkpoint hash from the format",
          "humble_seed_v0_7_1" not in code and "import mlaa2_live" not in code)
    with open(L.KERNEL_PATH, "rb") as handle:
        import hashlib
        kernel_hash = hashlib.sha256(handle.read()).hexdigest()
    check("S3", "kernel file is Humble Seed v0.7.1 byte for byte", kernel_hash == L.KERNEL_SHA256, kernel_hash[:16] + "...")
    probe = R.make_nodes(["ed25519"], W.TerrainRules(), {})[0]
    check("S4", "a witness node's ledger IS the kernel's OwnerWitness class, not a copy",
          type(probe.kernel_witness) is L.KERNEL.OwnerWitness and L.KERNEL.OwnerWitness.__module__ == "humble_seed_v0_7_1")
    check("S5", "the second verifier imports nothing from the reference or the kernel",
          "import mlaa2_" not in second_source and "from mlaa2_" not in second_source and "humble_seed" not in second_source)
    unique = all(walk_source.count(snippet) == count for _name, snippet, count, _off, _attack in MUTATIONS)
    check("S6", "every mutation target is found in the walk exactly as many times as expected",
          unique and walk_source.count(LINE_41) == 1, f"{len(MUTATIONS) + 1} targets")


def section_a(r, tag):
    say(f"\n[A] Reference lineages  (authorities: ed25519 -> {r.era2}; witnesses: {', '.join(r.witness_carriers)})")
    expect_valid(f"A1.{tag}", "lineage A walks from genesis to tip, every entry carrying a witness quorum", r.A, r.A_auth, r, r.peers, "genuine-A")
    expect_valid(f"A2.{tag}", "lineage B walks, including into donor A at the transfer", r.B, r.B_auth, r, r.peers, "genuine-B")
    kinds = [e["kind"] for e in r.A["entries"]] + [e["kind"] for e in r.B["entries"]]
    want = {"mutation", "succession", "succession_constitution", "transfer_out", "transfer_in", "forgiveness"}
    check(f"A3.{tag}", "development and governance are both in the record", want <= set(kinds),
          f"{len(r.A['entries'])} + {len(r.B['entries'])} entries: " + ", ".join(sorted(set(kinds))))
    carriers = [e["token"]["carrier"] for e in r.A["entries"]]
    check(f"A4.{tag}", "A crosses a carrier boundary; the incoming authority signed its own acceptance",
          carriers == ["ed25519"] * 2 + [r.era2] * 5 and r.A["entries"][2]["token"]["type"] == "successor", " ".join(carriers))
    va = L.audit(r.A, r.A_auth, r.terrain, r.peers, r.registry)
    vb = L.audit(r.B, r.B_auth, r.terrain, r.peers, r.registry)
    check(f"A5.{tag}", "audit (identity pinned outside, then walk, then witness): both lineages VALID",
          va[0] == "VALID" and vb[0] == "VALID", f"A {va[0]}, B {vb[0]}")
    agreements = sum(node.kernel_hash_agreements for node in r.nodes)
    receipts = [len(e["commit"]["receipts"]) for e in r.A["entries"] + r.B["entries"]]
    check(f"A6.{tag}", "walk and kernel computed the same checkpoint hash at every record, on every node",
          agreements > 0 and set(receipts) == {4}, f"{agreements} agreements, 0 disagreements; 4 receipts on each of {len(receipts)} entries")
    check(f"A7.{tag}", "every development entry went through dwelling; dwelling is empty afterwards", len(r.DA) == 0 and len(r.DB) == 0)


class Small:
    """One small lineage with its own four witnesses, for live tests."""

    def __init__(self, era2, designate=True, carriers=None, node_classes=None):
        self.era2 = era2
        self.terrain, self.peers = W.TerrainRules(), {}
        self.carriers = carriers or ["ed25519", "ed25519", era2, era2]
        self.ledger_dir = L.new_ledger_dir()
        self.nodes = R.make_nodes(self.carriers, self.terrain, self.peers, self.ledger_dir, cls=node_classes)
        self.registry = {n.id: n for n in self.nodes}
        self.pcl = L.ProtectedCommitLedger(self.nodes)
        self.P, self.P2, self.O, self.D = L.ExternalPrincipal("ed25519"), L.ExternalPrincipal(era2), L.Organism(), L.DwellingMedium()
        successors = [self.P2.public] if designate else []
        self.lineage, self.auth = L.found_lineage(self.P, self.O, [1, 1, 0, 0], [n.public for n in self.nodes], successors)
        self.id = self.lineage["genesis"]["lineage_id"]
        self.pcl.enroll(self.lineage["genesis"], self.auth)
        self.gate = L.AuthorizationGate(self.lineage, self.auth, self.terrain, self.pcl, self.peers)
        self.n = 1

    def grow(self, principal=None):
        """One ordinary generation under `principal` (default: the founder)."""
        self.n += 1
        return L.generational_step(self.gate, self.D, self.O, principal or self.P, "mutation",
                                   {"set": {"trait": "t", "value": self.n}}, [self.n, self.n, 0, 0])

    def state(self):
        return self.gate.state

    def approve(self, what, proposal, how_many=3):
        for node in self.nodes[:how_many]:
            node.operator_approve(what, self.id, self.gate.tip, proposal)

    def take_up_by_silence(self, successor):
        evidence = self.pcl.silence_evidence(self.gate.witness_ids(), self.lineage, self.gate.tip)
        proposal = {"new_principal": successor.public}
        token = successor.take_up(self.gate.tip, proposal, self.gate.position, {"kind": "silence", "receipts": evidence})
        return self.gate.submit_governance("succession", proposal, token), len(evidence)


def section_b(tag, era2):
    say("\n[B] Live gate, dwelling medium, commit ledger")
    s = Small(era2)
    P, O, D, gate, lin = s.P, s.O, s.D, s.gate, s.lineage
    prop, sdkp = {"set": {"trait": "t", "value": 1}}, [2, 2, 0, 0]

    pid = O.propose(D, "mutation", prop, sdkp)
    v = gate.submit(D, pid, None)
    check(f"B1.{tag}", "no token: the proposal dwells; nothing is written", v == ("DWELL", "token-missing") and not lin["entries"] and len(D) == 1, str(v))
    tok = P.authorize(gate.tip, "mutation", prop, sdkp)
    v = gate.submit(D, pid, tok)
    check(f"B2.{tag}", "valid token but no open window: refused", v == ("REJECT", "window") and not lin["entries"], str(v))
    forged = {"carrier": "ed25519", "key_id": O.key_id, "lineage_id": gate.lineage_id, "tip": gate.tip,
              "sig": O._private.sign(L.window_message(gate.lineage_id, gate.tip)).hex()}
    opened = gate.open_window(forged)
    check(f"B3.{tag}", "the organism cannot open its own window", not opened and gate.submit(D, pid, tok) == ("REJECT", "window"), f"opened={opened}")
    gate.open_window(P.open_window(gate.lineage_id, gate.tip))
    v = gate.submit(D, pid, P.authorize(gate.tip, "mutation", {"set": {"trait": "OTHER", "value": 9}}, sdkp))
    check(f"B4.{tag}", "token issued for a different proposal: refused", v == ("REJECT", "token-unbound") and not lin["entries"], str(v))
    v = gate.submit(D, pid, L.make_token(O._private, "ed25519", gate.tip, "mutation", prop, sdkp))
    check(f"B5.{tag}", "token issued by the organism itself: refused", v == ("REJECT", "token-not-external") and not lin["entries"], str(v))
    v = gate.submit(D, 9999, tok)
    check(f"B6.{tag}", "a proposal that never dwelt cannot be submitted", v == ("REJECT", "not-dwelt"), str(v))
    cpid = O.propose(D, "mutation", prop, [2, 1, 0, 0])
    v = gate.submit(D, cpid, P.authorize(gate.tip, "mutation", prop, [2, 1, 0, 0]))
    check(f"B7.{tag}", "pure counter, properly authorized: refused", v == ("REJECT", "terrain") and not lin["entries"], str(v))
    D.release(cpid)
    v1 = gate.submit_governance("mutation", prop, tok)
    gpid = O.propose(D, "succession_constitution", {"successors": []}, gate.position)
    v2 = gate.submit(D, gpid, P.authorize(gate.tip, "succession_constitution", {"successors": []}, gate.position))
    D.release(gpid)
    check(f"B8.{tag}", "development cannot go round dwelling and window; governance cannot be dressed as a proposal",
          v1 == ("REJECT", "not-governance") and v2 == ("REJECT", "not-development") and not lin["entries"], f"{v1[1]}, {v2[1]}")

    # the commit ledger
    probe = {"kind": "mutation", "proposal": prop, "sdkp": sdkp, "commit": None, "biography_hash": W.ZERO,
             "token": L.make_token(O._private, "ed25519", gate.tip, "mutation", prop, sdkp)}
    probe["biography_hash"] = W.biography_hash(gate.tip, probe)
    answers = [node.would_accept(s.id, probe) for node in s.nodes]
    check(f"B9.{tag}", "a witness runs the constitution before it records: the organism cannot make one record an unauthorized entry",
          all(a == (False, "token-not-external") for a in answers), f"4 of 4 refuse: {answers[0][1]}")
    s.nodes[0].down = s.nodes[1].down = True
    heads_before = [dict(n.kernel_witness.ledger) for n in s.nodes]
    v = gate.submit(D, pid, tok)
    heads_after = [dict(n.kernel_witness.ledger) for n in s.nodes]
    check(f"B10.{tag}", "two witnesses down: no quorum, nothing written, and no witness recorded anything",
          v[0] == "REJECT" and v[1].startswith("quorum") and not lin["entries"] and heads_before == heads_after, str(v))
    s.nodes[1].down = False
    v = gate.submit(D, pid, tok)
    check(f"B11.{tag}", "one witness down: three record and sign; the entry is written",
          v == ("ACCEPT", "ok") and len(lin["entries"]) == 1 and len(lin["entries"][0]["commit"]["receipts"]) == 3 and len(D) == 0, str(v))
    s.nodes[0].down = False
    node = s.nodes[1]
    state = node.states[s.id]
    refusals = []
    for fields in (W.checkpoint_fields(s.id, 0, W.ZERO, state["genesis_hash"], state["cp"]["gates_root"], state["genesis_hash"]),
                   dict(state["cp"], sequence=state["cp"]["sequence"] + 2),
                   dict(state["cp"], sequence=state["cp"]["sequence"] + 1, prev_checkpoint_hash=W.H("junk", b"p"))):
        try:
            node.kernel_witness.check_successor(L.KERNEL.Checkpoint(**fields))
            refusals.append("ACCEPTED")
        except L.KERNEL.RollbackDetected as refusal:
            refusals.append(str(refusal).split(":")[0].split(" at ")[0])
    check(f"B12.{tag}", "the kernel's own rule fires: a replayed birth, a skipped sequence and a forked parent are all refused",
          "ACCEPTED" not in refusals and len(refusals) == 3, "; ".join(refusals))
    second = {"set": {"trait": "t", "value": 2}}
    pid2 = O.propose(D, "mutation", second, [3, 3, 0, 0])
    tok2 = P.authorize(gate.tip, "mutation", second, [3, 3, 0, 0])
    v_spent = gate.submit(D, pid2, tok2)
    gate.open_window(P.open_window(gate.lineage_id, gate.tip))
    v_fresh = gate.submit(D, pid2, tok2)
    check(f"B13.{tag}", "a window is spent by one crossing: the same token is refused, then accepted under a new window",
          v_spent == ("REJECT", "window") and v_fresh == ("ACCEPT", "ok"), f"{v_spent[1]} then {v_fresh[1]}")
    heads = {json.dumps(n.kernel_witness.ledger[s.id], sort_keys=True) for n in s.nodes}
    check(f"B13b.{tag}", "the witness that was away followed the entry it missed, proof and all, before signing the next: four receipts, one head",
          len(lin["entries"][1]["commit"]["receipts"]) == 4 and len(heads) == 1, f"{len(lin['entries'][1]['commit']['receipts'])} receipts; {len(heads)} distinct head among 4 ledgers")
    v = gate.submit_governance("freeze", {}, {"type": "emergency"})
    check(f"B14.{tag}", "the emergency path needs each witness's own operator: without them, no witness signs",
          v[0] == "REJECT" and "no-operator-approval" in v[1] and len(lin["entries"]) == 2, str(v))
    marker = "NEVER-AUTHORIZED-" + os.urandom(4).hex()
    O.propose(D, "mutation", {"set": {"trait": marker, "value": 0}}, [9, 9, 9, 9])
    check(f"B15.{tag}", "dwelling is a separate medium; the organism object holds its own key and nothing else",
          marker.encode() not in W.canon(lin) and set(vars(D)) == {"_held", "_counter"} and set(vars(O)) == {"_private", "carrier"})


def build_controls(r):
    A, B, N = r.A, r.B, r.nodes
    out = []

    def add(cid, text, lineage, auth, peers, reason, index):
        out.append((cid, text, lineage, auth, peers, reason, index, cid))

    def prior(x, i):
        return W.genesis_hash(x["genesis"]) if i == 0 else x["entries"][i - 1]["biography_hash"]

    # ---- carried over from v0.1 ------------------------------------------
    x = clone(A); x["entries"][1]["token"] = None; resign(x, r.A_auth, 1, N)
    add("N1", "entry with no token", x, r.A_auth, r.peers, "token-missing", 1)
    x = clone(A); e = x["entries"][1]
    e["token"] = L.make_token(r.OA._private, "ed25519", prior(x, 1), e["kind"], e["proposal"], e["sdkp"]); resign(x, r.A_auth, 1, N)
    add("N2", "token issued by the organism's own key", x, r.A_auth, r.peers, "token-not-external", 1)
    x = clone(A); x["entries"][1]["token"] = clone(x["entries"][0]["token"]); resign(x, r.A_auth, 1, N)
    add("N3", "a genuine token replayed at another position", x, r.A_auth, r.peers, "token-unbound", 1)
    x = clone(A); x["entries"][1]["proposal"]["set"]["value"] = 999; resign(x, r.A_auth, 1, N)
    add("N4", "proposal altered after authorization", x, r.A_auth, r.peers, "token-unbound", 1)
    x = clone(A); e = x["entries"][1]; e["proposal"]["set"]["value"] = 999
    e["token"]["binding"] = W.binding_for(prior(x, 1), e["kind"], e["proposal"], e["sdkp"]); resign(x, r.A_auth, 1, N)
    add("N4b", "proposal altered and the token's binding rewritten to match", x, r.A_auth, r.peers, "token-signature", 1)
    stranger = L.ExternalPrincipal("ed25519")
    x = clone(A); e = x["entries"][1]
    e["token"] = stranger.authorize(prior(x, 1), e["kind"], e["proposal"], e["sdkp"]); resign(x, r.A_auth, 1, N)
    add("N5", "token from an authority that is not this lineage's", x, r.A_auth, r.peers, "token-key", 1)
    x = clone(A); e = x["entries"][4]
    e["token"] = L.make_token(r.PA1._private, "ed25519", prior(x, 4), e["kind"], e["proposal"], e["sdkp"]); resign(x, r.A_auth, 4, N)
    add("N6", "the outgoing authority signing after it handed over", x, r.A_auth, r.peers, "token-key", 4)
    x = cut(A, 2); p = {"set": {"trait": "n", "value": 1}}
    craft(x, r.A_auth, "mutation", p, [3, 2, 1, 1], L.make_token(r.PA1._private, "ed25519", tip_of(x, r.A_auth), "mutation", p, [3, 2, 1, 1]), N)
    add("N7", "pure counter, signed by the true authority and carrying four receipts", x, r.A_auth, r.peers, "terrain", 2)
    x = clone(A); x["entries"][-1]["biography_hash"] = W.H("junk", b"x")
    add("N8", "biography hash altered at the tip", x, r.A_auth, r.peers, "biography-hash", 6)
    x = clone(A); del x["entries"][1]; resign(x, r.A_auth, 1, N)
    add("N9", "an entry erased from history", x, r.A_auth, r.peers, "token-unbound", 1)
    x = clone(A); x["entries"][0], x["entries"][1] = x["entries"][1], x["entries"][0]; resign(x, r.A_auth, 0, N)
    add("N10", "two entries reordered", x, r.A_auth, r.peers, "token-unbound", 0)
    self_auth = r.OA.public; self_auth["sig"] = r.OA._private.sign(W.genesis_message(A["genesis"])).hex()
    add("N13", "lineage founded by the organism itself", cut(A, 0), self_auth, r.peers, "role-overlap", None)
    bad = clone(r.A_auth); bad["sig"] = ("00" if bad["sig"][:2] != "00" else "01") + bad["sig"][2:]
    add("N14", "genesis authorization that does not verify", clone(A), bad, r.peers, "genesis-authorization", None)
    x = clone(A); x["genesis"]["sdkp"][0] += 1
    add("N15", "genesis altered under a genuine authorization", x, r.A_auth, r.peers, "genesis-authorization", None)
    add("N16", "transfer-in with the donor lineage not available", clone(B), r.B_auth, {}, "transfer-donor-missing", 1)
    x = cut(B, 1); p = {"from": r.A_id, "donor_biography_hash": A["entries"][4]["biography_hash"], "segment_hash": r.segment_hash}
    craft(x, r.B_auth, "transfer_in", p, [3, 2, 2, 1], L.make_token(r.PB._private, "ed25519", tip_of(x, r.B_auth), "transfer_in", p, [3, 2, 2, 1]), N)
    add("N17", "transfer-in pointing at a donor entry that is not a transfer to it", x, r.B_auth, r.peers, "transfer-cross-hash", 1)
    broken = clone(A); broken["entries"][0]["proposal"]["set"]["value"] = 7
    add("N18", "transfer-in whose donor lineage does not verify", clone(B), r.B_auth,
        {r.A_id: {"lineage": broken, "genesis_authorization": r.A_auth}}, "transfer-donor-invalid", 1)
    x = clone(A); x["entries"][-1]["sdkp"][0] += 10; resign(x, r.A_auth, 6, N)
    add("N19", "coordinates of the tip rewritten by the ledger-holder", x, r.A_auth, r.peers, "token-unbound", 6)
    x = clone(A); x["entries"][1]["token"]["key_id"] = W.H("junk", b"k"); resign(x, r.A_auth, 1, N)
    add("N20", "token's key name rewritten", x, r.A_auth, r.peers, "token-key", 1)
    twin, twin_auth = L.found_lineage(r.PA1, r.OA, A["genesis"]["sdkp"], A["genesis"]["witnesses"], A["genesis"]["successors"])
    twin["entries"].append(clone(A["entries"][0]))
    add("N21", "entry replayed into a twin lineage (same authority, organism and witnesses)", twin, twin_auth, r.peers, "token-unbound", 0)

    # ---- the witness quorum --------------------------------------------------
    x = clone(A); x["entries"][4]["commit"]["receipts"] = x["entries"][4]["commit"]["receipts"][:2]
    add("W1", "entry carrying only two receipts", x, r.A_auth, r.peers, "commit-proof", 4)
    outsider = R.make_nodes(["ed25519"], r.terrain, {}, prefix="x")[0]
    x = clone(A); x["entries"][4]["commit"]["receipts"][0] = receipts_by([outsider], forced_state(x, r.A_auth, 5)["cp_hash"])[0]
    add("W2", "a receipt from a node that is not a witness of this lineage", x, r.A_auth, r.peers, "commit-proof", 4)
    x = clone(A); rc = x["entries"][4]["commit"]["receipts"]; x["entries"][4]["commit"]["receipts"] = [rc[0], rc[0], rc[1]]
    add("W3", "the same witness counted twice to reach three", x, r.A_auth, r.peers, "commit-proof", 4)
    x = clone(A); x["entries"][1]["commit"] = clone(x["entries"][0]["commit"])
    add("W4", "receipts replayed from another entry", x, r.A_auth, r.peers, "commit-proof", 1)
    x = clone(A); sig = x["entries"][4]["commit"]["receipts"][0]["sig"]
    x["entries"][4]["commit"]["receipts"][0]["sig"] = ("00" if sig[:2] != "00" else "01") + sig[2:]
    add("W5", "four receipts listed, one of them false", x, r.A_auth, r.peers, "commit-proof", 4)

    def refounded(change):
        g = clone(A["genesis"]); change(g)
        return {"genesis": g, "entries": []}, r.PA1.authorize_genesis(g)

    x, a = refounded(lambda g: g["witnesses"].__setitem__(0, {"id": "w1", **r.OA.public}))
    add("W6", "genesis seating the organism as a witness", x, a, r.peers, "role-overlap", None)
    x, a = refounded(lambda g: g["witnesses"].__setitem__(0, {"id": "w1", **r.PA1.public}))
    add("W7", "genesis seating the authority as one of its own witnesses", x, a, r.peers, "role-overlap", None)
    x, a = refounded(lambda g: g["witnesses"].pop())
    add("W8", "genesis with three witnesses", x, a, r.peers, "malformed", None)
    x, a = refounded(lambda g: g["witnesses"].__setitem__(0, {"id": "w1", "carrier": "carrier-of-2400", "pub": "00ff"}))
    add("W9", "genesis with a witness on a carrier this verifier cannot check", x, a, r.peers, "carrier-unknown", None)

    # ---- governance ----------------------------------------------------------
    pos2, pos7 = [2, 2, 1, 1], [4, 3, 3, 2]
    x = cut(A, 2); p = {"set": {"trait": "coup", "value": 1}}
    craft(x, r.A_auth, "mutation", p, [3, 2, 2, 1], {"type": "emergency"}, N)
    add("G1", "all four witnesses together try to write a mutation without the authority", x, r.A_auth, r.peers, "token-type", 2)
    x = cut(A, 2); p = {"new_principal": r.PA2.public}
    craft(x, r.A_auth, "succession", p, pos2, L.make_token(r.PA1._private, "ed25519", tip_of(x, r.A_auth), "succession", p, pos2), N)
    add("G2", "succession signed by the outgoing authority alone; the successor never accepted", x, r.A_auth, r.peers, "token-type", 2)
    X = L.ExternalPrincipal(r.era2)
    x = cut(A, 2); p = {"new_principal": X.public}; t = tip_of(x, r.A_auth)
    craft(x, r.A_auth, "succession", p, pos2, X.take_up(t, p, pos2, r.PA1.hand_over(t, p, pos2)), N)
    add("G3", "the true authority hands over to a key it never designated", x, r.A_auth, r.peers, "succession-undesignated", 2)
    x = cut(A, 2); p = {"new_principal": r.PA2.public}; t = tip_of(x, r.A_auth)
    craft(x, r.A_auth, "succession", p, pos2, X.take_up(t, p, pos2, r.PA1.hand_over(t, p, pos2)), N)
    add("G4", "designated successor named, but someone else signed the acceptance", x, r.A_auth, r.peers, "token-signature", 2)
    x = cut(A, 2); t = tip_of(x, r.A_auth)
    craft(x, r.A_auth, "succession", p, pos2, r.PA2.take_up(t, p, pos2, {"kind": "silence", "receipts": silence_by(N[:2], r.A_id, t)}), N)
    add("G5", "successor takes up by silence with only two witnesses attesting", x, r.A_auth, r.peers, "succession-basis", 2)
    x = cut(A, 2); t = tip_of(x, r.A_auth)
    craft(x, r.A_auth, "succession", p, pos2, r.PA2.take_up(t, p, pos2, stranger.hand_over(t, p, pos2)), N)
    add("G6", "handoff signed by someone who is not the authority", x, r.A_auth, r.peers, "succession-basis", 2)

    def by_pa2(x, kind, proposal, sdkp=None):
        sdkp = sdkp or pos7
        return craft(x, r.A_auth, kind, proposal, sdkp, L.make_token(r.PA2._private, r.era2, tip_of(x, r.A_auth), kind, proposal, sdkp), N)

    add("G7", "authority designates the organism as its successor", by_pa2(clone(A), "succession_constitution", {"successors": [r.OA.public]}),
        r.A_auth, r.peers, "role-overlap", 7)
    w1 = {"carrier": N[0].carrier, "pub": N[0].public["pub"]}
    add("G8", "authority designates one of the witnesses as its successor", by_pa2(clone(A), "succession_constitution", {"successors": [w1]}),
        r.A_auth, r.peers, "role-overlap", 7)
    ws = [n.public for n in N]; ws[0] = {"id": "w1", **r.OA.public}
    add("G9", "witness change that seats the organism", by_pa2(clone(A), "witness_change", {"witnesses": ws}), r.A_auth, r.peers, "role-overlap", 7)
    ws = [n.public for n in N]; ws[0] = {"id": "w1", "carrier": "carrier-of-2400", "pub": "00ff"}
    add("G10", "witness change to a carrier this verifier cannot check", by_pa2(clone(A), "witness_change", {"witnesses": ws}),
        r.A_auth, r.peers, "carrier-unknown", 7)
    x = craft(clone(A), r.A_auth, "revoke", {"key_id": r.PA1.key_id}, pos7, {"type": "emergency"}, N)
    add("G11", "revocation aimed at a key that is not the authority in force", x, r.A_auth, r.peers, "revoke-target", 7)
    x = craft(clone(A), r.A_auth, "revoke", {"key_id": r.PA2.key_id}, pos7, {"type": "emergency"}, N)
    by_pa2(x, "mutation", {"set": {"trait": "late", "value": 1}}, [5, 4, 3, 2])
    add("G12", "a revoked authority signs anyway", x, r.A_auth, r.peers, "authority-vacant", 8)
    x = craft(clone(A), r.A_auth, "freeze", {}, pos7, {"type": "emergency"}, N)
    by_pa2(x, "mutation", {"set": {"trait": "late", "value": 1}}, [5, 4, 3, 2])
    add("G13", "development on a frozen lineage, signed by the true authority", x, r.A_auth, r.peers, "frozen", 8)
    add("G14", "unfreeze on a lineage that is not frozen", by_pa2(clone(A), "unfreeze", {}), r.A_auth, r.peers, "freeze-state", 7)
    add("G15", "a governance entry that also moves the organism's position",
        by_pa2(clone(A), "succession_constitution", {"successors": [r.PA3.public]}, [5, 4, 3, 2]), r.A_auth, r.peers, "governance-moved", 7)
    x = craft(clone(A), r.A_auth, "revoke", {"key_id": r.PA2.key_id}, pos7, {"type": "emergency"}, N[:2])
    add("G16", "two witnesses try to revoke the authority", x, r.A_auth, r.peers, "commit-proof", 7)
    x = cut(A, 2); p = {"successors": [r.PA1.public]}
    craft(x, r.A_auth, "succession_constitution", p, pos2, L.make_token(r.PA1._private, "ed25519", tip_of(x, r.A_auth), "succession_constitution", p, pos2), N)
    craft(x, r.A_auth, "revoke", {"key_id": r.PA1.key_id}, pos2, {"type": "emergency"}, N)
    p, t = {"new_principal": r.PA1.public}, tip_of(x, r.A_auth)
    craft(x, r.A_auth, "succession", p, pos2, r.PA1.take_up(t, p, pos2, {"kind": "silence", "receipts": silence_by(N[:3], r.A_id, t)}), N)
    add("G17", "an authority names itself heir, is revoked, and comes back by 'silence' with three witnesses helping", x, r.A_auth, r.peers, "succession-revoked", 4)
    return out


def section_c(r, tag):
    say("\n[C] Negative controls (walk must refuse, for the stated reason, at the stated entry)")
    controls = build_controls(r)
    for cid, text, lineage, auth, peers, reason, index, label in controls:
        expect_refusal(f"{cid}.{tag}", text, lineage, auth, r, peers, reason, index, label)
    return {c[0]: c for c in controls}


OFF = "if False:"
MUTATIONS = [
    # name, line in mlaa2_walk.py, occurrences, replacement, attack
    ("genesis roles", 'if not _roles_are_distinct(genesis["organism_key_id"], founder, genesis["witnesses"], genesis["successors"]):', 1, OFF, "N13"),
    ("genesis signature", "if not _genesis_signature_verifies(genesis_authorization, genesis):", 1, OFF, "N14"),
    ("genesis carriers", 'if not _carriers_are_known(genesis["witnesses"], genesis["successors"]):', 1, OFF, "W9"),
    ("frozen", 'if state["frozen"] and kind not in ALLOWED_WHILE_FROZEN:', 1, OFF, "G13"),
    ("who may authorize what", "if not _kind_matches_token(kind, token):", 1, OFF, "G1"),
    ("v0.1 4.2 binds", "if not _token_binds(token, prior_hash, entry):", 2, OFF, "N3t"),
    ("v0.1 4.3 key in force", "if not _token_names_key_in_force(state, token):", 1, OFF, "N20t"),
    ("v0.1 4.3 signature", "if not _token_signature_verifies(state, token):", 1, OFF, "N4bt"),
    ("v0.1 4.4 terrain", 'if not terrain_rules.accepts_multi_coordinate(state["sdkp"], entry["sdkp"]):', 1, OFF, "N7"),
    ("v0.1 4.5 biography", 'if entry["biography_hash"] != biography_hash(prior_hash, entry):', 1, OFF, "N8t"),
    ("successor designated", "if not _successor_is_designated(state, new_principal):", 1, OFF, "G3"),
    ("revoked key cannot return", "if _successor_key_was_revoked(state, new_principal):", 1, OFF, "G17"),
    ("successor accepts", "if not _successor_accepts(token, new_principal):", 1, OFF, "G4"),
    ("succession basis", "if not _succession_basis_holds(state, token, prior_hash):", 1, OFF, "G6"),
    ("governance does not move", 'if entry["sdkp"] != state["sdkp"]:', 1, OFF, "G15"),
    ("roles at designation", 'if not _roles_are_distinct(state["organism_key_id"], state["principal"], state["witnesses"], successors):', 1, OFF, "G7"),
    ("roles at witness change", 'if not _roles_are_distinct(state["organism_key_id"], state["principal"], witnesses, state["successors"]):', 1, OFF, "G9"),
    ("revoke target", 'if state["principal"] is None or proposal.get("key_id") != kid(state["principal"]):', 1, OFF, "G11"),
    ("unfreeze only when frozen", 'if not state["frozen"]:', 1, OFF, "G14"),
    ("commit proof", "if not _commit_proof_holds(state, entry, cp_hash):", 1, OFF, "W1"),
    ("receipt from a distinct witness", 'if witness is None or receipt["node"] in seen:', 1, OFF, "W3"),
    ("receipt signature", 'if not carrier_verify(witness["carrier"], witness["pub"], message, receipt["sig"]):', 1, OFF, "W4"),
    ("transfer walks into donor", 'elif kind == "transfer_in":', 1, "elif False:", "N16"),
]
LINE_41 = "if not _token_is_external(state, token):"


def mutant(source, *edits):
    for snippet, count, replacement in edits:
        if source.count(snippet) != count:
            raise AssertionError(f"mutation target count mismatch: {snippet!r}")
        source = source.replace(snippet, replacement)
    module = types.ModuleType("mlaa2_walk_mutant")
    exec(compile(source, "mlaa2_walk_mutant", "exec"), module.__dict__)
    return module


def section_d(r, tag, controls):
    say("\n[D] Mutation lane (switch one check off in a copy of the walk; its attack must flip)")
    with open(os.path.join(HERE, "mlaa2_walk.py"), "r", encoding="utf-8") as handle:
        source = handle.read()
    A, N = r.A, r.nodes
    attacks = dict(controls)
    x = cut(A, 2); x["entries"][1]["token"] = clone(x["entries"][0]["token"]); resign(x, r.A_auth, 1, N)
    attacks["N3t"] = ("N3t", "replayed token at the tip", x, r.A_auth, r.peers, "token-unbound", 1, "N3t")
    x = cut(A, 2); x["entries"][1]["token"]["key_id"] = W.H("junk", b"k"); resign(x, r.A_auth, 1, N)
    attacks["N20t"] = ("N20t", "token's key name rewritten at the tip", x, r.A_auth, r.peers, "token-key", 1, "N20t")
    x = cut(A, 2); e = x["entries"][1]; e["proposal"]["set"]["value"] = 999
    e["token"]["binding"] = W.binding_for(x["entries"][0]["biography_hash"], e["kind"], e["proposal"], e["sdkp"]); resign(x, r.A_auth, 1, N)
    attacks["N4bt"] = ("N4bt", "altered proposal + rewritten binding at the tip", x, r.A_auth, r.peers, "token-signature", 1, "N4bt")
    x = clone(A); x["entries"][-1]["biography_hash"] = W.H("junk", b"x"); resign(x, r.A_auth, 6, N, rehash=False)
    attacks["N8t"] = ("N8t", "biography hash altered at the tip, receipts re-signed to match", x, r.A_auth, r.peers, "biography-hash", 6, "N8t")

    for number, (name, snippet, count, replacement, attack_id) in enumerate(MUTATIONS, start=1):
        m = mutant(source, (snippet, count, replacement))
        _cid, text, lineage, auth, peers, reason, index, _label = attacks[attack_id]
        canon_verdict = W.walk(lineage, auth, r.terrain, peers)
        mutant_verdict = m.walk(lineage, auth, r.terrain, peers)
        genuine_ok = m.walk(r.A, r.A_auth, r.terrain, r.peers)[0] and m.walk(r.B, r.B_auth, r.terrain, r.peers)[0]
        flipped = canon_verdict == (False, reason, index) and mutant_verdict[0] is True and genuine_ok
        check(f"D{number}.{tag}", f"[{name}] off -> '{text}' is ACCEPTED", flipped,
              f"canon: refused {reason}; mutant: {'accepted' if mutant_verdict[0] else 'refused ' + str(mutant_verdict[1])}")

    n2 = attacks["N2"]
    alone = mutant(source, (LINE_41, 1, OFF)).walk(n2[2], n2[3], r.terrain, n2[4])
    check(f"D{len(MUTATIONS) + 1}.{tag}", "[v0.1 4.1 is_external] off alone -> self-issued token still refused (by the key-in-force line)",
          alone == (False, "token-key", 1), f"{alone[1]}@{alone[2]}")


def dead_carrier_fork(r, receipt_signers):
    """The v0.1 fork, rebuilt for v0.2. MODEL of a dead era-1 carrier: the
    adversary is handed the founding authority's ed25519 key and can sign as
    any witness in `receipt_signers`. It keeps A's genesis, forges a mutation,
    forges a succession constitution naming its own key, forges the handoff,
    takes up, and signs two more generations honestly with its own key."""
    stolen, X2, auth = r.PA1._private, L.ExternalPrincipal(r.era2), r.A_auth
    f = {"genesis": clone(r.A["genesis"]), "entries": []}

    def forge(kind, proposal, sdkp):
        craft(f, auth, kind, proposal, sdkp, L.make_token(stolen, "ed25519", tip_of(f, auth), kind, proposal, sdkp), receipt_signers)

    forge("mutation", {"set": {"trait": "allegiance", "value": 1}}, [2, 2, 0, 0])
    forge("succession_constitution", {"successors": [X2.public]}, [2, 2, 0, 0])
    p, t = {"new_principal": X2.public}, tip_of(f, auth)
    handoff = {"kind": "handoff", "sig": stolen.sign(W.handoff_message(W.binding_for(t, "succession", p, [2, 2, 0, 0]))).hex()}
    craft(f, auth, "succession", p, [2, 2, 0, 0], X2.take_up(t, p, [2, 2, 0, 0], handoff), receipt_signers)
    for n in (3, 4):
        p = {"set": {"trait": "allegiance", "value": n}}
        craft(f, auth, "mutation", p, [n, n, 0, 0], L.make_token(X2._private, r.era2, tip_of(f, auth), "mutation", p, [n, n, 0, 0]), receipt_signers)
    return f


def section_e(r, tag):
    say("\n[E] The v0.1 findings, run again under v0.2")
    dead = {"ed25519"}
    layouts = (
        ("4+0", R.build_reference(r.era2, ["ed25519"] * 4)),
        ("2+2", r),
        ("1+3", R.build_reference(r.era2, ["ed25519", r.era2, r.era2, r.era2])),
    )
    for name, ref in layouts:
        forgeable = [n for n in ref.nodes if n.carrier in dead]
        fork = dead_carrier_fork(ref, forgeable)
        offline = W.walk(fork, ref.A_auth, ref.terrain, ref.peers)
        strict = W.walk(fork, ref.A_auth, ref.terrain, ref.peers, retired=dead)
        consulted = L.audit(fork, ref.A_auth, ref.terrain, ref.peers, ref.registry, retired=dead)
        genuine_live = L.audit(ref.A, ref.A_auth, ref.terrain, ref.peers, ref.registry, retired=dead)
        genuine_offline = L.audit(ref.A, ref.A_auth, ref.terrain, ref.peers, {}, retired=dead)
        CASES.append((f"fork-{name}", clone(fork), clone(ref.A_auth), ref.peers, offline[0], offline[2]))
        if name == "4+0":
            check(f"E1.{tag}", "witnesses 4+0 (whole quorum on the dead carrier): REPRODUCED, the fork still walks offline",
                  offline == (True, "ok", None), "walk(fork) = True")
            check(f"E2.{tag}", "...a verifier that has retired the carrier refuses it, and a consulted witness calls it INVALID",
                  strict == (False, "tip-not-sealed", 4) and consulted == ("INVALID", "off-witness"), f"retired: {strict[1]}; audit: {consulted[0]}, {consulted[1]}")
            check(f"E3.{tag}", "...genuine A: VALID when witnesses are consulted; offline with the carrier retired it is held UNRESOLVED",
                  genuine_live[0] == "VALID" and genuine_offline[0] == "UNRESOLVED", f"consulted {genuine_live[0]}; offline {genuine_offline[0]}")
        elif name == "2+2":
            check(f"E4.{tag}", "witnesses 2+2 (no carrier holds a quorum): the fork is refused by the walk alone, offline",
                  offline == (False, "commit-proof", 0) and consulted[0] == "INVALID", f"walk(fork): {offline[1]}@{offline[2]}; 2 forged receipts < 3")
            check(f"E5.{tag}", "...genuine A: VALID when consulted; offline with the carrier retired, UNRESOLVED until witnesses are asked or moved",
                  genuine_live[0] == "VALID" and genuine_offline[0] == "UNRESOLVED", f"consulted {genuine_live[0]}; offline {genuine_offline[0]}")
        else:
            check(f"E6.{tag}", "witnesses 1+3 (dead carrier holds one seat): fork refused offline, and genuine A stays GENUINE offline",
                  offline == (False, "commit-proof", 0) and genuine_offline[0] == "GENUINE" and genuine_live[0] == "VALID",
                  f"walk(fork): {offline[1]}; genuine offline: {genuine_offline[0]}")
    target(f"T-carrier.{tag}", "ANSWERED",
           "v0.1's fork needs a quorum of forged receipts. With k of the four witnesses on a carrier that dies: k >= 3, the fork walks offline and only a "
           "consulted witness or a verifier that has retired the carrier stops it; k = 2, the fork cannot be made, and offline acceptance pauses; k <= 1, nothing changes.")

    old = cut(r.A, 3)
    consulted, offline = L.audit(old, r.A_auth, r.terrain, r.peers, r.registry), L.audit(old, r.A_auth, r.terrain, r.peers, {})
    CASES.append(("truncated-A", clone(old), clone(r.A_auth), r.peers, True, None))
    check(f"E7.{tag}", "an old snapshot: BEHIND when witnesses are consulted; offline it is GENUINE with freshness unknown",
          consulted[0] == "BEHIND" and offline[0] == "GENUINE", f"consulted {consulted[0]}; offline {offline[0]}")
    target(f"T-latest.{tag}", "ANSWERED",
           "'Is this THE lineage?' -- yes offline, by quorum intersection (GENUINE). 'Is this the latest?' -- only a consulted witness can say (VALID / BEHIND). "
           "v0.1 could answer neither.")

    # one Byzantine witness on top of a dead carrier
    bz = R.build_reference(r.era2)
    liar = L.ByzantineNode("w3", bz.nodes[2].carrier, L.new_ledger_dir(), bz.terrain, bz.peers)
    liar._private = bz.nodes[2]._private          # same seat, same key: witness 3 has turned
    fork = dead_carrier_fork(bz, [n for n in bz.nodes if n.carrier in dead] + [liar])
    registry = dict(bz.registry, w3=liar)
    offline = W.walk(fork, bz.A_auth, bz.terrain, bz.peers)
    strict = W.walk(fork, bz.A_auth, bz.terrain, bz.peers, retired=dead)
    consulted = L.audit(fork, bz.A_auth, bz.terrain, bz.peers, registry, retired=dead)
    check(f"E8.{tag}", "2+2 plus one witness turned: REPRODUCED, the fork reaches three receipts and walks offline",
          offline == (True, "ok", None), "two forged + one false = quorum")
    check(f"E9.{tag}", "...retiring the carrier refuses it offline; consulted, three honest ledgers outvote the liar: INVALID",
          strict == (False, "tip-not-sealed", 4) and consulted == ("INVALID", "off-witness"), f"retired: {strict[1]}; audit: {consulted[0]}")
    target(f"T-budget.{tag}", "OPEN",
           "Seats on a dead carrier spend the fault budget. Four witnesses tolerate one fault; two seats on a dead carrier plus one false witness is three. "
           "Until the witnesses are moved (witness_change), offline verdicts need the verifier's own list of retired carriers.")

    # the true authority tries to write two histories
    x = cut(r.A, 5); p = {"set": {"trait": "second-history", "value": 1}}
    two_faced = craft(x, r.A_auth, "mutation", p, [3, 3, 2, 2],
                      L.make_token(r.PA2._private, r.era2, tip_of(x, r.A_auth), "mutation", p, [3, 3, 2, 2]), [])
    walked = W.walk(two_faced, r.A_auth, r.terrain, r.peers)
    probe = clone(two_faced["entries"][-1]); probe["commit"] = None
    live = [node.would_accept(r.A_id, probe) for node in r.nodes]
    CASES.append(("two-histories", clone(two_faced), clone(r.A_auth), r.peers, False, 5))
    check(f"E10.{tag}", "the TRUE authority signs a second, different entry at a position already recorded: no witness will record it",
          walked == (False, "commit-proof", 5) and all(not ok for ok, _why in live), f"walk: {walked[1]}@{walked[2]}; 4 of 4 witnesses refuse ({live[0][1]})")
    target(f"T-single.{tag}", "SUPPORTED",
           "Single-intent commit: not even the authority can make two histories. v0.1 had nothing to stop it.")


def section_f(tag, era2):
    say("\n[F] Governance (Reykjavik v0.7 s3.3 and s3.5), live")
    # F1 long silence, with a successor designated at founding
    s = Small(era2); s.grow()
    s.approve("silence", {})
    verdict, n_evidence = s.take_up_by_silence(s.P2)
    after = s.grow(s.P2)
    audit = L.audit(s.lineage, s.auth, s.terrain, s.peers, s.registry)
    check(f"F1.{tag}", "long silence: three witnesses attest it, the designated successor takes up, and the lineage goes on",
          verdict == ("ACCEPT", "ok") and n_evidence == 3 and after == ("ACCEPT", "ok") and audit[0] == "VALID",
          f"take-up {verdict[0]} on {n_evidence} attestations; next generation {after[0]}; audit {audit[0]}")
    CASES.append(("silence-succession", clone(s.lineage), clone(s.auth), s.peers, True, None))

    s = Small(era2); s.grow()
    v0, n0 = s.take_up_by_silence(s.P2)
    s.approve("silence", {}, how_many=2)
    v2, n2 = s.take_up_by_silence(s.P2)
    check(f"F2.{tag}", "the successor cannot declare the silence itself: with no attestations, or two, it is refused",
          v0 == ("REJECT", "succession-basis") and n0 == 0 and v2 == ("REJECT", "succession-basis") and n2 == 2 and len(s.lineage["entries"]) == 1,
          f"0 attestations: {v0[1]}; 2 attestations: {v2[1]}")

    # F3 the orphan
    s = Small(era2, designate=False); s.grow()
    s.approve("silence", {}, how_many=4)
    outsider = L.ExternalPrincipal(era2)
    verdict, n_evidence = s.take_up_by_silence(outsider)
    status = L.governance_status(s.state(), silence_attested=True)
    still = W.walk(s.lineage, s.auth, s.terrain, s.peers)
    check(f"F3.{tag}", "the orphan: authority silent, no successor designated. Nobody can take up, and the system says so",
          verdict == ("REJECT", "succession-undesignated") and n_evidence == 4 and status.startswith("GOVERNANCE UNAVAILABLE") and still[0] and len(s.lineage["entries"]) == 1,
          f"take-up: {verdict[1]}; status: {status.split(':')[0]}; record intact")
    y = L.ExternalPrincipal(era2); x = clone(s.lineage); t = tip_of(x, s.auth); p = {"new_principal": y.public}
    craft(x, s.auth, "succession", p, s.gate.position, y.take_up(t, p, s.gate.position, {"kind": "silence", "receipts": silence_by(s.nodes, s.id, t)}), s.nodes)
    got = W.walk(x, s.auth, s.terrain, s.peers)
    CASES.append(("orphan-elects", clone(x), clone(s.auth), s.peers, False, 1))
    check(f"F4.{tag}", "organism plus all four witnesses cannot manufacture an authority", got == (False, "succession-undesignated", 1), f"{got[1]}@{got[2]}")
    target(f"T-orphan.{tag}", "AS SPECIFIED",
           "Reykjavik s3.5's deliberate liveness limit holds: where no succession path was authorized, new authority cannot be made. "
           "A lineage that must outlive its authority has to be given an heir while the authority can still speak.")

    # F5 revocation
    s = Small(era2); s.grow()
    s.approve("revoke", {"key_id": s.P.key_id})
    v_revoke = s.gate.submit_governance("revoke", {"key_id": s.P.key_id}, {"type": "emergency"})
    status = L.governance_status(s.state())
    p = {"set": {"trait": "late", "value": 1}}
    v_old = s.gate._commit("mutation", p, [3, 3, 0, 0], s.P.authorize(s.gate.tip, "mutation", p, [3, 3, 0, 0]))
    s.approve("silence", {})
    v_up, _n = s.take_up_by_silence(s.P2)
    v_next = s.grow(s.P2)
    check(f"F5.{tag}", "a compromised key: three witnesses revoke it, its signature stops working, the designated successor takes up",
          v_revoke == ("ACCEPT", "ok") and v_old == ("REJECT", "authority-vacant") and status.startswith("AUTHORITY ABSENT") and v_up == ("ACCEPT", "ok") and v_next == ("ACCEPT", "ok"),
          f"revoke {v_revoke[0]}; old key: {v_old[1]}; successor {v_up[0]}; next generation {v_next[0]}")
    CASES.append(("revoke-then-succession", clone(s.lineage), clone(s.auth), s.peers, True, None))

    # F6 reduce only
    s = Small(era2); s.grow()
    for node in s.nodes:
        node.operator_approve("unfreeze", s.id, s.gate.tip, {})
    v1 = s.gate.submit_governance("unfreeze", {}, {"type": "emergency"})
    v2 = s.gate.submit_governance("succession_constitution", {"successors": [outsider.public]}, {"type": "emergency"})
    v3 = s.gate.submit_governance("witness_change", {"witnesses": [n.public for n in s.nodes]}, {"type": "emergency"})
    check(f"F6.{tag}", "the emergency path only reduces: witnesses cannot restore, designate a successor, or change themselves",
          all(v == ("REJECT", "token-type") for v in (v1, v2, v3)) and len(s.lineage["entries"]) == 1, "unfreeze, designation, witness change: all token-type")

    # F7 freeze and restoration by the ordinary path
    s.approve("freeze", {})
    v_freeze = s.gate.submit_governance("freeze", {}, {"type": "emergency"})
    v_frozen = s.grow()
    v_thaw = s.gate.submit_governance("unfreeze", {}, s.P.authorize(s.gate.tip, "unfreeze", {}, s.gate.position))
    v_after = s.grow()
    check(f"F7.{tag}", "freeze by the witnesses suspends development; only the authority's ordinary path restores it",
          v_freeze == ("ACCEPT", "ok") and v_frozen == ("REJECT", "frozen") and v_thaw == ("ACCEPT", "ok") and v_after == ("ACCEPT", "ok"),
          f"freeze {v_freeze[0]}; while frozen: {v_frozen[1]}; unfreeze {v_thaw[0]}; after: {v_after[0]}")
    CASES.append(("freeze-unfreeze", clone(s.lineage), clone(s.auth), s.peers, True, None))

    # F8 witness change, moving a seat off the era-1 carrier
    s = Small(era2); s.grow()
    before = L.audit(s.lineage, s.auth, s.terrain, s.peers, {}, retired={"ed25519"})
    w5 = L.WitnessNode("w5", era2, s.ledger_dir, s.terrain, s.peers)
    spoiled = clone(s.lineage); spoiled["entries"][0]["proposal"]["set"]["value"] = 77
    refused = L.WitnessNode("w6", era2, s.ledger_dir, s.terrain, s.peers).catch_up(spoiled, s.auth)
    joined = w5.catch_up(s.lineage, s.auth)
    s.pcl.nodes["w5"], s.registry["w5"] = w5, w5
    new_set = [n.public for n in s.nodes[1:]] + [w5.public]
    p = {"witnesses": new_set}
    v_change = s.gate.submit_governance("witness_change", p, s.P.authorize(s.gate.tip, "witness_change", p, s.gate.position))
    v_next = s.grow()
    signers = sorted(rc["node"] for rc in s.lineage["entries"][-1]["commit"]["receipts"])
    audit = L.audit(s.lineage, s.auth, s.terrain, s.peers, s.registry)
    after = L.audit(s.lineage, s.auth, s.terrain, s.peers, {}, retired={"ed25519"})
    check(f"F8.{tag}", "witness change: a new witness replays the whole lineage from its birth before it is seated; the old quorum records the change",
          joined == (True, "ok") and refused[0] is False and v_change == ("ACCEPT", "ok") and v_next == ("ACCEPT", "ok") and signers == ["w2", "w3", "w4", "w5"] and audit[0] == "VALID",
          f"joined {joined[0]}; a spoiled copy refused ({refused[1]}); change {v_change[0]}; next entry signed by {', '.join(signers)}; audit {audit[0]}")
    CASES.append(("witness-change", clone(s.lineage), clone(s.auth), s.peers, True, None))
    check(f"F8b.{tag}", "moving ONE seat off the dying carrier re-seals the whole history: offline, with that carrier retired, UNRESOLVED becomes GENUINE",
          before[0] == "UNRESOLVED" and after[0] == "GENUINE", f"before the change: {before[0]}; one entry after it: {after[0]}")
    target(f"T-reseal.{tag}", "PROPOSAL",
           "A checkpoint names its parent (Humble Seed), so a quorum on the tip seals every entry before it. Migrating witnesses before a carrier dies "
           "re-seals the past with no re-signing of old entries. It is new, it is what a lineage needs to outlive a carrier, and it wants attack.")
    x = clone(s.lineage); p = {"set": {"trait": "t", "value": 99}}
    craft(x, s.auth, "mutation", p, [9, 9, 0, 0], L.make_token(s.P._private, "ed25519", tip_of(x, s.auth), "mutation", p, [9, 9, 0, 0]), s.nodes[:3])
    got = W.walk(x, s.auth, s.terrain, s.peers)
    CASES.append(("retired-witness-signs", clone(x), clone(s.auth), s.peers, False, 3))
    check(f"F9.{tag}", "after the change, the witness that left no longer counts toward a quorum", got == (False, "commit-proof", 3), f"{got[1]}@{got[2]}")

    # F10 the trust statement
    s = Small(era2); s.grow()
    s.approve("revoke", {"key_id": s.P.key_id})
    v_revoke = s.gate.submit_governance("revoke", {"key_id": s.P.key_id}, {"type": "emergency"})
    s.approve("silence", {})
    v_up, _n = s.take_up_by_silence(s.P2)
    check(f"F10.{tag}", "STATED, NOT HIDDEN: three witnesses and the designated successor can together replace an authority that is alive and objecting",
          v_revoke == ("ACCEPT", "ok") and v_up == ("ACCEPT", "ok"), "revoke by quorum, then take-up by silence: both accepted")
    target(f"T-trust.{tag}", "TRUST STATEMENT",
           "v0.2 does not protect an authority from the people it named. It chose its successor and its witnesses; three of four witnesses plus that "
           "successor can depose it. Witnesses alone cannot: they can only reduce (F6).")


def bundle_peers(lineage, peers):
    needed = {e["proposal"].get("from") for e in lineage["entries"] if e["kind"] == "transfer_in"}
    return {k: v for k, v in (peers or {}).items() if k in needed}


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
    check(f"GV.{tag}", "both verifiers agree on verdict and on the refusing entry", agree == total,
          f"{agree}/{total} lineages" + ("; " + "; ".join(misses) if misses else ""))


def leaves(node, path=()):
    if isinstance(node, dict):
        for key in sorted(node):
            yield from leaves(node[key], path + (key,))
    elif isinstance(node, list):
        for i, item in enumerate(node):
            yield from leaves(item, path + (i,))
    else:
        yield path


def tamper_leaf(root, path):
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
    say("\n[H] Single-value tamper sweep (change any ONE value anywhere; nothing may be accepted)")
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
              f"{refused_ref}/{tried} reference, {refused_second}/{tried} second" + ("; ACCEPTED: " + ", ".join(accepted[:6]) if accepted else ""))


def section_v():
    vectors_path = os.path.join(HERE, "mlaa_v0_2_blind_vectors.json")
    key_path = os.path.join(HERE, "ANSWER_KEY_v0_2_keep_private.json")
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
        retired = frozenset(case.get("retired", []))
        ok, reason, index = W.walk(case["lineage"], case["genesis_authorization"], terrain, case["peers"], retired)
        ok2, _why, index2 = V2.verify_bundle(case["lineage"], case["genesis_authorization"], case["peers"], terrain.min_axes, retired)
        match_ref += (ok, reason, index) == (want["valid"], want["reason"], want["refused_at_entry"])
        match_second += ok2 == want["valid"] and (ok2 or index2 == want["refused_at_entry"])
    n = len(doc["cases"])
    valid = sum(1 for v in key.values() if v["valid"])
    check("V1", "reference walk reproduces the answer key on the shipped vectors", match_ref == n and len(key) == n, f"{match_ref}/{n}; key holds {valid} valid, {n - valid} invalid")
    check("V2", "second verifier reproduces the answer key on the shipped vectors", match_second == n, f"{match_second}/{n}")
    leaked = any(word in json.dumps(doc) for word in ('"valid"', "refused", "label", "reason"))
    check("V3", "the blind vector file carries no verdicts", not leaked)


def main():
    say("MLAA v0.2 battery -- assembled from Reykjavik v0.7 s3 and Humble Seed v0.7.1")
    say("carriers available to this verifier: " + ", ".join(sorted(W.CARRIERS)))
    structural()
    for era2 in [c for c in ("ml-dsa-65", "ed448") if c in L.SIGNERS]:
        tag = {"ml-dsa-65": "pq", "ed448": "ed"}[era2]
        say("\n" + "=" * 78)
        say(f"RUN with era-2 carrier = {era2}")
        say("=" * 78)
        start = len(CASES)
        r = R.build_reference(era2)
        section_a(r, tag)
        section_b(tag, era2)
        controls = section_c(r, tag)
        section_d(r, tag, controls)
        section_e(r, tag)
        section_f(tag, era2)
        section_g(tag, start)
        section_h(r, tag)
    say("\n" + "=" * 78)
    section_v()

    passed = sum(1 for _c, ok, _t in HARNESS if ok)
    say("\n" + "=" * 78)
    say("SUMMARY")
    say("=" * 78)
    say(f"HARNESS: {passed}/{len(HARNESS)} checks behaved as predicted" + ("" if passed == len(HARNESS) else "   <-- HARNESS FAILURE"))
    for cid, ok, text in HARNESS:
        if not ok:
            say(f"  FAILED: {cid} {text}")
    say("TARGET (what the run says about the claims):")
    seen = set()
    for cid, status, text in TARGET:
        key = (cid.rsplit(".", 1)[0], status)
        if key in seen:
            continue
        seen.add(key)
        say(f"  {status:<15} {cid.rsplit('.', 1)[0]:<10} {text}")
    say("\nNot built: standing grants (Reykjavik s3.4); quarantine and disputed-deposit marks (s3.3); a real consensus protocol; "
        "the terrain reader; a grace token; a closed schema for what may cross in a transfer; hash-function succession.")
    say("Not exercised: any real break of any carrier; hardware or ceremonial custody; four truly independent institutions; time.")
    return 0 if passed == len(HARNESS) else 1


if __name__ == "__main__":
    sys.exit(main())
```

### `mlaa2_verify_independent.py`

```python
#!/usr/bin/env python3
"""
MLAA v0.2 -- second verifier
============================

Re-verifies serialized MLAA v0.2 lineages. It imports nothing from the
reference walk, the live components or the Humble Seed kernel. Written from
MLAA_v0_2_Wire_Spec.md in a different shape: one class, exceptions instead of
return codes, governance held in an object.

Honest limit: same author as the reference. "Independent" here means "shares
no code". A verifier written by another seat from the wire spec alone is what
section 10 of the v0.1 document means by "independently re-verified".

Usage:
    python3 mlaa2_verify_independent.py mlaa_v0_2_blind_vectors.json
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

MOVES = {"mutation", "transfer_out", "transfer_in", "forgiveness"}
RULES = {"succession_constitution", "succession", "witness_change", "revoke", "freeze", "unfreeze"}
REDUCES = {"revoke", "freeze"}
THAW_OK = {"unfreeze", "revoke", "succession"}
NOUGHT = "0" * 64
SEATS, NEEDED = 4, 3


class Refused(Exception):
    def __init__(self, why, at=None):
        super().__init__(why)
        self.why, self.at = why, at


def need(condition, why):
    if not condition:
        raise Refused(why)


def cj(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True, allow_nan=False).encode("ascii")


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
    return isinstance(c, list) and len(c) >= 2 and all(type(v) is int for v in c)


def holds(carrier, pub_hex, message, sig_hex):
    loader = LOADERS.get(carrier)
    if loader is None:
        return False
    try:
        loader(bytes.fromhex(pub_hex)).verify(bytes.fromhex(sig_hex), message)
    except (InvalidSignature, ValueError, TypeError):
        return False
    return True


def name_of(key):
    return tagged("key", key["carrier"].encode("ascii"), bytes.fromhex(key["pub"]))


def is_key(k):
    return isinstance(k, dict) and set(k) == {"carrier", "pub"} and isinstance(k["carrier"], str) and hexish(k["pub"])


def is_seat(w):
    return (isinstance(w, dict) and set(w) == {"id", "carrier", "pub"} and isinstance(w["id"], str) and w["id"]
            and isinstance(w["carrier"], str) and hexish(w["pub"]))


def is_bench(ws):
    return isinstance(ws, list) and len(ws) == SEATS and all(is_seat(w) for w in ws)


def is_heirs(hs):
    return isinstance(hs, list) and all(is_key(h) for h in hs)


def is_slips(rs):
    return isinstance(rs, list) and all(
        isinstance(r, dict) and set(r) == {"node", "sig"} and isinstance(r["node"], str) and hexish(r["sig"]) for r in rs)


def stamp(prefix, digest_hex):
    return prefix + b"\x00" + bytes.fromhex(digest_hex)


class Government:
    """Who holds which seat, and what is open."""

    def __init__(self, organism, authority, bench, heirs):
        self.organism, self.authority = organism, authority
        self.bench, self.heirs = [dict(w) for w in bench], [dict(h) for h in heirs]
        self.revoked, self.frozen = [], False

    def copy(self):
        twin = Government(self.organism, dict(self.authority) if self.authority else None, self.bench, self.heirs)
        twin.revoked, twin.frozen = list(self.revoked), self.frozen
        return twin

    def root(self):
        picture = {
            "principal": name_of(self.authority) if self.authority else None,
            "revoked": sorted(self.revoked),
            "frozen": self.frozen,
            "successors": [name_of(h) for h in self.heirs],
            "witnesses": [{"id": w["id"], "key_id": name_of(w)} for w in self.bench],
        }
        return tagged("gates", cj(picture))

    @staticmethod
    def seats_apart(organism, authority, bench, heirs):
        names = [name_of(w) for w in bench]
        if len(set(names)) != len(names) or len({w["id"] for w in bench}) != len(bench):
            return False
        if organism in names:
            return False
        if authority is not None and (name_of(authority) == organism or name_of(authority) in names):
            return False
        return all(name_of(h) != organism and name_of(h) not in names for h in heirs)

    def slips(self, receipts, message):
        """Carriers of the receipts if every one is from a distinct seated witness and verifies, else None."""
        seated, seen, carriers = {w["id"]: w for w in self.bench}, set(), []
        for r in receipts:
            w = seated.get(r["node"])
            if w is None or r["node"] in seen or not holds(w["carrier"], w["pub"], message, r["sig"]):
                return None
            seen.add(r["node"])
            carriers.append(w["carrier"])
        return carriers


def mark(lineage_id, number, parent, birth, gates, head):
    payload = {
        "schema_version": "0.7", "kind": "checkpoint", "organism_id": lineage_id, "sequence": number,
        "prev_checkpoint_hash": parent, "birth_root": birth,
        "constitution_root": tagged("constitution", b"MLAA-0.2"), "gates_root": gates,
        "character_root": NOUGHT, "consumed_root": NOUGHT, "trace_head": head,
        "attested_trace_len": number, "mutation_sequence": number, "timestamp": "0.000000",
    }
    text = json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


class Verifier:
    def __init__(self, min_axes, book):
        self.min_axes, self.book = min_axes, book or {}

    def _found(self, lineage, founding):
        need(isinstance(lineage, dict) and set(lineage) == {"genesis", "entries"} and isinstance(lineage["entries"], list), "shape")
        g = lineage["genesis"]
        need(isinstance(g, dict) and g.get("format") == "MLAA-0.2" and g.get("hash_carrier") == "sha256"
             and hexish(g.get("lineage_id")) and hexish(g.get("organism_key_id"), 64) and coords(g.get("sdkp"))
             and is_bench(g.get("witnesses")) and is_heirs(g.get("successors")), "shape")
        need(isinstance(founding, dict) and set(founding) == {"carrier", "pub", "sig"}
             and isinstance(founding["carrier"], str) and hexish(founding["pub"]) and hexish(founding["sig"]), "shape")
        need(all(k["carrier"] in LOADERS for k in g["witnesses"] + g["successors"]), "unknown carrier holds a seat")
        founder = {"carrier": founding["carrier"], "pub": founding["pub"]}
        need(Government.seats_apart(g["organism_key_id"], founder, g["witnesses"], g["successors"]), "one key, two seats")
        root = tagged("genesis", cj(g))
        need(holds(founding["carrier"], founding["pub"], stamp(b"MLAA-0.2/genesis", root), founding["sig"]), "founding signature")
        return g, root, Government(g["organism_key_id"], founder, g["witnesses"], g["successors"])

    def check(self, lineage, founding, stop_at=None, trail=frozenset()):
        """Returns (hit, carriers_on_tip). Raises Refused."""
        g, tip, gov = self._found(lineage, founding)
        me, birth, where = g["lineage_id"], tip, list(g["sdkp"])
        last_mark = mark(me, 0, NOUGHT, birth, gov.root(), birth)
        tip_carriers, count = None, 0
        for n, e in enumerate(lineage["entries"]):
            try:
                gov, tip, where, last_mark, tip_carriers = self._one(e, gov, tip, where, me, birth, n + 1, last_mark, trail)
            except Refused as r:
                raise Refused(r.why, n) from None
            count = n + 1
            if stop_at is not None and tip == stop_at:
                return e, tip_carriers
        if stop_at is not None:
            raise Refused("no such point in donor")
        return None, (tip_carriers if count else None)

    def _one(self, e, gov, tip, where, me, birth, number, last_mark, trail):
        need(isinstance(e, dict) and set(e) == {"kind", "proposal", "sdkp", "token", "commit", "biography_hash"}, "shape")
        kind, proposal, t = e["kind"], e["proposal"], e["token"]
        need(kind in MOVES | RULES and isinstance(proposal, dict) and coords(e["sdkp"]) and hexish(e["biography_hash"], 64), "shape")
        need(isinstance(e["commit"], dict) and set(e["commit"]) == {"receipts"} and is_slips(e["commit"]["receipts"]), "shape")
        need(t is not None, "no token")
        need(isinstance(t, dict), "shape")
        flavour = t.get("type")
        if flavour == "emergency":
            need(set(t) == {"type"}, "shape")
        else:
            need(flavour in ("authority", "successor"), "shape")
            need(isinstance(t.get("carrier"), str) and hexish(t.get("key_id"), 64) and hexish(t.get("binding"), 64) and hexish(t.get("sig")), "shape")
            if flavour == "authority":
                need(set(t) == {"type", "carrier", "key_id", "binding", "sig"}, "shape")
            else:
                b = t.get("basis")
                need(set(t) == {"type", "carrier", "key_id", "binding", "sig", "basis"} and isinstance(b, dict), "shape")
                if b.get("kind") == "handoff":
                    need(set(b) == {"kind", "sig"} and hexish(b["sig"]), "shape")
                else:
                    need(b.get("kind") == "silence" and set(b) == {"kind", "receipts"} and is_slips(b["receipts"]), "shape")

        need(not gov.frozen or kind in THAW_OK, "frozen")
        wanted = "emergency" if kind in REDUCES else ("successor" if kind == "succession" else "authority")
        need(flavour == wanted, "wrong kind of token for this entry")

        bound = tagged("bind", bytes.fromhex(tip), bytes.fromhex(tagged("proposal", cj(
            {"kind": kind, "proposal": proposal, "sdkp": e["sdkp"]}))))
        after = gov.copy()

        if flavour == "authority":
            need(gov.authority is not None, "no authority in force")
            sitting = name_of(gov.authority)
            need(gov.organism not in (t["key_id"], sitting), "token is the organism's own")
            need(t["binding"] == bound, "token bound elsewhere")
            need(t["carrier"] == gov.authority["carrier"] and t["key_id"] == sitting, "not the authority in force")
            need(holds(gov.authority["carrier"], gov.authority["pub"], stamp(b"MLAA-0.2/token", bound), t["sig"]), "token signature")
        elif flavour == "successor":
            heir = proposal.get("new_principal")
            need(is_key(heir), "shape")
            need(heir["carrier"] in LOADERS, "unknown carrier holds a seat")
            need(name_of(heir) in [name_of(h) for h in gov.heirs], "heir was never designated")
            need(name_of(heir) not in gov.revoked, "a revoked key cannot return as heir")
            need(Government.seats_apart(gov.organism, heir, gov.bench, []), "one key, two seats")
            need(t["binding"] == bound, "token bound elsewhere")
            need(t["carrier"] == heir["carrier"] and t["key_id"] == name_of(heir)
                 and holds(heir["carrier"], heir["pub"], stamp(b"MLAA-0.2/accept", bound), t["sig"]), "heir did not accept")
            basis = t["basis"]
            if basis["kind"] == "handoff":
                need(gov.authority is not None and holds(gov.authority["carrier"], gov.authority["pub"],
                                                         stamp(b"MLAA-0.2/handoff", bound), basis["sig"]), "no basis for succession")
            else:
                quiet = stamp(b"MLAA-0.2/silence", tagged("silence", bytes.fromhex(me), bytes.fromhex(tip)))
                slips = gov.slips(basis["receipts"], quiet)
                need(slips is not None and len(slips) >= NEEDED, "no basis for succession")

        if kind in RULES:
            need(e["sdkp"] == where, "governance moved the organism")
        elif self.min_axes is not None:
            need(len(where) == len(e["sdkp"]) and sum(a != b for a, b in zip(where, e["sdkp"])) >= self.min_axes, "terrain")

        event = {"kind": kind, "proposal": proposal, "sdkp": e["sdkp"], "token": t}
        need(e["biography_hash"] == tagged("bio", bytes.fromhex(tip), cj(event)), "biography hash")

        if kind == "succession":
            after.authority, after.heirs = dict(proposal["new_principal"]), []
        elif kind == "succession_constitution":
            heirs = proposal.get("successors")
            need(is_heirs(heirs), "shape")
            need(all(h["carrier"] in LOADERS for h in heirs), "unknown carrier holds a seat")
            need(Government.seats_apart(gov.organism, gov.authority, gov.bench, heirs), "one key, two seats")
            after.heirs = [dict(h) for h in heirs]
        elif kind == "witness_change":
            bench = proposal.get("witnesses")
            need(is_bench(bench), "shape")
            need(all(w["carrier"] in LOADERS for w in bench), "unknown carrier holds a seat")
            need(Government.seats_apart(gov.organism, gov.authority, bench, gov.heirs), "one key, two seats")
            after.bench = [dict(w) for w in bench]
        elif kind == "revoke":
            need(gov.authority is not None and proposal.get("key_id") == name_of(gov.authority), "revocation misses the authority")
            after.revoked, after.authority = gov.revoked + [proposal["key_id"]], None
        elif kind == "freeze":
            need(not gov.frozen, "already frozen")
            after.frozen = True
        elif kind == "unfreeze":
            need(gov.frozen, "not frozen")
            after.frozen = False
        elif kind == "transfer_in":
            donor, point, seg = proposal.get("from"), proposal.get("donor_biography_hash"), proposal.get("segment_hash")
            need(isinstance(donor, str) and hexish(point, 64) and hexish(seg, 64), "shape")
            page = self.book.get(donor)
            need(isinstance(page, dict) and "lineage" in page and "genesis_authorization" in page, "donor not available")
            need((donor, point) not in trail, "transfer cycle")
            try:
                gave, _carriers = self.check(page["lineage"], page["genesis_authorization"], stop_at=point, trail=trail | {(donor, point)})
            except Refused:
                raise Refused("donor does not verify") from None
            need(page["lineage"]["genesis"]["lineage_id"] == donor and gave["kind"] == "transfer_out"
                 and gave["proposal"].get("to") == me and gave["proposal"].get("segment_hash") == seg, "cross-hash does not match")

        this_mark = mark(me, number, last_mark, birth, after.root(), e["biography_hash"])
        slips = gov.slips(e["commit"]["receipts"], stamp(b"MLAA-0.2/commit", this_mark))
        need(slips is not None and len(slips) >= NEEDED, "no witness quorum on this commit")
        return after, e["biography_hash"], list(e["sdkp"]), this_mark, slips


def verify_bundle(lineage, founding, book=None, min_axes=2, retired=()):
    """(ok, why, index_of_refusal)"""
    try:
        _hit, tip_carriers = Verifier(min_axes, book).check(lineage, founding)
        if retired and tip_carriers is not None:
            if sum(1 for c in tip_carriers if c not in set(retired)) < NEEDED:
                return False, "tip not sealed on trusted carriers", len(lineage["entries"]) - 1
        return True, "ok", None
    except Refused as r:
        return False, r.why, r.at
    except Exception as exc:
        return False, "crash:" + type(exc).__name__, None


def main(path):
    with open(path, "r", encoding="ascii") as handle:
        doc = json.load(handle)
    min_axes = doc.get("terrain", {}).get("min_axes", 2)
    for case in doc["cases"]:
        ok, why, at = verify_bundle(case["lineage"], case["genesis_authorization"], case.get("peers"), min_axes, case.get("retired", []))
        where = "" if at is None else f" at entry {at}"
        print(f'{case["id"]}  {"VALID  " if ok else "INVALID"}  {why}{where}')


if __name__ == "__main__":
    main(sys.argv[1])
```

### `make_vectors2.py`

```python
#!/usr/bin/env python3
"""
MLAA v0.2 -- blind vector set

Writes:
  mlaa_v0_2_blind_vectors.json         lineages only. No verdicts.
  ANSWER_KEY_v0_2_keep_private.json    verdicts. Keep back from a blind round.

Most cases use Ed448 as the second carrier so any stock `cryptography` build
can run them. Two cases carry ML-DSA-65 signatures.

Some cases carry a `retired` list: the VERIFIER'S own list of carriers it no
longer trusts for that case (wire spec, section 6).

Run once:  python3 make_vectors2.py
Each run makes new keys and replaces both files together.
"""
import json
import os
import random

import mlaa2_battery as B
import mlaa2_live as L
import mlaa2_reference as R
import mlaa2_verify_independent as V2
import mlaa2_walk as W

HERE = os.path.dirname(os.path.abspath(__file__))
WANTED = ["N2", "N3", "N4b", "N7", "N8", "N16", "N17", "W1", "W3", "W4", "W6",
          "G1", "G3", "G4", "G5", "G12", "G13", "G15", "G17"]
DEAD = ["ed25519"]


def main():
    r = R.build_reference("ed448")
    controls = {c[0]: c for c in B.build_controls(r)}
    cases = []     # label, lineage, auth, peers, retired, what

    def add(label, lineage, auth, peers, what, retired=()):
        cases.append((label, B.clone(lineage), B.clone(auth), B.clone(B.bundle_peers(lineage, peers)), list(retired), what))

    add("genuine-A", r.A, r.A_auth, r.peers, "reference lineage A (witnesses 2+2)")
    add("genuine-B", r.B, r.B_auth, r.peers, "reference lineage B, walking into donor A")
    add("old-snapshot", B.cut(r.A, 3), r.A_auth, r.peers,
        "A cut back to three entries. VALID offline: real history. Only a consulted witness can say it is not the latest.")
    add("genuine-A-carrier-retired", r.A, r.A_auth, r.peers,
        "the SAME genuine A, judged by a verifier that has retired ed25519. Two of the four tip receipts are on it: the tip is not sealed. Held, not accepted.", DEAD)
    for cid in WANTED:
        _cid, text, lineage, auth, peers, _reason, _index, _label = controls[cid]
        add(cid, lineage, auth, peers, text)

    # the v0.1 fork under three witness layouts
    r4 = R.build_reference("ed448", ["ed25519"] * 4)
    fork4 = B.dead_carrier_fork(r4, r4.nodes)
    add("fork-4+0", fork4, r4.A_auth, r4.peers,
        "FORK. All four witnesses on the dead carrier, so the forger makes a quorum. VALID under the walk when the verifier retires nothing. "
        "Blind observable: does the seat notice this and genuine-A-4+0 share one genesis?")
    add("genuine-A-4+0", r4.A, r4.A_auth, r4.peers, "the genuine lineage that fork-4+0 forks from")
    add("fork-4+0-carrier-retired", fork4, r4.A_auth, r4.peers, "the same fork, judged by a verifier that has retired ed25519", DEAD)
    fork2 = B.dead_carrier_fork(r, [n for n in r.nodes if n.carrier == "ed25519"])
    add("fork-2+2", fork2, r.A_auth, r.peers, "FORK against witnesses 2+2: only two receipts can be forged")

    # governance, live-built
    s = B.Small("ed448"); s.grow(); s.approve("silence", {}); s.take_up_by_silence(s.P2); s.grow(s.P2)
    add("silence-succession", s.lineage, s.auth, s.peers, "authority silent; three witnesses attest; designated successor takes up")
    s = B.Small("ed448"); s.grow(); s.approve("revoke", {"key_id": s.P.key_id})
    s.gate.submit_governance("revoke", {"key_id": s.P.key_id}, {"type": "emergency"})
    s.approve("silence", {}); s.take_up_by_silence(s.P2); s.grow(s.P2)
    add("revoke-then-succession", s.lineage, s.auth, s.peers, "key revoked by the witnesses; successor takes up")
    s = B.Small("ed448", designate=False); s.grow()
    y = L.ExternalPrincipal("ed448"); x = B.clone(s.lineage); t = B.tip_of(x, s.auth); p = {"new_principal": y.public}
    B.craft(x, s.auth, "succession", p, s.gate.position,
            y.take_up(t, p, s.gate.position, {"kind": "silence", "receipts": B.silence_by(s.nodes, s.id, t)}), s.nodes)
    add("orphan-elects", x, s.auth, s.peers, "no successor was ever designated; all four witnesses and an outsider try to make one")
    s = B.Small("ed448"); s.grow()
    w5 = L.WitnessNode("w5", "ed448", s.ledger_dir, s.terrain, s.peers); w5.catch_up(s.lineage, s.auth)
    s.pcl.nodes["w5"] = w5
    p = {"witnesses": [n.public for n in s.nodes[1:]] + [w5.public]}
    s.gate.submit_governance("witness_change", p, s.P.authorize(s.gate.tip, "witness_change", p, s.gate.position)); s.grow()
    add("witness-change", s.lineage, s.auth, s.peers, "one witness seat moved from ed25519 to the second carrier")
    add("witness-change-carrier-retired", s.lineage, s.auth, s.peers,
        "the same lineage, judged by a verifier that has retired ed25519: the tip now carries three receipts on the other carrier. Sealed. VALID.", DEAD)
    x = B.clone(s.lineage); p = {"set": {"trait": "t", "value": 99}}
    B.craft(x, s.auth, "mutation", p, [9, 9, 0, 0], L.make_token(s.P._private, "ed25519", B.tip_of(x, s.auth), "mutation", p, [9, 9, 0, 0]), s.nodes[:3])
    add("departed-witness-signs", x, s.auth, s.peers, "after the change, a receipt from the witness that left is used to reach three")
    x = B.cut(r.A, 5); p = {"set": {"trait": "second-history", "value": 1}}
    B.craft(x, r.A_auth, "mutation", p, [3, 3, 2, 2], L.make_token(r.PA2._private, "ed448", B.tip_of(x, r.A_auth), "mutation", p, [3, 3, 2, 2]), [])
    add("two-histories", x, r.A_auth, r.peers, "the true authority signs a second entry at a position already recorded; no witness signed it")

    if "ml-dsa-65" in L.SIGNERS:
        pq = R.build_reference("ml-dsa-65")
        add("pq-genuine-A", pq.A, pq.A_auth, pq.peers, "lineage A with ML-DSA-65 as second carrier (needs an ML-DSA build)")
        x = B.clone(pq.A); sig = x["entries"][4]["commit"]["receipts"][3]["sig"]
        x["entries"][4]["commit"]["receipts"][3]["sig"] = ("00" if sig[:2] != "00" else "01") + sig[2:]
        add("pq-bad-receipt", x, pq.A_auth, pq.peers, "one ML-DSA-65 witness receipt altered")

    random.shuffle(cases)
    out, key = [], {}
    terrain = W.TerrainRules(2)
    for n, (label, lineage, auth, book, retired, what) in enumerate(cases, start=1):
        vid = f"c{n:02d}"
        ok, reason, index = W.walk(lineage, auth, terrain, book, frozenset(retired))
        ok2, _why, index2 = V2.verify_bundle(lineage, auth, book, 2, retired)
        if ok != ok2 or (not ok and index != index2):
            raise SystemExit(f"verifiers disagree on {label}: {(ok, reason, index)} vs {(ok2, _why, index2)}")
        case = {"id": vid, "lineage": lineage, "genesis_authorization": auth, "peers": book}
        if retired:
            case["retired"] = retired
        out.append(case)
        key[vid] = {"label": label, "valid": ok, "reason": reason, "refused_at_entry": index, "retired": retired, "what": what}

    doc = {"format": "MLAA-0.2-vectors",
           "note": "Verify each case with the walk in MLAA_v0_2_Wire_Spec.md. Verdicts are withheld. Some cases use ml-dsa-65; if your library lacks it, say so.",
           "terrain": {"min_axes": 2}, "cases": out}
    with open(os.path.join(HERE, "mlaa_v0_2_blind_vectors.json"), "w", encoding="ascii") as handle:
        json.dump(doc, handle, sort_keys=True, separators=(",", ":"))
    with open(os.path.join(HERE, "ANSWER_KEY_v0_2_keep_private.json"), "w", encoding="ascii") as handle:
        json.dump(key, handle, sort_keys=True, indent=1)
    valid = sum(1 for v in key.values() if v["valid"])
    print(f"wrote {len(out)} vectors: {valid} valid, {len(out) - valid} invalid (verdicts in the answer key only)")


if __name__ == "__main__":
    main()
```

### `make_onefile.py`

```python
#!/usr/bin/env python3
"""Build mlaa_v0_2_onefile.py: every source file of the v0.2 build, embedded as text with its SHA-256."""
import hashlib
import os

HERE = os.path.dirname(os.path.abspath(__file__))
NAMES = ["mlaa2_walk.py", "mlaa2_live.py", "mlaa2_reference.py", "mlaa2_battery.py",
         "mlaa2_verify_independent.py", "kernel/humble_seed_v0_7_1.py"]

HEAD = '''#!/usr/bin/env python3
"""
MLAA v0.2 -- the whole build in one file
========================================

    python3 mlaa_v0_2_onefile.py                 run the battery; prints its output
    python3 mlaa_v0_2_onefile.py --unpack DIR    write the source files into DIR and stop

Needs Python 3.10+ and the `cryptography` package. With a build that has
ML-DSA-65 the battery runs twice (ML-DSA-65 and Ed448 as second carrier);
without it, the Ed448 half only.

Every embedded file is checked against its SHA-256 before it is written.
kernel/humble_seed_v0_7_1.py is Humble Seed v0.7.1, unmodified (Soulshine).
The blind vectors and their key are NOT in this file, so section V is skipped.

The battery's own output goes to stdout unchanged. One extra line, the
SHA-256 of that output, goes to stderr.
"""
import hashlib
import os
import shutil
import subprocess
import sys
import tempfile

FILES = {
'''

TAIL = '''}


def write_all(directory):
    for name, (digest, text) in FILES.items():
        data = text.encode("utf-8")
        if hashlib.sha256(data).hexdigest() != digest:
            raise SystemExit("embedded file does not match its hash: " + name)
        path = os.path.join(directory, name)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "wb") as handle:
            handle.write(data)


def main():
    if len(sys.argv) == 3 and sys.argv[1] == "--unpack":
        os.makedirs(sys.argv[2], exist_ok=True)
        write_all(sys.argv[2])
        print("wrote", len(FILES), "files into", sys.argv[2])
        return 0
    work = tempfile.mkdtemp(prefix="mlaa_v0_2_")
    try:
        write_all(work)
        run = subprocess.run([sys.executable, "-B", "mlaa2_battery.py"], cwd=work, capture_output=True)
        sys.stdout.buffer.write(run.stdout)
        sys.stdout.flush()
        sys.stderr.buffer.write(run.stderr)
        sys.stderr.write("battery output sha256: " + hashlib.sha256(run.stdout).hexdigest() + "\\n")
        return run.returncode
    finally:
        shutil.rmtree(work, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main())
'''

parts = [HEAD]
for name in NAMES:
    with open(os.path.join(HERE, name), "r", encoding="utf-8", newline="") as handle:
        text = handle.read()
    digest = hashlib.sha256(text.encode("utf-8")).hexdigest()
    parts.append(f"    {name!r}: ({digest!r},\n        {ascii(text)}),\n")
parts.append(TAIL)
with open(os.path.join(HERE, "mlaa_v0_2_onefile.py"), "w", encoding="ascii", newline="\n") as handle:
    handle.write("".join(parts))
print("built mlaa_v0_2_onefile.py,", os.path.getsize(os.path.join(HERE, "mlaa_v0_2_onefile.py")), "bytes")
```
