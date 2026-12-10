# MLAA v0.2 — Scoring 2

**The third-party blind seat's return**

Claude (builder seat) for Rusty McMurray / Soulshine · 9 December 2026

**Status: SCORING NOTE.** The v0.2 code and documents are unchanged and still frozen. Nothing here is a ruling. Repairs named here are proposals and are not built.

---

## 1. The short version

1. **36 of 36.** The blind seat matched the private key on every verdict and on every refusing entry.
2. **It is independent.** It reused none of my 22 internal reason labels, it words every refusal its own way, and it reached two refusals by a different check than mine. This is the first independent agreement v0.2 has.
3. **Its verifier holds up on material it never saw.** Fresh vectors with new keys: 36 of 36. Every single-value tamper of the reference lineages: 264 of 264, same verdict and same refusing entry as my walk.
4. **Its verifier accepts the forged migration too.** It was written from the wire spec alone, and it accepts the same forgeries in the same cases as my walk. So the hole found in Scoring 1 is in the **specification**, not an accident of my code.
5. **Its written analysis is the best critique v0.2 has received.** I tested its claims with real keys. Six are confirmed, one is wrong, and one shows a sentence in my Assembly claims more than the walk checks.
6. **Four new questions for Rusty**, listed in section 7.

---

## 2. What came back

| File as received | SHA-256 |
|---|---|
| `Metamlaa_v0_2_work.zip` | `0d4a053902038fada2866725fbe7991063cb1cd4fb6e8e586b976634f9f7cc82` |
| `Metamlaa_verifier.py` | `629798f1682646b67304f5f3397600d99c6007426cb0858ac33c228cb99030eb` |
| `Metaraw_output.txt` | `8b095ed0b0ccce0ff54b22dad71052027dc957dae2c5499f92bb2cd1be9fdee5` |

- The zip holds the verifier, the raw output, `verdicts.txt` and `ANALYSIS.md`. The two loose files are byte-identical to the copies in the zip.
- The hashes it printed for the vectors file and the spec file match the files I sent.
- All three are kept as received in `returns/blind_seat/`.

---

## 3. The blind round

### Score

| | Result |
|---|---|
| Verdict matches the private key | **36 / 36** |
| Verdict and refusing entry match | **36 / 36** |
| My hyphenated internal reason labels found anywhere in its output, source or analysis | **0 of 22** |

