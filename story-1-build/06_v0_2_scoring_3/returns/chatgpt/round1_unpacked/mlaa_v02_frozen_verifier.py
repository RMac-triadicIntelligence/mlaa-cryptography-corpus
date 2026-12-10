#!/usr/bin/env python3
"""Offline MLAA v0.2 wire verifier. Supply one MLAA-0.2-vectors JSON file.

Each stdout line contains the case ID, VALID or INVALID, and the zero-based
refusal index in the submitted lineage. Root refusals use JSON null. Requires
Python 3.10+ and cryptography with the public signature carriers being used.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from collections.abc import Generator
from dataclasses import dataclass, replace
from pathlib import Path
from typing import Any

from cryptography.exceptions import InvalidSignature, UnsupportedAlgorithm
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
from cryptography.hazmat.primitives.asymmetric.ed448 import Ed448PublicKey

PUBLIC_KEYS = {
    'ed25519': (32, 64, Ed25519PublicKey.from_public_bytes),
    'ed448': (57, 114, Ed448PublicKey.from_public_bytes),
}
try:
    from cryptography.hazmat.primitives.asymmetric.mldsa import MLDSA65PublicKey
except ImportError:
    pass
else:
    PUBLIC_KEYS['ml-dsa-65'] = (1952, 3309, MLDSA65PublicKey.from_public_bytes)

DEVELOPMENT = {'mutation', 'transfer_out', 'transfer_in', 'forgiveness'}
GOVERNANCE = {'succession_constitution', 'succession', 'witness_change', 'revoke', 'freeze', 'unfreeze'}
ZERO = '00' * 32


class Refused(Exception):
    def __init__(self, index=None):
        self.index = index
        super().__init__(index)


def require(predicate):
    if not predicate:
        raise Refused()


def schema(record, names, *, extra=False):
    require(isinstance(record, dict))
    keys = set(names.split())
    require(keys <= record.keys() if extra else keys == record.keys())


def raw(text, length=None):
    require(isinstance(text, str) and bool(text))
    if length is not None:
        require(len(text) == 2 * length)
    try:
        result = bytes.fromhex(text)
    except ValueError as error:
        raise Refused() from error
    require(result.hex() == text)
    return result


def canon(obj):
    try:
        return json.dumps(obj, sort_keys=True, separators=(',', ':'), ensure_ascii=True,
                          allow_nan=False).encode('ascii')
    except (ValueError, TypeError, RecursionError, OverflowError) as error:
        raise Refused() from error


def tagged(tag, *parts):
    h = hashlib.sha256(tag.encode('ascii') + b'\0')
    for part in parts:
        h.update(len(part).to_bytes(8, 'big'))
        h.update(part)
    return h.hexdigest()


CONSTITUTION = tagged('constitution', b'MLAA-0.2')


def message(purpose, digest):
    return b'MLAA-0.2/' + purpose.encode('ascii') + b'\0' + raw(digest, 32)


def position(value):
    require(isinstance(value, list) and len(value) >= 2 and all(type(a) is int for a in value))
    return tuple(value)


@dataclass(frozen=True)
class Key:
    carrier: str
    kid: str
    signature_size: int
    public_key: Any

    @classmethod
    def from_parts(cls, carrier, pub):
        require(isinstance(carrier, str) and carrier in PUBLIC_KEYS)
        size, sig_size, load = PUBLIC_KEYS[carrier]
        public = raw(pub, size)
        try:
            key = load(public)
        except (ValueError, UnsupportedAlgorithm) as error:
            raise Refused() from error
        return cls(carrier, tagged('key', carrier.encode('ascii'), public), sig_size, key)

    @classmethod
    def read(cls, obj):
        schema(obj, 'carrier pub')
        return cls.from_parts(obj['carrier'], obj['pub'])

    def verify(self, sig, signed_bytes):
        try:
            self.public_key.verify(raw(sig, self.signature_size), signed_bytes)
        except (InvalidSignature, ValueError, UnsupportedAlgorithm) as error:
            raise Refused() from error


@dataclass(frozen=True)
class Seat:
    name: str
    key: Key


def seats(values):
    require(isinstance(values, list) and len(values) == 4)
    result = []
    for v in values:
        schema(v, 'id carrier pub')
        require(isinstance(v['id'], str) and bool(v['id']))
        result.append(Seat(v['id'], Key.from_parts(v['carrier'], v['pub'])))
    return tuple(result)


def heirs(values):
    require(isinstance(values, list))
    return tuple(Key.read(k) for k in values)


@dataclass(frozen=True)
class Governance:
    authority: Key | None
    revoked: frozenset[str]
    frozen: bool
    successors: tuple[Key, ...]
    witnesses: tuple[Seat, ...]

    def check_separation(self, organism):
        names = {s.name for s in self.witnesses}
        identities = {s.key.kid for s in self.witnesses}
        require(len(names) == len(identities) == 4 and organism not in identities)
        reserved = identities | {organism}
        require(self.authority is None or self.authority.kid not in reserved)
        require(all(k.kid not in reserved for k in self.successors))

    def gates_hash(self):
        fields = {
            'principal': self.authority.kid if self.authority is not None else None,
            'revoked': sorted(self.revoked),
            'frozen': self.frozen,
            'successors': [k.kid for k in self.successors],
            'witnesses': [{'id': s.name, 'key_id': s.key.kid} for s in self.witnesses],
        }
        return tagged('gates', canon(fields))


def checkpoint(lineage_id, sequence, previous, birth, gates, trace):
    payload = {
        'attested_trace_len': sequence, 'birth_root': birth, 'character_root': ZERO,
        'consumed_root': ZERO, 'constitution_root': CONSTITUTION, 'gates_root': gates,
        'kind': 'checkpoint', 'mutation_sequence': sequence, 'organism_id': lineage_id,
        'prev_checkpoint_hash': previous, 'schema_version': '0.7', 'sequence': sequence,
        'timestamp': '0.000000', 'trace_head': trace,
    }
    return hashlib.sha256(canon(payload)).hexdigest()


def receipts(values, roster, signed_bytes):
    require(isinstance(values, list) and 3 <= len(values) <= 4)
    remaining = {s.name: s.key for s in roster}
    carriers = []
    for vote in values:
        schema(vote, 'node sig')
        node = vote['node']
        require(isinstance(node, str) and node in remaining)
        key = remaining.pop(node)
        key.verify(vote['sig'], signed_bytes)
        carriers.append(key.carrier)
    return tuple(carriers)


def authorized_by(key, token, binding, purpose):
    require(key is not None and token['carrier'] == key.carrier and token['key_id'] == key.kid)
    require(token['binding'] == binding)
    key.verify(token['sig'], message(purpose, binding))


def permission(kind, proposal, token, state, organism, lineage_id, prior, binding):
    """Return the accepted successor key on succession. Other operations return None."""
    if kind in {'revoke', 'freeze'}:
        schema(token, 'type')
        require(token['type'] == 'emergency')
        return None
    if kind != 'succession':
        schema(token, 'type carrier key_id binding sig')
        require(token['type'] == 'authority' and token['key_id'] != organism)
        require(state.authority is not None and state.authority.kid != organism)
        authorized_by(state.authority, token, binding, 'token')
        return None

    schema(token, 'type carrier key_id binding sig basis')
    require(token['type'] == 'successor')
    incoming = Key.read(proposal.get('new_principal'))
    require(any(k.kid == incoming.kid for k in state.successors))
    require(incoming.kid != organism and incoming.kid not in state.revoked)
    require(all(s.key.kid != incoming.kid for s in state.witnesses))
    authorized_by(incoming, token, binding, 'accept')
    basis = token['basis']
    require(isinstance(basis, dict))
    if basis.get('kind') == 'handoff':
        schema(basis, 'kind sig')
        require(state.authority is not None)
        state.authority.verify(basis['sig'], message('handoff', binding))
    else:
        schema(basis, 'kind receipts')
        require(basis['kind'] == 'silence')
        silence = tagged('silence', raw(lineage_id), raw(prior, 32))
        receipts(basis['receipts'], state.witnesses, message('silence', silence))
    return incoming


def effects(kind, proposal, state, organism, successor):
    if kind == 'succession':
        return replace(state, authority=successor, successors=())
    if kind == 'succession_constitution':
        changed = replace(state, successors=heirs(proposal.get('successors')))
        changed.check_separation(organism)
        return changed
    if kind == 'witness_change':
        changed = replace(state, witnesses=seats(proposal.get('witnesses')))
        changed.check_separation(organism)
        return changed
    if kind == 'revoke':
        require(state.authority is not None and proposal.get('key_id') == state.authority.kid)
        return replace(state, authority=None, revoked=state.revoked | {state.authority.kid})
    if kind == 'freeze':
        require(not state.frozen)
        return replace(state, frozen=True)
    if kind == 'unfreeze':
        require(state.frozen)
        return replace(state, frozen=False)
    return state


@dataclass(frozen=True)
class NeededExport:
    index: int
    donor: str
    tip: str
    recipient: str
    segment: str

    @property
    def location(self):
        return self.donor, self.tip

    @property
    def expected(self):
        return self.recipient, self.segment


def read_import(proposal, recipient, index):
    donor, tip, segment = (proposal.get(k) for k in ('from', 'donor_biography_hash', 'segment_hash'))
    raw(donor)
    raw(tip, 32)
    raw(segment, 32)
    return NeededExport(index, donor, tip, recipient, segment)


def seal_holds(retired, signers):
    return not retired or sum(carrier not in retired for carrier in signers) >= 3


def read_chain(lineage, founding, min_axes, retired, requested=None):
    schema(lineage, 'genesis entries')
    entries = lineage['entries']
    require(isinstance(entries, list))
    g = lineage['genesis']
    schema(g, 'format hash_carrier lineage_id organism_key_id sdkp witnesses successors', extra=True)
    require(g['format'] == 'MLAA-0.2' and g['hash_carrier'] == 'sha256')
    lineage_id, organism = g['lineage_id'], g['organism_key_id']
    raw(lineage_id)
    raw(organism, 32)
    require(requested is None or requested.donor == lineage_id)
    coordinates = position(g['sdkp'])
    schema(founding, 'carrier pub sig')
    founder = Key.from_parts(founding['carrier'], founding['pub'])
    state = Governance(founder, frozenset(), False, heirs(g['successors']), seats(g['witnesses']))
    state.check_separation(organism)
    birth = tagged('genesis', canon(g))
    founder.verify(founding['sig'], message('genesis', birth))
    previous_checkpoint = checkpoint(lineage_id, 0, ZERO, birth, state.gates_hash(), birth)
    prior = birth
    last_signers = ()

    for index, e in enumerate(entries):
        try:
            schema(e, 'kind proposal sdkp token commit biography_hash')
            kind, proposal, token = e['kind'], e['proposal'], e['token']
            require(isinstance(kind, str) and (kind in DEVELOPMENT or kind in GOVERNANCE))
            require(isinstance(proposal, dict) and isinstance(token, dict))
            next_coordinates = position(e['sdkp'])
            trace = e['biography_hash']
            raw(trace, 32)
            schema(e['commit'], 'receipts')
            require(not state.frozen or kind in {'unfreeze', 'revoke', 'succession'})
            content = {k: e[k] for k in ('kind', 'proposal', 'sdkp')}
            proposal_hash = tagged('proposal', canon(content))
            binding = tagged('bind', raw(prior, 32), raw(proposal_hash, 32))
            successor = permission(kind, proposal, token, state, organism, lineage_id, prior, binding)
            if kind in GOVERNANCE:
                require(next_coordinates == coordinates)
            else:
                require(len(next_coordinates) == len(coordinates))
                require(sum(a != b for a, b in zip(coordinates, next_coordinates)) >= min_axes)
            content['token'] = token
            require(trace == tagged('bio', raw(prior, 32), canon(content)))
            next_state = effects(kind, proposal, state, organism, successor)
            if kind == 'transfer_in':
                yield read_import(proposal, lineage_id, index)
            new_checkpoint = checkpoint(lineage_id, index + 1, previous_checkpoint, birth,
                                        next_state.gates_hash(), trace)
            last_signers = receipts(e['commit']['receipts'], state.witnesses,
                                    message('commit', new_checkpoint))
            state, coordinates, prior, previous_checkpoint = next_state, next_coordinates, trace, new_checkpoint
            if requested is not None and trace == requested.tip:
                require(kind == 'transfer_out' and seal_holds(retired, last_signers))
                return proposal.get('to'), proposal.get('segment_hash')
        except Refused as error:
            raise Refused(index) from error
    require(requested is None)
    if entries and not seal_holds(retired, last_signers):
        raise Refused(len(entries) - 1)
    return None


@dataclass
class Frame:
    chain: Generator
    request: NeededExport | None = None
    outer_import: int | None = None


def walk(lineage, genesis_authorization, min_axes, peers, retired=None):
    """Return (wire verdict as bool, first refused index in the submitted lineage)."""
    if retired is None:
        retired = []
    if (type(min_axes) is not int or min_axes < 0 or not isinstance(peers, dict)
            or not isinstance(retired, list) or not all(isinstance(c, str) for c in retired)):
        return False, None
    retirement_policy = frozenset(retired)
    todo = [Frame(read_chain(lineage, genesis_authorization, min_axes, retirement_policy))]
    pending = set()
    proven = {}  # Completed exports, local to this verifier invocation and policy.
    while todo:
        current = todo[-1]
        try:
            request = next(current.chain)
        except Refused as failure:
            return False, failure.index if current.request is None else current.outer_import
        except StopIteration as end:
            todo.pop()
            if current.request is None:
                return True, None
            if end.value != current.request.expected:
                return False, current.outer_import
            where = current.request.location
            pending.remove(where)
            proven[where] = end.value
            continue

        origin = request.index if current.request is None else current.outer_import
        where = request.location
        if where in pending:
            return False, origin
        if where in proven:
            if proven[where] != request.expected:
                return False, origin
            continue
        peer = peers.get(request.donor)
        if not isinstance(peer, dict):
            return False, origin
        pending.add(where)
        dep = read_chain(peer.get('lineage'), peer.get('genesis_authorization'), min_axes,
                         retirement_policy, request)
        todo.append(Frame(dep, request, origin))
    raise RuntimeError('missing walk verdict')


def valid(lineage, genesis_authorization, min_axes, peers, retired=None):
    return walk(lineage, genesis_authorization, min_axes, peers, retired)[0]


def unique(pairs):
    obj = dict(pairs)
    if len(pairs) != len(obj):
        raise ValueError('duplicate JSON member')
    return obj


def nonfinite(value):
    raise ValueError('nonfinite JSON number ' + value)


def read_batch(path):
    with path.open(encoding='utf-8') as handle:
        obj = json.load(handle, object_pairs_hook=unique, parse_constant=nonfinite)
    if not isinstance(obj, dict) or obj.get('format') != 'MLAA-0.2-vectors':
        raise ValueError('expected MLAA-0.2-vectors')
    terrain = obj.get('terrain')
    k = terrain.get('min_axes') if isinstance(terrain, dict) else None
    rows = obj.get('cases')
    if type(k) is not int or k < 0 or not isinstance(rows, list):
        raise ValueError('invalid vector envelope')
    ids = set()
    for row in rows:
        if not isinstance(row, dict) or not isinstance(row.get('id'), str) or row['id'] in ids:
            raise ValueError('each case needs a unique string id')
        ids.add(row['id'])
    return k, rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('vectors', type=Path)
    args = parser.parse_args()
    try:
        k, rows = read_batch(args.vectors)
    except (OSError, ValueError, RecursionError) as error:
        print(str(error), file=sys.stderr)
        return 2
    for row in rows:
        okay, idx = walk(row.get('lineage'), row.get('genesis_authorization'), k,
                         row.get('peers'), row.get('retired', []))
        print(json.dumps({'id': row['id'], 'verdict': 'VALID' if okay else 'INVALID',
                          'refusal_index': idx}, separators=(',', ':')))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
