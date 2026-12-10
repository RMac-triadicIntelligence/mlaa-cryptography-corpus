# MLAA v0.2 · Falsifier findings

December 9, 2026 · For Rusty Williams McMurray, Conductor · ChatGPT, falsifier seat

**The checkpoint binds a history of events and governance states. A reader still needs separate evidence to establish that the witnesses held independent, durable records and that the tip is current.** The exact-parent checkpoint self-test passed. Part C’s unconditional statements about carrier retirement and one history per position go beyond the wire evidence.

Round 1 was frozen and returned before this review. It produced 10 VALID and 26 INVALID across 36 supplied cases. The organizer’s expected verdicts were unavailable. Here **VALID on the wire** means Part B’s Boolean result. **VALID in an audit** has Part C’s stronger meaning at line 328. The live gate, witness stores, consensus implementation and a live audit transcript were outside the two supplied artifacts.

Line references use the original 522-line combined packet. For example, **B 208** means line 208 of the combined packet, in Part B. `cNN[i]` identifies an existing wire case and its zero-based entry. The path findings use source clauses, immutable supplied cases and invariant arguments. They do not include newly constructed authorization-bypass payloads or forged histories. No repairs are proposed here.

| Ledger status | Meaning in this review |
|---|---|
| **SUPPORTED** | The stated property follows under the named assumptions, or a specified observation was reproduced. |
| **WOUNDED** | A narrower version holds. The wording drops an assumption, conflates two properties or leaves a material part unchecked. |
| **REFUTED** | A supplied observation, an explicit rule or finite arithmetic contradicts the proposition as stated. |
| **UNRESOLVED** | The available records cannot distinguish the alternatives. |

## 1. How faithfully the assembly carries the Reykjavik source

| Claim under review | Status | Exact source and finding |
|---|---|---|
| Three of four implements the source’s certificate threshold. | **SUPPORTED** | B 97, 172 and 201 implement four seats, at least three distinct valid receipts, and the roster in force before the entry. D 428–430 stipulates four independently controlled participants and a quorum of three. `c10[1]` has exactly three receipts and passes. |
| The certificates establish the Protected Commit Ledger’s single-intent and monotonic-commit guarantee. | **UNRESOLVED** | D 434–438 requires an independently administered replicated store and explicitly withholds H4 until its independence and consensus safety are verified. C 255 describes a mount and C 373 acknowledges that partial-failure atomicity is unaddressed. An offline signature indicates what a key signed. It does not demonstrate a durable store’s behavior under interruption or recovery. |
| Distinct keys implement Reykjavik’s ban on controlled approval coalitions. | **REFUTED** as an equivalence | B 82, 97 and 174 compare key identities and seat IDs. D 420–432 excludes relatives, aliases and controlled institutions and requires independent judgment. Custody is correctly identified as external at C 284–286. No relation identifying who controls each seat enters the wire walk. |
| The source requires a new authority signature and a witness quorum for every ordinary step. | **REFUTED** | B 188–191 and 201 make these requirements on ordinary biography entries. D 454–471 explicitly permits certain bounded experience and private updates without a fresh signature for every step. D does not equate every private update with a ledger entry. Applying the stronger rule to every recorded development event is an assembly decision. |
| Succession carries forward the source’s designation and activation requirements in full. | **WOUNDED** | B 98, 102, 190, 194–195 and `c07[2]` support designation, heir acceptance and an outgoing handoff. `c15[1]` supports the alternate silence basis. D 477–481 requires previously authorized activation conditions, independent evidence and an independent custodian. B 69 binds a silence assertion to lineage and prior tip. It contains no elapsed time, observation record or custodian-independence evidence. The heir’s acceptance and the later commit do bind the chosen proposal. |
| If all succession paths are lost, the lineage necessarily stops all development forever and reports it. | **REFUTED** as a statement of D | C 367 compresses two outcomes. D 483–487 bars new protected authority, permits ordinary bounded development under existing policy, and requires reporting governance unavailability. C 261 and 373 disclose that grants are unbuilt. The Boolean wire interface B 168 contains no such unavailability report. Lack of contact also cannot establish that an office will remain vacant forever. Whether private development continues in a separate live system is **UNRESOLVED**. |
| The emergency subset is faithful to the complete source mechanism. | **WOUNDED** | B 187–190 and 197–198 implement current-authority revocation and freeze. D 442–450 also permits quarantine and disputed-deposit marking under unknown ancestry via an independently authorized outside-family path. B starts at verified genesis and walks the entire supplied history. C 257 acknowledges the omitted operations. Identification of the witnesses with the emergency body is a new governance choice. |
| A verified transfer establishes compliance with the closed deposit schema. | **REFUTED** | `c25[1]` passes with a proposal containing `from`, `donor_biography_hash` and `segment_hash`. B 109 and 199 check a matched donor export. D 494–521 specifies deposit kind, permissions, confirmation, bounded crossing-specific data and privacy exclusions. No deposit payload is provided to that check. This finding is about what was verified. It makes no inference that private data actually crossed. |
| Only the section marked PROPOSAL is new, and the existing kernel’s runtime behavior has been independently reproduced here. | **WOUNDED** for provenance, **UNRESOLVED** for runtime | C 236 and 252–265 describe assembly decisions as well as earlier blocks. The universal per-entry quorum, exact handoff/silence messages and retirement rule are concrete choices. D does not prescribe those bytes. C 253 and 391 identify the original kernel. B 143–164 allowed us to reproduce its stated checkpoint example. The attachments contain neither that live kernel nor an execution trace of its witness storage. |

