#!/usr/bin/env python3
"""
MLAA v0.4 battery -- the one-use Keeper, against the predictions sealed before it was built.

usage: mlaa4_battery.py <dir holding the frozen v0.2 sources> [live carrier: ed448 | ml-dsa-65]

MODEL of a dead carrier, as sealed: the forger is handed every key on that
carrier that was ever REVEALED. A key published only as a hash is not handed
over. No carrier is actually broken here.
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
import mlaa4_keeper as K          # noqa: E402
import mlaa4_live as V            # noqa: E402

D = "ed25519"                     # the carrier that dies
PREREG = os.path.join(HERE, "PREREG_v0_4.json")
SEALED = open(os.path.join(HERE, "PREREG_v0_4.sha256")).read().split()[0]
PRED = json.load(open(PREREG))["predictions"]
ROWS, EXTRA = [], []
OK = ("ACCEPT", "ok")


def say(line=""):
    print(line)


def result(pid, got, detail=""):
    want = PRED[pid][0]
    ROWS.append((pid, want, got, detail))
    mark = "as predicted" if got == want else "SURPRISE"
    say(f"  {pid:<4} {mark:<13} predicted {want:<12} got {got:<12} {PRED[pid][1]}")
    if detail:
        say(f"       {detail}")


def extra(xid, ok, text):
    EXTRA.append((xid, ok))
    say(f"  {xid:<4} {'as built' if ok else 'NOT AS BUILT'}  {text}")


# --------------------------------------------------------------------------
# The forger's tools
# --------------------------------------------------------------------------
class ForgedSeat:
    """Signs as one seat by writing testimonies into a COPY of that seat's
    line, with keys the forger holds, in the order it holds them."""

    def __init__(self, node, line_copy, keys):
        self.id, self.line_id, self.copy, self.keys = node.id, node.line_id, line_copy, list(keys)
        self._private = self

    def sign(self, message: bytes) -> bytes:
        carrier, private = self.keys.pop(0)
        seq = len(self.copy)
        self.copy.append(V.testimony(seq, K.event_hash(self.copy[-1]), carrier, private, message))
        return K.blob(seq)

    def beside(self, found_event) -> dict:
        return {"line": self.line_id, "seq": json.loads(self.sign(K.beside_message(K.event_hash(found_event))))["seq"]}


class OwnHand:
    """A line used directly by the hand that holds it, around its own
    exact-successor witness."""

    def __init__(self, node):
        self.id, self.node, self._private = node.id, node, self

    def sign(self, message: bytes) -> bytes:
        return self.node.testify(message)


class Cite:
    """Signs as a seat by pointing at a position. Writes nothing."""

    def __init__(self, node, seq):
        self.id, self.seq, self._private = node.id, seq, self

    def sign(self, _message: bytes) -> bytes:
        return K.blob(self.seq)


def wf(lineage, x, view=None):
    return K.walk4(lineage, x.auth, x.world.terrain, x.world.peers, view if view is not None else x.world.view)


def why(r):
    return "walks" if r[0] else f"{r[1]}{'' if r[2] is None else '@' + str(r[2])}"


def audit(lineage, x, view=None, reachable=None):
    return V.audit4(lineage, x.auth, x.world.terrain, x.world.peers, view if view is not None else x.world.view,
                    x.world.registry if reachable is None else reachable)


def forge(x, seats, own_lines=None):
    """A fork from the genesis, made only with what the forger holds.
    With `own_lines`, the forger first seats lines of its own."""
    f, auth = B.cut(x.lineage, 0), x.auth
    pos = lambda: list(B.forced_state(f, auth)["sdkp"])                      # noqa: E731
    if x.P.carrier == D:
        signer = x.P
    elif x.heir is not None and x.heir.carrier == D:
        state = B.forced_state(f, auth)
        B.craft(f, auth, "revoke", {"key_id": W.kid(state["principal"])}, pos(), {"type": "emergency"}, seats)
        tip, p = B.tip_of(f, auth), {"new_principal": x.heir.public}
        basis = {"kind": "silence", "receipts": B.silence_by(seats, x.id, tip)}
        B.craft(f, auth, "succession", p, pos(), x.heir.take_up(tip, p, pos(), basis), seats)
        signer = x.heir
    else:
        return None
    token = lambda kind, p, s: L.make_token(signer._private, signer.carrier, B.tip_of(f, auth), kind, p, s)   # noqa: E731
    signers = seats
    if own_lines:
        p = {"witnesses": [k.public for k in own_lines]}
        B.craft(f, auth, "witness_change", p, pos(), token("witness_change", p, pos()), seats)
        signers = own_lines
    p, s = {"set": {"trait": "allegiance", "value": 1}}, [9, 9, 0, 0]
    B.craft(f, auth, "mutation", p, s, token("mutation", p, s), signers)
    return f


def forger_lines(world, seats):
    """Four lines the forger founds for itself, 'beside' the lines it robbed."""
    made = []
    for n in range(1, 5):
        line = world.line(f"x{n}", LIVE)
        line.line[0]["beside"] = [seat.beside(line.line[0]) for seat in seats[:3]]
        made.append(line)
    return made, {k.line_id: k.line for k in made}


def shown_to_one(x, keeper, others, value):
    """An entry at x's tip, signed by the stolen authority key, carrying
    testimonies from `others` and ONE real receipt from a living line shown only this."""
    state = B.forced_state(x.lineage, x.auth)
    p, s = {"set": {"trait": "allegiance", "value": value}}, [7, 7, 0, 0]
    entry = {"kind": "mutation", "proposal": p, "sdkp": s, "commit": None, "biography_hash": W.ZERO,
             "token": L.make_token(x.P._private, x.P.carrier, B.tip_of(x.lineage, x.auth), "mutation", p, s)}
    entry["biography_hash"] = W.biography_hash(state["prior_hash"], entry)
    receipt, reason = keeper.commit(x.id, entry)
    entry["commit"] = {"receipts": B.receipts_by(others, B.forced_step(state, entry)["cp_hash"]) + ([receipt] if receipt else [])}
    out = B.clone(x.lineage)
    out["entries"].append(entry)
    return out, reason


def swap_receipt(lineage, auth, drop_node, seat):
    """Replace one real receipt on the last entry with one made by `seat`."""
    trial = B.clone(lineage)
    cp = B.forced_state(trial, auth)["cp_hash"]
    kept = [r for r in trial["entries"][-1]["commit"]["receipts"] if r["node"] != drop_node]
    trial["entries"][-1]["commit"]["receipts"] = kept + B.receipts_by([seat], cp)
    return trial


def signers_of(entry):
    return ", ".join(sorted(r["node"] for r in entry["commit"]["receipts"]))


# --------------------------------------------------------------------------
# Rule controls. Each returns True when the thing is REFUSED, under module KM
# (the real line rules, or a mutant of them).
# --------------------------------------------------------------------------
def _small(batch=8):
    w = V.World([D, D, D, D], LIVE, batch)
    return w, V.Kept(w)


def _stops_before(KM, w, node, events) -> bool:
    lines = w.copy_of_lines()
    lines[node.line_id] = lines[node.line_id] + events
    return KM.View(w.view.anchors, lines).settle().length[node.line_id] == len(lines[node.line_id]) - len(events)


def _next(node):
    return len(node.line), K.event_hash(node.line[-1])


def _entry_with(x, signers):
    f, p, s = B.clone(x.lineage), {"set": {"trait": "t", "value": 99}}, [8, 8, 0, 0]
    B.craft(f, x.auth, "mutation", p, s, L.make_token(x.P._private, x.P.carrier, B.tip_of(f, x.auth), "mutation", p, s), signers)
    return f


def n1(KM):
    w, x = _small(); x.grow(); k1 = w.keepers[0]
    _seq, carrier, private = k1._spent[-1]
    return _stops_before(KM, w, k1, [V.testimony(*_next(k1), carrier, private, b"a second thing")])


def n2(KM):
    w, _x = _small(); k1 = w.keepers[0]
    return _stops_before(KM, w, k1, [V.testimony(*_next(k1), LIVE, L.SIGNERS[LIVE].generate(), b"a thing")])


def n3(KM):
    w, _x = _small(); k1 = w.keepers[0]
    rogue = V.Outside(LIVE, LIVE)
    hashes = k1._make(2, LIVE)[1]
    return _stops_before(KM, w, k1, [rogue._event("grant", *_next(k1), hashes, rogue._now, rogue._next)])


def n4(KM):
    w, _x = _small(); stranger = w.line("s1")
    lines = w.copy_of_lines(); lines[stranger.line_id] = stranger.line
    return stranger.line_id not in KM.View(w.view.anchors, lines).settle().in_force


def n5(KM):
    w, _x = _small()
    ring = [w.line(f"r{n}") for n in range(1, 5)]
    for a in ring:
        others = [b for b in ring if b is not a]
        for b in others:
            b.operator_decides(a.line_id)
        assert a.ask_beside(others) == ["ok", "ok", "ok"]
    lines = w.copy_of_lines(); lines.update({a.line_id: a.line for a in ring})
    return not (set(a.line_id for a in ring) & KM.View(w.view.anchors, lines).settle().in_force)


def n6(KM):
    w, x = _small(); x.grow()
    f = _entry_with(x, [Cite(k, len(k.line) + 5) for k in w.keepers])
    return K.walk4(f, x.auth, w.terrain, w.peers, KM.View(w.view.anchors, w.view.lines))[0] is False


def n7(KM):
    w, x = _small(); x.grow()
    f = _entry_with(x, [Cite(k, len(k.line) - 1) for k in w.keepers])      # each line's testimony about the entry before
    return K.walk4(f, x.auth, w.terrain, w.peers, KM.View(w.view.anchors, w.view.lines))[0] is False


def n8(KM):
    w, _x = _small(); k1 = w.keepers[0]
    carrier, private = k1._store[1]                                          # the second unused Keeper, ahead of the first
    return _stops_before(KM, w, k1, [V.testimony(*_next(k1), carrier, private, b"a thing")])


def n9(KM):
    w, _x = _small(); stranger = w.line("s1")
    for fellow in w.keepers[1:3]:
        fellow.operator_decides(stranger.line_id)
    assert stranger.ask_beside(w.keepers[1:]) == ["ok", "ok", "no-operator-decision"]
    lines = w.copy_of_lines(); lines[stranger.line_id] = stranger.line
    return stranger.line_id not in KM.View(w.view.anchors, lines).settle().in_force


def r1(KM):
    """Not sealed. A Keeper of the old batch, never used, testifies after the next grant."""
    w, _x = _small(); k1 = w.keepers[0]
    carrier, private = k1._store[0]
    k1.grant()
    return _stops_before(KM, w, k1, [V.testimony(*_next(k1), carrier, private, b"a thing")])


def r2(KM):
    """Not sealed. A founding that fixes one of its own Keepers as the line's next authority."""
    outside = V.Outside(LIVE, LIVE)
    keeper = (LIVE, L.SIGNERS[LIVE].generate())
    outside._next = keeper
    event = outside.found([K.commitment(L.public_of(*keeper)), K.commitment(L.public_of(LIVE, L.SIGNERS[LIVE].generate()))])
    return KM.founding_holds(event) is None


