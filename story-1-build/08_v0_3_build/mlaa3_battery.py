#!/usr/bin/env python3
"""
MLAA v0.3 battery -- the Keeper, against the predictions sealed before it was built.

usage: mlaa3_battery.py <dir holding the frozen v0.2 sources> [live carrier: ed448 | ml-dsa-65]

MODEL of a dead carrier, as in v0.2: the forger is handed every private key
that ever lived on it. No carrier is actually broken here.
"""
import hashlib
import json
import os
import sys
import types

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = sys.argv[1]
LIVE = sys.argv[2] if len(sys.argv) > 2 else "ed448"
sys.path.insert(0, PKG)
sys.path.insert(0, HERE)

import mlaa2_walk as W            # noqa: E402  frozen v0.2
import mlaa2_live as L            # noqa: E402  frozen v0.2
import mlaa2_battery as B         # noqa: E402  frozen v0.2 (the forger's tools)
import mlaa3_keeper as K          # noqa: E402
import mlaa3_live as V            # noqa: E402

D = "ed25519"                     # the carrier that dies
PREREG = os.path.join(HERE, "PREREG_v0_3.json")
SEALED = open(os.path.join(HERE, "PREREG_v0_3.sha256")).read().split()[0]
PRED = json.load(open(PREREG))["predictions"]
ROWS, EXTRA = [], []


def say(line=""):
    print(line)


def result(pid, got, detail=""):
    want = PRED[pid][0]
    ROWS.append((pid, want, got, detail))
    mark = "as predicted" if got == want else "SURPRISE"
    say(f"  {pid:<4} {mark:<13} predicted {want:<12} got {got:<12} {PRED[pid][1]}")
    if detail:
        say(f"       {detail}")


# --------------------------------------------------------------------------
# The forger's tools
# --------------------------------------------------------------------------
class Thief:
    """Signs as one seat with a raw key it was handed, citing a point it
    chooses on that Keeper's line. Notes nothing, seals nothing."""

    def __init__(self, keeper, cite_seq=0, key_seq=None):
        self.id, self.keeper, self.cite = keeper.id, keeper, cite_seq
        self.key = keeper._keys[cite_seq if key_seq is None else key_seq]
        self._private = self

    def sign(self, message: bytes) -> bytes:
        return K.blob(self.cite, self.key.sign(message).hex())

    def witness_fellow(self, h: str) -> dict:
        return {"keeper": self.keeper.keeper_id, "seq": self.cite, "sig": self.key.sign(K.kwitness_message(h)).hex()}


def fellow_receipt(keeper, h, seq=None):
    """A fellow's witness of a Keeper event, signed with its raw key and not noted."""
    seq = len(keeper.line) - 1 if seq is None else seq
    return {"keeper": keeper.keeper_id, "seq": seq, "sig": keeper._keys[seq].sign(K.kwitness_message(h)).hex()}


def wf(lineage, x, view=None):
    return K.walk3(lineage, x.auth, x.world.terrain, x.world.peers, view if view is not None else x.world.view)


def audit(lineage, x, view=None, reachable=None):
    return V.audit3(lineage, x.auth, x.world.terrain, x.world.peers, view if view is not None else x.world.view,
                    x.world.registry if reachable is None else reachable)


