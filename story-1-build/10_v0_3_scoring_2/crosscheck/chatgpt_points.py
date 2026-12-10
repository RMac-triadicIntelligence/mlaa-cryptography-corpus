#!/usr/bin/env python3
"""Two points ChatGPT raised by reading the v0.3 source, built here as lineages.
  P1  the seal needs only a crossing that holds together on its own line; it need not be witnessed
  P2  the Keeper role check is applied to the main lineage and not to a donor walked inside it
usage: chatgpt_points.py <v0.2 sources> <v0.3 sources> [live carrier]
"""
import sys

sys.path.insert(0, sys.argv[1]); sys.path.insert(0, sys.argv[2])
LIVE = sys.argv[3] if len(sys.argv) > 3 else "ed448"

import mlaa2_walk as W            # noqa: E402
import mlaa2_live as L            # noqa: E402
import mlaa2_battery as B         # noqa: E402
import mlaa3_keeper as K          # noqa: E402
import mlaa3_live as V            # noqa: E402


def say(s=""):
    print(s)


def wf(lineage, auth, w, view=None):
    ok, reason, index = K.walk3(lineage, auth, w.terrain, w.peers, view if view is not None else w.view)
    return "walks" if ok else f"REFUSED ({reason}{'' if index is None else '@' + str(index)})"


say(f"Two source-review points from ChatGPT, built. live carrier: {LIVE}")
say()

# ---------------------------------------------------------------- P1
say("[P1] A crossing that NO fellow witnessed still decides what its Keeper's old receipts are worth")
w = V.World([LIVE] * 4, LIVE); x = V.Kept(w, LIVE); x.grow(); x.grow()
k1 = w.keepers[0]
event = k1.build_crossing(LIVE, [], sealed=[])[0]          # the Keeper's real next key, an empty seal, no fellows
lines = w.copy_of_lines(); lines[k1.keeper_id] = lines[k1.keeper_id] + [event]
view = K.View(w.view.anchors, lines).settle()
say(f"  k1's line: holds together through {view.key_valid[k1.keeper_id]} events; in force through {view.in_force[k1.keeper_id]}")
say(f"  genuine lineage, reader without that event: {wf(x.lineage, x.auth, w)}")
say(f"  genuine lineage, reader holding that event: {wf(x.lineage, x.auth, w, view)}")
say("  The crossing is not in force, so k1's new key signs nothing that counts. Its old signatures stop counting all the same.")
say()

# ---------------------------------------------------------------- P2
say("[P2] A Keeper takes up authority in a DONOR lineage, and a recipient's walk accepts the delivery it authorizes")
w = V.World([LIVE] * 4, LIVE)
k5 = V.KeeperNode("k5", LIVE, LIVE, w.ledger_dir, w.terrain, w.peers).found(beside=w.keepers[1:])
w.view.lines[k5.keeper_id] = k5.line
heir = {"carrier": "keeper", "pub": k5.keeper_id}
P, O = L.ExternalPrincipal(LIVE), L.Organism()
donor, dauth = L.found_lineage(P, O, [1, 1, 0, 0], [k.public for k in w.keepers], [heir])
donor_id = donor["genesis"]["lineage_id"]
say(f"  the donor on its own, read by the v0.3 walk: {wf(donor, dauth, w)}")
state = B.forced_state(donor, dauth); pos, tip = list(state["sdkp"]), B.tip_of(donor, dauth)
proposal = {"new_principal": heir}
binding = W.binding_for(tip, "succession", proposal, pos)
token = {"type": "successor", "carrier": "keeper", "key_id": W.key_id("keeper", k5.keeper_id), "binding": binding,
         "sig": K.blob(0, k5._keys[0].sign(W.accept_message(binding)).hex()).hex(),
         "basis": {"kind": "handoff", "sig": P._private.sign(W.handoff_message(binding)).hex()}}
B.craft(donor, dauth, "succession", proposal, pos, token, w.keepers)
rec = V.Kept(w, LIVE); rec.grow()
seg = W.H("segment", W.canon({"trait": "patience", "value": 2}))
out, s, tip = {"to": rec.id, "segment_hash": seg, "recipient_tip": rec.gate.tip}, [5, 5, 0, 0], B.tip_of(donor, dauth)
binding = W.binding_for(tip, "transfer_out", out, s)
token = {"type": "authority", "carrier": "keeper", "key_id": W.key_id("keeper", k5.keeper_id), "binding": binding,
         "sig": K.blob(0, k5._keys[0].sign(W.token_message(binding)).hex()).hex()}
B.craft(donor, dauth, "transfer_out", out, s, token, w.keepers)
w.peers[donor_id] = {"lineage": donor, "genesis_authorization": dauth}
with K.using(w.view):
    inner = W.walk(donor, dauth, w.terrain, w.peers)
say(f"  the donor as the v0.2 walk sees it (a Keeper is now its authority and signed a delivery): {'walks' if inner[0] else inner[1]}")
got = L.generational_step(rec.gate, rec.D, rec.O, rec.P, "transfer_in",
                          {"from": donor_id, "donor_biography_hash": B.tip_of(donor, dauth), "segment_hash": seg}, [6, 6, 0, 0])
say(f"  the recipient's gate and four Keepers take the delivery in: {got[0]} ({got[1]})")
say(f"  the recipient, read by the v0.3 walk: {wf(rec.lineage, rec.auth, w)}")
say("  'A Keeper witnesses and does nothing else' holds for the lineage being read, and not for a lineage it takes a delivery from.")
