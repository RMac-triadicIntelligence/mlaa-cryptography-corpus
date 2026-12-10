#!/usr/bin/env python3
"""Three attacks on the v0.3 Keeper that a read-through does not find.
Built by the builder against its own frozen v0.3 code, 9 December 2026, while
scoring Grok Expert's return (which reported the seal "holds").

usage: unwitness.py <v0.2 sources> <v0.3 sources> [live carrier]
"""
import sys

sys.path.insert(0, sys.argv[1]); sys.path.insert(0, sys.argv[2])
LIVE = sys.argv[3] if len(sys.argv) > 3 else "ed448"

import mlaa2_walk as W            # noqa: E402
import mlaa2_battery as B         # noqa: E402
import mlaa3_keeper as K          # noqa: E402
import mlaa3_live as V            # noqa: E402


def say(s=""):
    print(s)


def wf(lineage, x, view):
    ok, reason, index = K.walk3(lineage, x.auth, x.world.terrain, x.world.peers, view)
    return "walks" if ok else f"REFUSED ({reason}@{index})"


def crossing(keeper, fellows, sealed=None):
    """A crossing by the genuine Keeper, with its real next key. `sealed` lets it choose what to admit."""
    return keeper.build_crossing(LIVE, fellows, sealed=sealed)[0]


def view_with(world, keeper, event):
    lines = world.copy_of_lines()
    lines[keeper.keeper_id] = lines[keeper.keeper_id] + [event]
    return K.View(world.view.anchors, lines)


say(f"Attacks on the v0.3 Keeper found after the build. live carrier: {LIVE}")
say()

# ---------------------------------------------------------------- U1
say("[U1] A Keeper un-witnesses the past: it crosses and leaves genuine steps out of its seal")
w = V.World([LIVE] * 4, LIVE); x = V.Kept(w, LIVE)
k1, k2, k3, k4 = w.keepers
x.grow()                                   # entry 0: all four sign
k4.down = True; x.grow(); k4.down = False  # entry 1: a thin tip, signed by k1, k2, k3
signers = [sorted(r["node"] for r in e["commit"]["receipts"]) for e in x.lineage["entries"]]
say(f"  genuine lineage, receipts per entry: {signers}; before anything: {wf(x.lineage, x, w.view)}")
fellows = [k2, k3, k4]
honest = view_with(w, k1, crossing(k1, fellows))
empty = view_with(w, k1, crossing(k1, fellows, sealed=[]))
say(f"  k1 crosses and seals everything it signed        : in force {honest.settle().in_force[k1.keeper_id]}; lineage {wf(x.lineage, x, honest)}")
say(f"  k1 crosses and seals NOTHING (malice, or a crash) : in force {empty.settle().in_force[k1.keeper_id]}; lineage {wf(x.lineage, x, empty)}")
trimmed = B.clone(x.lineage)
for entry in trimmed["entries"]:
    entry["commit"]["receipts"] = [r for r in entry["commit"]["receipts"] if r["node"] != "k1"]
say(f"  ...the holder then drops k1's receipts everywhere : lineage {wf(trimmed, x, empty)}")
say("  One Keeper, acting alone and inside its own rules, makes a genuine thin tip unverifiable for every reader who holds its crossing.")
say()

# ---------------------------------------------------------------- U2
say("[U2] A Keeper crosses twice: two different crossings at the same point, both witnessed")
a, b = crossing(k1, fellows), crossing(k1, fellows, sealed=[])
va, vb = view_with(w, k1, a), view_with(w, k1, b)
say(f"  two crossing events differ: {K.event_hash(a) != K.event_hash(b)}; in force under each: {va.settle().in_force[k1.keeper_id]}, {vb.settle().in_force[k1.keeper_id]}")
say(f"  a reader holding the first : lineage {wf(x.lineage, x, va)}")
say(f"  a reader holding the second: lineage {wf(x.lineage, x, vb)}")
say("  The three fellows witnessed both. Nothing in v0.3 makes a fellow look at what it witnesses, or refuse a second crossing at the same point.")
say()

# ---------------------------------------------------------------- U3
say("[U3] Anyone who asks becomes a Keeper")
stranger = V.KeeperNode("s1", LIVE, LIVE, w.ledger_dir, w.terrain, w.peers).found(beside=[k2, k3, k4])
lines = w.copy_of_lines(); lines[stranger.keeper_id] = stranger.line
say(f"  a stranger asks three Keepers to stand beside its founding: in force {K.View(w.view.anchors, lines).settle().in_force[stranger.keeper_id]}")
say("  The fellows sign a hash they are handed. No one decides. (Who may become a Keeper is one of the open questions; the build answers it by accident.)")
