#!/usr/bin/env python3
"""
MLAA v0.1 -- battery
====================

Run:  python3 mlaa_battery.py

Sections
  A  the reference lineage (section 10's first executable artifact)
  B  the live gate and the dwelling medium
  C  negative controls -- each refusal asserted with its EXACT reason and index
  D  mutation lane -- each check of the walk switched off in a mutant copy;
     the paired attack must then print the opposite
  E  probes of the section 8 security claim after a modelled carrier break
  F  candidate repairs (not canon) run against the same forks
  G  second verifier (no shared code) re-verifies every lineage above
  H  single-leaf tamper sweep: change any one value anywhere in a lineage
  V  the shipped blind vectors, checked against the private answer key

Two kinds of line are kept apart (the cold-fence rule):
  HARNESS lines say whether the battery behaved as predicted.
  TARGET  lines say what that means for a claim in the architecture document.
A probe that reproduces an unsafe behaviour is a harness PASS and a target
finding at the same time.

The battery plays every role, including the external principals and the
adversary. Holding everyone's keys in one process is a property of a test,
not of the architecture.
"""
from __future__ import annotations

import copy
import json
import os
import sys
import types

import mlaa_candidates as C
import mlaa_live as L
import mlaa_reference as R
import mlaa_verify_independent as V2
import mlaa_walk as W

HERE = os.path.dirname(os.path.abspath(__file__))
HARNESS = []      # (id, ok, text)
TARGET = []       # (id, status, text)
CASES = []        # (label, lineage, auth, peers, expected_ok, expected_index)


def say(line=""):
    print(line)


def check(cid, text, ok, detail=""):
    HARNESS.append((cid, bool(ok), text))
    mark = "PASS" if ok else "FAIL"
    tail = f"  [{detail}]" if detail else ""
    say(f"  {mark}  {cid:<8} {text}{tail}")
    return bool(ok)


def target(cid, status, text):
    TARGET.append((cid, status, text))
    say(f"  >> TARGET {cid}: {status} -- {text}")


def clone(x):
    return copy.deepcopy(x)


def prior_of(lineage, i):
    if i == 0:
        return W.genesis_hash(lineage["genesis"])
    return lineage["entries"][i - 1]["biography_hash"]


def rechain(lineage, start=0):
    """The most capable ledger-holder: recomputes every hash it is able to."""
    for i in range(start, len(lineage["entries"])):
        entry = lineage["entries"][i]
        entry["biography_hash"] = W.biography_hash(prior_of(lineage, i), entry)
    return lineage


def append_signed(lineage, private_key, carrier, kind, proposal, sdkp):
    """Append an entry signed by whoever holds `private_key` -- honest or not."""
    prior = prior_of(lineage, len(lineage["entries"]))
    entry = {
        "kind": kind,
        "proposal": proposal,
        "sdkp": sdkp,
        "token": L.make_token(private_key, carrier, prior, kind, proposal, sdkp),
        "biography_hash": "0" * 64,
    }
    entry["biography_hash"] = W.biography_hash(prior, entry)
    lineage["entries"].append(entry)
    return lineage


def cut(lineage, n):
    out = clone(lineage)
    out["entries"] = out["entries"][:n]
    return out


def expect_valid(cid, text, lineage, auth, terrain, peers, label):
    ok, reason, index = W.walk(lineage, auth, terrain, peers)
    CASES.append((label, clone(lineage), clone(auth), peers, True, None))
    return check(cid, text, ok and reason == "ok", f"walk -> {ok}, {reason}")


def expect_refusal(cid, text, lineage, auth, terrain, peers, reason, index, label):
    got = W.walk(lineage, auth, terrain, peers)
    CASES.append((label, clone(lineage), clone(auth), peers, False, index))
    where = "" if index is None else f"@{index}"
    got_where = "" if got[2] is None else f"@{got[2]}"
    return check(
        cid, text, got == (False, reason, index),
        f"expected {reason}{where}; got {'ok' if got[0] else got[1]}{got_where}",
    )


