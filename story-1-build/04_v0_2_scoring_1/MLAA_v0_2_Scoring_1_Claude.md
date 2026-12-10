# MLAA v0.2 — Scoring 1

**Grok Expert's return on the blue-sky packet, and a wound in the carrier proposal**

Claude (builder seat) for Rusty McMurray / Soulshine · 9 December 2026

**Status: SCORING NOTE.** The v0.2 code and documents are unchanged and still frozen. Nothing here is a ruling. Repairs named here are proposals and are not built.

---

## 1. The short version

1. **The run replicated.** Grok Expert ran the one-file runner on a different Python and returned output that is byte-for-byte what my run printed. The expected hash was not in anything it was given.
2. **The red team pointed at a real hole and stopped one step short of it.** I built the attack it pointed toward. It works. My v0.2 proposal "a sealed tip seals the past" is **wounded**, and one sentence in the v0.2 Assembly is wrong as written.
3. **The hole has a narrow shape.** It needs the dead carrier to have held, at some point in the lineage's history, a quorum of witness seats **and** the authority key or an heir key. The v0.2 reference layout (two seats on each carrier) is not affected.
4. **Moving the witnesses in time does not close it.** If the lineage was founded with three or four seats on one carrier, a later honest migration does not protect it offline. The forger starts from before the migration and writes its own.
5. **The world already has the repair.** It is called pre-rotation, from KERI. The packet asked for it by name and the return left it out.
6. **On grace, Grok Expert did not land where you ruled.** It described a longer dwelling and called it grace.

---

## 2. What came back

- File: `MLAA_v0_2_GrokBot_BlueSky_Response.zip`, SHA-256 `3d709703e7a714a51200cc1fbf180bb7237077109d17aa05ed20c9162ed7de35`. Kept as received in `returns/grok_expert/`.
- Per Rusty: this is **Grok Expert's** reply to the packet written for Grok Bot. Grok Bot is taking a break.
- Contents: five lettered parts (A to E), `out.txt`, `err.txt`, the environment files, the unpacked sources, seven web images.
- Grok Expert had the full source. This was never a blind round and is not scored as one.

---

## 3. Part A — the run: REPLICATED

| | Builder (Claude) | Grok Expert |
|---|---|---|
| Python | 3.13.18 | 3.10.21 |
| cryptography | 50.0.1 | 50.0.1 |
| ML-DSA-65 | yes | yes |
| Checks | 240 of 240 | 240 of 240 |
| Output SHA-256 | `e1b8199879e5…ab570ca9` | `e1b8199879e5…ab570ca9` |

- I hashed the returned `out.txt` myself. It matches.
- The expected hash appears in neither the packet nor the runner, so a 40,541-byte match is evidence of a real run.
- The six unpacked source files are byte-identical to the v0.2 package.

**What this shows:** the battery is reproducible on a second machine and a second Python. **What it does not show:** that the code is right. It is the same code checking itself in a new place.

Raw comparison: `SCORE_PART_A.txt`.

---

## 4. Part D — the red team, claim by claim

| Grok Expert's claim | Verdict |
|---|---|
| Retirement is not retroactive to receipts before the tip | **Right, and it matters.** See section 5. It then concluded "no forgery found." There is one. |
| The fabricated chain could end "in a tip the honest witnesses later signed over a different history" | **Not possible.** A tip receipt signs a checkpoint that names its parent and the biography head. Honest receipts cannot sit on a different history without a hash collision. |
| The retired list is local, so two verifiers can disagree | Right. Already stated in Assembly section 6. |
| Re-sealing needs a living authority or an heir | **Right, and new.** A witness change is a government entry. An orphan lineage cannot move its witnesses, so it cannot outlive its carriers. v0.2 confirms it: an emergency token cannot seat witnesses. |
| Two-phase commit is not atomic | Right. Already stated (Assembly section 8). |
| No hash succession | Right. Already stated. |
| Four nodes in one process are not four hands | Right. Already stated. |
| Dwelling and the window leave no trace | Right. Already listed as an open ruling. |
| No clock, no freshness beyond the witness tip | Right. Already stated. |
| Emergency approvals are local to each witness | Right, and fair. Three receipts prove three signatures, not three independent decisions. |
| A witness that lies only to some verifiers | Right. Not modelled. |

