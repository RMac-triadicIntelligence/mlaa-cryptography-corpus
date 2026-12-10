#!/usr/bin/env python3
"""
MLAA v0.2 -- battery
====================

Run:  python3 mlaa2_battery.py

Sections
  S  structure: what is mounted, byte for byte
  A  the reference lineages
  B  the live gate, the dwelling medium and the commit ledger
  C  negative controls -- each refusal asserted with its EXACT reason and entry
  D  mutation lane -- each check switched off in a copy of the walk; its attack must flip
  E  the v0.1 findings, run again: a dead carrier, a fork, an old snapshot
  F  governance: long silence, the orphan, revocation, freeze, witness change
  G  second verifier (no shared code) re-verifies every lineage above
  H  single-value tamper sweep
  V  the shipped blind vectors against their private key

HARNESS lines say whether the battery behaved as predicted.
TARGET  lines say what that means for a claim. A probe that reproduces an
unsafe behaviour is a harness PASS and a target finding at once.

The battery plays every role: the authorities, the witnesses, their operators
and the adversary. Holding everyone's keys in one process is a property of a
test, not of the architecture.
"""
from __future__ import annotations

import copy
import json
import os
import sys
import types

import mlaa2_live as L
import mlaa2_reference as R
import mlaa2_verify_independent as V2
import mlaa2_walk as W

HERE = os.path.dirname(os.path.abspath(__file__))
HARNESS, TARGET, CASES = [], [], []


def say(line=""):
    print(line)


def check(cid, text, ok, detail=""):
    HARNESS.append((cid, bool(ok), text))
    tail = f"  [{detail}]" if detail else ""
    say(f"  {'PASS' if ok else 'FAIL'}  {cid:<8} {text}{tail}")
    return bool(ok)


def target(cid, status, text):
    TARGET.append((cid, status, text))
    say(f"  >> TARGET {cid}: {status} -- {text}")


def clone(x):
    return copy.deepcopy(x)


def cut(lineage, n):
    out = clone(lineage)
    out["entries"] = out["entries"][:n]
    return out


# --------------------------------------------------------------------------
# The adversary's tools. They compute what a walk WITH EVERY CHECK OFF would
# compute, so that forged receipts match and the check under test is the only
# thing standing in the way.
# --------------------------------------------------------------------------
def forced_step(state, entry):
    ns = dict(state)
    proposal, kind = entry["proposal"], entry["kind"]
    try:
        if kind == "succession":
            ns["principal"], ns["successors"] = dict(proposal["new_principal"]), []
        elif kind == "succession_constitution":
            ns["successors"] = [dict(s) for s in proposal["successors"]]
        elif kind == "witness_change":
            ns["witnesses"] = [dict(w) for w in proposal["witnesses"]]
        elif kind == "revoke":
            ns["revoked"], ns["principal"] = state["revoked"] + [proposal["key_id"]], None
        elif kind == "freeze":
            ns["frozen"] = True
        elif kind == "unfreeze":
            ns["frozen"] = False
        checkpoint = W.next_checkpoint(state, ns, entry)
    except Exception:
        ns = dict(state)
        checkpoint = W.next_checkpoint(state, ns, entry)
    ns["prior_hash"], ns["sdkp"], ns["index"] = entry["biography_hash"], list(entry["sdkp"]), state["index"] + 1
    ns["cp"], ns["cp_hash"] = checkpoint, W.checkpoint_hash(checkpoint)
    return ns


def forced_state(lineage, auth, n=None):
    state = W.initial_state(lineage["genesis"], auth)
    for entry in lineage["entries"][:n]:
        state = forced_step(state, entry)
    return state


def tip_of(lineage, auth):
    return forced_state(lineage, auth)["prior_hash"]


def receipts_by(signers, checkpoint_hash_):
    return [{"node": s.id, "sig": s._private.sign(W.commit_message(checkpoint_hash_)).hex()} for s in signers]


def silence_by(signers, lineage_id, tip_hash):
    return [{"node": s.id, "sig": s._private.sign(W.silence_message(lineage_id, tip_hash)).hex()} for s in signers]


def craft(lineage, auth, kind, proposal, sdkp, token, signers):
    """Append an entry with any token at all, and receipts from `signers`."""
    state = forced_state(lineage, auth)
    entry = {"kind": kind, "proposal": proposal, "sdkp": list(sdkp), "token": token, "commit": None, "biography_hash": W.ZERO}
    entry["biography_hash"] = W.biography_hash(state["prior_hash"], entry)
    entry["commit"] = {"receipts": receipts_by(signers, forced_step(state, entry)["cp_hash"])}
    lineage["entries"].append(entry)
    return lineage


def resign(lineage, auth, start, signers, rehash=True):
    """From `start` on: recompute every biography hash (unless rehash=False)
    and re-sign every receipt. The most capable ledger-holder there could be:
    one who also holds the witnesses' keys."""
    state = forced_state(lineage, auth, start)
    for entry in lineage["entries"][start:]:
        if rehash:
            entry["biography_hash"] = W.biography_hash(state["prior_hash"], entry)
        state = forced_step(state, entry)
        entry["commit"] = {"receipts": receipts_by(signers, state["cp_hash"])}
    return lineage


def expect_valid(cid, text, lineage, auth, r, peers, label):
    got = W.walk(lineage, auth, r.terrain, peers)
    CASES.append((label, clone(lineage), clone(auth), peers, True, None))
    return check(cid, text, got == (True, "ok", None), f"walk -> {got[0]}, {got[1]}")


def expect_refusal(cid, text, lineage, auth, r, peers, reason, index, label):
    got = W.walk(lineage, auth, r.terrain, peers)
    CASES.append((label, clone(lineage), clone(auth), peers, False, index))
    where = "" if index is None else f"@{index}"
    got_where = "" if got[2] is None else f"@{got[2]}"
    return check(cid, text, got == (False, reason, index),
                 f"expected {reason}{where}; got {'ok' if got[0] else got[1]}{got_where}")


# --------------------------------------------------------------------------
def structural():
    say("\n[S] Structure -- what is mounted")
    with open(os.path.join(HERE, "mlaa2_walk.py"), "r", encoding="utf-8") as handle:
        walk_source = handle.read()
    with open(os.path.join(HERE, "mlaa2_verify_independent.py"), "r", encoding="utf-8") as handle:
        second_source = handle.read()
    code = "\n".join(line for line in walk_source.splitlines() if not line.lstrip().startswith("#"))
    code = code.split('"""', 2)[2]
    check("S1", "the walk is verifier-only: no private keys, no signing, no key generation",
          not any(word in code for word in ("PrivateKey", ".sign(", ".generate(", "os.urandom")))
    check("S2", "the walk does not import the Humble Seed kernel; it recomputes the checkpoint hash from the format",
          "humble_seed_v0_7_1" not in code and "import mlaa2_live" not in code)
    with open(L.KERNEL_PATH, "rb") as handle:
        import hashlib
        kernel_hash = hashlib.sha256(handle.read()).hexdigest()
    check("S3", "kernel file is Humble Seed v0.7.1 byte for byte", kernel_hash == L.KERNEL_SHA256, kernel_hash[:16] + "...")
    probe = R.make_nodes(["ed25519"], W.TerrainRules(), {})[0]
    check("S4", "a witness node's ledger IS the kernel's OwnerWitness class, not a copy",
          type(probe.kernel_witness) is L.KERNEL.OwnerWitness and L.KERNEL.OwnerWitness.__module__ == "humble_seed_v0_7_1")
    check("S5", "the second verifier imports nothing from the reference or the kernel",
          "import mlaa2_" not in second_source and "from mlaa2_" not in second_source and "humble_seed" not in second_source)
    unique = all(walk_source.count(snippet) == count for _name, snippet, count, _off, _attack in MUTATIONS)
    check("S6", "every mutation target is found in the walk exactly as many times as expected",
          unique and walk_source.count(LINE_41) == 1, f"{len(MUTATIONS) + 1} targets")