# --------------------------------------------------------------------------
def section_a(r, tag):
    say(f"\n[A] Reference lineage  (era 1 = ed25519, era 2 = {r.era2})")
    expect_valid(f"A1.{tag}", "lineage A walks from genesis to tip", r.A, r.A_auth, r.terrain, r.peers, "genuine-A")
    expect_valid(f"A2.{tag}", "lineage B walks, including into donor A at the transfer", r.B, r.B_auth, r.terrain, r.peers, "genuine-B")
    kinds = [e["kind"] for e in r.A["entries"]] + [e["kind"] for e in r.B["entries"]]
    check(f"A3.{tag}", "all four section-7 operations are in the record", set(W.KINDS) <= set(kinds),
          f"{len(r.A['entries'])} + {len(r.B['entries'])} entries: " + ", ".join(sorted(set(kinds))))
    carriers = [e["token"]["carrier"] for e in r.A["entries"]]
    check(f"A4.{tag}", "A crosses a carrier boundary and both eras verify under their own key",
          carriers == ["ed25519"] * 3 + [r.era2] * 3, " ".join(carriers))
    check(f"A5.{tag}", "every entry went through dwelling; dwelling is empty afterwards",
          len(r.DA) == 0 and len(r.DB) == 0 and all(v == ("ACCEPT", "ok") for _k, v in r.log),
          f"{len(r.log)} generational steps")


def section_b(r, tag):
    say("\n[B] Live gate and dwelling medium")
    P, O, D = L.ExternalPrincipal("ed25519"), L.Organism(), L.DwellingMedium()
    lin, auth = L.found_lineage(P, O, [1, 1, 0, 0])
    gate = L.AuthorizationGate(lin, auth, r.terrain)
    prop, sdkp = {"set": {"trait": "t", "value": 1}}, [2, 2, 0, 0]

    pid = O.propose(D, "mutation", prop, sdkp)
    v = gate.submit(D, pid, None)
    check(f"B1.{tag}", "no token: the proposal dwells; nothing is written", v == ("DWELL", "token-missing") and not lin["entries"] and len(D) == 1, str(v))

    tok = P.authorize(gate.tip, "mutation", prop, sdkp)
    v = gate.submit(D, pid, tok)
    check(f"B2.{tag}", "valid token but no open window: refused", v == ("REJECT", "window") and not lin["entries"], str(v))

    forged_window = {
        "carrier": "ed25519", "key_id": O.key_id, "lineage_id": gate.lineage_id, "tip": gate.tip,
        "sig": O._private.sign(L.window_message(gate.lineage_id, gate.tip)).hex(),
    }
    opened = gate.open_window(forged_window)
    v = gate.submit(D, pid, tok)
    check(f"B3.{tag}", "the organism cannot open its own window", (not opened) and v == ("REJECT", "window"), f"opened={opened}, {v}")

    gate.open_window(P.open_window(gate.lineage_id, gate.tip))
    other = P.authorize(gate.tip, "mutation", {"set": {"trait": "OTHER", "value": 9}}, sdkp)
    v = gate.submit(D, pid, other)
    check(f"B4.{tag}", "token issued for a different proposal: refused", v == ("REJECT", "token-unbound") and not lin["entries"], str(v))

    selfmade = L.make_token(O._private, "ed25519", gate.tip, "mutation", prop, sdkp)
    v = gate.submit(D, pid, selfmade)
    check(f"B5.{tag}", "token issued by the organism itself: refused", v == ("REJECT", "token-not-external") and not lin["entries"], str(v))

    v = gate.submit(D, 9999, tok)
    check(f"B6.{tag}", "a proposal that never dwelt cannot be submitted", v == ("REJECT", "not-dwelt"), str(v))

    counter_pid = O.propose(D, "mutation", prop, [2, 1, 0, 0])
    counter_tok = P.authorize(gate.tip, "mutation", prop, [2, 1, 0, 0])
    v = gate.submit(D, counter_pid, counter_tok)
    check(f"B7.{tag}", "pure counter, properly authorized: refused (authority cannot override terrain)", v == ("REJECT", "terrain") and not lin["entries"], str(v))
    D.release(counter_pid)

    # B9 before B8: one window, two held proposals; the window names neither.
    second = {"set": {"trait": "second", "value": 2}}
    pid2 = O.propose(D, "mutation", second, sdkp)
    window = P.open_window(gate.lineage_id, gate.tip)
    gate.open_window(window)
    v = gate.submit(D, pid2, P.authorize(gate.tip, "mutation", second, sdkp))
    names_nothing = not ({"proposal", "binding", "kind", "sdkp"} & set(window))
    check(f"B9.{tag}", "the window carries no destination: it admits whichever held proposal is then authorized",
          v == ("ACCEPT", "ok") and names_nothing and len(lin["entries"]) == 1 and D.peek(pid) is not None, str(v))

    third = {"set": {"trait": "third", "value": 3}}
    pid3 = O.propose(D, "mutation", third, [3, 3, 0, 0])
    tok3 = P.authorize(gate.tip, "mutation", third, [3, 3, 0, 0])
    v_spent = gate.submit(D, pid3, tok3)
    gate.open_window(P.open_window(gate.lineage_id, gate.tip))
    v_fresh = gate.submit(D, pid3, tok3)
    check(f"B8.{tag}", "a window is spent by one crossing: the same valid token is refused, then accepted under a new window",
          v_spent == ("REJECT", "window") and v_fresh == ("ACCEPT", "ok") and len(lin["entries"]) == 2, f"{v_spent} then {v_fresh}")

    marker = "NEVER-AUTHORIZED-" + os.urandom(4).hex()
    O.propose(D, "mutation", {"set": {"trait": marker, "value": 0}}, [9, 9, 9, 9])
    check(f"B10.{tag}", "dwelling is a separate medium: held state is not in the record, and holds no path to it",
          marker.encode() not in W.canon(lin) and set(vars(D)) == {"_held", "_counter"}, "fields: " + ", ".join(sorted(vars(D))))
    check(f"B11.{tag}", "the organism object holds its own key and nothing else", set(vars(O)) == {"_private", "carrier"}, "fields: " + ", ".join(sorted(vars(O))))