def r3(KM):
    """Not sealed. The lineage's authority key is also fixed, by hash, as a Keeper of a line that witnesses it."""
    w, _x = _small(); k1 = w.keepers[0]
    P, O = L.ExternalPrincipal(LIVE), L.Organism()
    keys, hashes = k1._make(2, LIVE)
    keys[1], hashes[1] = (LIVE, P._private), K.commitment(P.public)
    k1.line.append(k1.outside.grant(*_next(k1), hashes)); k1._store = keys
    lineage, auth = L.found_lineage(P, O, [1, 1, 0, 0], [k.public for k in w.keepers], [])
    return KM.walk4(lineage, auth, w.terrain, w.peers, KM.View(w.view.anchors, w.view.lines))[1] == "role-overlap"


CONTROLS = {"N1": n1, "N2": n2, "N3": n3, "N4": n4, "N5": n5, "N6": n6, "N7": n7, "N8": n8, "N9": n9, "R1": r1, "R2": r2, "R3": r3}
MUTANTS = [
    ("M1 a testimony by any key counts; the batch is not checked",
     'if state["used"] >= len(state["pool"]) or commitment(event["key"]) != state["pool"][state["used"]]:', "if False:", "N2"),
    ("M2 a grant need not come from the key the authority fixed earlier",
     'if commitment(event["authority"]) != state["next_authority"]:', "if False:", "N3"),
    ("M3 one fellow beside a founding is enough", ">= QUORUM   # RULE quorum", ">= 1   # RULE quorum", "N9"),
    ("M4 any line that holds together counts, in force or not", "if lid not in in_force:", "if False:", "N5"),
    ("M5 a testimony counts whatever it is about", 'if event["digest"] != digest(message):', "if False:", "N7"),
    ("M6 any line may be its own beginning", "if lid in self.anchors:", "if True:", "N4"),
]
MUTANTS_NOT_SEALED = [
    ("M7 a grant retires nothing", 'state["pool"] = state["pool"][:state["used"]] + list(event["batch"])',
     'state["pool"] = state["pool"] + list(event["batch"])', "R1"),
    ("M8 a Keeper may be its own line's authority", 'if (fixed | state["keepers"]) & (outside | state["authorities"]):', "if False:", "R2"),
    ("M9 the lineage's authority may also be one of its Keepers",
     'if any(commitment(key) in line["keepers"] | line["authorities"] for key in principals):', "if False:", "R3"),
]