def forge(x, thieves, own_keepers=None):
    """A fork from the genesis, made only with keys from the dead carrier.
    With `own_keepers`, the forger first seats Keepers of its own."""
    f, auth = B.cut(x.lineage, 0), x.auth
    pos = lambda: list(B.forced_state(f, auth)["sdkp"])                      # noqa: E731
    if x.P.carrier == D:
        signer = x.P
    elif x.heir is not None and x.heir.carrier == D:
        state = B.forced_state(f, auth)
        B.craft(f, auth, "revoke", {"key_id": W.kid(state["principal"])}, pos(), {"type": "emergency"}, thieves)
        tip, p = B.tip_of(f, auth), {"new_principal": x.heir.public}
        basis = {"kind": "silence", "receipts": B.silence_by(thieves, x.id, tip)}
        B.craft(f, auth, "succession", p, pos(), x.heir.take_up(tip, p, pos(), basis), thieves)
        signer = x.heir
    else:
        return None
    token = lambda kind, p, s: L.make_token(signer._private, signer.carrier, B.tip_of(f, auth), kind, p, s)   # noqa: E731
    signers = thieves
    if own_keepers:
        p = {"witnesses": [k.public for k in own_keepers]}
        B.craft(f, auth, "witness_change", p, pos(), token("witness_change", p, pos()), thieves)
        signers = own_keepers
    p, s = {"set": {"trait": "allegiance", "value": 1}}, [9, 9, 0, 0]
    B.craft(f, auth, "mutation", p, s, token("mutation", p, s), signers)
    return f


def forger_keepers(world, thieves):
    """Four Keepers the forger makes for itself, founded 'beside' the Keepers it robbed."""
    made = []
    for n in range(1, 5):
        made.append(V.KeeperNode(f"x{n}", LIVE, LIVE, world.ledger_dir, world.terrain, world.peers).found(beside=thieves))
    return made, {k.keeper_id: k.line for k in made}


def shown_to_one(x, keeper, thieves, value):
    """An entry at x's tip, signed by the stolen authority key, carrying forged
    receipts for `thieves` and ONE real receipt from a living Keeper shown only this."""
    state = B.forced_state(x.lineage, x.auth)
    p, s = {"set": {"trait": "allegiance", "value": value}}, [7, 7, 0, 0]
    entry = {"kind": "mutation", "proposal": p, "sdkp": s, "commit": None, "biography_hash": W.ZERO,
             "token": L.make_token(x.P._private, x.P.carrier, B.tip_of(x.lineage, x.auth), "mutation", p, s)}
    entry["biography_hash"] = W.biography_hash(state["prior_hash"], entry)
    receipt, why = keeper.commit(x.id, entry)
    entry["commit"] = {"receipts": B.receipts_by(thieves, B.forced_step(state, entry)["cp_hash"]) + ([receipt] if receipt else [])}
    out = B.clone(x.lineage)
    out["entries"].append(entry)
    return out, why


def swap_receipt(lineage, auth, drop_node, thief):
    """Replace one real receipt on the last entry with one forged as another seat."""
    trial = B.clone(lineage)
    cp = B.forced_state(trial, auth)["cp_hash"]
    kept = [r for r in trial["entries"][-1]["commit"]["receipts"] if r["node"] != drop_node]
    trial["entries"][-1]["commit"]["receipts"] = kept + B.receipts_by([thief], cp)
    return trial


# --------------------------------------------------------------------------
# Rule controls. Each returns True when the thing is REFUSED, under module KM
# (the real Keeper rules, or a mutant of them).
# --------------------------------------------------------------------------
def _small():
    w = V.World([D, D, D, D], LIVE)
    return w, V.Kept(w)


def _k1_crossing_in_force(KM, w, event):
    lines = w.copy_of_lines()
    k1 = w.keepers[0]
    lines[k1.keeper_id] = lines[k1.keeper_id] + [event]
    return KM.View(w.view.anchors, lines).settle().in_force[k1.keeper_id]


def n1(KM):
    w, x = _small(); x.grow(); w.cross_all()
    f, p, s = B.clone(x.lineage), {"set": {"trait": "t", "value": 99}}, [8, 8, 0, 0]
    B.craft(f, x.auth, "mutation", p, s, L.make_token(x.P._private, x.P.carrier, B.tip_of(f, x.auth), "mutation", p, s),
            [Thief(k, 0) for k in w.keepers])
    return K.walk3(f, x.auth, w.terrain, w.peers, KM.View(w.view.anchors, w.view.lines))[0] is False


def n2(KM):
    w, _x = _small(); k1 = w.keepers[0]
    event = k1.build_crossing(LIVE, [], new_private=L.SIGNERS[LIVE].generate(), new_carrier=LIVE)[0]
    event["witnessed"] = [fellow_receipt(f, K.event_hash(event)) for f in w.keepers[1:]]
    return _k1_crossing_in_force(KM, w, event) == 1