def build_controls(r):
    """Each control: (id, text, lineage, auth, peers, reason, index, label)."""
    A, B = r.A, r.B
    controls = []

    def add(cid, text, lineage, auth, peers, reason, index):
        controls.append((cid, text, lineage, auth, peers, reason, index, cid))

    x = clone(A); x["entries"][1]["token"] = None; rechain(x, 1)
    add("N1", "entry with no token", x, r.A_auth, r.peers, "token-missing", 1)

    x = clone(A); e = x["entries"][1]
    e["token"] = L.make_token(r.OA._private, "ed25519", prior_of(x, 1), e["kind"], e["proposal"], e["sdkp"]); rechain(x, 1)
    add("N2", "token issued by the organism's own key", x, r.A_auth, r.peers, "token-not-external", 1)

    x = clone(A); x["entries"][1]["token"] = clone(x["entries"][0]["token"]); rechain(x, 1)
    add("N3", "a genuine token replayed at another position", x, r.A_auth, r.peers, "token-unbound", 1)

    x = clone(A); x["entries"][1]["proposal"]["set"]["value"] = 999; rechain(x, 1)
    add("N4", "proposal altered after authorization", x, r.A_auth, r.peers, "token-unbound", 1)

    x = clone(A); e = x["entries"][1]; e["proposal"]["set"]["value"] = 999
    e["token"]["binding"] = W.binding_for(prior_of(x, 1), e["kind"], e["proposal"], e["sdkp"]); rechain(x, 1)
    add("N4b", "proposal altered and the token's binding rewritten to match", x, r.A_auth, r.peers, "token-signature", 1)

    stranger = L.ExternalPrincipal("ed25519")
    x = clone(A); e = x["entries"][1]
    e["token"] = stranger.authorize(prior_of(x, 1), e["kind"], e["proposal"], e["sdkp"]); rechain(x, 1)
    add("N5", "token from an authority that is not this lineage's", x, r.A_auth, r.peers, "token-key", 1)

    x = clone(A); e = x["entries"][3]
    e["token"] = L.make_token(r.PA1._private, "ed25519", prior_of(x, 3), e["kind"], e["proposal"], e["sdkp"]); rechain(x, 3)
    add("N6", "the retired era-1 key signing in era 2", x, r.A_auth, r.peers, "token-key", 3)

    x = append_signed(cut(A, 2), r.PA1._private, "ed25519", "mutation", {"set": {"trait": "n", "value": 1}}, [3, 2, 1, 1])
    add("N7", "pure counter, signed by the true authority", x, r.A_auth, r.peers, "terrain", 2)

    x = clone(A); x["entries"][-1]["biography_hash"] = W.H("junk", b"x")
    add("N8", "biography hash altered at the tip", x, r.A_auth, r.peers, "biography-hash", 5)

    x = clone(A); del x["entries"][1]; rechain(x, 1)
    add("N9", "an entry erased from history", x, r.A_auth, r.peers, "token-unbound", 1)

    x = clone(A); x["entries"][0], x["entries"][1] = x["entries"][1], x["entries"][0]; rechain(x, 0)
    add("N10", "two entries reordered", x, r.A_auth, r.peers, "token-unbound", 0)

    x = append_signed(cut(A, 2), r.PA1._private, "ed25519", "succession", {"new_principal": r.OA.public}, [3, 2, 2, 1])
    add("N11", "succession that hands authority to the organism, signed by the true authority", x, r.A_auth, r.peers, "succession-not-external", 2)

    x = append_signed(cut(A, 2), r.PA1._private, "ed25519", "succession", {"new_principal": {"carrier": "carrier-of-2400", "pub": "00ff"}}, [3, 2, 2, 1])
    add("N12", "succession to a carrier this verifier cannot check", x, r.A_auth, r.peers, "succession-carrier", 2)

    self_auth = r.OA.public; self_auth["sig"] = r.OA._private.sign(W.genesis_message(A["genesis"])).hex()
    add("N13", "lineage founded by the organism itself", cut(A, 0), self_auth, r.peers, "genesis-not-external", None)

    bad = clone(r.A_auth); bad["sig"] = ("00" if bad["sig"][:2] != "00" else "01") + bad["sig"][2:]
    add("N14", "genesis authorization that does not verify", clone(A), bad, r.peers, "genesis-authorization", None)

    x = clone(A); x["genesis"]["sdkp"][0] += 1
    add("N15", "genesis altered under a genuine authorization", x, r.A_auth, r.peers, "genesis-authorization", None)

    add("N16", "transfer-in with the donor lineage not available", clone(B), r.B_auth, {}, "transfer-donor-missing", 1)

    x = cut(B, 1)
    append_signed(x, r.PB._private, "ed25519", "transfer_in",
                  {"from": r.A_id, "donor_biography_hash": A["entries"][3]["biography_hash"], "segment_hash": r.segment_hash}, [3, 2, 2, 1])
    add("N17", "transfer-in pointing at a donor entry that is not a transfer to it", x, r.B_auth, r.peers, "transfer-cross-hash", 1)

    broken_a = clone(A); broken_a["entries"][0]["proposal"]["set"]["value"] = 7
    add("N18", "transfer-in whose donor lineage does not verify", clone(B), r.B_auth,
        {r.A_id: {"lineage": broken_a, "genesis_authorization": r.A_auth}}, "transfer-donor-invalid", 1)

    x = clone(A); x["entries"][-1]["sdkp"][0] += 10; rechain(x, 5)
    add("N19", "terrain coordinates of the tip rewritten by the ledger-holder", x, r.A_auth, r.peers, "token-unbound", 5)

    x = clone(A); x["entries"][1]["token"]["key_id"] = W.H("junk", b"k"); rechain(x, 1)
    add("N20", "token's key name rewritten", x, r.A_auth, r.peers, "token-key", 1)

    twin, twin_auth = L.found_lineage(r.PA1, r.OA, A["genesis"]["sdkp"])
    twin["entries"].append(clone(A["entries"][0]))
    add("N21", "entry replayed into a twin lineage (same authority, same organism)", twin, twin_auth, r.peers, "token-unbound", 0)
    return controls