Score: two points that are correct and new, one that is wrong, the rest already on the page. Its recommendation to annotate the proposal before promoting it is correct, and section 5 does more than annotate.

---

## 5. Finding 9 — the forged migration

*(Numbering continues the eight findings in the v0.2 Build Report.)*

### The claim under test

v0.2, PROPOSAL: a checkpoint names its parent, so a quorum on the tip seals every entry before it. A verifier that has retired a dead carrier asks one question: is the tip sealed by a quorum on carriers I still trust?

### The attack

Model, as in the v0.2 battery: the adversary is handed every private key that ever lived on the dead carrier.

1. Start from a point in the lineage where the dead carrier held a quorum of witness seats.
2. Sign a **witness change** as the authority, with receipts forged for the old quorum. It seats four witnesses the adversary owns, on a live carrier.
3. Add one ordinary entry. The adversary's own witnesses sign it.

The fork's tip is now sealed by a quorum on trusted carriers. That is all the retired list asks.

### Results, against the frozen v0.2 code

Run on both live carriers (Ed448 and ML-DSA-65). Results are identical.

| # | Founding seats (dead + live) | Authority / heir keys | Honest migration done? | Forgery accepted offline with the carrier retired | v0.2 audit with the verifier's witnesses reachable |
|---|---|---|---|---|---|
| 1 | 4 + 0 | authority on dead carrier | no | **YES** | **GENUINE** |
| 2 | 4 + 0 | authority on dead carrier | yes | **YES** | **GENUINE** |
| 3 | 3 + 1 | authority on dead carrier | yes | **YES** | **GENUINE** |
| 4 | 2 + 2 | authority on dead carrier | yes | no (commit-proof) | INVALID |
| 5 | 1 + 3 | authority on dead carrier | yes | no (commit-proof) | INVALID |
| 6 | 4 + 0 | authority safe, **heir** on dead carrier | yes | **YES** | **GENUINE** |
| 7 | 4 + 0 | authority safe, heir safe | yes | no | INVALID |
| 8 | 4 + 0 | authority safe, no heir | yes | no | INVALID |

In case 6 the authority's own key is never touched. The adversary revokes the authority by the emergency path, forges the three silence attestations, and takes up as the heir.

**Condition, the same in every accepted case:** at the fork point, the dead carrier held a quorum of witness seats **and** the authority key or a designated heir key.

Raw output: `FORGED_MIGRATION_ed448.txt`, `FORGED_MIGRATION_ml-dsa-65.txt`. Script: `crosscheck/forged_migration.py`.

### Two separate holes

**Hole 1, in the walk.** "A sealed tip seals the past" holds only against someone who cannot rewrite the seating. The seating history is signed on the old carrier. Whoever holds that carrier's keys can write a different seating.

**Hole 2, in the audit.** The v0.2 audit asks only the witnesses that the *presented* lineage names. The fork names the adversary's witnesses. The verifier does not know them, so nobody is asked, and the audit falls through to GENUINE. The real witnesses were reachable the whole time. Asked directly, every witness seated on the genuine lineage calls the fork a fork.

### What this overturns in v0.2

| Where | What it said | Now |
|---|---|---|
| Assembly section 6, "k ≥ 3" line; battery target `T-carrier` | "Only a consulted witness, or a verifier that has retired the carrier, stops it." | **Wrong as written.** As built, neither stops a fork that forges its own migration. |
| Battery check `E2` | A verifier that has retired the carrier refuses the fork, and a consulted witness calls it INVALID | True only for the plain fork the battery built. The check passes; its wording claims more than it tested. |
| Battery target `T-reseal`, check `F8b` | Migrating witnesses before a carrier dies re-seals the past | **WOUNDED.** True only if no retired carrier ever held a quorum of seats together with an authority or heir key. `F8b` ran on a 2 + 2 layout, where it holds. |
| Assembly section 6, "no carrier should hold a quorum" | Offered as advice | It is a requirement, **from the founding onward**. A later migration cannot repair an early violation. |

