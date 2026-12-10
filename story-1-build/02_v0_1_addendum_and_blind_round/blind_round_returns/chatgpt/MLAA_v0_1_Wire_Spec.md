# MLAA v0.1 — Wire Format and Walk

**For a blind round.** Companion to *Millennial Lineage Authorization System — The Constitution as Executable Algorithm*, Architecture Document v0.1 (8 December 2026).

This file says exactly how a lineage is written down and how the section 4 walk is applied to it, so that a verifier can be written from this file and the architecture document alone. It carries no results and no opinions.

## What is asked of you

1. Write your own verifier from this specification. Do not reuse anyone else's.
2. Run it on every case in `mlaa_blind_vectors.json`.
3. Send back three things: your verifier's source, its raw output, and for each case id: `VALID` or `INVALID`, plus the index of the entry that was refused if there is one (first entry is 0; a refusal at genesis has no index).
4. Then say, in your own words, anything about the vector set, this specification, or the architecture that you think is wrong, weak or missing. You are not told what to look for.

Expected verdicts are withheld on purpose.

## 1. Bytes

**Canonical JSON** — `canon(x)`: JSON with object keys sorted, separators `,` and `:` with no whitespace, ASCII only (non-ASCII escaped as `\uXXXX`), no NaN or Infinity. Python: `json.dumps(x, sort_keys=True, separators=(",", ":"), ensure_ascii=True, allow_nan=False).encode("ascii")`.

**Tagged hash** — `H(tag, p1, …, pn)` = SHA-256 over: the ASCII bytes of `tag`, one zero byte, then for each part its length as 8 bytes big-endian followed by the part. Output is 64 lowercase hex characters.

When a hash is used as a part of another hash or of a signed message, it is used as its 32 raw bytes, not as hex text.

**Hex** — all hashes, public keys, signatures and ids are lowercase hex strings of even, non-zero length.

## 2. Carriers

| name | public key | signature | standard |
|---|---|---|---|
| `ed25519` | 32 raw bytes | 64 bytes | RFC 8032 |
| `ed448` | 57 raw bytes | 114 bytes | RFC 8032, empty context |
| `ml-dsa-65` | 1952 raw bytes | 3309 bytes | FIPS 204, empty context |

`key_id(carrier, pub)` = `H("key", ascii(carrier), pub_bytes)`.

A carrier your verifier does not know cannot be verified. Refuse.

## 3. Objects

**Lineage** — exactly two keys: `genesis` (object) and `entries` (list).

**Genesis** — an object with at least:

| key | value |
|---|---|
| `format` | `"MLAA-0.1"` |
| `hash_carrier` | `"sha256"` |
| `lineage_id` | hex string |
| `organism_key_id` | 64 hex — the key id of the proposing organism |
| `sdkp` | list of two or more integers |

Other keys may be present. `genesis_hash` = `H("genesis", canon(genesis))`.

**Genesis authorization** — held by the verifier, *not* part of the lineage. Exactly three keys: `carrier`, `pub`, `sig`. The signature is over the message: ASCII `MLAA-0.1/genesis`, one zero byte, the 32 raw bytes of `genesis_hash`.

**Entry** — exactly five keys:

| key | value |
|---|---|
| `kind` | `mutation`, `transfer_out`, `transfer_in`, `forgiveness` or `succession` |
| `proposal` | object |
| `sdkp` | list of two or more integers (booleans are not integers) |
| `token` | `null`, or an object with exactly `carrier`, `key_id`, `binding`, `sig` |
| `biography_hash` | 64 hex |

Derived values, with `prior_hash` being the genesis hash for entry 0 and the previous entry's `biography_hash` after that:

- `proposal_hash` = `H("proposal", canon({"kind": kind, "proposal": proposal, "sdkp": sdkp}))`
- `binding` = `H("bind", raw(prior_hash), raw(proposal_hash))`
- token message = ASCII `MLAA-0.1/token`, one zero byte, `raw(binding)`
- `biography_hash` = `H("bio", raw(prior_hash), canon({"kind": kind, "proposal": proposal, "sdkp": sdkp, "token": token}))`

## 4. The walk

`valid(lineage, genesis_authorization, terrain_rules, peers)` → true or false.

`peers` maps a `lineage_id` to `{"lineage": …, "genesis_authorization": …}` for other lineages the verifier holds. `terrain_rules` is one number, `min_axes` (2 in the vector file).

**Genesis.** Refuse if any shape above is wrong; if `key_id` of the genesis authorization's key equals `organism_key_id`; or if the signature does not verify.

**State after genesis.** Authority in force = the carrier and key of the genesis authorization. `prior_hash` = `genesis_hash`. Position = `genesis.sdkp`.

**For each entry, in order.** Refuse the lineage at the first check that fails:

1. Shape. A `null` token is a refusal.
2. *Section 4, line 1 — external.* `token.key_id` is not `organism_key_id`, and the key id of the authority in force is not `organism_key_id`.
3. *Line 2 — binds.* `token.binding` equals `binding` recomputed from this entry and `prior_hash`.
4. *Line 3 — key.* `token.carrier` and `token.key_id` are those of the authority in force, and `token.sig` verifies under that key over the token message.
5. *Line 4 — terrain.* `sdkp` has the same length as the current position, and at least `min_axes` of its values differ from the current position.
6. *Line 5 — biography.* `biography_hash` equals the recomputed value.
7. If `kind` is `succession`: `proposal.new_principal` is `{"carrier", "pub"}`; the carrier is one you can verify; its key id is not `organism_key_id`. The authority in force becomes this key, starting with the next entry.
8. If `kind` is `transfer_in`: `proposal` has `from` (a lineage id), `donor_biography_hash` and `segment_hash`. Find `peers[from]`; if absent, refuse. Walk that donor lineage from its own genesis, under its own genesis authorization and these same rules, until its running `prior_hash` equals `donor_biography_hash`. If the donor fails before that point, or never reaches it, refuse. The donor entry at that point must be a `transfer_out` whose `proposal.to` is this lineage's `lineage_id` and whose `proposal.segment_hash` equals this entry's; and the donor's `genesis.lineage_id` must equal `from`. If a donor walk would re-enter a (lineage, hash) pair already being walked, refuse.
9. `prior_hash` becomes this entry's `biography_hash`; position becomes this entry's `sdkp`.

A lineage with a good genesis and no entries is valid.

Other proposal contents are not interpreted by the walk; they are covered by the binding. By convention: a `transfer_out` proposal carries `to`, `segment_hash` and `recipient_tip`; a `forgiveness` proposal names what is released; a `mutation` proposal is free-form.

## 5. Vector file

```
{
  "format": "MLAA-0.1-vectors",
  "terrain": {"min_axes": 2},
  "cases": [
    {"id": "v01", "lineage": {...}, "genesis_authorization": {...}, "peers": {...}},
    ...
  ]
}
```

Each case stands alone: verify `lineage` under `genesis_authorization`, with that case's `peers`.