def mutant(old, new):
    source = open(K.__file__).read()
    assert source.count(old) == 1, old
    module = types.ModuleType("mlaa4_keeper_mutant")
    module.__file__ = K.__file__
    exec(compile(source.replace(old, new), "mlaa4_keeper_mutant", "exec"), module.__dict__)
    W.CARRIERS[K.SEAT] = K._Seat            # the mutant registered its own seat; put the real one back
    return module


# --------------------------------------------------------------------------
def controls():
    say("[C] Controls")
    w = V.World([D, D, LIVE, LIVE], LIVE); x = V.Kept(w, auth_carrier=D)
    x.grow()
    result("C1", "HOLDS" if wf(x.lineage, x) == (True, "ok", None) else "REFUSED")
    before, left = W.canon(x.lineage), [k.supply for k in w.keepers]
    granted = w.grant_all()
    same = W.canon(x.lineage) == before
    ok = wf(x.lineage, x) == (True, "ok", None)
    grew = x.grow() == OK and x.grow() == OK and wf(x.lineage, x)[0]
    early = W.canon(x.lineage["entries"][:1]) == W.canon(json.loads(before)["entries"])
    now = sorted(set(k.line[-1]["key"]["carrier"] for k in w.keepers))
    result("C2", "HOLDS" if all(granted) and same and ok and grew and early and now == [LIVE] else "REFUSED",
           f"lineage byte-identical after four grants: {same}; walks: {ok}; grows on: {bool(grew)}; earlier entries unchanged: {early}; "
           f"Keepers now testifying are on {now}; unused Keepers the grants retired, per line: {left}")
    bundle = {"lineage": x.lineage, "genesis_authorization": x.auth}
    tried = refused = 0
    for path in B.leaves(bundle):
        trial = B.clone(bundle)
        if not B.tamper_leaf(trial, path):
            continue
        tried += 1
        refused += K.walk4(trial["lineage"], trial["genesis_authorization"], w.terrain, w.peers, w.view)[0] is False
    result("C3", "REFUSED" if tried and refused == tried else "WELL-FORMED", f"{refused} of {tried} tampers refused")
    fifth = w.line("k5")
    for fellow in w.keepers[1:]:
        fellow.operator_decides(fifth.line_id)
    fifth.ask_beside(w.keepers[1:])
    held = w.copy_of_lines(); held[fifth.line_id] = B.clone(fifth.line)
    whole = K.View(w.view.anchors, held).settle()
    sound = all(whole.length[lid] == len(line) and lid in whole.in_force for lid, line in held.items())
    tried = stopped = 0
    for lid, line in held.items():
        for path in B.leaves(line):
            lines = B.clone(held)
            if not B.tamper_leaf(lines[lid], path):
                continue
            tried += 1
            view = K.View(w.view.anchors, lines).settle()
            stopped += view.length[lid] < len(line) or lid not in view.in_force
    result("C4", "REFUSED" if sound and tried and stopped == tried else "WELL-FORMED",
           f"{stopped} of {tried} tampers, over four first lines and one line founded beside three; untampered, all five in force: {sound}")
    say()


def rules():
    say("[N] The line's rules, one refusal each")
    for pid in ("N1", "N2", "N3", "N4", "N5", "N6", "N7", "N8", "N9"):
        result(pid, "REFUSED" if CONTROLS[pid](K) else "WELL-FORMED")
    say()


