# Architecture Document
## Millennial Lineage Authorization System
### The Constitution as Executable Algorithm

**Version:** 0.1 (synthesis from thread)  
**Date:** 8 December 2026  
**Status:** Component map derived from the sealed corpus and the reframing that the algorithm is the constitution itself.

---

### 1. Purpose

Provide a substrate-independent cryptographic and governance architecture whose security and verifiability hold across centuries.

The algorithm is not a hardness assumption. The algorithm is the constitution, reduced to an executable verification walk. Any concrete signature scheme, lattice, hash function, hardware token, or human ceremony is merely a carrier for the external authorization step. When a carrier is broken or deprecated, the lineage continues under a new carrier. The walk remains the same.

---

### 2. Core Invariants (non-negotiable)

These are the constitution. Every component must preserve them.

1. **Propose ≠ Authorize**  
   An organism, key, process, or lineage may propose a transition. It may never authorize it.

2. **External Key Custody**  
   The authorizing principal and its private material remain outside the proposing system at all times.

3. **Biography Written Only by Authorized Events**  
   The permanent record is extended solely by events that have passed external authorization. Later operations inherit the shaped record.

4. **Multi-Coordinate Terrain**  
   Acceptance requires a change that registers on more than one independent coordinate (SDKP or equivalent). A pure counter is rejected.

5. **Dwelling Separate from Record**  
   Unresolved intermediate state is held in a medium distinct from the permanent biography.

6. **Nothing May Vouch for Itself**  
   No entry, signature, or internal state is accepted as proof of its own validity. Every binding step carries an external token.

7. **Grace + Love Window + Dwelling Required for Reliable Crossing**  
   A permission window (love) that lowers barriers without pushing, an external nudge (grace), and a dwelling state are jointly required. Neither grace nor love alone suffices.

8. **Fail-Closed**  
   Missing, replayed, self-issued, or unbound tokens cause rejection. Incomplete evidence produces dwelling or rejection, never silent acceptance.

---

### 3. Component Map

```text
┌─────────────────────────────────────────────────────────────────┐
│                     External Principal (Conductor)              │
│  Holds grace token / private authorizing material               │
│  Opens love window, supplies nudge, never resides inside        │
└───────────────────────────┬─────────────────────────────────────┘
                            │ external token (any substrate)
                            ▼
┌─────────────────────────────────────────────────────────────────┐
│                     Authorization Gate                          │
│  Reference-monitor style                                        │
│  Checks: token present, bound to exact proposal + prior hash,   │
│  not self-issued, not replayed, within window                   │
│  Fail-closed                                                    │
└───────────────────────────┬─────────────────────────────────────┘
                            │ authorized
                            ▼
┌──────────────────────┐    ┌──────────────────────────────────────┐
│   Dwelling Medium    │    │         Terrain Reader               │
│   Unresolved state   │◄──►│  Multi-coordinate (SDKP)             │
│   Separate from      │    │  Accepts only real multi-axis change │
│   record             │    │  Rejects pure counters               │
└──────────────────────┘    └──────────────────┬───────────────────┘
                                               │ accepted
                                               ▼
┌─────────────────────────────────────────────────────────────────┐
│                     Biography Ledger                            │
│  Append-only, hash-chained                                      │
│  Each entry: SDKP tuple + external token binding + prior hash   │
│  Individual fingerprint of the lineage                          │
│  Written only by authorized events                              │
└───────────────────────────┬─────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────────┐
│                     Verification Walk                           │
│  Pure function: valid(lineage, genesis, terrain_rules) → bool   │
│  Re-enacts every external authorization and terrain check       │
│  Substrate-independent                                          │
└─────────────────────────────────────────────────────────────────┘
```

**Supporting components**

- **Genesis Seed**  
  Empty or minimal initial object. First entry signed by external principal. Establishes the root hash and original authorization key (or threshold).

- **Forgiveness Operator**  
  External-witnessed release of a binding constraint while preserving the biography (learning). Does not erase history.

- **Transfer / Recombination Handler**  
  Authorized movement of a biography segment or state between lineages. Both ledgers record the event and cross-hash. Recipient terrain must accept the material as a multi-coordinate change.

- **Substrate Adapter**  
  Pluggable carrier for the external token (Ed25519, ML-DSA, SLH-DSA, threshold ceremony, hardware pin, future scheme). Adapter is outside the constitution; the walk only requires that the token be externally verifiable and bound.

---

### 4. The Executable Algorithm (Verification Walk)

