#!/usr/bin/env python3
"""
MLAA v0.2 -- second verifier
============================

Re-verifies serialized MLAA v0.2 lineages. It imports nothing from the
reference walk, the live components or the Humble Seed kernel. Written from
MLAA_v0_2_Wire_Spec.md in a different shape: one class, exceptions instead of
return codes, governance held in an object.

Honest limit: same author as the reference. "Independent" here means "shares
no code". A verifier written by another seat from the wire spec alone is what
section 10 of the v0.1 document means by "independently re-verified".

Usage:
    python3 mlaa2_verify_independent.py mlaa_v0_2_blind_vectors.json
"""
import hashlib
import json
import sys

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric import ed448, ed25519

try:
    from cryptography.hazmat.primitives.asymmetric import mldsa
except Exception:
    mldsa = None

LOADERS = {
    "ed25519": ed25519.Ed25519PublicKey.from_public_bytes,
    "ed448": ed448.Ed448PublicKey.from_public_bytes,
}
if mldsa is not None:
    LOADERS["ml-dsa-65"] = mldsa.MLDSA65PublicKey.from_public_bytes

MOVES = {"mutation", "transfer_out", "transfer_in", "forgiveness"}
RULES = {"succession_constitution", "succession", "witness_change", "revoke", "freeze", "unfreeze"}
REDUCES = {"revoke", "freeze"}
THAW_OK = {"unfreeze", "revoke", "succession"}
NOUGHT = "0" * 64
SEATS, NEEDED = 4, 3


class Refused(Exception):
    def __init__(self, why, at=None):
        super().__init__(why)
        self.why, self.at = why, at


def need(condition, why):
    if not condition:
        raise Refused(why)


def cj(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True, allow_nan=False).encode("ascii")


def tagged(tag, *chunks):
    m = hashlib.sha256(tag.encode("ascii") + b"\x00")
    for chunk in chunks:
        m.update(len(chunk).to_bytes(8, "big") + chunk)
    return m.hexdigest()


def hexish(s, exact=None):
    if not isinstance(s, str) or not s or len(s) % 2:
        return False
    if exact is not None and len(s) != exact:
        return False
    return not set(s) - set("0123456789abcdef")


def coords(c):
    return isinstance(c, list) and len(c) >= 2 and all(type(v) is int for v in c)


def holds(carrier, pub_hex, message, sig_hex):
    loader = LOADERS.get(carrier)
    if loader is None:
        return False
    try:
        loader(bytes.fromhex(pub_hex)).verify(bytes.fromhex(sig_hex), message)
    except (InvalidSignature, ValueError, TypeError):
        return False
    return True


def name_of(key):
    return tagged("key", key["carrier"].encode("ascii"), bytes.fromhex(key["pub"]))


def is_key(k):
    return isinstance(k, dict) and set(k) == {"carrier", "pub"} and isinstance(k["carrier"], str) and hexish(k["pub"])


def is_seat(w):
    return (isinstance(w, dict) and set(w) == {"id", "carrier", "pub"} and isinstance(w["id"], str) and w["id"]
            and isinstance(w["carrier"], str) and hexish(w["pub"]))


def is_bench(ws):
    return isinstance(ws, list) and len(ws) == SEATS and all(is_seat(w) for w in ws)


def is_heirs(hs):
    return isinstance(hs, list) and all(is_key(h) for h in hs)


def is_slips(rs):
    return isinstance(rs, list) and all(
        isinstance(r, dict) and set(r) == {"node", "sig"} and isinstance(r["node"], str) and hexish(r["sig"]) for r in rs)


def stamp(prefix, digest_hex):
    return prefix + b"\x00" + bytes.fromhex(digest_hex)