def holes():
    say("[H] The five holes of v0.3, as tests")
    w = V.World([LIVE] * 4, LIVE); x = V.Kept(w, LIVE); k1, k2, k3, k4 = w.keepers
    x.grow(); k4.down = True; x.grow(); k4.down = False
    thin = signers_of(x.lineage["entries"][-1])
    seq, carrier, private = k1._spent[-1]                 # the Keeper that witnessed the thin tip, used a second time
    genuine = B.clone(k1.line)
    altered = genuine[:seq] + [V.testimony(seq, genuine[seq]["prev"], carrier, private, b"something else")]
    reader = w.view_from(w.copy_of_lines())
    shown = reader.take(k1.line_id, altered)
    r = wf(x.lineage, x, reader)
    result("H1a", "HOLDS" if r[0] and shown[0] == "conflict" else "REFUSED",
           f"thin tip signed by {thin}; k1's line is shown with that testimony replaced; the reader's answer: {shown[0]} at position {shown[1]}; lineage {why(r)}")
    one = K.duplicity(k1.line_id, genuine, altered)
    base = B.clone(k2.line)
    first = k2.grant()                                     # and the outside of a line that grants twice at one position
    second = k2.outside._event("grant", first["seq"], first["prev"], k2._make(2, LIVE)[1], k2.outside._now, (LIVE, L.SIGNERS[LIVE].generate()))
    two = K.duplicity(k2.line_id, base + [first], base + [second])
    result("H1b", "DETECTED" if one and one["one_key"] and two and two["one_key"] else "NOT STOPPED",
           f"two testimonies under one Keeper key at position {one['seq'] if one else '-'}; two grants under one authority key at position {two['seq'] if two else '-'}")
    lone = w.view_from({**w.copy_of_lines(), k1.line_id: B.clone(altered)})
    r = wf(x.lineage, x, lone)
    result("H1c", "NOT STOPPED" if r[0] is False else "HOLDS", f"that reader, on the genuine lineage: {why(r)}")
    late = k4.late_witness(x.lineage, 1)
    again = B.clone(x.lineage)
    again["entries"][1]["commit"]["receipts"] = [e for e in again["entries"][1]["commit"]["receipts"] if e["node"] != "k1"] + [late]
    took = lone.take(k4.line_id, k4.line)
    r, r_genuine = wf(again, x, lone), wf(again, x)
    unchanged = B.forced_state(again, x.auth)["cp_hash"] == B.forced_state(x.lineage, x.auth)["cp_hash"]
    result("H1d", "RECOVERED" if late and took[0] == "taken" and r[0] and r_genuine[0] and unchanged else "NOT STOPPED",
           f"k4 follows what it missed and testifies; the entry is shown with {signers_of(again['entries'][1])}; that reader: {why(r)}; "
           f"a reader holding the genuine lines: {why(r_genuine)}; every hash in the lineage unchanged: {unchanged}")

    w = V.World([LIVE] * 4, LIVE); s = w.line("s1")
    answers = s.ask_beside(w.keepers[1:])
    view = w.view_from(w.view.lines, {s.line_id: s.line})
    P, O = L.ExternalPrincipal(LIVE), L.Organism()
    seated, sauth = L.found_lineage(P, O, [1, 1, 0, 0], [s.public] + [k.public for k in w.keepers[1:]], [])
    r = K.walk4(seated, sauth, w.terrain, w.peers, view)
    result("H4a", "REFUSED" if not view.knows(s.line_id) and r[0] is False else "WELL-FORMED",
           f"the three answer: {', '.join(answers)}; a lineage that seats the stranger: {why(r)}")
    for fellow in w.keepers[1:]:
        fellow.operator_decides(s.line_id)
    answers = s.ask_beside(w.keepers[1:])
    view = w.view_from(w.view.lines, {s.line_id: s.line})
    r = K.walk4(seated, sauth, w.terrain, w.peers, view)
    result("H4b", "HOLDS" if view.knows(s.line_id) and r[0] else "REFUSED",
           f"the three answer: {', '.join(answers)}, each spending one Keeper; the lineage that seats it: {why(r)}")
    bad = B.clone(w.line("s2").line[0])
    bad["sig"] = ("1" if bad["sig"][0] == "0" else "0") + bad["sig"][1:]
    for fellow in w.keepers[1:]:
        fellow.operator_decides(K.line_id(bad))
    looked = [fellow.stand_beside(bad)[1] for fellow in w.keepers[1:]]
    extra("X1", looked == ["founding-does-not-hold"] * 3, f"operators said yes to a founding whose signature is bad; the fellows look, and answer: {looked[0]}")

    w = V.World([LIVE] * 4, LIVE)
    k5 = w.line("k5")
    for fellow in w.keepers[1:]:
        fellow.operator_decides(k5.line_id)
    k5.ask_beside(w.keepers[1:])
    w.view.lines[k5.line_id] = k5.line
    heir = {"carrier": K.SEAT, "pub": k5.line_id}
    P, O = L.ExternalPrincipal(LIVE), L.Organism()
    donor, dauth = L.found_lineage(P, O, [1, 1, 0, 0], [k.public for k in w.keepers], [heir])
    donor_id = donor["genesis"]["lineage_id"]
    alone = K.walk4(donor, dauth, w.terrain, w.peers, w.view)
    state = B.forced_state(donor, dauth); pos, tip = list(state["sdkp"]), B.tip_of(donor, dauth)
    proposal = {"new_principal": heir}
    binding = W.binding_for(tip, "succession", proposal, pos)
    token = {"type": "successor", "carrier": K.SEAT, "key_id": W.key_id(K.SEAT, k5.line_id), "binding": binding,
             "sig": k5.testify(W.accept_message(binding)).hex(),
             "basis": {"kind": "handoff", "sig": P._private.sign(W.handoff_message(binding)).hex()}}
    B.craft(donor, dauth, "succession", proposal, pos, token, [OwnHand(k) for k in w.keepers])
    rec = V.Kept(w, LIVE); rec.grow()
    seg = W.H("segment", W.canon({"trait": "patience", "value": 2}))
    out, s_out, tip = {"to": rec.id, "segment_hash": seg, "recipient_tip": rec.gate.tip}, [5, 5, 0, 0], B.tip_of(donor, dauth)
    binding = W.binding_for(tip, "transfer_out", out, s_out)
    token = {"type": "authority", "carrier": K.SEAT, "key_id": W.key_id(K.SEAT, k5.line_id), "binding": binding,
             "sig": k5.testify(W.token_message(binding)).hex()}
    B.craft(donor, dauth, "transfer_out", out, s_out, token, [OwnHand(k) for k in w.keepers])
    w.peers[donor_id] = {"lineage": donor, "genesis_authorization": dauth}
    with K.using(w.view):
        inner = W.walk(donor, dauth, w.terrain, w.peers)
    delivery, s_in = {"from": donor_id, "donor_biography_hash": B.tip_of(donor, dauth), "segment_hash": seg}, [6, 6, 0, 0]
    gate = L.generational_step(rec.gate, rec.D, rec.O, rec.P, "transfer_in", delivery, s_in)
    forced = B.clone(rec.lineage)
    B.craft(forced, rec.auth, "transfer_in", delivery, s_in,
            L.make_token(rec.P._private, rec.P.carrier, B.tip_of(forced, rec.auth), "transfer_in", delivery, s_in), [OwnHand(k) for k in w.keepers])
    with K.using(w.view):
        v02 = W.walk(forced, rec.auth, w.terrain, w.peers)
    r = K.walk4(forced, rec.auth, w.terrain, w.peers, w.view)
    result("H5", "REFUSED" if inner[0] and v02[0] and r[0] is False and r[1] == "donor:keeper-may-not-authorize" else "WELL-FORMED",
           f"the donor read on its own: {why(alone)}; the v0.2 walk alone, on the donor: {why(inner + (None,) if len(inner) == 2 else inner)}; "
           f"the recipient with the delivery forced in, v0.2 walk alone: {why(v02)}; v0.4 walk: {why(r)}")
    extra("X2", gate[0] == "REJECT" and "donor:keeper-may-not-authorize" in gate[1], f"the recipient's living lines are asked to take that delivery in: {gate[0]} ({gate[1]})")
    say()


