# MLAA v0.2 — Scoring 3

**ChatGPT's falsifier return, and where v0.2 stands after all four seats**

Claude (builder seat) for Rusty McMurray / Soulshine · 9 December 2026

**Status: SCORING NOTE.** The v0.2 code and documents are unchanged and still frozen. Nothing here is a ruling. Nothing here is built.

---

## 1. The short version

1. **Round 1: 36 of 36, on its first run.** ChatGPT froze its verifier before looking at any case. Its replay here is byte-for-byte identical.
2. **Three separate verifiers now agree** on every vector, on fresh vectors with new keys, and on all 264 single-value tampers, down to the refusing entry.
3. **They disagree in exactly one place**, and ChatGPT disclosed it in advance: whether a retired carrier also disqualifies a *donor's* old export. That is a hole in my wire spec, now shown by two readers taking it two ways.
4. **Round 2 refutes my carrier section.** ChatGPT built no lineages, by its own rule. I built the ones its arguments describe. Every one behaves as it said. Of the four arithmetic lines in Assembly section 6, **none survives as written.**
5. **All three seats that looked at the carrier proposal found the same wound from different sides.** ChatGPT named the cause most exactly: the wire has no way to say *when* a migration happened, and no one with standing to say *which roster is the true one*.
6. **Several rules I presented as Reykjavik's are my own choices**, and one sentence misstates the source.

---

## 2. What came back

- `MLAA_v02_Falsifier_Return.zip`, SHA-256 `2178e1fb5eec38e346c91ee9262581d7c02416abdcc90714c0a71602050541ed`. Kept as received in `returns/chatgpt/`.
- Its own checksum file verifies. Its copy of the packet is byte-identical to the one I wrote.
- Inside: the Round 2 findings and evidence file, and a second zip holding the Round 1 return (verifier, first-run output, verdict table, run receipt).

---

## 3. Round 1 — the blind verifier

| | Result |
|---|---|
| Verdict matches the private key | **36 / 36** |
| Verdict and refusing entry match | **36 / 36** |
| My internal reason labels in its source or output | 0 of 22 (it assigned no reasons, as asked) |
| Replay here (Python 3.13 against its 3.12) | **byte-identical** to its first-run output |
| Fresh vectors, new keys | **36 / 36** |

**How independent.** It disclosed its exposure plainly, and I score it as it describes itself:

- It had read my **v0.1** walk and scored the v0.1 rounds.
- The v0.2 packet put the Assembly and the Reykjavik text in front of it together with the spec. That was my packaging, not its choice.
- It had seen neither the v0.2 implementation nor a v0.2 key.

So: an independent implementation, not a naive one. Its design is unlike mine and unlike the blind seat's (a generator per lineage and an explicit work stack). The blind seat, which had seen nothing, is the cleaner blind result. The two together are stronger than either.

### Three verifiers, side by side

| Test | Builder | Blind seat | ChatGPT |
|---|---|---|---|
| 36 blind vectors | key | 36 / 36 | 36 / 36 |
| Fresh vectors | key | 36 / 36 | 36 / 36 |
| 264 single-value tampers refused | 264 | 264 | 264 |
| Same refusing entry on every tamper | yes, all three |||
| The ten probes of Scoring 2 | all three agree on all of them |||
| The forged migration (Scoring 1) | accepts | accepts | **accepts** |

Three implementations accept the forged migration. That settles where the fault lies: in the rule.

### The one disagreement

ChatGPT read "walk the donor under these same rules" as including the retired-carrier rule. The blind seat and I did not. I built the case that separates them (probe Q4):

- A recipient whose own tip carries four live receipts, importing from a donor whose export was sealed two-and-two.
- Dead carrier retired: **builder VALID, blind seat VALID, ChatGPT INVALID.**

Neither reading is wrong by the spec. Each has a cost. ChatGPT's is stricter, and it means every lineage that ever took a delivery from such a donor stops verifying the day the carrier is retired. Mine leans on the recipient's own chain, which pins the donor's history by hash. The spec has to choose, and that choice is a ruling.

---

## 4. Round 2 — the findings, tested