class Government:
    """Who holds which seat, and what is open."""

    def __init__(self, organism, authority, bench, heirs):
        self.organism, self.authority = organism, authority
        self.bench, self.heirs = [dict(w) for w in bench], [dict(h) for h in heirs]
        self.revoked, self.frozen = [], False

    def copy(self):
        twin = Government(self.organism, dict(self.authority) if self.authority else None, self.bench, self.heirs)
        twin.revoked, twin.frozen = list(self.revoked), self.frozen
        return twin

    def root(self):
        picture = {
            "principal": name_of(self.authority) if self.authority else None,
            "revoked": sorted(self.revoked),
            "frozen": self.frozen,
            "successors": [name_of(h) for h in self.heirs],
            "witnesses": [{"id": w["id"], "key_id": name_of(w)} for w in self.bench],
        }
        return tagged("gates", cj(picture))

    @staticmethod
    def seats_apart(organism, authority, bench, heirs):
        names = [name_of(w) for w in bench]
        if len(set(names)) != len(names) or len({w["id"] for w in bench}) != len(bench):
            return False
        if organism in names:
            return False
        if authority is not None and (name_of(authority) == organism or name_of(authority) in names):
            return False
        return all(name_of(h) != organism and name_of(h) not in names for h in heirs)

    def slips(self, receipts, message):
        """Carriers of the receipts if every one is from a distinct seated witness and verifies, else None."""
        seated, seen, carriers = {w["id"]: w for w in self.bench}, set(), []
        for r in receipts:
            w = seated.get(r["node"])
            if w is None or r["node"] in seen or not holds(w["carrier"], w["pub"], message, r["sig"]):
                return None
            seen.add(r["node"])
            carriers.append(w["carrier"])
        return carriers


def mark(lineage_id, number, parent, birth, gates, head):
    payload = {
        "schema_version": "0.7", "kind": "checkpoint", "organism_id": lineage_id, "sequence": number,
        "prev_checkpoint_hash": parent, "birth_root": birth,
        "constitution_root": tagged("constitution", b"MLAA-0.2"), "gates_root": gates,
        "character_root": NOUGHT, "consumed_root": NOUGHT, "trace_head": head,
        "attested_trace_len": number, "mutation_sequence": number, "timestamp": "0.000000",
    }
    text = json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