def the_outside():
    say("[O] The count, and the outside")
    w = V.World([LIVE] * 4, LIVE, batch=3); x = V.Kept(w, LIVE)
    first = [x.grow() for _ in range(3)]
    for k in w.keepers:
        k.outside.silent = True
    asked, before = w.grant_all(), W.canon(x.lineage)
    stopped = x.grow()
    supplies = [k.supply for k in w.keepers]
    intact = W.canon(x.lineage) == before and wf(x.lineage, x)[0]
    result("O2", "STOPS" if first == [OK] * 3 and asked == [None] * 4 and stopped == ("REJECT", "quorum:no-keeper-left") and supplies == [0] * 4 and intact
           else "NOT STOPPED",
           f"three entries on a batch of three; the outside, asked: {asked.count(None)} of 4 silent; the next entry: {stopped[0]} ({stopped[1]}); "
           f"supply per line {supplies}; what was already written still walks: {intact}")
    for k in w.keepers:
        k.outside.silent = False
    granted, resumed = w.grant_all(3), x.grow()
    result("O3", "HOLDS" if all(granted) and resumed == OK and wf(x.lineage, x)[0] else "REFUSED", f"four grants of three; the next entry: {resumed[0]}")

    w = V.World([D, LIVE, LIVE, LIVE], LIVE); x = V.Kept(w, LIVE); x.grow(); x.grow()
    k1 = w.keepers[0]; k1.dead = k1.down = True
    x.grow()
    tries, notes = [("a key it revealed, used again", k1.revealed(D)[-1]), ("a key of the thief's own", (LIVE, L.SIGNERS[LIVE].generate()))], []
    for name, key in tries:
        line_copy = B.clone(k1.line)
        trial = swap_receipt(x.lineage, x.auth, "k4", ForgedSeat(k1, line_copy, [key]))
        took = w.view_from(w.copy_of_lines()).take(k1.line_id, line_copy)
        r = wf(trial, x, w.view_from({**w.copy_of_lines(), k1.line_id: line_copy}))
        notes.append((took[0] == "refused" and r[0] is False, f"{name}: the reader's answer to the longer copy: {took[0]}; made to hold it anyway: {why(r)}"))
    result("O4", "REFUSED" if all(ok for ok, _t in notes) else "NOT STOPPED", "; ".join(t for _ok, t in notes))

    w = V.World([LIVE] * 4, LIVE); x = V.Kept(w, LIVE); x.grow(); k1 = w.keepers[0]
    k1.down = True; x.grow(); k1.down = False
    line_copy = B.clone(k1.line)
    trial = swap_receipt(x.lineage, x.auth, "k4", ForgedSeat(k1, line_copy, [k1._store[0]]))      # the next unused Keeper, taken from the store
    reader = w.view_from(w.copy_of_lines())
    took = reader.take(k1.line_id, line_copy)
    r = wf(trial, x, reader)
    result("O6a", "NOT STOPPED" if took[0] == "taken" and r[0] else "REFUSED", f"the reader's answer to the thief's copy: {took[0]}; the entry with a forged testimony from k1: {why(r)}")
    x.grow()
    evidence, shown = K.duplicity(k1.line_id, k1.line, line_copy), reader.take(k1.line_id, k1.line)
    result("O6b", "DETECTED" if evidence and evidence["one_key"] and shown[0] == "conflict" else "NOT STOPPED",
           f"two testimonies under one Keeper key at position {evidence['seq'] if evidence else '-'}; the reader who took the thief's copy, shown the genuine line: {shown[0]}")
    say()