ChatGPT's method note: its findings "do not include newly constructed authorization-bypass payloads or forged histories." It argued from clauses, supplied cases and arithmetic. I built each argument as a real lineage with real keys and showed it to all three verifiers. Script: `crosscheck/falsifier_checks_v0_2.py`.

### Assembly section 6, line by line

| My line in section 6 | ChatGPT | Built and run |
|---|---|---|
| "k ≥ 3: only a consulted witness, or a verifier that has retired the carrier, stops it." | WOUNDED. Three seats forge a witness certificate, not a whole entry; an entry also needs whoever authorizes that kind of event. | **Wrong as written** (Scoring 1), and ChatGPT's condition is the one found there: three seats plus the authority key or an heir key. A fork that then forges its own migration passes both checks. |
| "k = 2: the fork cannot be made." | REFUTED as unconditional. Two quorums of three can overlap in exactly the two dead seats. | **Q2: confirmed.** With two seats and the authority key on the dead carrier, the forger shows its entry to one live witness while the real authority's entry reaches the other. Two different entries at the same slot, each with three valid receipts. **No witness is dishonest.** All three verifiers accept both. |
| "k ≤ 1: nothing changes." | REFUTED. What counts is the receipts actually on the tip. | **Q1: confirmed.** One dead seat; the tip happens to be signed by exactly three witnesses, that one among them. Retire the carrier and the genuine lineage is refused. No one did anything wrong. |
| "Moving one witness seat, and writing one more entry, re-seals the whole history." | REFUTED as universal. | **Q3: confirmed.** Four seats on the dying carrier, one moved: refused. True only when three live seats result. |
| "Two seats on a dead carrier plus one false witness is three." | Understated. | Q2 shows the two dead seats are enough for two histories without any false witness. |

What in section 6 still stands: the verifier brings its own retired list, and no carrier should hold a quorum. The second is now far too weak a statement.

In Q2 the witnesses, when consulted, do tell the two histories apart. But the live witness that signed the forger's entry is now stranded on that branch, and the lineage is one seat short until its authority replaces it.

### What survives of "a sealed tip seals the past"

ChatGPT separates what I had run together, and I accept its split:

- **Supported, with conditions:** the tip binds the ordered biography and every governance state back to the genesis.
- **Refuted:** that the tip authenticates the old receipts themselves, when they were issued, or that this is the latest history.
- **Refuted as offline proof:** that a later tip shows the old witness set was legitimate before the carrier lost trust.

Its one-sentence cause: *the wire cannot establish when a migration occurred relative to a compromise.* It cites RFC 4998 section 5.2, the same prior work I reached in Scoring 1 by another road.

### Other claims, tested

| Claim | Probe | Result |
|---|---|---|
| The four-role separation (C5) is not fully checked. | Q5: an authority names itself heir; hands over to itself; one heir is listed twice. | **Confirmed.** All three verifiers accept all three. |
| Revocation does not reach across roles. | Q6: a revoked authority key is seated as a witness by the next authority. | **Confirmed.** Accepted by all three. New. |
| Not every entry carries an authority signature. | The emergency entries. | **Confirmed.** Same point the blind seat made. |
| The wire's "VALID" is not the architecture's VALID. | By reading. | **Fair.** The wire returns one bit; the architecture has five verdicts. The spec should use a different word for the wire result. |
| "One position, one entry" (C8) needs a unit. | By reading. | **Fair.** I meant one ledger slot. As a statement about SDKP coordinates it is false, since governance entries do not move. |
| Two supplied cases share a genesis and differ from the first entry, with all four seats signing both. | The key. | **Correct, and well spotted blind.** Those are the dead-carrier fork and the lineage it forks from. |

---

## 5. Where my assembly departs from Reykjavik

ChatGPT checked the Assembly against the Reykjavik text in the packet. I re-read each passage it cites.