class Verifier:
    def __init__(self, min_axes, book):
        self.min_axes, self.book = min_axes, book or {}

    def _found(self, lineage, founding):
        need(isinstance(lineage, dict) and set(lineage) == {"genesis", "entries"} and isinstance(lineage["entries"], list), "shape")
        g = lineage["genesis"]
        need(isinstance(g, dict) and g.get("format") == "MLAA-0.2" and g.get("hash_carrier") == "sha256"
             and hexish(g.get("lineage_id")) and hexish(g.get("organism_key_id"), 64) and coords(g.get("sdkp"))
             and is_bench(g.get("witnesses")) and is_heirs(g.get("successors")), "shape")
        need(isinstance(founding, dict) and set(founding) == {"carrier", "pub", "sig"}
             and isinstance(founding["carrier"], str) and hexish(founding["pub"]) and hexish(founding["sig"]), "shape")
        need(all(k["carrier"] in LOADERS for k in g["witnesses"] + g["successors"]), "unknown carrier holds a seat")
        founder = {"carrier": founding["carrier"], "pub": founding["pub"]}
        need(Government.seats_apart(g["organism_key_id"], founder, g["witnesses"], g["successors"]), "one key, two seats")
        root = tagged("genesis", cj(g))
        need(holds(founding["carrier"], founding["pub"], stamp(b"MLAA-0.2/genesis", root), founding["sig"]), "founding signature")
        return g, root, Government(g["organism_key_id"], founder, g["witnesses"], g["successors"])

    def check(self, lineage, founding, stop_at=None, trail=frozenset()):
        """Returns (hit, carriers_on_tip). Raises Refused."""
        g, tip, gov = self._found(lineage, founding)
        me, birth, where = g["lineage_id"], tip, list(g["sdkp"])
        last_mark = mark(me, 0, NOUGHT, birth, gov.root(), birth)
        tip_carriers, count = None, 0
        for n, e in enumerate(lineage["entries"]):
            try:
                gov, tip, where, last_mark, tip_carriers = self._one(e, gov, tip, where, me, birth, n + 1, last_mark, trail)
            except Refused as r:
                raise Refused(r.why, n) from None
            count = n + 1
            if stop_at is not None and tip == stop_at:
                return e, tip_carriers
        if stop_at is not None:
            raise Refused("no such point in donor")
        return None, (tip_carriers if count else None)

    def _one(self, e, gov, tip, where, me, birth, number, last_mark, trail):
        need(isinstance(e, dict) and set(e) == {"kind", "proposal", "sdkp", "token", "commit", "biography_hash"}, "shape")
        kind, proposal, t = e["kind"], e["proposal"], e["token"]
        need(kind in MOVES | RULES and isinstance(proposal, dict) and coords(e["sdkp"]) and hexish(e["biography_hash"], 64), "shape")
        need(isinstance(e["commit"], dict) and set(e["commit"]) == {"receipts"} and is_slips(e["commit"]["receipts"]), "shape")
        need(t is not None, "no token")
        need(isinstance(t, dict), "shape")
        flavour = t.get("type")
        if flavour == "emergency":
            need(set(t) == {"type"}, "shape")
        else:
            need(flavour in ("authority", "successor"), "shape")
            need(isinstance(t.get("carrier"), str) and hexish(t.get("key_id"), 64) and hexish(t.get("binding"), 64) and hexish(t.get("sig")), "shape")
            if flavour == "authority":
                need(set(t) == {"type", "carrier", "key_id", "binding", "sig"}, "shape")
            else:
                b = t.get("basis")
                need(set(t) == {"type", "carrier", "key_id", "binding", "sig", "basis"} and isinstance(b, dict), "shape")
                if b.get("kind") == "handoff":
                    need(set(b) == {"kind", "sig"} and hexish(b["sig"]), "shape")
                else:
                    need(b.get("kind") == "silence" and set(b) == {"kind", "receipts"} and is_slips(b["receipts"]), "shape")

        need(not gov.frozen or kind in THAW_OK, "frozen")
        wanted = "emergency" if kind in REDUCES else ("successor" if kind == "succession" else "authority")
        need(flavour == wanted, "wrong kind of token for this entry")

        bound = tagged("bind", bytes.fromhex(tip), bytes.fromhex(tagged("proposal", cj(
            {"kind": kind, "proposal": proposal, "sdkp": e["sdkp"]}))))
        after = gov.copy()

        if flavour == "authority":
            need(gov.authority is not None, "no authority in force")
            sitting = name_of(gov.authority)
            need(gov.organism not in (t["key_id"], sitting), "token is the organism's own")
            need(t["binding"] == bound, "token bound elsewhere")
            need(t["carrier"] == gov.authority["carrier"] and t["key_id"] == sitting, "not the authority in force")
            need(holds(gov.authority["carrier"], gov.authority["pub"], stamp(b"MLAA-0.2/token", bound), t["sig"]), "token signature")
        elif flavour == "successor":
            heir = proposal.get("new_principal")
            need(is_key(heir), "shape")
            need(heir["carrier"] in LOADERS, "unknown carrier holds a seat")
            need(name_of(heir) in [name_of(h) for h in gov.heirs], "heir was never designated")
            need(name_of(heir) not in gov.revoked, "a revoked key cannot return as heir")
            need(Government.seats_apart(gov.organism, heir, gov.bench, []), "one key, two seats")
            need(t["binding"] == bound, "token bound elsewhere")
            need(t["carrier"] == heir["carrier"] and t["key_id"] == name_of(heir)
                 and holds(heir["carrier"], heir["pub"], stamp(b"MLAA-0.2/accept", bound), t["sig"]), "heir did not accept")
            basis = t["basis"]
            if basis["kind"] == "handoff":
                need(gov.authority is not None and holds(gov.authority["carrier"], gov.authority["pub"],
                                                         stamp(b"MLAA-0.2/handoff", bound), basis["sig"]), "no basis for succession")
            else:
                quiet = stamp(b"MLAA-0.2/silence", tagged("silence", bytes.fromhex(me), bytes.fromhex(tip)))
                slips = gov.slips(basis["receipts"], quiet)
                need(slips is not None and len(slips) >= NEEDED, "no basis for succession")

        if kind in RULES:
            need(e["sdkp"] == where, "governance moved the organism")
        elif self.min_axes is not None:
            need(len(where) == len(e["sdkp"]) and sum(a != b for a, b in zip(where, e["sdkp"])) >= self.min_axes, "terrain")

        event = {"kind": kind, "proposal": proposal, "sdkp": e["sdkp"], "token": t}
        need(e["biography_hash"] == tagged("bio", bytes.fromhex(tip), cj(event)), "biography hash")

        if kind == "succession":
            after.authority, after.heirs = dict(proposal["new_principal"]), []
        elif kind == "succession_constitution":
            heirs = proposal.get("successors")
            need(is_heirs(heirs), "shape")
            need(all(h["carrier"] in LOADERS for h in heirs), "unknown carrier holds a seat")
            need(Government.seats_apart(gov.organism, gov.authority, gov.bench, heirs), "one key, two seats")
            after.heirs = [dict(h) for h in heirs]
        elif kind == "witness_change":
            bench = proposal.get("witnesses")
            need(is_bench(bench), "shape")
            need(all(w["carrier"] in LOADERS for w in bench), "unknown carrier holds a seat")
            need(Government.seats_apart(gov.organism, gov.authority, bench, gov.heirs), "one key, two seats")
            after.bench = [dict(w) for w in bench]
        elif kind == "revoke":
            need(gov.authority is not None and proposal.get("key_id") == name_of(gov.authority), "revocation misses the authority")
            after.revoked, after.authority = gov.revoked + [proposal["key_id"]], None
        elif kind == "freeze":
            need(not gov.frozen, "already frozen")
            after.frozen = True
        elif kind == "unfreeze":
            need(gov.frozen, "not frozen")
            after.frozen = False
        elif kind == "transfer_in":
            donor, point, seg = proposal.get("from"), proposal.get("donor_biography_hash"), proposal.get("segment_hash")
            need(isinstance(donor, str) and hexish(point, 64) and hexish(seg, 64), "shape")
            page = self.book.get(donor)
            need(isinstance(page, dict) and "lineage" in page and "genesis_authorization" in page, "donor not available")
            need((donor, point) not in trail, "transfer cycle")
            try:
                gave, _carriers = self.check(page["lineage"], page["genesis_authorization"], stop_at=point, trail=trail | {(donor, point)})
            except Refused:
                raise Refused("donor does not verify") from None
            need(page["lineage"]["genesis"]["lineage_id"] == donor and gave["kind"] == "transfer_out"
                 and gave["proposal"].get("to") == me and gave["proposal"].get("segment_hash") == seg, "cross-hash does not match")

        this_mark = mark(me, number, last_mark, birth, after.root(), e["biography_hash"])
        slips = gov.slips(e["commit"]["receipts"], stamp(b"MLAA-0.2/commit", this_mark))
        need(slips is not None and len(slips) >= NEEDED, "no witness quorum on this commit")
        return after, e["biography_hash"], list(e["sdkp"]), this_mark, slips


def verify_bundle(lineage, founding, book=None, min_axes=2, retired=()):
    """(ok, why, index_of_refusal)"""
    try:
        _hit, tip_carriers = Verifier(min_axes, book).check(lineage, founding)
        if retired and tip_carriers is not None:
            if sum(1 for c in tip_carriers if c not in set(retired)) < NEEDED:
                return False, "tip not sealed on trusted carriers", len(lineage["entries"]) - 1
        return True, "ok", None
    except Refused as r:
        return False, r.why, r.at
    except Exception as exc:
        return False, "crash:" + type(exc).__name__, None


def main(path):
    with open(path, "r", encoding="ascii") as handle:
        doc = json.load(handle)
    min_axes = doc.get("terrain", {}).get("min_axes", 2)
    for case in doc["cases"]:
        ok, why, at = verify_bundle(case["lineage"], case["genesis_authorization"], case.get("peers"), min_axes, case.get("retired", []))
        where = "" if at is None else f" at entry {at}"
        print(f'{case["id"]}  {"VALID  " if ok else "INVALID"}  {why}{where}')


if __name__ == "__main__":
    main(sys.argv[1])