def section_c(r, tag):
    say("\n[C] Negative controls (walk must refuse, for the stated reason, at the stated entry)")
    controls = build_controls(r)
    for cid, text, lineage, auth, peers, reason, index, label in controls:
        expect_refusal(f"{cid}.{tag}", text, lineage, auth, r.terrain, peers, reason, index, label)
    return {c[0]: c for c in controls}


OFF = "if False:"
MUTATIONS = [
    ("genesis-external", "if _genesis_authority_is_proposer(genesis_authorization, genesis):", "N13"),
    ("genesis-signature", "if not _genesis_signature_verifies(genesis_authorization, genesis):", "N14"),
    ("4.2 binds", "if not _token_binds(token, prior_hash, entry):", "N3t"),
    ("4.3 key-in-force", "if not _token_names_key_in_force(state, token):", "N20"),
    ("4.3 signature", "if not _token_signature_verifies(state, token):", "N4bt"),
    ("4.4 terrain", 'if not terrain_rules.accepts_multi_coordinate(state["sdkp"], entry["sdkp"]):', "N7"),
    ("4.5 biography", 'if entry["biography_hash"] != biography_hash(prior_hash, entry):', "N8"),
    ("7 succession", "if _succession_hands_authority_to_proposer(state, new_principal):", "N11"),
    ("5 transfer", 'if entry["kind"] == "transfer_in":', "N16"),
]
LINE_41 = "if not _token_is_external(state, token):"


def mutant(source, *snippets):
    for snippet in snippets:
        if source.count(snippet) != 1:
            raise AssertionError(f"mutation target not unique in mlaa_walk.py: {snippet!r}")
        source = source.replace(snippet, OFF)
    module = types.ModuleType("mlaa_walk_mutant")
    exec(compile(source, "mlaa_walk_mutant", "exec"), module.__dict__)
    return module