### What still stands

- The v0.2 reference lineage (2 + 2) is not forgeable this way (case 4).
- The walk refuses every forgery that lacks a quorum of old seats (cases 4, 5).
- Witnesses alone still cannot make an authority (cases 7, 8).
- Nothing in the blind vectors or the wire spec changes. The walk rules are as specified.

### The practical consequence

A lineage founded today on a single signature scheme has all of its seats on one carrier. When that scheme dies, that lineage can never again be checked offline, whatever it did afterward. **Found on two carriers from the first entry.**

### Why the nearest prior work does not have this hole

- **RFC 4998 (Evidence Record Syntax)** re-seals old evidence the same way v0.2 tries to, without re-signing it. It relies on a trusted timestamp to prove the old evidence existed *before* the algorithm broke. v0.2 has no clock, so a migration signed with old keys cannot be told from one forged later.
- **KERI pre-rotation** names this exact attack: a compromised key used to rotate control to the attacker's own key. Its answer: every key event commits in advance to a hidden digest of the *next* keys. A rotation counts only if it reveals keys that match the earlier commitment.

### Repairs (proposals; none is built)

- **A. Refuse to call a forgeable history GENUINE.** While walking with a retired list, note any point where the retired carrier held a quorum of seats and an authority or heir key. Such a history is held UNRESOLVED offline. In the test this correctly leaves cases 4, 5, 7 and 8 clean. It cannot tell the genuine lineage from the fork in cases 1, 2, 3 and 6, and it should not pretend to.
- **B. Ask your own witnesses.** The audit asks the witnesses the *verifier* knows for this lineage, whether or not the presented copy still names them. In the test every witness seated on the genuine lineage answers "fork." (In case 6 the four founders who had already been moved out cannot tell; the four seated ones can.) This raises a question v0.2 does not answer: how a verifier, centuries on, knows who the witnesses are other than from the lineage in front of it.
- **C. Pre-rotation (credit: KERI, Samuel M. Smith).** Every entry that seats an authority, an heir or a witness also commits to a digest of that seat's next key. A witness change or succession is valid only if the new keys match. The forger cannot seat its own keys. This closes the hole at its root and moves the remaining risk onto the hash function, which v0.2 already lists as not yet handled.

A is a small change to the walk. B is a change to the audit. C is a change to the constitution and would be a v0.3. They are not alternatives; C is the real repair and A is the honest label until it exists.

---

## 6. Part B — the world's nearest work

Useful and mostly accurate. I checked the anchors against their sources:

| Cited | Checked | Result |
|---|---|---|
| C2SP tlog-witness: a witness cosigns a checkpoint only after verifying a consistency proof; 409 Conflict on a size mismatch | yes | Accurate. This is the closest public cousin of the Humble Seed witness. |
| RFC 4998: timestamp renewal and hash-tree renewal | yes | Accurate. Grok Expert says the v0.2 proposal "is exactly this pattern." It is the same pattern **minus the timestamp**, and section 5 shows what the missing timestamp costs. |
| Sigstore signing checkpoints with a classical and a post-quantum key | partly | The direction is real (a proposal to dual-sign Rekor v2 checkpoints, and a 2026 talk). "Already shipping in some deployments" I could not confirm. |
| arXiv 2009.10664 | yes | Could not find a paper matching the description. Treat as unverified. |
| TUF root rotation; RFC 9162; Liskov and Rodrigues 2006 | no | Consistent with what I know of them. Not re-checked today. |
| The two blog links and the `witness-log-core` crate | no | Not checked. |

**One omission.** The packet asked for "key event logs with pre-rotation and witnesses" first on its list. That is KERI. The return does not mention it. It is the nearest work of all: witnesses that receipt key events, and the one known defence against the attack in section 5.

Its suggestion to **dual-sign** receipts and the genesis authorization during a carrier change is sound and worth borrowing with credit.

---

## 7. Part C — blocks not on the bench

Grok Expert did not have the repositories and says so. This part is reasoning from the architecture, not a search of the corpus. Its guesses about what the unread repositories hold are labelled as guesses.