def section_a(r, tag):
    say(f"\n[A] Reference lineages  (authorities: ed25519 -> {r.era2}; witnesses: {', '.join(r.witness_carriers)})")
    expect_valid(f"A1.{tag}", "lineage A walks from genesis to tip, every entry carrying a witness quorum", r.A, r.A_auth, r, r.peers, "genuine-A")
    expect_valid(f"A2.{tag}", "lineage B walks, including into donor A at the transfer", r.B, r.B_auth, r, r.peers, "genuine-B")
    kinds = [e["kind"] for e in r.A["entries"]] + [e["kind"] for e in r.B["entries"]]
    want = {"mutation", "succession", "succession_constitution", "transfer_out", "transfer_in", "forgiveness"}
    check(f"A3.{tag}", "development and governance are both in the record", want <= set(kinds),
          f"{len(r.A['entries'])} + {len(r.B['entries'])} entries: " + ", ".join(sorted(set(kinds))))
    carriers = [e["token"]["carrier"] for e in r.A["entries"]]
    check(f"A4.{tag}", "A crosses a carrier boundary; the incoming authority signed its own acceptance",
          carriers == ["ed25519"] * 2 + [r.era2] * 5 and r.A["entries"][2]["token"]["type"] == "successor", " ".join(carriers))
    va = L.audit(r.A, r.A_auth, r.terrain, r.peers, r.registry)
    vb = L.audit(r.B, r.B_auth, r.terrain, r.peers, r.registry)
    check(f"A5.{tag}", "audit (identity pinned outside, then walk, then witness): both lineages VALID",
          va[0] == "VALID" and vb[0] == "VALID", f"A {va[0]}, B {vb[0]}")
    agreements = sum(node.kernel_hash_agreements for node in r.nodes)
    receipts = [len(e["commit"]["receipts"]) for e in r.A["entries"] + r.B["entries"]]
    check(f"A6.{tag}", "walk and kernel computed the same checkpoint hash at every record, on every node",
          agreements > 0 and set(receipts) == {4}, f"{agreements} agreements, 0 disagreements; 4 receipts on each of {len(receipts)} entries")
    check(f"A7.{tag}", "every development entry went through dwelling; dwelling is empty afterwards", len(r.DA) == 0 and len(r.DB) == 0)


class Small:
    """One small lineage with its own four witnesses, for live tests."""

    def __init__(self, era2, designate=True, carriers=None, node_classes=None):
        self.era2 = era2
        self.terrain, self.peers = W.TerrainRules(), {}
        self.carriers = carriers or ["ed25519", "ed25519", era2, era2]
        self.ledger_dir = L.new_ledger_dir()
        self.nodes = R.make_nodes(self.carriers, self.terrain, self.peers, self.ledger_dir, cls=node_classes)
        self.registry = {n.id: n for n in self.nodes}
        self.pcl = L.ProtectedCommitLedger(self.nodes)
        self.P, self.P2, self.O, self.D = L.ExternalPrincipal("ed25519"), L.ExternalPrincipal(era2), L.Organism(), L.DwellingMedium()
        successors = [self.P2.public] if designate else []
        self.lineage, self.auth = L.found_lineage(self.P, self.O, [1, 1, 0, 0], [n.public for n in self.nodes], successors)
        self.id = self.lineage["genesis"]["lineage_id"]
        self.pcl.enroll(self.lineage["genesis"], self.auth)
        self.gate = L.AuthorizationGate(self.lineage, self.auth, self.terrain, self.pcl, self.peers)
        self.n = 1

    def grow(self, principal=None):
        """One ordinary generation under `principal` (default: the founder)."""
        self.n += 1
        return L.generational_step(self.gate, self.D, self.O, principal or self.P, "mutation",
                                   {"set": {"trait": "t", "value": self.n}}, [self.n, self.n, 0, 0])

    def state(self):
        return self.gate.state

    def approve(self, what, proposal, how_many=3):
        for node in self.nodes[:how_many]:
            node.operator_approve(what, self.id, self.gate.tip, proposal)

    def take_up_by_silence(self, successor):
        evidence = self.pcl.silence_evidence(self.gate.witness_ids(), self.lineage, self.gate.tip)
        proposal = {"new_principal": successor.public}
        token = successor.take_up(self.gate.tip, proposal, self.gate.position, {"kind": "silence", "receipts": evidence})
        return self.gate.submit_governance("succession", proposal, token), len(evidence)


def section_b(tag, era2):
    say("\n[B] Live gate, dwelling medium, commit ledger")
    s = Small(era2)
    P, O, D, gate, lin = s.P, s.O, s.D, s.gate, s.lineage
    prop, sdkp = {"set": {"trait": "t", "value": 1}}, [2, 2, 0, 0]

    pid = O.propose(D, "mutation", prop, sdkp)
    v = gate.submit(D, pid, None)
    check(f"B1.{tag}", "no token: the proposal dwells; nothing is written", v == ("DWELL", "token-missing") and not lin["entries"] and len(D) == 1, str(v))
    tok = P.authorize(gate.tip, "mutation", prop, sdkp)
    v = gate.submit(D, pid, tok)
    check(f"B2.{tag}", "valid token but no open window: refused", v == ("REJECT", "window") and not lin["entries"], str(v))
    forged = {"carrier": "ed25519", "key_id": O.key_id, "lineage_id": gate.lineage_id, "tip": gate.tip,
              "sig": O._private.sign(L.window_message(gate.lineage_id, gate.tip)).hex()}
    opened = gate.open_window(forged)
    check(f"B3.{tag}", "the organism cannot open its own window", not opened and gate.submit(D, pid, tok) == ("REJECT", "window"), f"opened={opened}")
    gate.open_window(P.open_window(gate.lineage_id, gate.tip))
    v = gate.submit(D, pid, P.authorize(gate.tip, "mutation", {"set": {"trait": "OTHER", "value": 9}}, sdkp))
    check(f"B4.{tag}", "token issued for a different proposal: refused", v == ("REJECT", "token-unbound") and not lin["entries"], str(v))
    v = gate.submit(D, pid, L.make_token(O._private, "ed25519", gate.tip, "mutation", prop, sdkp))
    check(f"B5.{tag}", "token issued by the organism itself: refused", v == ("REJECT", "token-not-external") and not lin["entries"], str(v))
    v = gate.submit(D, 9999, tok)
    check(f"B6.{tag}", "a proposal that never dwelt cannot be submitted", v == ("REJECT", "not-dwelt"), str(v))
    cpid = O.propose(D, "mutation", prop, [2, 1, 0, 0])
    v = gate.submit(D, cpid, P.authorize(gate.tip, "mutation", prop, [2, 1, 0, 0]))
    check(f"B7.{tag}", "pure counter, properly authorized: refused", v == ("REJECT", "terrain") and not lin["entries"], str(v))
    D.release(cpid)
    v1 = gate.submit_governance("mutation", prop, tok)
    gpid = O.propose(D, "succession_constitution", {"successors": []}, gate.position)
    v2 = gate.submit(D, gpid, P.authorize(gate.tip, "succession_constitution", {"successors": []}, gate.position))
    D.release(gpid)
    check(f"B8.{tag}", "development cannot go round dwelling and window; governance cannot be dressed as a proposal",
          v1 == ("REJECT", "not-governance") and v2 == ("REJECT", "not-development") and not lin["entries"], f"{v1[1]}, {v2[1]}")

    # the commit ledger
    probe = {"kind": "mutation", "proposal": prop, "sdkp": sdkp, "commit": None, "biography_hash": W.ZERO,
             "token": L.make_token(O._private, "ed25519", gate.tip, "mutation", prop, sdkp)}
    probe["biography_hash"] = W.biography_hash(gate.tip, probe)
    answers = [node.would_accept(s.id, probe) for node in s.nodes]
    check(f"B9.{tag}", "a witness runs the constitution before it records: the organism cannot make one record an unauthorized entry",
          all(a == (False, "token-not-external") for a in answers), f"4 of 4 refuse: {answers[0][1]}")
    s.nodes[0].down = s.nodes[1].down = True
    heads_before = [dict(n.kernel_witness.ledger) for n in s.nodes]
    v = gate.submit(D, pid, tok)
    heads_after = [dict(n.kernel_witness.ledger) for n in s.nodes]
    check(f"B10.{tag}", "two witnesses down: no quorum, nothing written, and no witness recorded anything",
          v[0] == "REJECT" and v[1].startswith("quorum") and not lin["entries"] and heads_before == heads_after, str(v))
    s.nodes[1].down = False
    v = gate.submit(D, pid, tok)
    check(f"B11.{tag}", "one witness down: three record and sign; the entry is written",
          v == ("ACCEPT", "ok") and len(lin["entries"]) == 1 and len(lin["entries"][0]["commit"]["receipts"]) == 3 and len(D) == 0, str(v))
    s.nodes[0].down = False
    node = s.nodes[1]
    state = node.states[s.id]
    refusals = []
    for fields in (W.checkpoint_fields(s.id, 0, W.ZERO, state["genesis_hash"], state["cp"]["gates_root"], state["genesis_hash"]),
                   dict(state["cp"], sequence=state["cp"]["sequence"] + 2),
                   dict(state["cp"], sequence=state["cp"]["sequence"] + 1, prev_checkpoint_hash=W.H("junk", b"p"))):
        try:
            node.kernel_witness.check_successor(L.KERNEL.Checkpoint(**fields))
            refusals.append("ACCEPTED")
        except L.KERNEL.RollbackDetected as refusal:
            refusals.append(str(refusal).split(":")[0].split(" at ")[0])
    check(f"B12.{tag}", "the kernel's own rule fires: a replayed birth, a skipped sequence and a forked parent are all refused",
          "ACCEPTED" not in refusals and len(refusals) == 3, "; ".join(refusals))
    second = {"set": {"trait": "t", "value": 2}}
    pid2 = O.propose(D, "mutation", second, [3, 3, 0, 0])
    tok2 = P.authorize(gate.tip, "mutation", second, [3, 3, 0, 0])
    v_spent = gate.submit(D, pid2, tok2)
    gate.open_window(P.open_window(gate.lineage_id, gate.tip))
    v_fresh = gate.submit(D, pid2, tok2)
    check(f"B13.{tag}", "a window is spent by one crossing: the same token is refused, then accepted under a new window",
          v_spent == ("REJECT", "window") and v_fresh == ("ACCEPT", "ok"), f"{v_spent[1]} then {v_fresh[1]}")
    heads = {json.dumps(n.kernel_witness.ledger[s.id], sort_keys=True) for n in s.nodes}
    check(f"B13b.{tag}", "the witness that was away followed the entry it missed, proof and all, before signing the next: four receipts, one head",
          len(lin["entries"][1]["commit"]["receipts"]) == 4 and len(heads) == 1, f"{len(lin['entries'][1]['commit']['receipts'])} receipts; {len(heads)} distinct head among 4 ledgers")
    v = gate.submit_governance("freeze", {}, {"type": "emergency"})
    check(f"B14.{tag}", "the emergency path needs each witness's own operator: without them, no witness signs",
          v[0] == "REJECT" and "no-operator-approval" in v[1] and len(lin["entries"]) == 2, str(v))
    marker = "NEVER-AUTHORIZED-" + os.urandom(4).hex()
    O.propose(D, "mutation", {"set": {"trait": marker, "value": 0}}, [9, 9, 9, 9])
    check(f"B15.{tag}", "dwelling is a separate medium; the organism object holds its own key and nothing else",
          marker.encode() not in W.canon(lin) and set(vars(D)) == {"_held", "_counter"} and set(vars(O)) == {"_private", "carrier"})