def section_d(r, tag, controls):
    say("\n[D] Mutation lane (switch one check off in a copy of the walk; the attack must flip)")
    with open(os.path.join(HERE, "mlaa_walk.py"), "r", encoding="utf-8") as handle:
        source = handle.read()

    attacks = dict(controls)
    # tip-targeted forms, so nothing downstream of the tampered entry can object
    x = cut(r.A, 2); x["entries"][1]["token"] = clone(x["entries"][0]["token"]); rechain(x, 1)
    attacks["N3t"] = ("N3t", "replayed token at the tip", x, r.A_auth, r.peers, "token-unbound", 1, "N3t")
    x = cut(r.A, 2); e = x["entries"][1]; e["proposal"]["set"]["value"] = 999
    e["token"]["binding"] = W.binding_for(prior_of(x, 1), e["kind"], e["proposal"], e["sdkp"]); rechain(x, 1)
    attacks["N4bt"] = ("N4bt", "altered proposal + rewritten binding at the tip", x, r.A_auth, r.peers, "token-signature", 1, "N4bt")
    x = cut(r.A, 2); x["entries"][1]["token"]["key_id"] = W.H("junk", b"k"); rechain(x, 1)
    attacks["N20"] = ("N20", "token's key name rewritten at the tip", x, r.A_auth, r.peers, "token-key", 1, "N20")

    for name, snippet, attack_id in MUTATIONS:
        m = mutant(source, snippet)
        _cid, text, lineage, auth, peers, reason, index, _label = attacks[attack_id]
        canon_verdict = W.walk(lineage, auth, r.terrain, peers)
        mutant_verdict = m.walk(lineage, auth, r.terrain, peers)
        genuine_ok = m.walk(r.A, r.A_auth, r.terrain, r.peers)[0] and m.walk(r.B, r.B_auth, r.terrain, r.peers)[0]
        flipped = canon_verdict == (False, reason, index) and mutant_verdict[0] is True and genuine_ok
        check(f"D{MUTATIONS.index((name, snippet, attack_id)) + 1}.{tag}", f"check [{name}] off -> '{text}' is ACCEPTED", flipped,
              f"canon: refused {reason}; mutant: {'accepted' if mutant_verdict[0] else 'refused ' + mutant_verdict[1]}")

    # Section 4 line 1 is covered from both sides; it takes two switches to flip it.
    x = append_signed(cut(r.A, 2), r.PA1._private, "ed25519", "succession", {"new_principal": r.OA.public}, [3, 2, 2, 1])
    append_signed(x, r.OA._private, "ed25519", "mutation", {"set": {"trait": "self-rule", "value": 1}}, [3, 3, 2, 2])
    succ_snippet = MUTATIONS[7][1]
    canon_verdict = W.walk(x, r.A_auth, r.terrain, r.peers)
    only_41 = mutant(source, LINE_41).walk(x, r.A_auth, r.terrain, r.peers)
    only_succ = mutant(source, succ_snippet).walk(x, r.A_auth, r.terrain, r.peers)
    both = mutant(source, LINE_41, succ_snippet).walk(x, r.A_auth, r.terrain, r.peers)
    check(f"D10.{tag}", "check [4.1 is_external] off alone -> self-rule attack still refused (by the succession check)",
          canon_verdict == (False, "succession-not-external", 2) and only_41 == (False, "succession-not-external", 2), f"{only_41[1]}@{only_41[2]}")
    check(f"D11.{tag}", "check [7 succession] off alone -> self-rule attack still refused (by line 4.1)",
          only_succ == (False, "token-not-external", 3), f"{only_succ[1]}@{only_succ[2]}")
    check(f"D12.{tag}", "both off -> organism becomes its own authority and the walk ACCEPTS", both[0] is True,
          "accepted" if both[0] else f"refused {both[1]}")
    n2 = attacks["N2"]
    alone = mutant(source, LINE_41).walk(n2[2], n2[3], r.terrain, n2[4])
    check(f"D13.{tag}", "check [4.1 is_external] off alone -> self-issued token still refused (by line 4.3)",
          alone == (False, "token-key", 1), f"{alone[1]}@{alone[2]}")
    target(f"T-4.1.{tag}", "NOTE",
           "section 4 line 1 never refuses anything that line 4.3, the genesis check or the succession check would not also refuse. "
           "Externality carries its own weight only where a key is INTRODUCED: at genesis and at succession.")