```text
function valid(lineage, genesis_authorization, terrain_rules) → boolean:
    if not verify_external(genesis_authorization, lineage.genesis):
        return false
    prior_hash = lineage.genesis.hash
    for entry in lineage.entries:
        if not entry.token.is_external():
            return false
        if not entry.token.binds(entry.proposal, prior_hash):
            return false
        if not entry.token.verifies_under_current_or_historical_key():
            return false
        if not terrain_rules.accepts_multi_coordinate(entry.sdkp):
            return false
        if entry.biography_hash != hash(prior_hash, entry.authorized_event):
            return false
        prior_hash = entry.biography_hash
    return true
```

The function is pure. It can be executed by any machine, any language, or by hand. It never trusts internal state of a proposer. It never requires a substrate-specific trapdoor.

---

### 5. Data Flows

**Normal generational step (mutation)**  
1. Organism proposes next state and enters dwelling.  
2. External principal opens love window and issues grace token bound to proposal + current biography hash.  
3. Authorization Gate verifies token.  
4. Terrain Reader checks multi-coordinate change.  
5. On success, Biography Ledger appends SDKP entry + binding.  
6. Dwelling medium cleared or reset.

**Transfer / recombination**  
1. Donor proposes segment.  
2. External witness authorizes.  
3. Recipient Terrain Reader must accept as multi-coordinate change.  
4. Both Biography Ledgers append; recipient records donor biography hash.  
5. Later verification of recipient walks into donor lineage or fails.

**Verification (any future time)**  
Any party runs the walk from genesis to tip using the historical external keys appropriate to each generation.

---

### 6. Substrate Independence

| Layer              | Fixed by Constitution          | Replaceable Carrier          |
|--------------------|--------------------------------|------------------------------|
| Authorization      | Must be external, bound, non-self | Any signature, threshold, hardware pin, ceremony |
| Terrain reading    | Must be multi-coordinate      | SDKP, any equivalent axes    |
| Biography          | Append-only, authorized only  | Any hash-chained log         |
| Dwelling           | Separate medium               | Lattice point, memory, gel, paper |
| Hardness           | Forgery of external tokens + consistent multi-gen biography | Current PQC scheme; future schemes |

When a carrier is deprecated, an authorized transition introduces the new carrier. Prior entries remain verifiable under their original carriers. The walk is unchanged.

---

### 7. Evolutionary Operations

All are instances of the same walk:

- **Mutation** — authorized change of state or parameters inside one lineage.  
- **Transfer** — authorized recombination across lineages with cross-hash.  
- **Forgiveness** — authorized release of constraint; biography preserved.  
- **Key rotation / succession** — authorized introduction of a new external principal or token type, recorded in the biography.

No operation can be completed by the proposing organism alone.

---

### 8. Security Model

An adversary (classical or quantum) succeeds only by:

- producing external authorizations it does not hold, or  
- constructing a counterfeit biography that satisfies the multi-coordinate terrain rule at every generation.

Breaking the signature scheme used in one era compromises only the generations that relied on that scheme. It does not allow skipping the walk, inventing missing witnesses, or collapsing terrain checks into counters.

The Gödel residue remains: a sufficiently rich self-referential system cannot internally certify the consistency of its own commitments. External authorization is mandatory on every substrate, in every century.

---

### 9. Component Responsibilities (summary)

| Component              | Responsibility                                      | Must Not                          |
|------------------------|-----------------------------------------------------|-----------------------------------|
| External Principal     | Issue bound tokens, open windows, hold private material | Reside inside proposer            |
| Authorization Gate     | Enforce external, bound, non-replayed tokens        | Accept self-issued or unbound     |
| Dwelling Medium        | Hold unresolved state                               | Write to biography                |
| Terrain Reader         | Demand multi-coordinate change                      | Accept pure counters              |
| Biography Ledger       | Append only authorized events, chain hashes         | Accept self-vouching entries      |
| Verification Walk      | Re-enact entire lineage purely                      | Trust proposer-internal state     |
| Substrate Adapter      | Carry current external token                        | Alter constitutional checks       |
| Transfer Handler       | Cross-lineage authorized move with dual record      | Allow un-witnessed transfer       |

---

### 10. Open Implementation Notes

- The walk can be sealed and mutation-tested in the style of existing batteries (explicit path that prints the opposite of every claim).  
- A reference lineage starting from a genesis seed, performing authorized mutations and one transfer, then independently re-verified, constitutes the first executable artifact.  
- Concrete substrate adapters (current PQC schemes) are interchangeable and outside the constitution.  
- Physical or ceremonial external principals are first-class; they simply supply tokens the walk can verify.

---

This document is the component map of the constitution made executable.  
The algorithm is the walk.  
The walk is substrate-independent.  
The lineage can continue for millennia.