def forged_migration():
    say("[T1] The forged migration of 9 December")
    layouts = (("four lines' first batches on the dead carrier, authority on it too", [D, D, D, D], D, None),
               ("three of four on the dead carrier, authority on it too", [D, D, D, LIVE], D, None),
               ("four on the dead carrier, authority safe, heir on it", [D, D, D, D], LIVE, D))
    a, b, c, d, notes = [], [], [], [], []
    for name, first, auth_carrier, heir_carrier in layouts:
        w = V.World(first, LIVE, batch=12)
        old = w.copy_of_lines()                            # a reader's copies from the founding, before any testimony
        x = V.Kept(w, auth_carrier, heir_carrier)
        for _ in range(10):
            x.grow()
        w.grant_all(); x.grow()                            # the lines move to the live carrier, and go on
        robbed = [k for k in w.keepers if k.first_carrier == D]
        copies = {k.line_id: B.clone(old[k.line_id]) for k in robbed}
        plain = forge(x, [ForgedSeat(k, copies[k.line_id], k.revealed(D)) for k in robbed])
        copies2 = {k.line_id: B.clone(old[k.line_id]) for k in robbed}
        seats2 = [ForgedSeat(k, copies2[k.line_id], k.revealed(D)) for k in robbed]
        own, own_lines = forger_lines(w, seats2)
        seated = forge(x, seats2, own)
        current = w.view_from(w.copy_of_lines())
        shown = sorted(set(current.take(lid, line)[0] for lid, line in copies.items()))
        ra = wf(plain, x, current)
        rd = wf(seated, x, w.view_from(w.copy_of_lines(), own_lines))
        stale, stale2 = w.view_from(old, copies), w.view_from(old, {**copies2, **own_lines})
        rb, rb2 = wf(plain, x, stale), wf(seated, x, stale2)
        rc, rc2 = audit(plain, x, stale), audit(seated, x, stale2)
        a.append(ra[0] is False and shown == ["conflict"]); b.append(rb[0]); c.append(rc[0] == "INVALID" and rc2[0] == "INVALID"); d.append(rd[0] is False)
        notes.append(f"{name}: revealed Keeper keys per robbed line {len(robbed[0].revealed(D))}; reader holding current lines -> rewritten copies: "
                     f"{', '.join(shown)}; fork {why(ra)}; forger's own lines {why(rd)}. Reader with founding-day copies -> fork {why(rb)}, "
                     f"own lines {why(rb2)}; asked -> {rc[0]}, {rc2[0]}")
    result("T1a", "REFUSED" if all(a) else "WELL-FORMED")
    result("T1b", "WELL-FORMED" if all(b) else "REFUSED")
    result("T1c", "DETECTED" if all(c) else "NOT STOPPED")
    result("T1d", "REFUSED" if all(d) else "WELL-FORMED")
    for note in notes:
        say(f"       {note}")
    say()


def split_view():
    say("[T2] The split view")
    w = V.World([LIVE] * 4, LIVE); x = V.Kept(w, LIVE); x.grow()
    k1, k2, k3, k4 = w.keepers
    copies = {k.line_id: B.clone(k.line) for k in (k1, k2)}
    seats = [ForgedSeat(k, copies[k.line_id], [k._store[0]]) for k in (k1, k2)]      # each line's next unused Keeper, stolen
    forged, reason = shown_to_one(x, k3, seats, 1)
    grew = x.grow()
    theirs = w.view_from({**w.copy_of_lines(), **copies})
    fa, ga, fb = wf(forged, x, theirs), wf(x.lineage, x), wf(forged, x)
    result("T2a", "WELL-FORMED" if fa[0] and ga[0] else "REFUSED",
           f"k3, shown only the forger's entry, testifies: {reason}; the real entry: {grew[0]}, by {signers_of(x.lineage['entries'][-1])}; "
           f"forger's history with the thief's copies of k1 and k2: {why(fa)}; the real history with the genuine lines: {why(ga)}")
    reports = V.scout_round(w.keepers, x.id)
    evidence = V.scout_lines(w.view.lines, theirs.lines)
    result("T2b", "DETECTED" if reports and len(evidence) == 2 and all(e["one_key"] for e in evidence) else "NOT STOPPED",
           f"{len(reports)} pair(s) of lines hold different steps at slot {reports[0][0] if reports else '-'}; "
           f"{len(evidence)} line(s) exist in two versions, each with two testimonies under one Keeper key")
    result("T2c", "REFUSED" if fb[0] is False else "WELL-FORMED", why(fb))
    say()


def thin_tip():
    say("[T3] The thin tip")
    w = V.World([D, LIVE, LIVE, LIVE], LIVE); x = V.Kept(w, LIVE); x.grow()
    w.keepers[3].down = True
    x.grow()
    w.keepers[3].down = False
    thin, before = signers_of(x.lineage["entries"][-1]), W.canon(x.lineage)
    granted, moved = w.grant_all(), x.grow()
    tip = B.cut(x.lineage, 2)
    held = all(granted) and moved == OK and W.canon(tip) == before and wf(tip, x)[0] and wf(x.lineage, x)[0]
    now = sorted(set(k.line[-1]["key"]["carrier"] for k in w.keepers))
    result("T3a", "HOLDS" if held and now == [LIVE] else "REFUSED",
           f"tip signed by {thin}; all four lines are then granted new batches and testify on {now}; the old tip: byte-identical and walks: {bool(held)}")
    say()