def build_controls(r):
    A, B, N = r.A, r.B, r.nodes
    out = []

    def add(cid, text, lineage, auth, peers, reason, index):
        out.append((cid, text, lineage, auth, peers, reason, index, cid))

    def prior(x, i):
        return W.genesis_hash(x["genesis"]) if i == 0 else x["entries"][i - 1]["biography_hash"]

    # ---- carried over from v0.1 ------------------------------------------
    x = clone(A); x["entries"][1]["token"] = None; resign(x, r.A_auth, 1, N)
    add("N1", "entry with no token", x, r.A_auth, r.peers, "token-missing", 1)
    x = clone(A); e = x["entries"][1]
    e["token"] = L.make_token(r.OA._private, "ed25519", prior(x, 1), e["kind"], e["proposal"], e["sdkp"]); resign(x, r.A_auth, 1, N)
    add("N2", "token issued by the organism's own key", x, r.A_auth, r.peers, "token-not-external", 1)
    x = clone(A); x["entries"][1]["token"] = clone(x["entries"][0]["token"]); resign(x, r.A_auth, 1, N)
    add("N3", "a genuine token replayed at another position", x, r.A_auth, r.peers, "token-unbound", 1)
    x = clone(A); x["entries"][1]["proposal"]["set"]["value"] = 999; resign(x, r.A_auth, 1, N)
    add("N4", "proposal altered after authorization", x, r.A_auth, r.peers, "token-unbound", 1)
    x = clone(A); e = x["entries"][1]; e["proposal"]["set"]["value"] = 999
    e["token"]["binding"] = W.binding_for(prior(x, 1), e["kind"], e["proposal"], e["sdkp"]); resign(x, r.A_auth, 1, N)
    add("N4b", "proposal altered and the token's binding rewritten to match", x, r.A_auth, r.peers, "token-signature", 1)
    stranger = L.ExternalPrincipal("ed25519")
    x = clone(A); e = x["entries"][1]
    e["token"] = stranger.authorize(prior(x, 1), e["kind"], e["proposal"], e["sdkp"]); resign(x, r.A_auth, 1, N)
    add("N5", "token from an authority that is not this lineage's", x, r.A_auth, r.peers, "token-key", 1)
    x = clone(A); e = x["entries"][4]
    e["token"] = L.make_token(r.PA1._private, "ed25519", prior(x, 4), e["kind"], e["proposal"], e["sdkp"]); resign(x, r.A_auth, 4, N)
    add("N6", "the outgoing authority signing after it handed over", x, r.A_auth, r.peers, "token-key", 4)
    x = cut(A, 2); p = {"set": {"trait": "n", "value": 1}}
    craft(x, r.A_auth, "mutation", p, [3, 2, 1, 1], L.make_token(r.PA1._private, "ed25519", tip_of(x, r.A_auth), "mutation", p, [3, 2, 1, 1]), N)
    add("N7", "pure counter, signed by the true authority and carrying four receipts", x, r.A_auth, r.peers, "terrain", 2)
    x = clone(A); x["entries"][-1]["biography_hash"] = W.H("junk", b"x")
    add("N8", "biography hash altered at the tip", x, r.A_auth, r.peers, "biography-hash", 6)
    x = clone(A); del x["entries"][1]; resign(x, r.A_auth, 1, N)
    add("N9", "an entry erased from history", x, r.A_auth, r.peers, "token-unbound", 1)
    x = clone(A); x["entries"][0], x["entries"][1] = x["entries"][1], x["entries"][0]; resign(x, r.A_auth, 0, N)
    add("N10", "two entries reordered", x, r.A_auth, r.peers, "token-unbound", 0)
    self_auth = r.OA.public; self_auth["sig"] = r.OA._private.sign(W.genesis_message(A["genesis"])).hex()
    add("N13", "lineage founded by the organism itself", cut(A, 0), self_auth, r.peers, "role-overlap", None)
    bad = clone(r.A_auth); bad["sig"] = ("00" if bad["sig"][:2] != "00" else "01") + bad["sig"][2:]
    add("N14", "genesis authorization that does not verify", clone(A), bad, r.peers, "genesis-authorization", None)
    x = clone(A); x["genesis"]["sdkp"][0] += 1
    add("N15", "genesis altered under a genuine authorization", x, r.A_auth, r.peers, "genesis-authorization", None)
    add("N16", "transfer-in with the donor lineage not available", clone(B), r.B_auth, {}, "transfer-donor-missing", 1)
    x = cut(B, 1); p = {"from": r.A_id, "donor_biography_hash": A["entries"][4]["biography_hash"], "segment_hash": r.segment_hash}
    craft(x, r.B_auth, "transfer_in", p, [3, 2, 2, 1], L.make_token(r.PB._private, "ed25519", tip_of(x, r.B_auth), "transfer_in", p, [3, 2, 2, 1]), N)
    add("N17", "transfer-in pointing at a donor entry that is not a transfer to it", x, r.B_auth, r.peers, "transfer-cross-hash", 1)
    broken = clone(A); broken["entries"][0]["proposal"]["set"]["value"] = 7
    add("N18", "transfer-in whose donor lineage does not verify", clone(B), r.B_auth,
        {r.A_id: {"lineage": broken, "genesis_authorization": r.A_auth}}, "transfer-donor-invalid", 1)
    x = clone(A); x["entries"][-1]["sdkp"][0] += 10; resign(x, r.A_auth, 6, N)
    add("N19", "coordinates of the tip rewritten by the ledger-holder", x, r.A_auth, r.peers, "token-unbound", 6)
    x = clone(A); x["entries"][1]["token"]["key_id"] = W.H("junk", b"k"); resign(x, r.A_auth, 1, N)
    add("N20", "token's key name rewritten", x, r.A_auth, r.peers, "token-key", 1)
    twin, twin_auth = L.found_lineage(r.PA1, r.OA, A["genesis"]["sdkp"], A["genesis"]["witnesses"], A["genesis"]["successors"])
    twin["entries"].append(clone(A["entries"][0]))
    add("N21", "entry replayed into a twin lineage (same authority, organism and witnesses)", twin, twin_auth, r.peers, "token-unbound", 0)

    # ---- the witness quorum --------------------------------------------------
    x = clone(A); x["entries"][4]["commit"]["receipts"] = x["entries"][4]["commit"]["receipts"][:2]
    add("W1", "entry carrying only two receipts", x, r.A_auth, r.peers, "commit-proof", 4)
    outsider = R.make_nodes(["ed25519"], r.terrain, {}, prefix="x")[0]
    x = clone(A); x["entries"][4]["commit"]["receipts"][0] = receipts_by([outsider], forced_state(x, r.A_auth, 5)["cp_hash"])[0]
    add("W2", "a receipt from a node that is not a witness of this lineage", x, r.A_auth, r.peers, "commit-proof", 4)
    x = clone(A); rc = x["entries"][4]["commit"]["receipts"]; x["entries"][4]["commit"]["receipts"] = [rc[0], rc[0], rc[1]]
    add("W3", "the same witness counted twice to reach three", x, r.A_auth, r.peers, "commit-proof", 4)
    x = clone(A); x["entries"][1]["commit"] = clone(x["entries"][0]["commit"])
    add("W4", "receipts replayed from another entry", x, r.A_auth, r.peers, "commit-proof", 1)
    x = clone(A); sig = x["entries"][4]["commit"]["receipts"][0]["sig"]
    x["entries"][4]["commit"]["receipts"][0]["sig"] = ("00" if sig[:2] != "00" else "01") + sig[2:]
    add("W5", "four receipts listed, one of them false", x, r.A_auth, r.peers, "commit-proof", 4)

    def refounded(change):
        g = clone(A["genesis"]); change(g)
        return {"genesis": g, "entries": []}, r.PA1.authorize_genesis(g)

    x, a = refounded(lambda g: g["witnesses"].__setitem__(0, {"id": "w1", **r.OA.public}))
    add("W6", "genesis seating the organism as a witness", x, a, r.peers, "role-overlap", None)
    x, a = refounded(lambda g: g["witnesses"].__setitem__(0, {"id": "w1", **r.PA1.public}))
    add("W7", "genesis seating the authority as one of its own witnesses", x, a, r.peers, "role-overlap", None)
    x, a = refounded(lambda g: g["witnesses"].pop())
    add("W8", "genesis with three witnesses", x, a, r.peers, "malformed", None)
    x, a = refounded(lambda g: g["witnesses"].__setitem__(0, {"id": "w1", "carrier": "carrier-of-2400", "pub": "00ff"}))
    add("W9", "genesis with a witness on a carrier this verifier cannot check", x, a, r.peers, "carrier-unknown", None)

    # ---- governance ----------------------------------------------------------
    pos2, pos7 = [2, 2, 1, 1], [4, 3, 3, 2]
    x = cut(A, 2); p = {"set": {"trait": "coup", "value": 1}}
    craft(x, r.A_auth, "mutation", p, [3, 2, 2, 1], {"type": "emergency"}, N)
    add("G1", "all four witnesses together try to write a mutation without the authority", x, r.A_auth, r.peers, "token-type", 2)
    x = cut(A, 2); p = {"new_principal": r.PA2.public}
    craft(x, r.A_auth, "succession", p, pos2, L.make_token(r.PA1._private, "ed25519", tip_of(x, r.A_auth), "succession", p, pos2), N)
    add("G2", "succession signed by the outgoing authority alone; the successor never accepted", x, r.A_auth, r.peers, "token-type", 2)
    X = L.ExternalPrincipal(r.era2)
    x = cut(A, 2); p = {"new_principal": X.public}; t = tip_of(x, r.A_auth)
    craft(x, r.A_auth, "succession", p, pos2, X.take_up(t, p, pos2, r.PA1.hand_over(t, p, pos2)), N)
    add("G3", "the true authority hands over to a key it never designated", x, r.A_auth, r.peers, "succession-undesignated", 2)
    x = cut(A, 2); p = {"new_principal": r.PA2.public}; t = tip_of(x, r.A_auth)
    craft(x, r.A_auth, "succession", p, pos2, X.take_up(t, p, pos2, r.PA1.hand_over(t, p, pos2)), N)
    add("G4", "designated successor named, but someone else signed the acceptance", x, r.A_auth, r.peers, "token-signature", 2)
    x = cut(A, 2); t = tip_of(x, r.A_auth)
    craft(x, r.A_auth, "succession", p, pos2, r.PA2.take_up(t, p, pos2, {"kind": "silence", "receipts": silence_by(N[:2], r.A_id, t)}), N)
    add("G5", "successor takes up by silence with only two witnesses attesting", x, r.A_auth, r.peers, "succession-basis", 2)
    x = cut(A, 2); t = tip_of(x, r.A_auth)
    craft(x, r.A_auth, "succession", p, pos2, r.PA2.take_up(t, p, pos2, stranger.hand_over(t, p, pos2)), N)
    add("G6", "handoff signed by someone who is not the authority", x, r.A_auth, r.peers, "succession-basis", 2)

    def by_pa2(x, kind, proposal, sdkp=None):
        sdkp = sdkp or pos7
        return craft(x, r.A_auth, kind, proposal, sdkp, L.make_token(r.PA2._private, r.era2, tip_of(x, r.A_auth), kind, proposal, sdkp), N)

    add("G7", "authority designates the organism as its successor", by_pa2(clone(A), "succession_constitution", {"successors": [r.OA.public]}),
        r.A_auth, r.peers, "role-overlap", 7)
    w1 = {"carrier": N[0].carrier, "pub": N[0].public["pub"]}
    add("G8", "authority designates one of the witnesses as its successor", by_pa2(clone(A), "succession_constitution", {"successors": [w1]}),
        r.A_auth, r.peers, "role-overlap", 7)
    ws = [n.public for n in N]; ws[0] = {"id": "w1", **r.OA.public}
    add("G9", "witness change that seats the organism", by_pa2(clone(A), "witness_change", {"witnesses": ws}), r.A_auth, r.peers, "role-overlap", 7)
    ws = [n.public for n in N]; ws[0] = {"id": "w1", "carrier": "carrier-of-2400", "pub": "00ff"}
    add("G10", "witness change to a carrier this verifier cannot check", by_pa2(clone(A), "witness_change", {"witnesses": ws}),
        r.A_auth, r.peers, "carrier-unknown", 7)
    x = craft(clone(A), r.A_auth, "revoke", {"key_id": r.PA1.key_id}, pos7, {"type": "emergency"}, N)
    add("G11", "revocation aimed at a key that is not the authority in force", x, r.A_auth, r.peers, "revoke-target", 7)
    x = craft(clone(A), r.A_auth, "revoke", {"key_id": r.PA2.key_id}, pos7, {"type": "emergency"}, N)
    by_pa2(x, "mutation", {"set": {"trait": "late", "value": 1}}, [5, 4, 3, 2])
    add("G12", "a revoked authority signs anyway", x, r.A_auth, r.peers, "authority-vacant", 8)
    x = craft(clone(A), r.A_auth, "freeze", {}, pos7, {"type": "emergency"}, N)
    by_pa2(x, "mutation", {"set": {"trait": "late", "value": 1}}, [5, 4, 3, 2])
    add("G13", "development on a frozen lineage, signed by the true authority", x, r.A_auth, r.peers, "frozen", 8)
    add("G14", "unfreeze on a lineage that is not frozen", by_pa2(clone(A), "unfreeze", {}), r.A_auth, r.peers, "freeze-state", 7)
    add("G15", "a governance entry that also moves the organism's position",
        by_pa2(clone(A), "succession_constitution", {"successors": [r.PA3.public]}, [5, 4, 3, 2]), r.A_auth, r.peers, "governance-moved", 7)
    x = craft(clone(A), r.A_auth, "revoke", {"key_id": r.PA2.key_id}, pos7, {"type": "emergency"}, N[:2])
    add("G16", "two witnesses try to revoke the authority", x, r.A_auth, r.peers, "commit-proof", 7)
    x = cut(A, 2); p = {"successors": [r.PA1.public]}
    craft(x, r.A_auth, "succession_constitution", p, pos2, L.make_token(r.PA1._private, "ed25519", tip_of(x, r.A_auth), "succession_constitution", p, pos2), N)
    craft(x, r.A_auth, "revoke", {"key_id": r.PA1.key_id}, pos2, {"type": "emergency"}, N)
    p, t = {"new_principal": r.PA1.public}, tip_of(x, r.A_auth)
    craft(x, r.A_auth, "succession", p, pos2, r.PA1.take_up(t, p, pos2, {"kind": "silence", "receipts": silence_by(N[:3], r.A_id, t)}), N)
    add("G17", "an authority names itself heir, is revoked, and comes back by 'silence' with three witnesses helping", x, r.A_auth, r.peers, "succession-revoked", 4)
    return out