def n3(KM):
    w, _x = _small(); k1 = w.keepers[0]
    event = k1.build_crossing(LIVE, [])[0]
    h = K.event_hash(event)
    event["witnessed"] = [fellow_receipt(k1, h), fellow_receipt(w.keepers[1], h), fellow_receipt(w.keepers[2], h)]
    return _k1_crossing_in_force(KM, w, event) == 1


def n4(KM):
    w, _x = _small(); k1 = w.keepers[0]
    event = k1.build_crossing(LIVE, [])[0]
    event["witnessed"] = [fellow_receipt(f, K.event_hash(event)) for f in w.keepers[1:3]]
    return _k1_crossing_in_force(KM, w, event) == 1


def n5(KM):
    w, _x = _small()
    stranger = V.KeeperNode("s1", LIVE, LIVE, w.ledger_dir, w.terrain, w.peers).found()
    lines = w.copy_of_lines(); lines[stranger.keeper_id] = stranger.line
    return KM.View(w.view.anchors, lines).settle().in_force[stranger.keeper_id] == 0


def n6(KM):
    w, _x = _small()
    ring = [V.KeeperNode(f"r{n}", LIVE, LIVE, w.ledger_dir, w.terrain, w.peers).found() for n in range(1, 5)]
    for a in ring:
        a.line[0]["beside"] = [fellow_receipt(b, K.event_hash(a.line[0])) for b in ring if b is not a]
    lines = w.copy_of_lines(); lines.update({a.keeper_id: a.line for a in ring})
    settled = KM.View(w.view.anchors, lines).settle().in_force
    return all(settled[a.keeper_id] == 0 for a in ring)


def n7(KM):
    w, x = _small(); x.grow()
    f, p, s = B.clone(x.lineage), {"set": {"trait": "t", "value": 99}}, [8, 8, 0, 0]
    B.craft(f, x.auth, "mutation", p, s, L.make_token(x.P._private, x.P.carrier, B.tip_of(f, x.auth), "mutation", p, s),
            [Thief(k, cite_seq=5, key_seq=0) for k in w.keepers])
    return K.walk3(f, x.auth, w.terrain, w.peers, KM.View(w.view.anchors, w.view.lines))[0] is False


def n8(KM):
    w, x = _small(); x.grow()
    lines = {kid: line for kid, line in w.view.lines.items() if kid != w.keepers[3].keeper_id}
    return K.walk3(x.lineage, x.auth, w.terrain, w.peers, KM.View(w.view.anchors, lines)) == (False, "keeper-not-settled", None)


def n9(KM):
    w, _x = _small(); k1 = w.keepers[0]
    event = k1.build_crossing(LIVE, [], old_private=L.SIGNERS[D].generate())[0]
    event["witnessed"] = [fellow_receipt(f, K.event_hash(event)) for f in w.keepers[1:]]
    return _k1_crossing_in_force(KM, w, event) == 1


CONTROLS = {"N1": n1, "N2": n2, "N3": n3, "N4": n4, "N5": n5, "N6": n6, "N7": n7, "N8": n8, "N9": n9}
MUTANTS = [
    ("M1 the arriving key need not match the commitment", 'if commitment(event["key"]) != line[i - 1]["next"]:', "if False:", "N2"),
    ("M2 a Keeper may witness its own crossing", "if who == kid:", "if False:", "N3"),
    ("M3 one fellow is enough", ">= QUORUM   # RULE quorum", ">= 1   # RULE quorum", "N4"),
    ("M4 any Keeper whose line holds together counts, in force or not", "if seq >= in_force.get(kid, 0):", "if seq >= self.key_valid.get(kid, 0):", "N6"),
    ("M5 the seal is not checked", 'if self.key_valid[kid] <= seq + 1 or digest(message) not in line[seq + 1]["sealed"]:', "if False:", "N1"),
    ("M6 the key being left need not sign", 'if not W.carrier_verify(keys[i - 1]["carrier"], keys[i - 1]["pub"], leave_message(h), event.get("sig_old")):', "if False:", "N9"),
    ("M7 any Keeper may be its own beginning", "if i == 0 and kid in self.anchors:", "if i == 0:", "N5"),
]