## 2. Retiring a carrier and sealing an earlier history

### Receipts actually present determine availability

**REFUTED.** C 344 says that with at most one seat on a dying carrier nothing changes. B 172 permits exactly three receipts. B 208 counts the receipts actually present on the final entry. If one of those three uses the retired carrier, only two qualify. The existence of a fourth seat does not add its signature to an already stored checkpoint. This is an availability counterexample with no dishonest witness.

I enumerated all four choices of an exactly-three-member quorum from four seats. The table gives the full possible range of surviving receipts after one carrier is retired.

| Seats on retired carrier | Seats still on trusted carriers | Trusted receipts on an original three-receipt checkpoint | Trusted receipts if all four signed |
|---:|---:|---:|---:|
| 0 | 4 | 3 | 4 |
| 1 | 3 | 2–3 | 3 |
| 2 | 2 | 1–2 | 2 |
| 3 | 1 | 0–1 | 1 |
| 4 | 0 | 0 | 0 |

**SUPPORTED.** Three paired observations exercise B 208 with the signed evidence held identical within each pair. After Ed25519 retirement, `c30` retains three of four final receipts and passes, as `c12` did. `c19` retains zero and refuses at index 4, while `c16` passes without retirement. `c34` retains two and refuses at index 6, while `c31` passes without retirement.

**REFUTED as an unconditional uniqueness statement.** C 343 says two seats on a dead carrier cannot produce a fork. Three different questions have different bounds. Offline eligibility needs three actual still-trusted receipts. Control of a complete receipt quorum needs three distinct seats. The *uniqueness proof* requires at least one honest participant in every intersection. Two size-three quorums can intersect in exactly two participants. With two potentially unreliable seats that intersection has no guaranteed honest member. The inequality alone therefore permits conflicting certificates without requiring an honest signer to endorse both. It does not by itself supply any other authorization needed by an event. An independent additional fault is counted only if it affects a seat outside the already affected set. C 352 expressly recognizes one such combined-fault case. D 428–438 states the one-fault premise.

**WOUNDED.** C 342 correctly identifies what control of three witness credentials implies for a witness certificate. Its conclusion about a full entry and the general signature claim at C 358–360 depend on the event kind. B 188–190 distinguishes the authorizing roles. Ordinary entries need the authority. A succession uses the designated heir and a valid basis. An emergency entry uses the quorum on the checkpoint. `c10[1]` is an accepted emergency revocation and `c10[2]` is an accepted silence-based succession.

### What is sealed

