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