def section_c(r, tag):
    say("\n[C] Negative controls (walk must refuse, for the stated reason, at the stated entry)")
    controls = build_controls(r)
    for cid, text, lineage, auth, peers, reason, index, label in controls:
        expect_refusal(f"{cid}.{tag}", text, lineage, auth, r, peers, reason, index, label)
    return {c[0]: c for c in controls}


OFF = "if False:"
MUTATIONS = [
    # name, line in mlaa2_walk.py, occurrences, replacement, attack
    ("genesis roles", 'if not _roles_are_distinct(genesis["organism_key_id"], founder, genesis["witnesses"], genesis["successors"]):', 1, OFF, "N13"),
    ("genesis signature", "if not _genesis_signature_verifies(genesis_authorization, genesis):", 1, OFF, "N14"),
    ("genesis carriers", 'if not _carriers_are_known(genesis["witnesses"], genesis["successors"]):', 1, OFF, "W9"),
    ("frozen", 'if state["frozen"] and kind not in ALLOWED_WHILE_FROZEN:', 1, OFF, "G13"),
    ("who may authorize what", "if not _kind_matches_token(kind, token):", 1, OFF, "G1"),
    ("v0.1 4.2 binds", "if not _token_binds(token, prior_hash, entry):", 2, OFF, "N3t"),
    ("v0.1 4.3 key in force", "if not _token_names_key_in_force(state, token):", 1, OFF, "N20t"),
    ("v0.1 4.3 signature", "if not _token_signature_verifies(state, token):", 1, OFF, "N4bt"),
    ("v0.1 4.4 terrain", 'if not terrain_rules.accepts_multi_coordinate(state["sdkp"], entry["sdkp"]):', 1, OFF, "N7"),
    ("v0.1 4.5 biography", 'if entry["biography_hash"] != biography_hash(prior_hash, entry):', 1, OFF, "N8t"),
    ("successor designated", "if not _successor_is_designated(state, new_principal):", 1, OFF, "G3"),
    ("revoked key cannot return", "if _successor_key_was_revoked(state, new_principal):", 1, OFF, "G17"),
    ("successor accepts", "if not _successor_accepts(token, new_principal):", 1, OFF, "G4"),
    ("succession basis", "if not _succession_basis_holds(state, token, prior_hash):", 1, OFF, "G6"),
    ("governance does not move", 'if entry["sdkp"] != state["sdkp"]:', 1, OFF, "G15"),
    ("roles at designation", 'if not _roles_are_distinct(state["organism_key_id"], state["principal"], state["witnesses"], successors):', 1, OFF, "G7"),
    ("roles at witness change", 'if not _roles_are_distinct(state["organism_key_id"], state["principal"], witnesses, state["successors"]):', 1, OFF, "G9"),
    ("revoke target", 'if state["principal"] is None or proposal.get("key_id") != kid(state["principal"]):', 1, OFF, "G11"),
    ("unfreeze only when frozen", 'if not state["frozen"]:', 1, OFF, "G14"),
    ("commit proof", "if not _commit_proof_holds(state, entry, cp_hash):", 1, OFF, "W1"),
    ("receipt from a distinct witness", 'if witness is None or receipt["node"] in seen:', 1, OFF, "W3"),
    ("receipt signature", 'if not carrier_verify(witness["carrier"], witness["pub"], message, receipt["sig"]):', 1, OFF, "W4"),
    ("transfer walks into donor", 'elif kind == "transfer_in":', 1, "elif False:", "N16"),
]
LINE_41 = "if not _token_is_external(state, token):"