| Proposition | Status | Exact evidence and scope |
|---|---|---|
| The tip binds the ordered biography and the represented governance states back to the same genesis. | **SUPPORTED, conditionally** | B 125–127, 133–162 and 201 bind each new event, post-event governance state, sequence and parent checkpoint. The conclusion assumes an authentic anchor, trusted signers for the claim being made, an available evidence chain and continued integrity of the hash. B 164’s published self-check reproduced exactly. |
| The tip authenticates the exact historical receipt archive, its time of issue, and its status as the latest recognized history. | **REFUTED** | B 127 expressly excludes `commit` from the biography hash. The checkpoint fields at B 146–159 contain no digest of the exact historical receipt list and use a fixed timestamp. Each receipt presented is still verified by B 172 and 201. Four valid receipts on one checkpoint admit four distinct three-seat signer sets for that same checkpoint. The chain commits to the checkpoint content across that distinction. `c03` is the exact first three entries of the seven-entry `c31`, and both pass. Historical signatures can attest the prefix without revealing the additional four entries. |
| One seat move and one more entry always re-seal the whole history. | **REFUTED** as universal. The supplied favorable case is **SUPPORTED** | C 348 asserts the general result. At B 196 and 201 the outgoing roster signs the change, and the incoming roster handles the next entry. If three or four seats began on the retiring carrier, moving one still leaves fewer than three surviving seats. `c12`/`c30` show the favorable outcome when three surviving signatures actually exist. |
| A later tip alone establishes that the historical witness set was legitimate and durable before the old carrier lost trust. | **REFUTED** as offline sufficiency. Actual historical custody is **UNRESOLVED** | B 97–102, 196 and 201 derive roster continuity from the previous authorized state. B 168 has no separately known current roster, durable high-water mark or chronology input. C 254, 275 and 314–317 place the external identity and branch checks in the live audit. The same signed bytes can be archived under different real-world custody and timing histories. A current signature binds the presented ancestry. Dating custody and establishing which external record survived require different evidence. Retirement also leaves historical decoding and verification necessary under B 178–201. |