def one_hand():
    say("[T5] Three lines in one hand")
    w = V.World([LIVE] * 4, LIVE); x = V.Kept(w, LIVE); x.grow()
    k1, k2, _k3, k4 = w.keepers
    k4.down = True
    x.grow()                                   # history 1: k1, k2, k3 record it
    k4.down = False
    shown = {"genesis": x.lineage["genesis"], "entries": x.lineage["entries"][:-1]}
    class _At:                                 # x as it stood one step earlier, for building the second history
        lineage, auth, id, P = shown, x.auth, x.id, x.P
    other, reason = shown_to_one(_At, k4, [OwnHand(k1), OwnHand(k2)], 2)
    two = wf(x.lineage, x)[0] and wf(other, x)[0]
    with_k4 = audit(x.lineage, x)
    without = audit(x.lineage, x, reachable={lid: n for lid, n in w.registry.items() if n is not k4})
    ok = two and with_k4[0] == "DISPUTED" and without[0] == "VALID"
    result("T5", "NOT STOPPED" if ok else "REFUSED",
           f"k4, shown a second history, testifies: {reason}; ONE reader holding all four genuine lines walks both: {two}; "
           f"asked with k4 -> {with_k4[0]}; with k4 unreachable -> {without[0]}")
    steps = {W.commit_message(B.forced_state(h, x.auth)["cp_hash"]) for h in (x.lineage, other)}
    twice = [k.id for k in (k1, k2) if {K.digest(m) for m in steps} <= {e["digest"] for e in k.line if e["kind"] == "witness"}]
    extra("X3", twice == ["k1", "k2"], f"each of {', '.join(twice)} spent two Keepers on two different steps at one slot of the lineage; "
          "its own line shows both, to anyone who holds both histories")
    say()


def orphan():
    say("[T7] The orphan")
    w = V.World([D, D, D, D], LIVE); x = V.Kept(w, LIVE); x.grow()
    proposal = {"key_id": W.kid(x.P.public)}
    for node in w.keepers[:3]:
        node.operator_approve("revoke", x.id, x.gate.tip, proposal)
    revoked = x.gate.submit_governance("revoke", proposal, {"type": "emergency"})
    before = W.canon(x.lineage)
    granted = w.grant_all()
    held = wf(x.lineage, x)[0] and W.canon(x.lineage) == before
    stuck = x.grow()
    result("T7", "HOLDS" if revoked == OK and all(granted) and held else "REFUSED",
           f"authority revoked, no heir; each line's own outside then grants it a new batch; lineage unchanged and walks: {held}; a new entry: {stuck[0]} ({stuck[1]})")
    say()


def audits():
    say("[A] Asking the lines")
    w = V.World([D, D, LIVE, LIVE], LIVE); x = V.Kept(w, D); x.grow(); x.grow(); x.grow()
    result("A1", "HOLDS" if audit(x.lineage, x)[0] == "VALID" else "REFUSED")
    result("A2", "DETECTED" if audit(B.cut(x.lineage, 1), x)[0] == "BEHIND" else "NOT STOPPED")
    result("A4", "WELL-FORMED" if audit(x.lineage, x, reachable={})[0] == "WELL-FORMED" else "REFUSED")
    say()


def mutation_lane():
    say("[M] Mutation lane: break one line rule at a time; its control must flip")
    caught = []
    for name, old, new, control in MUTANTS:
        flipped = CONTROLS[control](mutant(old, new)) is False
        still = CONTROLS[control](K) is True
        caught.append(flipped and still)
        say(f"       {'caught   ' if flipped and still else 'SURVIVED '} {name}  (control {control})")
    result("M", "REFUSED" if all(caught) else "WELL-FORMED", f"{sum(caught)} of {len(caught)} mutants caught")
    say()