def mutant(source, *edits):
    for snippet, count, replacement in edits:
        if source.count(snippet) != count:
            raise AssertionError(f"mutation target count mismatch: {snippet!r}")
        source = source.replace(snippet, replacement)
    module = types.ModuleType("mlaa2_walk_mutant")
    exec(compile(source, "mlaa2_walk_mutant", "exec"), module.__dict__)
    return module


def section_d(r, tag, controls):
    say("\n[D] Mutation lane (switch one check off in a copy of the walk; its attack must flip)")
    with open(os.path.join(HERE, "mlaa2_walk.py"), "r", encoding="utf-8") as handle:
        source = handle.read()
    A, N = r.A, r.nodes
    attacks = dict(controls)
    x = cut(A, 2); x["entries"][1]["token"] = clone(x["entries"][0]["token"]); resign(x, r.A_auth, 1, N)
    attacks["N3t"] = ("N3t", "replayed token at the tip", x, r.A_auth, r.peers, "token-unbound", 1, "N3t")
    x = cut(A, 2); x["entries"][1]["token"]["key_id"] = W.H("junk", b"k"); resign(x, r.A_auth, 1, N)
    attacks["N20t"] = ("N20t", "token's key name rewritten at the tip", x, r.A_auth, r.peers, "token-key", 1, "N20t")
    x = cut(A, 2); e = x["entries"][1]; e["proposal"]["set"]["value"] = 999
    e["token"]["binding"] = W.binding_for(x["entries"][0]["biography_hash"], e["kind"], e["proposal"], e["sdkp"]); resign(x, r.A_auth, 1, N)
    attacks["N4bt"] = ("N4bt", "altered proposal + rewritten binding at the tip", x, r.A_auth, r.peers, "token-signature", 1, "N4bt")
    x = clone(A); x["entries"][-1]["biography_hash"] = W.H("junk", b"x"); resign(x, r.A_auth, 6, N, rehash=False)
    attacks["N8t"] = ("N8t", "biography hash altered at the tip, receipts re-signed to match", x, r.A_auth, r.peers, "biography-hash", 6, "N8t")

    for number, (name, snippet, count, replacement, attack_id) in enumerate(MUTATIONS, start=1):
        m = mutant(source, (snippet, count, replacement))
        _cid, text, lineage, auth, peers, reason, index, _label = attacks[attack_id]
        canon_verdict = W.walk(lineage, auth, r.terrain, peers)
        mutant_verdict = m.walk(lineage, auth, r.terrain, peers)
        genuine_ok = m.walk(r.A, r.A_auth, r.terrain, r.peers)[0] and m.walk(r.B, r.B_auth, r.terrain, r.peers)[0]
        flipped = canon_verdict == (False, reason, index) and mutant_verdict[0] is True and genuine_ok
        check(f"D{number}.{tag}", f"[{name}] off -> '{text}' is ACCEPTED", flipped,
              f"canon: refused {reason}; mutant: {'accepted' if mutant_verdict[0] else 'refused ' + str(mutant_verdict[1])}")

    n2 = attacks["N2"]
    alone = mutant(source, (LINE_41, 1, OFF)).walk(n2[2], n2[3], r.terrain, n2[4])
    check(f"D{len(MUTATIONS) + 1}.{tag}", "[v0.1 4.1 is_external] off alone -> self-issued token still refused (by the key-in-force line)",
          alone == (False, "token-key", 1), f"{alone[1]}@{alone[2]}")


