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