def mutant(old, new):
    source = open(K.__file__).read()
    assert source.count(old) == 1, old
    module = types.ModuleType("mlaa3_keeper_mutant")
    module.__file__ = K.__file__
    exec(compile(source.replace(old, new), "mlaa3_keeper_mutant", "exec"), module.__dict__)
    W.CARRIERS["keeper"] = K._Seat          # the mutant registered its own seat; put the real one back
    return module


# --------------------------------------------------------------------------
def controls():
    say("[C] Controls")
    w = V.World([D, D, LIVE, LIVE], LIVE); x = V.Kept(w, auth_carrier=D)
    x.grow()
    result("C1", "HOLDS" if wf(x.lineage, x) == (True, "ok", None) else "REFUSED")
    before = W.canon(x.lineage)
    w.cross_all()
    same = W.canon(x.lineage) == before
    ok = wf(x.lineage, x) == (True, "ok", None)
    grew = x.grow() == ("ACCEPT", "ok") and x.grow() == ("ACCEPT", "ok") and wf(x.lineage, x)[0]
    result("C2", "HOLDS" if same and ok and grew else "REFUSED",
           f"lineage byte-identical after four crossings: {same}; walks: {ok}; grows on under the new keys: {bool(grew)}; substrates now {sorted(set(k.substrate for k in w.keepers))}")
    bundle = {"lineage": x.lineage, "genesis_authorization": x.auth}
    tried = refused = 0
    for path in B.leaves(bundle):
        trial = B.clone(bundle)
        if not B.tamper_leaf(trial, path):
            continue
        tried += 1
        refused += K.walk3(trial["lineage"], trial["genesis_authorization"], w.terrain, w.peers, w.view)[0] is False
    result("C3", "REFUSED" if tried and refused == tried else "WELL-FORMED", f"{refused} of {tried} tampers refused")
    tried = stopped = 0
    for kid, line in w.view.lines.items():
        for path in B.leaves(line):
            lines = w.copy_of_lines()
            if not B.tamper_leaf(lines[kid], path):
                continue
            tried += 1
            stopped += K.View(w.view.anchors, lines).settle().in_force[kid] < len(line)
    result("C4", "REFUSED" if tried and stopped == tried else "WELL-FORMED", f"{stopped} of {tried} tampers of a Keeper's own line stop it at less than full length")
    say()


def rules():
    say("[N] The Keeper's rules, one refusal each")
    for pid, fn in CONTROLS.items():
        result(pid, "REFUSED" if fn(K) else "WELL-FORMED")
    say()


