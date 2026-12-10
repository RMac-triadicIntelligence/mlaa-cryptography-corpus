#!/usr/bin/env python3
"""Does the frozen v0.3 build have the hole that v0.4's X7 closes?
v0.2 ruled that no key holds two seats. In v0.3 a seat names a Keeper, so that rule sees the Keeper's id and not its key.
Here one key is BOTH the lineage's authority AND the key of one of the four Keepers that witness it.

usage: v0_3_role_overlap.py <v0.2 sources> <v0.3 sources> [live carrier]
"""
import sys

sys.path.insert(0, sys.argv[1]); sys.path.insert(0, sys.argv[2])
LIVE = sys.argv[3] if len(sys.argv) > 3 else "ed448"

import mlaa2_walk as W            # noqa: E402
import mlaa2_live as L            # noqa: E402
import mlaa2_battery as B         # noqa: E402
import mlaa3_keeper as K          # noqa: E402
import mlaa3_live as V            # noqa: E402

w = V.World([LIVE] * 4, LIVE)
k1 = w.keepers[0]
P, O = L.ExternalPrincipal(LIVE), L.Organism()
P._private = k1._keys[0]                                   # the authority IS Keeper k1's key
lineage, auth = L.found_lineage(P, O, [1, 1, 0, 0], [k.public for k in w.keepers], [])
same = P.public == k1.line[0]["key"]
p, s = {"set": {"trait": "t", "value": 2}}, [2, 2, 0, 0]
B.craft(lineage, auth, "mutation", p, s, L.make_token(P._private, P.carrier, B.tip_of(lineage, auth), "mutation", p, s), w.keepers)
got = K.walk3(lineage, auth, w.terrain, w.peers, w.view)
print(f"Frozen v0.3, one key as authority and as a Keeper. live carrier: {LIVE}")
print(f"  the lineage's authority key is Keeper k1's own key: {same}")
print(f"  that key authorizes an entry, and k1 is one of the four that witness it; v0.3 walk: {'walks' if got[0] else got[1]}")
print("  v0.2's rule that no key holds two seats does not see through a seat that names a Keeper.")
raise SystemExit(0 if same and got[0] else 1)