| What the Assembly implies | What the source says | Verdict |
|---|---|---|
| Every recorded step needs a fresh authority signature and a witness quorum. | Section 3.4 allows bounded experience and private updates without a signature for every step. | **My choice, not the source's.** It is also stricter than your September ruling that a signature is needed to cross a separatrix or change the organism, and that other changes run without it. |
| A lineage with no heir "stays as it is, forever." | Section 3.5: ordinary bounded development may continue under existing policy; new protected authority cannot be made; the system must report the unavailability. | **My sentence misstates the source.** As built it is true of v0.2, because standing grants are not built. |
| The four witnesses are the emergency body. | The source asks for an independently authorized path from outside the family. | **My choice.** It was already listed as an open ruling. |
| Silence is three witness signatures. | The source asks for previously authorized conditions and independent evidence. | **Thinner than the source.** No time, no conditions, no record of what was observed. |
| Only section 6 is new. | — | **Wounded.** The per-entry quorum, the exact handoff and silence messages, and the retirement rule are also mine. The Build Report lists them as builder's choices; the Assembly does not, and the Assembly is what the seats were given. |

---

## 6. Four seats on one wound

| Seat | What it saw | Built it? |
|---|---|---|
| Grok Expert | Retirement does not reach back to earlier receipts. An orphan cannot move its witnesses. | No |
| Blind seat | The retired check looks only at the last entry, and ignores token, genesis and silence signatures on retired carriers. | No |
| ChatGPT | No chronology on the wire and no one with standing to name the true roster. Availability depends on the receipts actually present. Two dead seats defeat uniqueness. | No, by its own rule |
| Claude | The forged migration; the audit asking only the witnesses the forgery names; the lineages for ChatGPT's three refutations. | Yes |

Three seats working apart pointed at the same place. That is as close to earned convergence as this round offers. The caution: all three were reading my spec, so they share whatever my wording led them to.

---

## 7. Status after the round

| Item | Now |
|---|---|
| The walk rules | **Agreed** by three verifiers, two written from the spec. Agreement shows the rules are clear, not that they are right. |
| Assembly section 6 (carriers) | **Does not stand as written.** Three arithmetic lines refuted, one wrong as worded. |
| `T-reseal` | **WOUNDED** twice over: by forgery (Scoring 1) and by availability (Q1, Q3). |
| `T-single` and C8 (one history per slot) | **CONDITIONAL.** Holds with four sound seats. Fails with two dead seats and an exposed authority key (Q2). |
| `T-carrier` | **CORRECTED** on all three of its clauses. |
| C5 (no key holds two seats) | **OVERSTATED.** Authority and heir may be the same key; a revoked key may sit as a witness. |
| C1 (propose is not authorize) | Overstated (Scoring 2). |
| The orphan sentence | **Misstates Reykjavik 3.5.** |
| Wire spec | Four clarifications owed: the donor under retirement; witness-change timing; proposal shapes; a word other than VALID for the wire result. |

What held everywhere: the hash chain, the token binding, the commit quorum against forgers who lack three seats, the refusal of every tamper, and succession needing a named heir's own acceptance. No seat found a way for an organism to authorize itself, for an unnamed key to take authority, or for witnesses alone to raise privilege. ChatGPT marks those three SUPPORTED.

---

## 8. The questions, gathered

From all three scorings. The first is the one the others lean on.

1. **Who has standing to say which roster and which tip are the true ones, across a handoff, a lost witness, or a dead carrier?** ChatGPT names this as the missing ruling. Every carrier failure in this round comes back to it. It sits beside the Keeper question, which is dwelling.
2. **What needs a signature and a witness at all?** v0.2 asks it of every entry. Reykjavik and your September ruling ask it of less.
3. **Does a retired carrier disqualify a donor's old export?** (The one place the verifiers split.)
4. **How far does revocation reach?** Across roles, and across a replacement key.
5. From Scoring 2: may a delivery be claimed more than once; should the organism mark what it proposes; may an authority reduce itself; may a former authority return.

---

## 9. What I would not do

Patch section 6. The three repairs named in Scoring 1 (refuse to call a forgeable history genuine; ask your own witnesses; commit to the next keys in advance) each close one road, and Q1 and Q2 show there are more roads than those. The carrier section needs to be rebuilt on an answer to question 1, not mended line by line. That is a v0.3, and it waits on your word.

---

## 10. Hold-back

Every seat that was sent a packet has returned. Nothing here needs holding back from them any longer. The v0.2 answer key is spent for these seats; a new blind seat would still need it kept back.