def forged_migration():
    say("[T1] The forged migration of 9 December")
    layouts = (("four first keys on the dead carrier, authority on it too", [D, D, D, D], D, None),
               ("three of four first keys on the dead carrier, authority on it too", [D, D, D, LIVE], D, None),
               ("four first keys on the dead carrier, authority safe, heir on it", [D, D, D, D], LIVE, D))
    a, b, d, e, notes, a3 = [], [], [], [], [], None
    for name, first, auth_carrier, heir_carrier in layouts:
        w = V.World(first, LIVE); x = V.Kept(w, auth_carrier, heir_carrier)
        x.grow(); x.grow()
        old_lines = w.copy_of_lines()                      # a reader's copies from before the Keepers moved
        w.cross_all(); x.grow()
        thieves = [Thief(k, 0) for k in w.keepers if k._carriers[0] == D]
        plain = forge(x, thieves)
        own, own_lines = forger_keepers(w, thieves)
        seated = forge(x, thieves, own)
        current = w.view_from(w.view.lines, own_lines)
        stale, stale_own = w.view_from(old_lines), w.view_from(old_lines, own_lines)
        ra, rd = wf(plain, x), wf(seated, x, current)
        rb1, rb2 = wf(plain, x, stale), wf(seated, x, stale_own)
        re1, re2 = audit(plain, x, stale), audit(seated, x, stale_own)
        a.append(ra[0] is False); d.append(rd[0] is False); b.append(rb1[0] and rb2[0])
        e.append(re1[0] == "INVALID" and re2[0] == "INVALID")
        a3 = a3 or re2
        notes.append(f"{name}: current lines -> plain {ra[1]}, own Keepers {rd[1]}; stale lines -> walks {rb1[0]}/{rb2[0]}; asked -> {re1[0]}/{re2[0]}")
    result("T1a", "REFUSED" if all(a) else "WELL-FORMED")
    result("T1b", "WELL-FORMED" if all(b) else "REFUSED")
    w = V.World([D, D, D, D], LIVE); x = V.Kept(w, D); x.grow(); x.grow()
    never = forge(x, [Thief(k, 0) for k in w.keepers])
    rc, rce = wf(never, x), audit(never, x)
    result("T1c", "WELL-FORMED" if rc[0] else "REFUSED")
    result("T1d", "REFUSED" if all(d) else "WELL-FORMED")
    result("T1e", "DETECTED" if all(e) and rce[0] == "INVALID" else "NOT STOPPED", f"Keepers never crossed, asked -> {rce[0]}")
    for note in notes:
        say(f"       {note}")
    say()
    return a3


def split_view():
    say("[T2] The split view")
    w = V.World([D, D, LIVE, LIVE], LIVE); x = V.Kept(w, D); x.grow()
    k1, k2, k3, _k4 = w.keepers
    forged, why = shown_to_one(x, k3, [Thief(k1, 0), Thief(k2, 0)], 1)
    grew = x.grow()
    signers = sorted(r["node"] for r in x.lineage["entries"][-1]["commit"]["receipts"])
    both = wf(forged, x)[0] and wf(x.lineage, x)[0]
    result("T2a", "WELL-FORMED" if both else "REFUSED",
           f"k3, shown only the forger's entry, signs: {why}; the real entry: {grew[0]}, signed by {', '.join(signers)}")
    reports = V.scout_round(w.keepers, x.id)
    result("T2b", "DETECTED" if reports else "NOT STOPPED", f"{len(reports)} pair(s) of Keepers hold different steps at slot {reports[0][0] if reports else '-'}")
    w.cross(k1); w.cross(k2)
    after_forged, after_real = wf(forged, x), wf(x.lineage, x)
    result("T2c", "RECOVERED" if after_forged[0] is False and after_real[0] else "NOT STOPPED",
           f"after k1 and k2 cross: forger's history {after_forged[1]}@{after_forged[2]}; real history walks: {after_real[0]}")
    say()


def thin_tip():
    say("[T3] The thin tip, and a Keeper that dies")
    w = V.World([D, LIVE, LIVE, LIVE], LIVE); x = V.Kept(w, LIVE); x.grow()
    w.keepers[3].down = True
    x.grow()
    w.keepers[3].down = False
    signers = sorted(r["node"] for r in x.lineage["entries"][-1]["commit"]["receipts"])
    before = W.canon(x.lineage)
    w.cross(w.keepers[0])
    held = wf(x.lineage, x)[0] and W.canon(x.lineage) == before
    result("T3a", "HOLDS" if held else "REFUSED", f"tip signed by {', '.join(signers)}; k1 then leaves the dying carrier; nothing re-signed")
    w = V.World([D, LIVE, LIVE, LIVE], LIVE); x = V.Kept(w, LIVE); x.grow()
    k1 = w.keepers[0]; k1.dead = k1.down = True
    x.grow()
    trial = swap_receipt(x.lineage, x.auth, "k4", Thief(k1, 0))
    result("T3b", "NOT STOPPED" if wf(trial, x)[0] else "REFUSED", "k1 died without crossing; a receipt forged with its last key is taken as its seat's")
    say()