def make_forks(r):
    """Adversary after a modelled break of the era-1 carrier.

    MODEL, not an attack on Ed25519: the battery hands the adversary the era-1
    private key, standing in for 'the era-1 signature scheme no longer resists
    forgery'. The era-2 carrier is treated as unbroken throughout."""
    stolen = r.PA1._private
    X2 = L.ExternalPrincipal(r.era2)          # the adversary's OWN authority, unbroken carrier

    hijack = {"genesis": clone(r.A["genesis"]), "entries": []}
    heir = {"new_principal": X2.public}
    if r.precommit:
        heir["next_principal_commit"] = C.heir_commit(L.ExternalPrincipal(r.era2).public)
    append_signed(hijack, stolen, "ed25519", "mutation", {"set": {"trait": "allegiance", "value": 1}}, [2, 2, 0, 0])
    append_signed(hijack, stolen, "ed25519", "succession", heir, [3, 3, 0, 0])
    append_signed(hijack, X2._private, r.era2, "mutation", {"set": {"trait": "allegiance", "value": 2}}, [4, 4, 0, 0])
    append_signed(hijack, X2._private, r.era2, "mutation", {"set": {"trait": "allegiance", "value": 3}}, [5, 5, 0, 0])

    late = cut(r.A, 1)                        # keeps the genuine first entry, forks after it
    append_signed(late, stolen, "ed25519", "succession", heir, [3, 2, 1, 1])
    append_signed(late, X2._private, r.era2, "mutation", {"set": {"trait": "allegiance", "value": 2}}, [4, 3, 1, 1])
    return stolen, X2, hijack, late


def section_e(r, tag):
    say("\n[E] Probes of section 8 after a modelled break of the era-1 carrier (canon walk, as written)")
    _stolen, _X2, hijack, late = make_forks(r)
    genuine = W.walk(r.A, r.A_auth, r.terrain, r.peers)
    forged = W.walk(hijack, r.A_auth, r.terrain, r.peers)
    CASES.append(("fork-hijack", clone(hijack), clone(r.A_auth), r.peers, True, None))
    same_root = W.genesis_hash(hijack["genesis"]) == W.genesis_hash(r.A["genesis"])
    tips_differ = hijack["entries"][-1]["biography_hash"] != r.A["entries"][-1]["biography_hash"]
    check(f"E1.{tag}", "REPRODUCED: a forked history from the same genesis passes the walk",
          genuine[0] and forged == (True, "ok", None) and same_root and tips_differ,
          "valid(genuine A) = True; valid(fork) = True; same genesis, different tip")
    under_new = [e for e in hijack["entries"] if e["token"]["carrier"] == r.era2]
    check(f"E2.{tag}", f"REPRODUCED: {len(under_new)} counterfeit generations accepted under the UNBROKEN carrier ({r.era2})",
          forged[0] and len(under_new) == 2, "the forged succession carries the break forward")
    lockstep = all(e["sdkp"][0] == e["sdkp"][1] and e["sdkp"][2:] == [0, 0] for e in hijack["entries"])
    check(f"E3.{tag}", "REPRODUCED: every forged entry passes the terrain rule with two counters in lockstep",
          forged[0] and lockstep, "sdkp = [n, n, 0, 0] at every generation")
    prefixes = [W.walk(cut(r.A, n), r.A_auth, r.terrain, r.peers)[0] for n in range(len(r.A["entries"]) + 1)]
    CASES.append(("truncated-A", cut(r.A, 3), clone(r.A_auth), r.peers, True, None))
    check(f"E4.{tag}", "REPRODUCED: every prefix of a valid lineage is a valid lineage",
          all(prefixes), f"{len(prefixes)} of {len(prefixes)} prefixes accepted -- an old snapshot is indistinguishable from the present")
    target(f"T-8a.{tag}", "WOUNDED",
           "section 8: 'Breaking the signature scheme used in one era compromises only the generations that relied on that scheme.' "
           "As written it does not hold: authority to name the next carrier flows through the broken era, so the fork inherits everything after it.")
    target(f"T-8b.{tag}", "WOUNDED",
           "section 8's second barrier ('a counterfeit biography that satisfies the multi-coordinate terrain rule at every generation') "
           "costs the forger nothing while the lineage reports its own coordinates.")
    target(f"T-4.{tag}", "OPEN",
           "valid() answers 'is this A well-formed lineage?'. It cannot answer 'is this THE lineage?' or 'is this the latest state?' from its three inputs.")
    return hijack, late