def dead_carrier_fork(r, receipt_signers):
    """The v0.1 fork, rebuilt for v0.2. MODEL of a dead era-1 carrier: the
    adversary is handed the founding authority's ed25519 key and can sign as
    any witness in `receipt_signers`. It keeps A's genesis, forges a mutation,
    forges a succession constitution naming its own key, forges the handoff,
    takes up, and signs two more generations honestly with its own key."""
    stolen, X2, auth = r.PA1._private, L.ExternalPrincipal(r.era2), r.A_auth
    f = {"genesis": clone(r.A["genesis"]), "entries": []}

    def forge(kind, proposal, sdkp):
        craft(f, auth, kind, proposal, sdkp, L.make_token(stolen, "ed25519", tip_of(f, auth), kind, proposal, sdkp), receipt_signers)

    forge("mutation", {"set": {"trait": "allegiance", "value": 1}}, [2, 2, 0, 0])
    forge("succession_constitution", {"successors": [X2.public]}, [2, 2, 0, 0])
    p, t = {"new_principal": X2.public}, tip_of(f, auth)
    handoff = {"kind": "handoff", "sig": stolen.sign(W.handoff_message(W.binding_for(t, "succession", p, [2, 2, 0, 0]))).hex()}
    craft(f, auth, "succession", p, [2, 2, 0, 0], X2.take_up(t, p, [2, 2, 0, 0], handoff), receipt_signers)
    for n in (3, 4):
        p = {"set": {"trait": "allegiance", "value": n}}
        craft(f, auth, "mutation", p, [n, n, 0, 0], L.make_token(X2._private, r.era2, tip_of(f, auth), "mutation", p, [n, n, 0, 0]), receipt_signers)
    return f


def section_e(r, tag):
    say("\n[E] The v0.1 findings, run again under v0.2")
    dead = {"ed25519"}
    layouts = (
        ("4+0", R.build_reference(r.era2, ["ed25519"] * 4)),
        ("2+2", r),
        ("1+3", R.build_reference(r.era2, ["ed25519", r.era2, r.era2, r.era2])),
    )
    for name, ref in layouts:
        forgeable = [n for n in ref.nodes if n.carrier in dead]
        fork = dead_carrier_fork(ref, forgeable)
        offline = W.walk(fork, ref.A_auth, ref.terrain, ref.peers)
        strict = W.walk(fork, ref.A_auth, ref.terrain, ref.peers, retired=dead)
        consulted = L.audit(fork, ref.A_auth, ref.terrain, ref.peers, ref.registry, retired=dead)
        genuine_live = L.audit(ref.A, ref.A_auth, ref.terrain, ref.peers, ref.registry, retired=dead)
        genuine_offline = L.audit(ref.A, ref.A_auth, ref.terrain, ref.peers, {}, retired=dead)
        CASES.append((f"fork-{name}", clone(fork), clone(ref.A_auth), ref.peers, offline[0], offline[2]))
        if name == "4+0":
            check(f"E1.{tag}", "witnesses 4+0 (whole quorum on the dead carrier): REPRODUCED, the fork still walks offline",
                  offline == (True, "ok", None), "walk(fork) = True")
            check(f"E2.{tag}", "...a verifier that has retired the carrier refuses it, and a consulted witness calls it INVALID",
                  strict == (False, "tip-not-sealed", 4) and consulted == ("INVALID", "off-witness"), f"retired: {strict[1]}; audit: {consulted[0]}, {consulted[1]}")
            check(f"E3.{tag}", "...genuine A: VALID when witnesses are consulted; offline with the carrier retired it is held UNRESOLVED",
                  genuine_live[0] == "VALID" and genuine_offline[0] == "UNRESOLVED", f"consulted {genuine_live[0]}; offline {genuine_offline[0]}")
        elif name == "2+2":
            check(f"E4.{tag}", "witnesses 2+2 (no carrier holds a quorum): the fork is refused by the walk alone, offline",
                  offline == (False, "commit-proof", 0) and consulted[0] == "INVALID", f"walk(fork): {offline[1]}@{offline[2]}; 2 forged receipts < 3")
            check(f"E5.{tag}", "...genuine A: VALID when consulted; offline with the carrier retired, UNRESOLVED until witnesses are asked or moved",
                  genuine_live[0] == "VALID" and genuine_offline[0] == "UNRESOLVED", f"consulted {genuine_live[0]}; offline {genuine_offline[0]}")
        else:
            check(f"E6.{tag}", "witnesses 1+3 (dead carrier holds one seat): fork refused offline, and genuine A stays GENUINE offline",
                  offline == (False, "commit-proof", 0) and genuine_offline[0] == "GENUINE" and genuine_live[0] == "VALID",
                  f"walk(fork): {offline[1]}; genuine offline: {genuine_offline[0]}")
    target(f"T-carrier.{tag}", "ANSWERED",
           "v0.1's fork needs a quorum of forged receipts. With k of the four witnesses on a carrier that dies: k >= 3, the fork walks offline and only a "
           "consulted witness or a verifier that has retired the carrier stops it; k = 2, the fork cannot be made, and offline acceptance pauses; k <= 1, nothing changes.")

    old = cut(r.A, 3)
    consulted, offline = L.audit(old, r.A_auth, r.terrain, r.peers, r.registry), L.audit(old, r.A_auth, r.terrain, r.peers, {})
    CASES.append(("truncated-A", clone(old), clone(r.A_auth), r.peers, True, None))
    check(f"E7.{tag}", "an old snapshot: BEHIND when witnesses are consulted; offline it is GENUINE with freshness unknown",
          consulted[0] == "BEHIND" and offline[0] == "GENUINE", f"consulted {consulted[0]}; offline {offline[0]}")
    target(f"T-latest.{tag}", "ANSWERED",
           "'Is this THE lineage?' -- yes offline, by quorum intersection (GENUINE). 'Is this the latest?' -- only a consulted witness can say (VALID / BEHIND). "
           "v0.1 could answer neither.")

    # one Byzantine witness on top of a dead carrier
    bz = R.build_reference(r.era2)
    liar = L.ByzantineNode("w3", bz.nodes[2].carrier, L.new_ledger_dir(), bz.terrain, bz.peers)
    liar._private = bz.nodes[2]._private          # same seat, same key: witness 3 has turned
    fork = dead_carrier_fork(bz, [n for n in bz.nodes if n.carrier in dead] + [liar])
    registry = dict(bz.registry, w3=liar)
    offline = W.walk(fork, bz.A_auth, bz.terrain, bz.peers)
    strict = W.walk(fork, bz.A_auth, bz.terrain, bz.peers, retired=dead)
    consulted = L.audit(fork, bz.A_auth, bz.terrain, bz.peers, registry, retired=dead)
    check(f"E8.{tag}", "2+2 plus one witness turned: REPRODUCED, the fork reaches three receipts and walks offline",
          offline == (True, "ok", None), "two forged + one false = quorum")
    check(f"E9.{tag}", "...retiring the carrier refuses it offline; consulted, three honest ledgers outvote the liar: INVALID",
          strict == (False, "tip-not-sealed", 4) and consulted == ("INVALID", "off-witness"), f"retired: {strict[1]}; audit: {consulted[0]}")
    target(f"T-budget.{tag}", "OPEN",
           "Seats on a dead carrier spend the fault budget. Four witnesses tolerate one fault; two seats on a dead carrier plus one false witness is three. "
           "Until the witnesses are moved (witness_change), offline verdicts need the verifier's own list of retired carriers.")

    # the true authority tries to write two histories
    x = cut(r.A, 5); p = {"set": {"trait": "second-history", "value": 1}}
    two_faced = craft(x, r.A_auth, "mutation", p, [3, 3, 2, 2],
                      L.make_token(r.PA2._private, r.era2, tip_of(x, r.A_auth), "mutation", p, [3, 3, 2, 2]), [])
    walked = W.walk(two_faced, r.A_auth, r.terrain, r.peers)
    probe = clone(two_faced["entries"][-1]); probe["commit"] = None
    live = [node.would_accept(r.A_id, probe) for node in r.nodes]
    CASES.append(("two-histories", clone(two_faced), clone(r.A_auth), r.peers, False, 5))
    check(f"E10.{tag}", "the TRUE authority signs a second, different entry at a position already recorded: no witness will record it",
          walked == (False, "commit-proof", 5) and all(not ok for ok, _why in live), f"walk: {walked[1]}@{walked[2]}; 4 of 4 witnesses refuse ({live[0][1]})")
    target(f"T-single.{tag}", "SUPPORTED",
           "Single-intent commit: not even the authority can make two histories. v0.1 had nothing to stop it.")