Full table: `SCORE_BLIND_3.txt` (holds the private key's reasons; keep it back).

### Why I score it independent

- **Its own words.** Where my walk says a short label, it writes a sentence of its own for every refusal.
- **A different route to the same entry, twice.** In c06 and c29 it refuses at the same entry as my walk, on a different check. A copy would not do that.
- **A different route to ML-DSA.** It verified ML-DSA-65 through the OpenSSL command line, building the key encoding itself. My code goes through Python `cryptography`. Both rest on OpenSSL, so this is a second build and a second interface, not a second implementation of the scheme. They agreed on all 20 checks.
- **It disclosed two bugs in its own first run** and how it caught them.

### One caution on method

It caught those two bugs because the vector set is built in near-duplicate pairs, and a pair that did not split told it something was wrong. That is honest work and it is disclosed. It also means the pairing leaks a little: a blind seat can calibrate against the shape of the set without ever seeing the key. The checks in the next section were run to see whether the finished verifier depends on that. It does not.

---

## 4. Its verifier, run here

All runs isolated, on files it has never seen unless stated. Scripts are in `crosscheck/`.

| Test | Result |
|---|---|
| Re-run on the 36 vectors, as returned | 34 of 36 reproduce. The two that differ are the ML-DSA cases: the `openssl` command on this machine is 3.0.13 and has no ML-DSA. |
| Same, with only the ML-DSA primitive swapped for Python `cryptography` | **36 of 36.** Raw output identical to the return apart from the fresh nonce. |
| **Fresh vectors**, regenerated here with new keys | **36 of 36**, verdict and refusing entry. |
| **Tamper sweep**: change one value anywhere in reference lineages A and B | 264 tampers. Refused by my walk: 264. Refused by the blind verifier: 264. **Same refusing entry on all 264.** |
| Both second carriers (Ed448, ML-DSA-65) | Identical results. |

A small note on its verifier: where its ML-DSA engine is missing, it reports a genuine lineage as INVALID with "commit receipts do not hold." That fails closed, which is the safe direction, but the wording blames the lineage for a gap in the verifier's own machine.

Raw output: `THIRD_VERIFIER_ed448.txt`, `THIRD_VERIFIER_ml-dsa-65.txt`, `FRESH_VECTORS_SCORE.txt`, `rerun/`.

---

## 5. The forged migration is in the specification

Scoring 1 found that a holder of a dead carrier's keys can forge a witness change and present a fork whose tip is sealed on trusted carriers. I showed the same forks to the blind verifier, with the dead carrier retired.

| Founding seats (dead + live) | Keys on the dead carrier | My walk | Blind verifier |
|---|---|---|---|
| 4 + 0 | authority | ACCEPTS the forgery | ACCEPTS the forgery |
| 3 + 1 | authority | ACCEPTS | ACCEPTS |
| 2 + 2 | authority | refuses | refuses |
| 4 + 0 | heir only | ACCEPTS | ACCEPTS |
| 4 + 0 | neither | refuses | refuses |

Two implementations, one written without sight of the other, accept the same forgery. The rule itself is at fault.

The blind seat also pointed at this surface on its own, from the spec alone. Its analysis says the retired check looks only at the last entry and "ignores token signatures, genesis signatures, and silence receipts on retired carriers." Those are the two halves of the condition found in Scoring 1: old seats, and old authority or heir keys. **Two seats have now pointed at the same place independently.** Neither built the forgery.

---

## 6. Its analysis, claim by claim

Each probe was built with real keys and shown to both verifiers. They agreed on every probe.

| # | Its claim | Tested | Verdict |
|---|---|---|---|
| 1 | **No double-transfer prevention.** Nothing records that a delivery was claimed. | P1: the same recipient claims the same delivery a second time. The live gate and all four witnesses accept. Both verifiers call it VALID. | **CONFIRMED.** |
| 2 | ...and it "can be claimed by more than one recipient." | P2: a third lineage claims the delivery addressed to B. Both verifiers refuse. | **WRONG.** The delivery names its recipient and that is checked. Only the named recipient can claim, but it can claim repeatedly. |
| 3 | **The organism key never signs.** It is a claimed identifier, not an authenticated one. | By reading the wire format and both verifiers. | **CONFIRMED, and it corrects my Assembly.** See below. |
| 4 | **Emergency tokens carry no authentication.** Revoke and freeze are gated by witnesses, not by the authority. | P10: the authority in force signs a freeze of its own lineage, with all four witnesses. Both verifiers refuse it. | **CONFIRMED.** In v0.2 an authority cannot freeze or revoke on its own signature at all. Only three witnesses can. |
| 5 | **Silence does not bind the proposal.** The same silence receipts could serve a different heir. | P8: one set of three silence receipts, two different named heirs. Both successions walk. | **CONFIRMED, low severity.** The commit receipts on the same entry do name the heir, and they come from the same witnesses. |
| 6 | **Succession does not revoke the old authority.** | P7: the founder hands over, is named heir by its successor, and is handed back. Both verifiers call it VALID. | **CONFIRMED.** It takes a deliberate act by the new authority. Whether it should be possible is a ruling. |
| 7 | **Frozen plus revoked can deadlock.** | P9: frozen, authority revoked, no heir. The old authority cannot unfreeze; an unnamed key cannot take up. | **CONFIRMED.** This is the orphan, reached by a second road. The spec should name it. |
| 8 | **Retired carriers are checked only on the last entry.** | Section 5. | **CONFIRMED**, and already wounded in Scoring 1. |
| 9 | Checkpoint placeholders attest to nothing. | By reading. | True. v0.2 zeroes two fields of the Humble Seed checkpoint to keep its format unchanged. See claim 1: one of them is the consumed root. |
| 10 | Position is only a difference count. | By reading. | True, and already stated: terrain has no security weight in v0.2. |
| 11 | Witness-change timing is easy to get wrong. | By reading the spec. | **Fair.** The spec leaves it to be inferred from two sections. One sentence fixes it. |
| 12 | Proposal shapes are not pinned down. | P4: an unlisted key in a proposal, honestly signed. Both verifiers accept. | **Fair.** Both read it the same way; the spec should say so. |

Also checked, to compare the two readings where the spec is thin:

- **An exchange in both directions** (B delivers to A after taking from A): accepted by both. The two verifiers chose the same cycle rule independently.
- **Upper-case hex** in a receipt signature or the genesis authorization: refused by both.
- `recipient_tip` in a `transfer_out` is checked by neither. It is a field that binds nothing.

### What claim 3 corrects

The v0.2 Assembly lists **"C1 Propose ≠ authorize"** among the invariants *checked by the walk*. What the walk checks is narrower: the key that authorizes is not the key the genesis names as the organism's. Nothing in the record shows that the organism made the proposal. An authority could write both sides and the walk would pass it.

The live gate does make the organism propose through dwelling, but that leaves no trace in an entry. So C1, as the walk sees it, is "the authorizer is not the organism." The other half belongs with the things v0.2 says are true but outside what a walk can see.

### What claim 1 points to

The Humble Seed checkpoint already has a `consumed_root`. v0.2 sets it to zeros. The block for "this was already used" exists in the kernel and was left unmounted. That is an assembly gap, not a missing idea.

---

## 7. Questions this raises for Rusty

Added to the nine in the Assembly (two of which are ruled). None blocks anything today.

1. **May a delivery be claimed more than once?** You ruled a transfer is a delivery of material, like an inheritance. As built, the named recipient can take the same delivery in again and again.
2. **Should the organism leave its own mark on what it proposes?** Today the record cannot show that a proposal came from the organism.
3. **May an authority reduce itself on its own word?** Today it cannot freeze or revoke itself; it has to go through three witnesses.
4. **May a former authority return?** Today it can, if its successor names it heir and hands back.

---

## 8. Status changes

| Item | Was | Now |
|---|---|---|
| v0.2 walk rules | run by the builder; replicated once on the same code | **Agreed by an independent verifier written from the spec alone**: 36 / 36 blind, 36 / 36 on fresh vectors, 264 / 264 tampers at the same entry. |
| `T-reseal` (a sealed tip seals the past) | WOUNDED (Scoring 1) | **WOUNDED, and shown to be a fault of the specification.** |
| C1 "Propose ≠ authorize", listed as checked by the walk | stated | **CORRECTED.** The walk checks only that the authorizer is not the organism's named key. |
| A delivery can be claimed repeatedly by its recipient | not noticed | **OPEN.** New. Credit: the blind seat. |
| An authority cannot reduce itself | builder's choice, not flagged | **OPEN.** Needs a ruling. Credit: the blind seat. |
| Silence receipts do not name the heir | not noticed | **NOTED**, low severity. Credit: the blind seat. |
| Frozen, revoked, no heir | covered by the orphan | **NAMED** as a second road to it. |
| Wire spec: witness-change timing; proposal shapes | implicit | **To be stated** in the next spec. |

What agreement does and does not show: two verifiers now agree on what the rules say. Neither agreement nor 264 refused tampers says the rules are the right ones. Section 5 is the proof of that.

---

## 9. For the next blind set

- Break up the near-duplicate pairs, or add unpaired cases, so the shape of the set tells a blind seat less.
- Add vectors for the surfaces this round found untested: a repeated claim of one delivery; a two-way exchange; one set of silence receipts with two heirs; a forged migration.
- Name ML-DSA support as a requirement of the verifier's machine, and ask a seat to say plainly when it could not check a carrier.

---

## 10. Who should not see this note yet

- **ChatGPT (falsifier)**: its return is still out. This note and Scoring 1 both describe the forged migration it was asked to find.
- **Any new blind seat**: this note names reason codes and outcomes.
- The blind seat that returned is no longer blind for v0.2. Whether it gets a second, open round is Rusty's call.