def section_f(r, rp, tag):
    say("\n[F] Candidate repairs -- NOT CANON, proposals only")
    _stolen, X2, hijack, late = make_forks(r)

    say("  Candidate A: the outside witness (invariant 6 applied to the lineage as a whole)")
    b_ok = W.walk(r.B, r.B_auth, r.terrain, r.peers)[0]
    held = C.checkpoints_held_by(r.B, r.A_id)
    check(f"FA0.{tag}", "B's ledger holds a cross-hash of A taken after A's succession", b_ok and held == [r.A_hash_at_transfer], f"{len(held)} checkpoint, from the transfer")
    v = C.witnessed_walk(r.A, r.A_auth, r.terrain, r.peers, held)
    check(f"FA1.{tag}", "genuine A, with B's checkpoint: VALID", v == ("VALID", "ok"), str(v))
    v = C.witnessed_walk(hijack, r.A_auth, r.terrain, r.peers, held)
    check(f"FA2.{tag}", "the fork that passed E1: now INVALID", v == ("INVALID", "off-witness"), str(v))
    v = C.witnessed_walk(cut(r.A, 3), r.A_auth, r.terrain, r.peers, held)
    check(f"FA3.{tag}", "old snapshot from before the witnessed point: INVALID (rollback caught)", v == ("INVALID", "off-witness"), str(v))
    stale = [r.A["entries"][0]["biography_hash"]]
    v_fork = C.witnessed_walk(late, r.A_auth, r.terrain, r.peers, stale)
    v_true = C.witnessed_walk(r.A, r.A_auth, r.terrain, r.peers, stale)
    late_passes_canon = W.walk(late, r.A_auth, r.terrain, r.peers)[0]
    check(f"FA4.{tag}", "LIMIT: witness older than the succession -> genuine and fork are BOTH held UNRESOLVED",
          late_passes_canon and v_fork == v_true == ("UNRESOLVED", "succession-unwitnessed"), f"genuine {v_true[0]}, fork {v_fork[0]}")

    say("  Candidate B: the heir committed in advance")
    _s, _x, hijack_p, _late_p = make_forks(rp)
    v = C.precommit_walk(rp.A, rp.A_auth, rp.terrain, rp.peers)
    check(f"FB1.{tag}", "genuine A (built with heir commitments): accepted", v == (True, "ok", None), str(v))
    canon = W.walk(hijack_p, rp.A_auth, rp.terrain, rp.peers)
    v = C.precommit_walk(hijack_p, rp.A_auth, rp.terrain, rp.peers)
    check(f"FB2.{tag}", "fork that names the adversary's key as heir: refused by the walk alone, no witness needed",
          canon[0] and v == (False, "heir-mismatch", 1), f"canon walk accepts; with heir check: {v[1]}@{v[2]}")
    confined = {"genesis": clone(rp.A["genesis"]), "entries": []}
    append_signed(confined, rp.PA1._private, "ed25519", "mutation", {"set": {"trait": "allegiance", "value": 1}}, [2, 2, 0, 0])
    append_signed(confined, rp.PA1._private, "ed25519", "succession", clone(rp.A["entries"][2]["proposal"]), [3, 3, 0, 0])
    v = C.precommit_walk(confined, rp.A_auth, rp.terrain, rp.peers)
    check(f"FB3.{tag}", "LIMIT: a forged era-1 history that names the TRUE heir is still accepted", v == (True, "ok", None), str(v))
    extended = clone(confined)
    append_signed(extended, X2._private, rp.era2, "mutation", {"set": {"trait": "allegiance", "value": 2}}, [4, 4, 0, 0])
    v = C.precommit_walk(extended, rp.A_auth, rp.terrain, rp.peers)
    check(f"FB4.{tag}", "...but it cannot take one step into the next era: the true heir's key is not the adversary's",
          v == (False, "token-key", 2), f"{v[1]}@{v[2]}")
    held_p = C.checkpoints_held_by(rp.B, rp.A_id)
    v = C.witnessed_walk(confined, rp.A_auth, rp.terrain, rp.peers, held_p)
    check(f"FAB.{tag}", "A and B together: the confined fork is INVALID", v == ("INVALID", "off-witness"), str(v))
    target(f"T-8a'.{tag}", "CANDIDATE",
           "with the heir committed in advance, section 8's sentence becomes true of the walk alone: a broken carrier can rewrite its own era and nothing after it.")
    target(f"T-4'.{tag}", "CANDIDATE",
           "with an outside witness, 'THE lineage' becomes answerable -- but only as far forward as the freshest witness, and an unwitnessed succession stays UNRESOLVED.")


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
    check(f"G1.{tag}", "both verifiers agree on verdict and on the refusing entry", agree == total, f"{agree}/{total} lineages" + ("; " + "; ".join(misses) if misses else ""))


def leaves(node, path=()):
    """Every scalar leaf of a JSON value, as a path."""
    if isinstance(node, dict):
        for key in sorted(node):
            yield from leaves(node[key], path + (key,))
    elif isinstance(node, list):
        for i, item in enumerate(node):
            yield from leaves(item, path + (i,))
    else:
        yield path


def tamper_leaf(root, path):
    """Change exactly one leaf, keeping its type and shape. Returns False if the leaf was left alone."""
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
    say("\n[H] Single-leaf tamper sweep (change any ONE value anywhere; nothing may be accepted)")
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
              f"{refused_ref}/{tried} reference, {refused_second}/{tried} second" + ("; ACCEPTED: " + ", ".join(accepted) if accepted else ""))