def section_f(tag, era2):
    say("\n[F] Governance (Reykjavik v0.7 s3.3 and s3.5), live")
    # F1 long silence, with a successor designated at founding
    s = Small(era2); s.grow()
    s.approve("silence", {})
    verdict, n_evidence = s.take_up_by_silence(s.P2)
    after = s.grow(s.P2)
    audit = L.audit(s.lineage, s.auth, s.terrain, s.peers, s.registry)
    check(f"F1.{tag}", "long silence: three witnesses attest it, the designated successor takes up, and the lineage goes on",
          verdict == ("ACCEPT", "ok") and n_evidence == 3 and after == ("ACCEPT", "ok") and audit[0] == "VALID",
          f"take-up {verdict[0]} on {n_evidence} attestations; next generation {after[0]}; audit {audit[0]}")
    CASES.append(("silence-succession", clone(s.lineage), clone(s.auth), s.peers, True, None))

    s = Small(era2); s.grow()
    v0, n0 = s.take_up_by_silence(s.P2)
    s.approve("silence", {}, how_many=2)
    v2, n2 = s.take_up_by_silence(s.P2)
    check(f"F2.{tag}", "the successor cannot declare the silence itself: with no attestations, or two, it is refused",
          v0 == ("REJECT", "succession-basis") and n0 == 0 and v2 == ("REJECT", "succession-basis") and n2 == 2 and len(s.lineage["entries"]) == 1,
          f"0 attestations: {v0[1]}; 2 attestations: {v2[1]}")

    # F3 the orphan
    s = Small(era2, designate=False); s.grow()
    s.approve("silence", {}, how_many=4)
    outsider = L.ExternalPrincipal(era2)
    verdict, n_evidence = s.take_up_by_silence(outsider)
    status = L.governance_status(s.state(), silence_attested=True)
    still = W.walk(s.lineage, s.auth, s.terrain, s.peers)
    check(f"F3.{tag}", "the orphan: authority silent, no successor designated. Nobody can take up, and the system says so",
          verdict == ("REJECT", "succession-undesignated") and n_evidence == 4 and status.startswith("GOVERNANCE UNAVAILABLE") and still[0] and len(s.lineage["entries"]) == 1,
          f"take-up: {verdict[1]}; status: {status.split(':')[0]}; record intact")
    y = L.ExternalPrincipal(era2); x = clone(s.lineage); t = tip_of(x, s.auth); p = {"new_principal": y.public}
    craft(x, s.auth, "succession", p, s.gate.position, y.take_up(t, p, s.gate.position, {"kind": "silence", "receipts": silence_by(s.nodes, s.id, t)}), s.nodes)
    got = W.walk(x, s.auth, s.terrain, s.peers)
    CASES.append(("orphan-elects", clone(x), clone(s.auth), s.peers, False, 1))
    check(f"F4.{tag}", "organism plus all four witnesses cannot manufacture an authority", got == (False, "succession-undesignated", 1), f"{got[1]}@{got[2]}")
    target(f"T-orphan.{tag}", "AS SPECIFIED",
           "Reykjavik s3.5's deliberate liveness limit holds: where no succession path was authorized, new authority cannot be made. "
           "A lineage that must outlive its authority has to be given an heir while the authority can still speak.")

    # F5 revocation
    s = Small(era2); s.grow()
    s.approve("revoke", {"key_id": s.P.key_id})
    v_revoke = s.gate.submit_governance("revoke", {"key_id": s.P.key_id}, {"type": "emergency"})
    status = L.governance_status(s.state())
    p = {"set": {"trait": "late", "value": 1}}
    v_old = s.gate._commit("mutation", p, [3, 3, 0, 0], s.P.authorize(s.gate.tip, "mutation", p, [3, 3, 0, 0]))
    s.approve("silence", {})
    v_up, _n = s.take_up_by_silence(s.P2)
    v_next = s.grow(s.P2)
    check(f"F5.{tag}", "a compromised key: three witnesses revoke it, its signature stops working, the designated successor takes up",
          v_revoke == ("ACCEPT", "ok") and v_old == ("REJECT", "authority-vacant") and status.startswith("AUTHORITY ABSENT") and v_up == ("ACCEPT", "ok") and v_next == ("ACCEPT", "ok"),
          f"revoke {v_revoke[0]}; old key: {v_old[1]}; successor {v_up[0]}; next generation {v_next[0]}")
    CASES.append(("revoke-then-succession", clone(s.lineage), clone(s.auth), s.peers, True, None))

    # F6 reduce only
    s = Small(era2); s.grow()
    for node in s.nodes:
        node.operator_approve("unfreeze", s.id, s.gate.tip, {})
    v1 = s.gate.submit_governance("unfreeze", {}, {"type": "emergency"})
    v2 = s.gate.submit_governance("succession_constitution", {"successors": [outsider.public]}, {"type": "emergency"})
    v3 = s.gate.submit_governance("witness_change", {"witnesses": [n.public for n in s.nodes]}, {"type": "emergency"})
    check(f"F6.{tag}", "the emergency path only reduces: witnesses cannot restore, designate a successor, or change themselves",
          all(v == ("REJECT", "token-type") for v in (v1, v2, v3)) and len(s.lineage["entries"]) == 1, "unfreeze, designation, witness change: all token-type")

    # F7 freeze and restoration by the ordinary path
    s.approve("freeze", {})
    v_freeze = s.gate.submit_governance("freeze", {}, {"type": "emergency"})
    v_frozen = s.grow()
    v_thaw = s.gate.submit_governance("unfreeze", {}, s.P.authorize(s.gate.tip, "unfreeze", {}, s.gate.position))
    v_after = s.grow()
    check(f"F7.{tag}", "freeze by the witnesses suspends development; only the authority's ordinary path restores it",
          v_freeze == ("ACCEPT", "ok") and v_frozen == ("REJECT", "frozen") and v_thaw == ("ACCEPT", "ok") and v_after == ("ACCEPT", "ok"),
          f"freeze {v_freeze[0]}; while frozen: {v_frozen[1]}; unfreeze {v_thaw[0]}; after: {v_after[0]}")
    CASES.append(("freeze-unfreeze", clone(s.lineage), clone(s.auth), s.peers, True, None))

    # F8 witness change, moving a seat off the era-1 carrier
    s = Small(era2); s.grow()
    before = L.audit(s.lineage, s.auth, s.terrain, s.peers, {}, retired={"ed25519"})
    w5 = L.WitnessNode("w5", era2, s.ledger_dir, s.terrain, s.peers)
    spoiled = clone(s.lineage); spoiled["entries"][0]["proposal"]["set"]["value"] = 77
    refused = L.WitnessNode("w6", era2, s.ledger_dir, s.terrain, s.peers).catch_up(spoiled, s.auth)
    joined = w5.catch_up(s.lineage, s.auth)
    s.pcl.nodes["w5"], s.registry["w5"] = w5, w5
    new_set = [n.public for n in s.nodes[1:]] + [w5.public]
    p = {"witnesses": new_set}
    v_change = s.gate.submit_governance("witness_change", p, s.P.authorize(s.gate.tip, "witness_change", p, s.gate.position))
    v_next = s.grow()
    signers = sorted(rc["node"] for rc in s.lineage["entries"][-1]["commit"]["receipts"])
    audit = L.audit(s.lineage, s.auth, s.terrain, s.peers, s.registry)
    after = L.audit(s.lineage, s.auth, s.terrain, s.peers, {}, retired={"ed25519"})
    check(f"F8.{tag}", "witness change: a new witness replays the whole lineage from its birth before it is seated; the old quorum records the change",
          joined == (True, "ok") and refused[0] is False and v_change == ("ACCEPT", "ok") and v_next == ("ACCEPT", "ok") and signers == ["w2", "w3", "w4", "w5"] and audit[0] == "VALID",
          f"joined {joined[0]}; a spoiled copy refused ({refused[1]}); change {v_change[0]}; next entry signed by {', '.join(signers)}; audit {audit[0]}")
    CASES.append(("witness-change", clone(s.lineage), clone(s.auth), s.peers, True, None))
    check(f"F8b.{tag}", "moving ONE seat off the dying carrier re-seals the whole history: offline, with that carrier retired, UNRESOLVED becomes GENUINE",
          before[0] == "UNRESOLVED" and after[0] == "GENUINE", f"before the change: {before[0]}; one entry after it: {after[0]}")
    target(f"T-reseal.{tag}", "PROPOSAL",
           "A checkpoint names its parent (Humble Seed), so a quorum on the tip seals every entry before it. Migrating witnesses before a carrier dies "
           "re-seals the past with no re-signing of old entries. It is new, it is what a lineage needs to outlive a carrier, and it wants attack.")
    x = clone(s.lineage); p = {"set": {"trait": "t", "value": 99}}
    craft(x, s.auth, "mutation", p, [9, 9, 0, 0], L.make_token(s.P._private, "ed25519", tip_of(x, s.auth), "mutation", p, [9, 9, 0, 0]), s.nodes[:3])
    got = W.walk(x, s.auth, s.terrain, s.peers)
    CASES.append(("retired-witness-signs", clone(x), clone(s.auth), s.peers, False, 3))
    check(f"F9.{tag}", "after the change, the witness that left no longer counts toward a quorum", got == (False, "commit-proof", 3), f"{got[1]}@{got[2]}")

    # F10 the trust statement
    s = Small(era2); s.grow()
    s.approve("revoke", {"key_id": s.P.key_id})
    v_revoke = s.gate.submit_governance("revoke", {"key_id": s.P.key_id}, {"type": "emergency"})
    s.approve("silence", {})
    v_up, _n = s.take_up_by_silence(s.P2)
    check(f"F10.{tag}", "STATED, NOT HIDDEN: three witnesses and the designated successor can together replace an authority that is alive and objecting",
          v_revoke == ("ACCEPT", "ok") and v_up == ("ACCEPT", "ok"), "revoke by quorum, then take-up by silence: both accepted")
    target(f"T-trust.{tag}", "TRUST STATEMENT",
           "v0.2 does not protect an authority from the people it named. It chose its successor and its witnesses; three of four witnesses plus that "
           "successor can depose it. Witnesses alone cannot: they can only reduce (F6).")