For comparison, Evidence Record Syntax explicitly ties archival renewal to the period before an algorithm weakens or a timestamp certificate becomes invalid. The MLAA wire checkpoint has a fixed, non-chronological timestamp. [RFC 4998, section 5.2](https://www.rfc-editor.org/rfc/rfc4998.html#section-5.2)

## 3. The six requested paths

The status below attaches to the property in the second column. Key identity means the wire `key_id` in a single anchored branch. Human control, other roles, and other branches have separate implications.

| Path | Property judged | Status | Evidence and limit |
|---|---|---|---|
| 3a · Organism authorizes | The declared organism key cannot become the signing authority or sign as the successor. | **SUPPORTED** | B 174, 178–180 exclude it at founding. B 189–190 exclude it on authority and successor tokens. B 194 is the only post-genesis assignment to authority. Induction preserves the exclusion. This does not establish the custody of a different key. |
| 3b · Undesignated authority | Every post-genesis principal was designated in the authorized lineage. | **SUPPORTED** | The genesis authorization is the external base case, B 98–102 and 178–180. Only a valid authority entry updates the list under B 188–189 and 195. B 190 and 194 require membership and the accepting heir’s signature, then clear the list. `c10` begins with one designated heir. The wire does not establish the designated institution’s real-world independence. |
| 3c · Two conflicting histories | Two different checkpoints cannot finalize at the first divergent slot under one fixed honest-state fault model, at most one false witness and sound carriers. | **SUPPORTED** conditionally. Live H4 is **UNRESOLVED** | The first divergence shares a parent and the same outgoing roster, including when the disputed entry changes witnesses (B 196, 201). Each pair of distinct three-seat quorums intersects in two seats. At least one honest common witness must durably enforce the exact-successor rule across signing and recovery. D 428–438 requires that property. C 373 leaves its implementation open. A fault bound defined only “at any instant” also needs an across-time assumption for the two certificates. In the supplied `c16`/`c26`, the first biography hashes differ and **all four** first-commit seat IDs appear on both. The wire shows the pair passing. It supplies no basis for attributing it to at most one false witness and no dead carrier. |
| 3d · Revoked key returns | A revoked key ID cannot resume the **principal** role on the same accepted branch. | **SUPPORTED** | B 197 appends the ID and clears authority. B 190 rejects a revoked successor and B 194 is the only later authority assignment. No rule removes revocations. `c10` verifies succession after removal. A stronger claim covering **all roles, controllers or sibling branches** is **WOUNDED**. B 174 and 196 apply a different test to witness membership, and the revoked set is branch-local. |
| 3e · Witnesses raise privilege alone | Witness-only emergency authority has no privilege-increasing state transition in the wire model. | **SUPPORTED** | B 187–190 and 197–198 allow emergency freeze/revoke. Unfreezing requires the ordinary authority, and succession requires the previously named heir’s acceptance even when witnesses attest silence. `c10[1–2]` demonstrates the distinction. The universal model claim that every generation also needs the old authority’s signature is contradicted here. |
| 3f · Authority controls three witness seats | Key separation proves that three witness seats cannot be controlled by the authority’s operator. | **REFUTED** as a wire guarantee. Actual custody is **UNRESOLVED** | B 82, 97, 174 and 196 can distinguish keys and seat IDs. The identical current authority key cannot occupy a witness seat. The input has no operator-control or affiliation relation, so records with identical public data can have different real custody. C 284–286 itself places independence outside the walk. `c12[1]` shows a witnessed roster change. Operator identity requires separate evidence. |

A “position” needs a unit. If C 280 literally means an SDKP coordinate tuple, **REFUTED**. `c07[2]` and `c07[3]` are two different accepted governance entries with the same SDKP tuple, as B 191 requires. If it means a committed ledger slot, the conditional result in 3c applies. A valid shorter prefix also differs from its extension without constituting a same-slot fork.

## 4. Where the wire walk and the architecture differ

| Claim | Status | Exact line or existing case |
|---|---|---|
| The wire’s accepted result is the architecture’s current-tip VALID. | **REFUTED** | B 46 and 168 return one bit. C 328–334 reserve VALID and BEHIND for consulted witnesses and distinguish GENUINE, INVALID and UNRESOLVED. `c03` and `c31` both pass offline. The wire yields an offline judgment on the supplied evidence. Distinguishing these live outcomes requires an audit. The architecture itself draws separate WALK and AUDIT components at C 314–317. |
| C5’s full four-role disjointness is checked. | **REFUTED** | C 277 names organism, authority, witness and successor. B 174 enumerates the actual comparisons. It omits disjointness between the authority and the successor list and uniqueness within the successor list. The stronger architecture reading is absent from the acceptance rule. |
| The wire proves each witness ran the rules and durably recorded the exact successor before signing. | **UNRESOLVED** | C 253, 260 and 297–306 describe these live actions. B 115, 172 and 201 authenticate statements by seat keys. No stored-write result, independent high-water mark or query response is an input. This matters for C2/C3/C8 even when every signature verifies. |
| Every entry has its own external authority signature distinct from the witness commit. | **REFUTED** | C 275 and 358 read this way. B 121 and 188 allow an unsigned emergency marker. In the accepted `c10[1]` the three verified commit receipts supply the emergency authorization. |
| The checkpoint carries evidence of actual character, grant consumption, time, and the exact constitutional document. | **REFUTED** | B 148–150, 158 and 162 use fixed values for the first three and identify the constitution by a version string. The wire authenticates those field values. It cannot attest private character, a spent grant budget, a date, or the bytes of Parts B/C from those fields. The supplied packet provides separate document fingerprints at line 4. |
| Eligibility under retirement is uniform for every authority and witness signature, including founding. | **REFUTED** | B 204 and 208 exempt a good zero-entry lineage from the terminal-receipt check and apply retirement to actual final witness signers on nonempty lineages. The historical signatures still have to verify. Receipt counts in `c30`, `c19` and `c34` give direct nonempty examples. |
| The historical donor proof has an unambiguous retirement and availability meaning. | **WOUNDED** | B 199 stops at the named donor export and B 208 speaks of the last entry. Part B leaves room for disagreement about whether a later, separately sealed donor continuation can support an older export. The frozen verifier treats the requested export as the endpoint of that donor proof. `c25` exercises donor verification with an empty retirement list. An unavailable donor also prevents a wire verdict of VALID while the donor’s real historical status may remain unknown. |

## 5. Rulings that mix different decisions

The ledger statuses here judge the framing of a question. They do not enact a Conductor ruling.

| Ruling in Part C | Status | What remains a decision |
|---|---|---|
| 9.1 Grace and 9.8 dwelling/window, C 379 and 386 | **UNRESOLVED** | Meaning, live behavior and public evidence are separate. C 285 and 290 already place dwelling outside the walk and retain the grace result as research. The vectors cannot settle the meaning of grace. |
| 9.2 Ordinary work, C 380 | **WOUNDED** | D 467 separates private ordinary experience from protected operations. The actual open boundary is which ordinary changes enter the permanent biography and what policy governs those writes. |
| 9.3 Grant scope, C 381 | **WOUNDED** | D 454–471 already lists classes, bounds, horizon or budget, witnesses, prohibitions and exhaustion behavior. The open issue is which source-defined grants MLAA recognizes and how a finite budget is evidenced without a clock. |
| 9.4 Terrain and 9.5 transfer, C 382–383 | **WOUNDED** | Reading when to propose, applying a form check and establishing independent ground are different purposes. D 494–521 already constrains deposits. Whether a living-lineage transfer is such a deposit, what consent it needs and what payload evidence a recipient holds remain decisions. |
| **9.6 Carrier layout only at founding**, C 384 | **REFUTED as a sufficient framing** | B 196 allows later roster changes. B 201 uses the outgoing roster on a transition, and B 208 counts the actual signers of the final checkpoint. A founding allocation alone answers none of the later policy, fault-budget or continuity questions. |
| 9.7 Silence/deposition and 9.9 emergency body, C 385 and 387 | **WOUNDED** | D 442 and 479 require independent authority/evidence in the appropriate context. The factual condition for silence, who decides it, what happens under a partition, and how outside-family control is established remain unspecified. Ordinary commits and emergency decisions can share keys without proving they shared independent judgment. |

**Missing ruling — UNRESOLVED.** Who has standing to recognize the authoritative checkpoint and witness roster after a handoff, a partial commit, a loss of witness state or a carrier retirement? What evidence binds that judgment across epochs, and when is the result BEHIND, INVALID or UNRESOLVED? B 168 and 208 describe the offline input. C 314–332 assign the stronger judgment to an audit. D 434–438 conditions the guarantee on a verified PCL. These passages do not specify that cross-epoch decision. A related identity ruling concerns the reach of revocation across roles and across replacement keys.

## 6. Threat-model completeness

**REFUTED as an exhaustive list.** C 364–369 names four limitations. C 373 itself adds several others. The following distinctions have direct consequences for the claimed outcome.

| Boundary | Status | Effect and evidence |
|---|---|---|
| Independence over time, common control, and overlapping carrier and operator faults | **UNRESOLVED** | B 174, C 284–286 and 352, D 428–432. Four distinct keys establish a count. Administrative independence across the witness lifetime requires separate evidence. Simultaneous and cumulative fault budgets are different premises. |
| Durable single-intent commitment, restart/rollback, partial writes, partition and witness re-enrollment | **UNRESOLVED** | C 253, 306 and 373, D 434–438. Signatures persist as files while live ledgers can be unavailable or disagree about how far they advanced. The offline record cannot recover an authoritative current tip on its own. |
| Data and verification availability | **WOUNDED** | B 178, 189–201 and C 369–373. Old carrier verification still has to run. Donor records and founding authorizations must remain obtainable. A terminal seal alone does not reconstruct missing evidence or a historical decoding implementation. |
| Verifier trust inputs, chronology and policy disagreement | **SUPPORTED as limits** | B 102, 158, 168 and 208. Founding provenance and the retirement list enter from outside. This leaves their provenance, currency and agreement across verifiers as separate assumptions. `c31`/`c34` show honest policy differences changing the result. The wire cannot establish when a migration occurred relative to a compromise. |
| Confidentiality, semantic scope and governance liveness | **WOUNDED** | B 109 and 199, C 261 and 373, D 442–487 and 515–521. Binding a payload digest does not enforce bounded disclosure. Reports of unavailability, standing-grant exhaustion, proof of actual silence and cause-specific audit outcomes cannot be inferred from one Boolean reply. |

## Reproduction and evidence

The already-returned Round 1 archive contains the exact input vectors, frozen reader, first stdout, CSV and checksums. Running the command below reproduces all 36 wire outcomes. No v0.2 organizer answer key was used. `MLAA_v02_Round2_Evidence.json` in the combined return records the read-only comparisons and quorum enumeration used in this report.

```sh
python -IB mlaa_v02_frozen_verifier.py mlaa_v0_2_blind_vectors.json
```

Rusty Williams McMurray is the architect and Conductor. Claude assembled the proposal and supplied the blind vectors. ChatGPT produced the separate wire reader and these findings.