def section_v():
    """The shipped blind vectors, checked against the shipped answer key by both verifiers."""
    vectors_path = os.path.join(HERE, "mlaa_blind_vectors.json")
    key_path = os.path.join(HERE, "ANSWER_KEY_keep_private.json")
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
        ok, reason, index = W.walk(case["lineage"], case["genesis_authorization"], terrain, case["peers"])
        ok2, _why, index2 = V2.verify_bundle(case["lineage"], case["genesis_authorization"], case["peers"], terrain.min_axes)
        match_ref += (ok, reason, index) == (want["valid"], want["reason"], want["refused_at_entry"])
        match_second += ok2 == want["valid"] and (ok2 or index2 == want["refused_at_entry"])
    n = len(doc["cases"])
    valid = sum(1 for v in key.values() if v["valid"])
    check("V1", "reference walk reproduces the answer key on the shipped vectors", match_ref == n and len(key) == n, f"{match_ref}/{n}; key holds {valid} valid, {n - valid} invalid")
    check("V2", "second verifier reproduces the answer key on the shipped vectors", match_second == n, f"{match_second}/{n}")
    leaked = any(word in json.dumps(doc) for word in ("valid\"", "refused", "label", "reason"))
    check("V3", "the blind vector file carries no verdicts", not leaked)


def structural():
    say("\n[S] Structure")
    with open(os.path.join(HERE, "mlaa_walk.py"), "r", encoding="utf-8") as handle:
        walk_source = handle.read()
    with open(os.path.join(HERE, "mlaa_verify_independent.py"), "r", encoding="utf-8") as handle:
        second_source = handle.read()
    code = "\n".join(line for line in walk_source.splitlines() if not line.lstrip().startswith("#"))
    code = code.split('"""', 2)[2]  # drop the module docstring
    check("S1", "the walk is verifier-only: no private keys, no signing, no key generation in mlaa_walk.py",
          not any(word in code for word in ("PrivateKey", ".sign(", ".generate(", "os.urandom")))
    check("S2", "the second verifier imports nothing from the reference",
          "import mlaa_" not in second_source and "from mlaa_" not in second_source)
    for name, snippet, _attack in MUTATIONS:
        if walk_source.count(snippet) != 1:
            check("S3", f"mutation target unique: {name}", False)
            return
    check("S3", "every mutation target is one unique line of the walk", walk_source.count(LINE_41) == 1, f"{len(MUTATIONS) + 1} targets")


def main():
    say("MLAA v0.1 battery -- Millennial Lineage Authorization System, Architecture Document v0.1")
    say("carriers available to this verifier: " + ", ".join(sorted(W.CARRIERS)))
    structural()
    era2_list = [c for c in ("ml-dsa-65", "ed448") if c in L.SIGNERS]
    for era2 in era2_list:
        tag = {"ml-dsa-65": "pq", "ed448": "ed"}[era2]
        say("\n" + "=" * 78)
        say(f"RUN with era-2 carrier = {era2}")
        say("=" * 78)
        start = len(CASES)
        r = R.build_reference(era2, precommit=False)
        rp = R.build_reference(era2, precommit=True)
        section_a(r, tag)
        section_b(r, tag)
        controls = section_c(r, tag)
        section_d(r, tag, controls)
        section_e(r, tag)
        section_f(r, rp, tag)
        section_g(tag, start)
        section_h(r, tag)

    say("\n" + "=" * 78)
    section_v()

    passed = sum(1 for _c, ok, _t in HARNESS if ok)
    say("\n" + "=" * 78)
    say("SUMMARY")
    say("=" * 78)
    say(f"HARNESS: {passed}/{len(HARNESS)} checks behaved as predicted"
        + ("" if passed == len(HARNESS) else "   <-- HARNESS FAILURE"))
    for cid, ok, text in HARNESS:
        if not ok:
            say(f"  FAILED: {cid} {text}")
    say("TARGET (what the run says about the document's claims):")
    seen = set()
    for cid, status, text in TARGET:
        key = (cid.rsplit(".", 1)[0], status)
        if key in seen:
            continue
        seen.add(key)
        say(f"  {status:<9} {cid.rsplit('.', 1)[0]:<6} {text}")
    say("\nNot exercised: any real break of any carrier (modelled by handing over a key); "
        "hardware or ceremonial custody; any terrain model; hash-function succession; time.")
    return 0 if passed == len(HARNESS) else 1


if __name__ == "__main__":
    sys.exit(main())