def one_of_four():
    say("[T4] One Keeper of four has crossed")
    w = V.World([D, D, D, D], LIVE); x = V.Kept(w, D); x.grow(); x.grow()
    w.cross(w.keepers[0]); x.grow()
    forged = forge(x, [Thief(k, 0) for k in w.keepers[1:]])
    r, asked = wf(forged, x), audit(forged, x)
    result("T4", "WELL-FORMED" if r[0] else "REFUSED", f"asking the Keepers -> {asked[0]}")
    say()


def ring_and_one_hand():
    say("[T5] The ring, and three Keepers in one hand")
    result("T5a", "REFUSED" if n6(K) else "WELL-FORMED")
    w = V.World([LIVE] * 4, LIVE); x = V.Kept(w, LIVE); x.grow()
    k1, k2, _k3, k4 = w.keepers
    k4.down = True
    x.grow()                                   # history 1: k1, k2, k3 record it
    k4.down = False
    shown = {"genesis": x.lineage["genesis"], "entries": x.lineage["entries"][:-1]}
    class _At:                                 # x as it stood one step earlier, for building the second history
        lineage, auth, id, P = shown, x.auth, x.id, x.P
    other, why = shown_to_one(_At, k4, [Thief(k1, 0), Thief(k2, 0)], 2)
    two = wf(x.lineage, x)[0] and wf(other, x)[0]
    with_k4 = audit(x.lineage, x)
    without = audit(x.lineage, x, reachable={kid: n for kid, n in w.registry.items() if n is not k4})
    ok = two and with_k4[0] == "DISPUTED" and without[0] == "VALID"
    result("T5b", "NOT STOPPED" if ok else "REFUSED",
           f"k4, shown a second history, signs: {why}; both walk: {two}; asked with k4 -> {with_k4[0]}; with k4 unreachable -> {without[0]}")
    say()


def stolen_key():
    say("[T6] A Keeper's own key is stolen")
    w = V.World([LIVE] * 4, LIVE); x = V.Kept(w, LIVE); x.grow()
    k1 = w.keepers[0]
    k1.down = True
    x.grow()
    k1.down = False
    trial = swap_receipt(x.lineage, x.auth, "k4", Thief(k1, 0))
    result("T6a", "NOT STOPPED" if wf(trial, x)[0] else "REFUSED")
    event = k1.build_crossing(LIVE, [], new_private=L.SIGNERS[LIVE].generate(), new_carrier=LIVE)[0]
    event["witnessed"] = [fellow_receipt(f, K.event_hash(event)) for f in w.keepers[1:]]
    result("T6b", "REFUSED" if _k1_crossing_in_force(K, w, event) == 1 else "NOT STOPPED", "even with three fellows witnessing it")
    w.cross(k1)
    fell, real = wf(trial, x), wf(x.lineage, x)
    result("T6c", "RECOVERED" if fell[0] is False and real[0] else "NOT STOPPED", f"forged receipt: {fell[1]}@{fell[2]}; the real entry still walks: {real[0]}")
    w = V.World([LIVE] * 4, LIVE); k1 = w.keepers[0]
    event = k1.build_crossing(LIVE, [])[0]                 # the thief holds the committed next key too
    event["witnessed"] = [fellow_receipt(f, K.event_hash(event)) for f in w.keepers[1:]]
    result("T6d", "NOT STOPPED" if _k1_crossing_in_force(K, w, event) == 2 else "REFUSED")
    say()


def orphan():
    say("[T7] The orphan")
    w = V.World([D, D, D, D], LIVE); x = V.Kept(w, LIVE); x.grow()
    proposal = {"key_id": W.kid(x.P.public)}
    for node in w.keepers[:3]:
        node.operator_approve("revoke", x.id, x.gate.tip, proposal)
    revoked = x.gate.submit_governance("revoke", proposal, {"type": "emergency"})
    before = W.canon(x.lineage)
    w.cross_all()
    held = wf(x.lineage, x)[0] and W.canon(x.lineage) == before
    stuck = x.grow()
    result("T7", "HOLDS" if revoked == ("ACCEPT", "ok") and held else "REFUSED",
           f"authority revoked, no heir; four Keepers then cross on their own; lineage unchanged and walks: {held}; a new entry: {stuck[0]} ({stuck[1]})")
    result("T8", "NOT BUILT")
    say()


