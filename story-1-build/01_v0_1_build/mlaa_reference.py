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
