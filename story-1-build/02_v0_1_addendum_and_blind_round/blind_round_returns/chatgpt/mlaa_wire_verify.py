#!/usr/bin/env python3
"""Verify an MLAA v0.1 vector file offline and print one JSON verdict per case.

Usage: python mlaa_wire_verify.py mlaa_blind_vectors.json
Requires Python 3.10+ and cryptography. For all three carriers, use a build
that provides ML-DSA-65. This module accepts public data only.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from collections.abc import Generator
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from cryptography.exceptions import InvalidSignature, UnsupportedAlgorithm
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
from cryptography.hazmat.primitives.asymmetric.ed448 import Ed448PublicKey

# Public-key byte length, signature byte length, public-key decoder.
ALGORITHMS = {
    'ed25519': (32, 64, Ed25519PublicKey.from_public_bytes),
    'ed448': (57, 114, Ed448PublicKey.from_public_bytes),
}
try:
    from cryptography.hazmat.primitives.asymmetric.mldsa import MLDSA65PublicKey
except ImportError:
    pass
else:
    ALGORITHMS['ml-dsa-65'] = (1952, 3309, MLDSA65PublicKey.from_public_bytes)

EVENT_KINDS = ('mutation', 'forgiveness', 'succession', 'transfer_in', 'transfer_out')


class Refusal(Exception):
    def __init__(self, index: int | None = None):
        self.index = index
        super().__init__(index)


def require(condition):
    if not condition:
        raise Refusal()


def fields(obj, *names, allow_extra=False):
    require(isinstance(obj, dict))
    require(set(names) <= obj.keys() if allow_extra else set(names) == obj.keys())


def octets(value, size=None):
    require(isinstance(value, str) and bool(value))
    if size is not None:
        require(len(value) == 2 * size)
    try:
        data = bytes.fromhex(value)
    except ValueError as error:
        raise Refusal() from error
    require(value == data.hex())
    return data


def position(value):
    require(isinstance(value, list) and len(value) >= 2)
    require(all(type(axis) is int for axis in value))
    return tuple(value)


def canonical(value):
    try:
        return json.dumps(value, ensure_ascii=True, sort_keys=True,
                          allow_nan=False, separators=(',', ':')).encode('ascii')
    except (TypeError, ValueError, OverflowError, RecursionError) as error:
        raise Refusal() from error


def digest(tag, *chunks):
    result = hashlib.sha256(tag.encode('ascii') + b'\0')
    for chunk in chunks:
        result.update(len(chunk).to_bytes(8, 'big'))
        result.update(chunk)
    return result.digest()


@dataclass(frozen=True)
class Authority:
    carrier: str
    identity: bytes
    public_key: Any
    signature_size: int

    @classmethod
    def read(cls, carrier, public_hex):
        require(isinstance(carrier, str) and carrier in ALGORITHMS)
        size, signature_size, decode = ALGORITHMS[carrier]
        raw = octets(public_hex, size)
        try:
            public_key = decode(raw)
        except (ValueError, UnsupportedAlgorithm) as error:
            raise Refusal() from error
        return cls(carrier, digest('key', carrier.encode('ascii'), raw), public_key, signature_size)

    def check(self, signature, message):
        raw = octets(signature, self.signature_size)
        try:
            self.public_key.verify(raw, message)
        except (InvalidSignature, ValueError, UnsupportedAlgorithm) as error:
            raise Refusal() from error


@dataclass(frozen=True)
class Import:
    entry_index: int
    source_id: str
    donor_tip: bytes
    receiver_id: str
    segment_hash: str

    @property
    def reference(self):
        return self.source_id, self.donor_tip

    @property
    def expected_export(self):
        return self.receiver_id, self.segment_hash


def chain(lineage, authorization, min_axes, dependency=None):
    """Yield any donor evidence needed, in order. Stop at the requested export."""
    fields(lineage, 'genesis', 'entries')
    entries = lineage['entries']
    require(isinstance(entries, list))
    root = lineage['genesis']
    fields(root, 'format', 'hash_carrier', 'lineage_id', 'organism_key_id', 'sdkp', allow_extra=True)
    require(root['format'] == 'MLAA-0.1' and root['hash_carrier'] == 'sha256')
    lineage_id = root['lineage_id']
    octets(lineage_id)
    if dependency is not None:
        require(dependency.source_id == lineage_id)
    organism = octets(root['organism_key_id'], 32)
    coordinates = position(root['sdkp'])
    fields(authorization, 'carrier', 'pub', 'sig')
    authority = Authority.read(authorization['carrier'], authorization['pub'])
    require(authority.identity != organism)
    prior = digest('genesis', canonical(root))
    authority.check(authorization['sig'], b'MLAA-0.1/genesis\0' + prior)

    for index, entry in enumerate(entries):
        try:
            fields(entry, 'kind', 'proposal', 'sdkp', 'token', 'biography_hash')
            kind, proposal = entry['kind'], entry['proposal']
            require(kind in EVENT_KINDS and isinstance(proposal, dict))
            next_coordinates = position(entry['sdkp'])
            recorded_tip = octets(entry['biography_hash'], 32)
            token = entry['token']
            fields(token, 'carrier', 'key_id', 'binding', 'sig')
            named_key = octets(token['key_id'], 32)
            require(named_key != organism and authority.identity != organism)
            event = {field: entry[field] for field in ('kind', 'proposal', 'sdkp')}
            binding = digest('bind', prior, digest('proposal', canonical(event)))
            require(octets(token['binding'], 32) == binding)
            require(named_key == authority.identity and token['carrier'] == authority.carrier)
            authority.check(token['sig'], b'MLAA-0.1/token\0' + binding)
            require(len(next_coordinates) == len(coordinates))
            require(sum(a != b for a, b in zip(coordinates, next_coordinates)) >= min_axes)
            event['token'] = token
            require(digest('bio', prior, canonical(event)) == recorded_tip)

            if kind == 'succession':
                replacement = proposal.get('new_principal')
                fields(replacement, 'carrier', 'pub')
                authority = Authority.read(replacement['carrier'], replacement['pub'])
                require(authority.identity != organism)
            elif kind == 'transfer_in':
                source = proposal.get('from')
                segment = proposal.get('segment_hash')
                octets(source)
                octets(segment, 32)
                export_tip = octets(proposal.get('donor_biography_hash'), 32)
                yield Import(index, source, export_tip, lineage_id, segment)

            prior, coordinates = recorded_tip, next_coordinates
            if dependency is not None and prior == dependency.donor_tip:
                require(kind == 'transfer_out')
                return proposal.get('to'), proposal.get('segment_hash')
        except Refusal as error:
            raise Refusal(index) from error
    require(dependency is None)
    return None


@dataclass
class Frame:
    stream: Generator
    dependency: Import | None = None
    root_index: int | None = None


def verify(lineage, genesis_authorization, min_axes, peers):
    """Return (valid, first refusal index in the submitted lineage). Genesis uses None."""
    if type(min_axes) is not int or min_axes < 2 or not isinstance(peers, dict):
        return False, None
    stack = [Frame(chain(lineage, genesis_authorization, min_axes))]
    pending = set()
    exports = {}  # Completed donor prefixes, scoped to this one case.
    while stack:
        frame = stack[-1]
        try:
            request = next(frame.stream)
        except Refusal as failure:
            return False, failure.index if frame.dependency is None else frame.root_index
        except StopIteration as done:
            stack.pop()
            if frame.dependency is None:
                return True, None
            if done.value != frame.dependency.expected_export:
                return False, frame.root_index
            reference = frame.dependency.reference
            pending.remove(reference)
            exports[reference] = done.value
            continue

        origin = request.entry_index if frame.dependency is None else frame.root_index
        reference = request.reference
        if reference in pending:
            return False, origin
        if reference in exports:
            if exports[reference] != request.expected_export:
                return False, origin
            continue
        donor = peers.get(request.source_id)
        if not isinstance(donor, dict):
            return False, origin
        pending.add(reference)
        stream = chain(donor.get('lineage'), donor.get('genesis_authorization'), min_axes, request)
        stack.append(Frame(stream, request, origin))
    raise RuntimeError('walk ended without a verdict')


def valid(lineage, genesis_authorization, terrain_rules, peers):
    return verify(lineage, genesis_authorization, terrain_rules, peers)[0]


def unique_keys(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError('ambiguous JSON object with duplicate keys')
    return result


def bad_constant(name):
    raise ValueError(f'{name} is outside the JSON number format')


def read_cases(path):
    with path.open(encoding='utf-8') as data:
        batch = json.load(data, object_pairs_hook=unique_keys, parse_constant=bad_constant)
    if not isinstance(batch, dict) or batch.get('format') != 'MLAA-0.1-vectors':
        raise ValueError('expected an MLAA-0.1-vectors file')
    terrain = batch.get('terrain')
    threshold = terrain.get('min_axes') if isinstance(terrain, dict) else None
    if type(threshold) is not int or threshold < 2:
        raise ValueError('terrain.min_axes must be an integer of at least two')
    cases = batch.get('cases')
    if not isinstance(cases, list):
        raise ValueError('cases must be an array')
    seen = set()
    for case in cases:
        if not isinstance(case, dict) or not isinstance(case.get('id'), str) or case['id'] in seen:
            raise ValueError('each case needs a unique string id')
        seen.add(case['id'])
    return threshold, cases


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('vectors', type=Path)
    args = parser.parse_args()
    try:
        threshold, cases = read_cases(args.vectors)
    except (OSError, ValueError, RecursionError) as error:
        print(f'Cannot read vectors: {error}', file=sys.stderr)
        return 2
    for case in cases:
        passed, index = verify(case.get('lineage'), case.get('genesis_authorization'),
                               threshold, case.get('peers'))
        print(json.dumps({'id': case['id'], 'verdict': 'VALID' if passed else 'INVALID',
                          'refusal_index': index}, ensure_ascii=True, separators=(',', ':')))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