def audits(a3):
    say("[A] Asking the Keepers")
    w = V.World([D, D, LIVE, LIVE], LIVE); x = V.Kept(w, D); x.grow(); x.grow(); x.grow()
    result("A1", "HOLDS" if audit(x.lineage, x)[0] == "VALID" else "REFUSED")
    result("A2", "DETECTED" if audit(B.cut(x.lineage, 1), x)[0] == "BEHIND" else "NOT STOPPED")
    result("A3", "DETECTED" if a3 and a3[0] == "INVALID" else "NOT STOPPED", f"{a3[0]}: {a3[1]}" if a3 else "")
    result("A4", "WELL-FORMED" if audit(x.lineage, x, reachable={})[0] == "WELL-FORMED" else "REFUSED")
    say()


def mutation_lane():
    say("[M] Mutation lane: break one Keeper rule at a time; its control must flip")
    caught = []
    for name, old, new, control in MUTANTS:
        flipped = CONTROLS[control](mutant(old, new)) is False
        still = CONTROLS[control](K) is True
        caught.append(flipped and still)
        say(f"       {'caught   ' if flipped and still else 'SURVIVED '} {name}  (control {control})")
    K.set_view(None)
    result("M", "REFUSED" if all(caught) else "WELL-FORMED", f"{sum(caught)} of {len(caught)} mutants caught")
    say()


def extras():
    say("[X] Found while building; not in the sealed list")
    w = V.World([LIVE] * 4, LIVE)
    P, O = L.ExternalPrincipal(LIVE), L.Organism()
    heir = {"carrier": "keeper", "pub": w.keepers[0].keeper_id}
    lineage, auth = L.found_lineage(P, O, [1, 1, 0, 0], [k.public for k in w.keepers], [heir])
    got = K.walk3(lineage, auth, w.terrain, w.peers, w.view)
    EXTRA.append(("X1", got == (False, "keeper-may-not-authorize", None)))
    say(f"  X1   a Keeper named as an heir to authority: {got[1]}  (K2: a Keeper witnesses and does nothing else)")
    say()


def main():
    actual = hashlib.sha256(open(PREREG, "rb").read()).hexdigest()
    say("MLAA v0.3 battery -- the Keeper, against predictions sealed before it was built")
    say(f"predictions file sha256: {actual}  ({'matches the seal' if actual == SEALED else 'DOES NOT MATCH THE SEAL'})")
    say(f"dead carrier: {D}. live carrier: {LIVE}. v0.2 sources: imported unmodified.")
    say()
    controls(); rules()
    a3 = forged_migration()
    split_view(); thin_tip(); one_of_four(); ring_and_one_hand(); stolen_key(); orphan(); audits(a3)
    mutation_lane(); extras()
    surprises = [r for r in ROWS if r[1] != r[2]]
    say("SUMMARY")
    say(f"  predictions sealed: {len(PRED)}; run: {len(ROWS)}; as predicted: {len(ROWS) - len(surprises)}; surprises: {len(surprises)}")
    for pid, want, got, _detail in surprises:
        say(f"  SURPRISE {pid}: predicted {want}, got {got}")
    by = {}
    for _pid, _want, got, _d in ROWS:
        by[got] = by.get(got, 0) + 1
    say("  outcomes: " + ", ".join(f"{label} {n}" for label, n in sorted(by.items())))
    say(f"  extras: {sum(1 for _n, ok in EXTRA if ok)} of {len(EXTRA)} behaved as built")
    return 0 if actual == SEALED and len(ROWS) == len(PRED) else 1


if __name__ == "__main__":
    raise SystemExit(main())