def extras():
    say("[X] Found or added while building; not in the sealed list")
    w = V.World([LIVE] * 4, LIVE)
    P, O = L.ExternalPrincipal(LIVE), L.Organism()
    heir = {"carrier": K.SEAT, "pub": w.keepers[0].line_id}
    lineage, auth = L.found_lineage(P, O, [1, 1, 0, 0], [k.public for k in w.keepers], [heir])
    got = K.walk4(lineage, auth, w.terrain, w.peers, w.view)
    extra("X4", got == (False, "keeper-may-not-authorize", None), f"a line named as an heir to authority: {got[1]}")
    extra("X5", r1(K), "a grant retires the unused Keepers of the batch before it: one of them, testifying afterwards, is refused  [PROPOSAL]")
    extra("X6", r2(K), "a founding that fixes one of its own Keepers as the line's next authority does not hold (no Keeper authorizes Keepers)")
    w2, _x2 = _small(); j1 = w2.keepers[0]
    P2, O2 = L.ExternalPrincipal(LIVE), L.Organism()
    keys, hashes = j1._make(2, LIVE)
    keys[1], hashes[1] = (LIVE, P2._private), K.commitment(P2.public)
    j1.line.append(j1.outside.grant(*_next(j1), hashes)); j1._store = keys
    both, bauth = L.found_lineage(P2, O2, [1, 1, 0, 0], [k.public for k in w2.keepers], [])
    with K.using(w2.view):
        v02 = W.walk(both, bauth, w2.terrain, w2.peers)
    got = K.walk4(both, bauth, w2.terrain, w2.peers, w2.view)
    extra("X7", v02[0] and got[1] == "role-overlap",
          f"FOUND WHILE BUILDING: a seat that names a line hides the line's keys from v0.2's rule that no key holds two seats. "
          f"A lineage whose authority key is also fixed as a Keeper of a line that witnesses it: v0.2 walk alone: {why(v02)}; v0.4 walk: {got[1]}")
    w3, _x3 = _small(); j1 = w3.keepers[0]
    P3, O3 = L.ExternalPrincipal(LIVE), L.Organism()
    j1.line.append(j1.outside.grant(*_next(j1), [K.commitment(O3.public)])); j1._store = [(O3.carrier, O3._private)]
    j1.testify(b"anything")
    org, oauth = L.found_lineage(P3, O3, [1, 1, 0, 0], [k.public for k in w3.keepers], [])
    got = K.walk4(org, oauth, w3.terrain, w3.peers, w3.view)
    extra("X8", got[1] == "role-overlap", f"the same for the organism's key, once a line has revealed it as a Keeper: {got[1]}")
    for xid, (name, old, new, control) in zip(("X9", "X10", "X11"), MUTANTS_NOT_SEALED):
        flipped = CONTROLS[control](mutant(old, new)) is False
        extra(xid, flipped and CONTROLS[control](K) is True, f"mutant {name}: {'caught' if flipped else 'SURVIVED'} (control {control})")
    k1 = w.keepers[0]
    base, unused = B.clone(k1.line), k1._store[0]
    race_a = base + [V.testimony(len(base), K.event_hash(base[-1]), unused[0], unused[1], b"a thing")]
    race_b = base + [k1.grant()]
    both = K.holds_through(k1.line_id, race_a) == len(race_a) and K.holds_through(k1.line_id, race_b) == len(race_b)
    evidence = K.duplicity(k1.line_id, race_a, race_b)
    extra("X12", both and evidence is not None and evidence["one_key"] is False,
          "WRINKLE: a line has two writers. A testimony and a grant can both be the next event; each copy holds together, "
          "and no key was used twice. Two versions of the line, with no one to blame")

    w = V.World([LIVE] * 4, LIVE, batch=4); x, y = V.Kept(w, LIVE), V.Kept(w, LIVE)
    spent, starved = [x.grow() for _ in range(4)], y.grow()
    extra("X13", spent == [OK] * 4 and starved == ("REJECT", "quorum:no-keeper-left"),
          f"WRINKLE: Keepers are a shared, counted supply. One lineage takes four steps on lines with a batch of four; "
          f"a second lineage kept by the same lines then asks for one step: {starved[0]} ({starved[1]})")

    w = V.World([LIVE] * 4, LIVE); k1, k2, k3, k4 = w.keepers; s = w.line("s1")
    early = B.clone(s.line)                                # a reader who met the founding before anyone stood beside it
    for fellow in (k2, k3, k4):
        fellow.operator_decides(s.line_id)
    s.ask_beside([k2, k3, k4])
    reader = w.view_from(w.copy_of_lines(), {s.line_id: B.clone(early)})
    wrong = reader.take_beside(s.line_id, s.line[0]["beside"][:2] + [{"line": k1.line_id, "seq": 0}])
    right = reader.take_beside(s.line_id, s.line[0]["beside"])
    extra("X14", wrong is False and right is True and reader.knows(s.line_id),
          "a reader who held a founding before its fellows stood is shown their pointers later: a list with a bad pointer is not taken; the true list is, and the line stands")
    seq, carrier, private = k2._spent[-1]                  # k2's testimony beside the founding, replaced in an altered copy
    altered = B.clone(k2.line)[:seq] + [V.testimony(seq, k2.line[seq]["prev"], carrier, private, b"something else")]
    lone = w.view_from({**w.copy_of_lines(), k2.line_id: altered}, {s.line_id: B.clone(s.line)})
    lost = not lone.knows(s.line_id)
    k1.operator_decides(s.line_id)
    fourth, _reason = k1.stand_beside(s.line[0])
    lone.take(k1.line_id, k1.line)
    back = lone.take_beside(s.line_id, s.line[0]["beside"][1:] + [fourth])
    extra("X15", lost and back and lone.knows(s.line_id),
          "a founding is as thin as its three fellows: a reader given an altered copy of ONE fellow's line does not have the new line in force "
          f"(NOT STOPPED: {lost}); a fourth fellow stands beside it later and that reader takes it (RECOVERED: {bool(back)})")

    w = V.World([LIVE] * 4, LIVE); x = V.Kept(w, LIVE); x.grow(); k1 = w.keepers[0]
    reader = w.view_from(w.copy_of_lines())                # has not yet seen what comes next on k1's line
    stolen = k1.outside._next                              # the outside's NEXT key: published only as a hash, taken from its keeping
    thief_keys = [(LIVE, L.SIGNERS[LIVE].generate()) for _ in range(50)]
    thief_line = B.clone(k1.line)
    thief_line.append(V.signed({"format": K.FORMAT, "kind": "grant", "seq": len(thief_line), "prev": K.event_hash(thief_line[-1]),
                                "authority": L.public_of(*stolen), "next_authority": K.commitment(L.public_of(LIVE, L.SIGNERS[LIVE].generate())),
                                "batch": [K.commitment(L.public_of(*key)) for key in thief_keys]}, stolen[1]))
    pointer = json.loads(ForgedSeat(k1, thief_line, thief_keys).sign(b"anything the thief likes"))
    took = reader.take(k1.line_id, thief_line)
    said = reader.verify_receipt(k1.line_id, pointer["seq"], b"anything the thief likes")
    x.grow()
    evidence, shown = K.duplicity(k1.line_id, k1.line, thief_line), reader.take(k1.line_id, k1.line)
    extra("X16", took[0] == "taken" and said and shown[0] == "conflict" and evidence is not None and evidence["one_key"] is False,
          f"NOT STOPPED (custody): the key of a line's OUTSIDE is stolen before it is used. The thief grants itself fifty Keepers; "
          f"a reader who had not seen that position: {took[0]}, and the thief's Keepers testify for the line: {said}. "
          f"Shown the genuine line afterwards: {shown[0]}; the two versions side by side show no key used twice")
    say()
    K.set_view(None)


def main():
    actual = hashlib.sha256(open(PREREG, "rb").read()).hexdigest()
    say("MLAA v0.4 battery -- the one-use Keeper, against predictions sealed before it was built")
    say(f"predictions file sha256: {actual}  ({'matches the seal' if actual == SEALED else 'DOES NOT MATCH THE SEAL'})")
    say(f"dead carrier: {D}. live carrier: {LIVE}. v0.2 sources: imported unmodified.")
    say()
    controls(); rules(); holes(); the_outside()
    forged_migration(); split_view(); thin_tip(); one_hand(); orphan(); audits()
    mutation_lane()
    result("X", "NOT BUILT")
    say()
    extras()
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