def bundle_peers(lineage, peers):
    needed = {e["proposal"].get("from") for e in lineage["entries"] if e["kind"] == "transfer_in"}
    return {k: v for k, v in (peers or {}).items() if k in needed}


def section_g(tag, start):
    say("\n[G] Second verifier (no shared code) re-verifies every lineage above")
    agree, total, misses = 0, 0, []
    for label, lineage, auth, peers, expected_ok, expected_index in CASES[start:]:
        ok, why, at = V2.verify_bundle(lineage, auth, peers, 2)
        total += 1
        if ok == expected_ok and (ok or at == expected_index):
            agree += 1
        else:
            misses.append(f"{label}: {ok} {why}@{at}")
    check(f"GV.{tag}", "both verifiers agree on verdict and on the refusing entry", agree == total,
          f"{agree}/{total} lineages" + ("; " + "; ".join(misses) if misses else ""))


def leaves(node, path=()):
    if isinstance(node, dict):
        for key in sorted(node):
            yield from leaves(node[key], path + (key,))
    elif isinstance(node, list):
        for i, item in enumerate(node):
            yield from leaves(item, path + (i,))
    else:
        yield path


def tamper_leaf(root, path):
    node = root
    for key in path[:-1]:
        node = node[key]
    value = node[path[-1]]
    if isinstance(value, bool) or value is None:
        return False
    if isinstance(value, int):
        node[path[-1]] = value + 1
    elif isinstance(value, str) and value in W.KINDS:
        node[path[-1]] = W.KINDS[(W.KINDS.index(value) + 1) % len(W.KINDS)]
    elif isinstance(value, str) and value and all(c in "0123456789abcdef" for c in value):
        node[path[-1]] = ("1" if value[0] == "0" else "0") + value[1:]
    elif isinstance(value, str):
        node[path[-1]] = value + "~"
    else:
        return False
    return True


def section_h(r, tag):
    say("\n[H] Single-value tamper sweep (change any ONE value anywhere; nothing may be accepted)")
    for name, lineage, auth in (("A", r.A, r.A_auth), ("B", r.B, r.B_auth)):
        bundle = {"lineage": lineage, "genesis_authorization": auth}
        tried = refused_ref = refused_second = 0
        accepted = []
        for path in leaves(bundle):
            trial = clone(bundle)
            if not tamper_leaf(trial, path):
                continue
            tried += 1
            ok_ref = W.walk(trial["lineage"], trial["genesis_authorization"], r.terrain, r.peers)[0]
            ok_second = V2.verify_bundle(trial["lineage"], trial["genesis_authorization"], r.peers, 2)[0]
            refused_ref += not ok_ref
            refused_second += not ok_second
            if ok_ref or ok_second:
                accepted.append("/".join(str(p) for p in path))
        check(f"H-{name}.{tag}", f"lineage {name}: every single-value tamper is refused by both verifiers",
              tried > 0 and refused_ref == tried and refused_second == tried,
              f"{refused_ref}/{tried} reference, {refused_second}/{tried} second" + ("; ACCEPTED: " + ", ".join(accepted[:6]) if accepted else ""))


def section_v():
    vectors_path = os.path.join(HERE, "mlaa_v0_2_blind_vectors.json")
    key_path = os.path.join(HERE, "ANSWER_KEY_v0_2_keep_private.json")
    if not (os.path.exists(vectors_path) and os.path.exists(key_path)):
        say("\n[V] Shipped blind vectors: files not present, section skipped")
        return
    say("\n[V] Shipped blind vectors against the private answer key")
    with open(vectors_path, "r", encoding="ascii") as handle:
        doc = json.load(handle)
    with open(key_path, "r", encoding="ascii") as handle:
        key = json.load(handle)
    terrain = W.TerrainRules(doc["terrain"]["min_axes"])
    match_ref = match_second = 0
    for case in doc["cases"]:
        want = key[case["id"]]
        retired = frozenset(case.get("retired", []))
        ok, reason, index = W.walk(case["lineage"], case["genesis_authorization"], terrain, case["peers"], retired)
        ok2, _why, index2 = V2.verify_bundle(case["lineage"], case["genesis_authorization"], case["peers"], terrain.min_axes, retired)
        match_ref += (ok, reason, index) == (want["valid"], want["reason"], want["refused_at_entry"])
        match_second += ok2 == want["valid"] and (ok2 or index2 == want["refused_at_entry"])
    n = len(doc["cases"])
    valid = sum(1 for v in key.values() if v["valid"])
    check("V1", "reference walk reproduces the answer key on the shipped vectors", match_ref == n and len(key) == n, f"{match_ref}/{n}; key holds {valid} valid, {n - valid} invalid")
    check("V2", "second verifier reproduces the answer key on the shipped vectors", match_second == n, f"{match_second}/{n}")
    leaked = any(word in json.dumps(doc) for word in ('"valid"', "refused", "label", "reason"))
    check("V3", "the blind vector file carries no verdicts", not leaked)


def main():
    say("MLAA v0.2 battery -- assembled from Reykjavik v0.7 s3 and Humble Seed v0.7.1")
    say("carriers available to this verifier: " + ", ".join(sorted(W.CARRIERS)))
    structural()
    for era2 in [c for c in ("ml-dsa-65", "ed448") if c in L.SIGNERS]:
        tag = {"ml-dsa-65": "pq", "ed448": "ed"}[era2]
        say("\n" + "=" * 78)
        say(f"RUN with era-2 carrier = {era2}")
        say("=" * 78)
        start = len(CASES)
        r = R.build_reference(era2)
        section_a(r, tag)
        section_b(tag, era2)
        controls = section_c(r, tag)
        section_d(r, tag, controls)
        section_e(r, tag)
        section_f(tag, era2)
        section_g(tag, start)
        section_h(r, tag)
    say("\n" + "=" * 78)
    section_v()

    passed = sum(1 for _c, ok, _t in HARNESS if ok)
    say("\n" + "=" * 78)
    say("SUMMARY")
    say("=" * 78)
    say(f"HARNESS: {passed}/{len(HARNESS)} checks behaved as predicted" + ("" if passed == len(HARNESS) else "   <-- HARNESS FAILURE"))
    for cid, ok, text in HARNESS:
        if not ok:
            say(f"  FAILED: {cid} {text}")
    say("TARGET (what the run says about the claims):")
    seen = set()
    for cid, status, text in TARGET:
        key = (cid.rsplit(".", 1)[0], status)
        if key in seen:
            continue
        seen.add(key)
        say(f"  {status:<15} {cid.rsplit('.', 1)[0]:<10} {text}")
    say("\nNot built: standing grants (Reykjavik s3.4); quarantine and disputed-deposit marks (s3.3); a real consensus protocol; "
        "the terrain reader; a grace token; a closed schema for what may cross in a transfer; hash-function succession.")
    say("Not exercised: any real break of any carrier; hardware or ceremonial custody; four truly independent institutions; time.")
    return 0 if passed == len(HARNESS) else 1


if __name__ == "__main__":
    sys.exit(main())