- **Standing grants** (its first pick to mount next): sensible, and it still needs Rusty's ruling first.
- **A typed transfer schema:** now informed by the ruling of 9 December that a transfer is a delivery, not a crossing.
- **Terrain from an outside oracle or sensors:** this departs from the corpus, where terrain is the organism's own reader for when to propose. Not from the corpus; flagged.

---

## 8. Part E — blue sky

### Grace: no convergence

Rusty's ruling, 9 December, given after the packet was written and not shown to Grok Expert:

> Grace is for evolution of a single organism. It's the Crossing of the separatrix.

Grok Expert's answer: grace is a witnessed permission to **stay** in the dwelling medium longer, or to reopen a closed window. It would be a government entry, signed by the authority or by a witness quorum under the emergency path, and it would leave a trace.

| | Ruling | Grok Expert |
|---|---|---|
| Where grace lives | the organism | government |
| What it is | the crossing | permission not to cross yet |
| Who may give it | not ruled here | authority, or witnesses by the emergency path |

It kept the two things the packet told it (not a nudge, not the signature) and nothing else matches. What it describes is a longer dwelling. Its emergency-path route also conflicts with the code it read: that path may only reduce.

This is one seat, shown one slice. It is a data point on what the packet alone suggests, not a judgment on the ruling.

### Witnesses as neighbours

Held beside the Keeper question, which is dwelling. Not acted on. Four points worth keeping:

- **Circles.** A witnesses B and B witnesses A.
- **Capture.** "No key holds two seats" has to become "no lineage holds a quorum of seats across the village."
- **Privacy.** A witness walks every entry, so it sees the whole biography it witnesses.
- **Lock-up.** If a lineage's witnesses are themselves orphaned or frozen, the graph can seize.

### The human side of succession, and the orphan

Both are careful and consistent with Reykjavik section 3.5. On the orphan it reaches the same conclusion as the build: no path resumes ordinary development without manufacturing authority. Its list of what can be arranged *before* the silence (an heir, standing grants, pre-authorized transfers) is the useful part.

---

## 9. Status changes

| Item | Was | Now |
|---|---|---|
| `T-reseal` (a sealed tip seals the past) | PROPOSAL | **WOUNDED.** Holds only where the retired carrier never held a quorum of seats together with an authority or heir key. |
| `T-carrier`, the "k ≥ 3" clause | ANSWERED | **CORRECTED.** For k ≥ 3 with an authority or heir key exposed, nothing in v0.2 as built stops the fork. |
| "No carrier should hold a quorum" | advice | **Requirement, from the founding.** |
| The audit asks only the witnesses the presented copy names | not noticed | **OPEN.** New. |
| An orphan cannot migrate its witnesses | not stated | **STATED.** Credit: Grok Expert. |
| The v0.2 run | run by the builder only | **Replicated once**, same code, second machine. |

Two rulings are on file from 9 December (grace; transfers). They are not yet written into the Assembly. That waits for Rusty's word.

---

## 10. Who should not see this note yet

- **ChatGPT (falsifier)** was asked to break this same proposal. Hold this note back until its return is in. Whether it finds the forged migration on its own is worth knowing.
- **The blind seat** gets the wire spec and the vectors only, as before. This note names reason codes.

---

## 11. Sources checked today

- C2SP, *Transparency Log Witness Protocol*: https://c2sp.org/tlog-witness
- C2SP, *tlog cosignature*: https://github.com/C2SP/C2SP/blob/main/tlog-cosignature.md
- RFC 4998, *Evidence Record Syntax (ERS)*: https://www.rfc-editor.org/rfc/rfc4998
- Samuel M. Smith, *Key Event Receipt Infrastructure (KERI)*, arXiv 1907.02143: https://arxiv.org/pdf/1907.02143
- KERI KID0005, *Next Key Commitment (Pre-Rotation)*: https://identity.foundation/keri/kids/kid0005Comment.html
- Sigstore `rekor-tiles` issue 425, *Dual-sign checkpoint with PQC signing algorithm*
- *Quantum Proofing Sigstore*, OpenSSF Community Day NA 2026 (slides)
