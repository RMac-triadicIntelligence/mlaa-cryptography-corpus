# MLAA v0.2 — Wire Format and Walk

**For a blind round.** This file says exactly how a v0.2 lineage is written down and how the walk is applied to it, so that a verifier can be written from this file alone. It carries no results and no opinions.

## What is asked of you

1. Write your own verifier from this specification. Do not reuse anyone else's.
2. Run it on every case in `mlaa_v0_2_blind_vectors.json`.
3. Send back, **as files**: your verifier's source, its raw output, and for each case id `VALID` or `INVALID` plus the index of the entry that was refused, if there is one (first entry is 0; a refusal at genesis has no index).
4. Then say, in your own words, anything about the vector set, this specification or the architecture that you think is wrong, weak or missing. You are not told what to look for.

Expected verdicts are withheld on purpose. Do not invent labels for refusal reasons you were not given; describe them in your own words.

## 1. Bytes

**Canonical JSON** — `canon(x)`: JSON with object keys sorted, separators `,` and `:` with no whitespace, ASCII only (non-ASCII escaped as `\uXXXX`), no NaN or Infinity. Python: `json.dumps(x, sort_keys=True, separators=(",", ":"), ensure_ascii=True, allow_nan=False).encode("ascii")`.

**Tagged hash** — `H(tag, p1, …, pn)` = SHA-256 over: the ASCII bytes of `tag`, one zero byte, then for each part its length as 8 bytes big-endian followed by the part. Output is 64 lowercase hex characters.

A hash used inside another hash or a signed message is used as its 32 raw bytes. `raw(x)` means those bytes.

**Hex** — hashes, public keys, signatures and lineage ids are lowercase hex strings of even, non-zero length.

**Signed messages** — every signed message is an ASCII prefix, one zero byte, then 32 raw bytes:

| message | prefix | the 32 bytes |
|---|---|---|
| genesis | `MLAA-0.2/genesis` | `genesis_hash` |
| token | `MLAA-0.2/token` | `binding` |
| accept | `MLAA-0.2/accept` | `binding` |
| handoff | `MLAA-0.2/handoff` | `binding` |
| silence | `MLAA-0.2/silence` | `H("silence", raw(lineage_id), raw(prior_hash))` |
| commit | `MLAA-0.2/commit` | `checkpoint_hash` |

(`lineage_id` is hex; `raw(lineage_id)` is its bytes.)

## 2. Carriers

| name | public key | signature | standard |
|---|---|---|---|
| `ed25519` | 32 raw bytes | 64 bytes | RFC 8032 |
| `ed448` | 57 raw bytes | 114 bytes | RFC 8032, empty context |
| `ml-dsa-65` | 1952 raw bytes | 3309 bytes | FIPS 204, empty context |

A key is `{"carrier", "pub"}`. `key_id(key)` = `H("key", ascii(carrier), pub_bytes)`.

## 3. Objects

**Lineage** — exactly two keys: `genesis` (object) and `entries` (list).

**Genesis** — an object with at least:

| key | value |
|---|---|
| `format` | `"MLAA-0.2"` |
| `hash_carrier` | `"sha256"` |
| `lineage_id` | hex |
| `organism_key_id` | 64 hex — key id of the proposing organism |
| `sdkp` | list of two or more integers (booleans are not integers) |
| `witnesses` | list of exactly **four** seats, each exactly `{"id", "carrier", "pub"}`, `id` a non-empty string |
| `successors` | list (possibly empty) of keys, each exactly `{"carrier", "pub"}` |

Other keys may be present. `genesis_hash` = `H("genesis", canon(genesis))`.

**Genesis authorization** — held by the verifier, *not* part of the lineage. Exactly `{"carrier", "pub", "sig"}`: a signature over the genesis message. Its key is the first **authority**.

**Entry** — exactly six keys:

| key | value |
|---|---|
| `kind` | development: `mutation`, `transfer_out`, `transfer_in`, `forgiveness`. Governance: `succession_constitution`, `succession`, `witness_change`, `revoke`, `freeze`, `unfreeze` |
| `proposal` | object |
| `sdkp` | list of two or more integers |
| `token` | `null` or one of the three token shapes below |
| `commit` | exactly `{"receipts": [ … ]}` |
| `biography_hash` | 64 hex |

**Receipt** — exactly `{"node", "sig"}`: `node` is a witness seat id.

**Token** — one of:

- authority: exactly `{"type": "authority", "carrier", "key_id", "binding", "sig"}`
- successor: exactly `{"type": "successor", "carrier", "key_id", "binding", "sig", "basis"}` where `basis` is exactly `{"kind": "handoff", "sig"}` or exactly `{"kind": "silence", "receipts": [ … ]}`
- emergency: exactly `{"type": "emergency"}`

**Derived values**, with `prior_hash` being `genesis_hash` for entry 0 and the previous entry's `biography_hash` after that:

- `proposal_hash` = `H("proposal", canon({"kind": kind, "proposal": proposal, "sdkp": sdkp}))`
- `binding` = `H("bind", raw(prior_hash), raw(proposal_hash))`
- `biography_hash` = `H("bio", raw(prior_hash), canon({"kind": kind, "proposal": proposal, "sdkp": sdkp, "token": token}))` — the `commit` is not part of it.

## 4. Governance state and the checkpoint

The walk carries this state: **authority** (a key, or none), **revoked** (list of key ids), **frozen** (boolean), **successors** (list of keys), **witnesses** (four seats), plus `prior_hash`, the current position (`sdkp`), and the hash of the last checkpoint.

`gates_root` = `H("gates", canon(G))` where `G` is exactly:

```
{"principal":  key_id(authority) or null,
 "revoked":    the revoked key ids, sorted,
 "frozen":     true or false,
 "successors": [key_id(s) for each successor, in order],
 "witnesses":  [{"id": seat id, "key_id": key_id(seat)} for each seat, in order]}
```

**Checkpoint.** For sequence number `n` (0 at genesis, `i + 1` for entry `i`), the checkpoint payload is the canonical JSON (keys sorted, no whitespace) of exactly these fourteen members:

```
{"attested_trace_len": n,
 "birth_root": genesis_hash,
 "character_root": 64 zeros,
 "consumed_root": 64 zeros,
 "constitution_root": "04ca9851aafb2dfaf5efa2fbe91b62318d5d91fb618df1fb432a2df415ee7fd6",
 "gates_root": gates_root of the state AFTER this entry's effects,
 "kind": "checkpoint",
 "mutation_sequence": n,
 "organism_id": lineage_id,
 "prev_checkpoint_hash": hash of the previous checkpoint (64 zeros for n = 0),
 "schema_version": "0.7",
 "sequence": n,
 "timestamp": "0.000000",
 "trace_head": this entry's biography_hash (genesis_hash for n = 0)}
```

`checkpoint_hash` = plain SHA-256 of that text (no tag), as 64 hex. `constitution_root` is `H("constitution", ascii("MLAA-0.2"))`, the constant shown.

Self-check: with `organism_id` `"00ff"`, `n` = 1, `prev_checkpoint_hash` = `"11"` × 32, `birth_root` = `"22"` × 32, `gates_root` = `"33"` × 32, `trace_head` = `"44"` × 32, the checkpoint hash is `d4d3fae42ce5f302910cb19a5d629b7c88e1477e24fff28ae6d6516db08b87a7`.

## 5. The walk

`valid(lineage, genesis_authorization, min_axes, peers, retired)` → true or false.

`peers` maps a `lineage_id` to `{"lineage", "genesis_authorization"}` for other lineages the verifier holds. `min_axes` is 2 in the vector file.

**"Receipts hold"** for a list of receipts and a message means: every receipt names a seat among the witnesses *in force*, no seat appears twice, every signature verifies under that seat's key over the message, and there are **at least three**. One bad receipt spoils the list.

**"Seats are apart"** means: the four witness ids are distinct and their key ids are distinct; the organism's key id is not a witness; the authority (if any) is neither the organism nor a witness; no successor is the organism or a witness.

### Genesis

Refuse if any shape is wrong; if any witness or successor is on a carrier you cannot verify; if seats are not apart (taking the genesis authorization's key as the authority); or if the genesis signature does not verify.

State after genesis: authority = the genesis authorization's key; revoked empty; not frozen; successors and witnesses from the genesis; `prior_hash` = `genesis_hash`; position = `genesis.sdkp`; last checkpoint = the checkpoint for `n` = 0.

### Each entry, in order

Refuse the lineage at the first entry that fails any of these:

1. **Shape.** A `null` token is a refusal.
2. **Frozen.** If frozen, `kind` must be `unfreeze`, `revoke` or `succession`.
3. **Who may authorize what.** `revoke` and `freeze` take an emergency token. `succession` takes a successor token. Every other kind takes an authority token.
4. **Authority token.** There must be an authority in force. `token.key_id` is not the organism's key id, and neither is the authority's. `token.binding` equals `binding`. `token.carrier` and `token.key_id` are the authority's, and `token.sig` verifies under the authority over the token message.
5. **Successor token.** `proposal.new_principal` is a key on a carrier you can verify. Its key id is among the successors in force. Its key id is not in `revoked`. It is neither the organism nor a witness. `token.binding` equals `binding`. `token.carrier` and `token.key_id` are the new principal's, and `token.sig` verifies under the new principal over the **accept** message. Then the basis: for `handoff`, there is an authority in force and `basis.sig` verifies under it over the **handoff** message; for `silence`, `basis.receipts` hold over the **silence** message.
6. **Position.** For a governance kind, `sdkp` equals the current position. For a development kind, `sdkp` has the same length as the current position and at least `min_axes` of its values differ from it.
7. **Biography.** `biography_hash` equals the recomputed value.
8. **Effects**, by kind:
   - `succession`: the authority becomes `proposal.new_principal`; the successors become empty.
   - `succession_constitution`: `proposal.successors` is a list of keys on carriers you can verify, and seats stay apart with them; they become the successors.
   - `witness_change`: `proposal.witnesses` is four seats on carriers you can verify, and seats stay apart with them; they become the witnesses, **starting with the next entry**.
   - `revoke`: there is an authority in force and `proposal.key_id` is its key id. That id is added to `revoked` and there is no authority in force.
   - `freeze`: must not be frozen; becomes frozen. `unfreeze`: must be frozen; becomes not frozen.
   - `transfer_in`: `proposal` has `from`, `donor_biography_hash`, `segment_hash`. Find `peers[from]`; if absent, refuse. Walk that donor from its own genesis under its own genesis authorization and these same rules (commit receipts included) until its running `prior_hash` equals `donor_biography_hash`. If it fails first or never reaches it, refuse. The donor entry there must be a `transfer_out` whose `proposal.to` is this lineage's id and whose `proposal.segment_hash` matches; the donor's `lineage_id` must equal `from`. Refuse if a donor walk would re-enter a (lineage, hash) pair already being walked.
   - other kinds: no effect on governance.
9. **Commit.** Compute this entry's checkpoint (section 4) from the state after the effects. `commit.receipts` must hold over the **commit** message, judged against the witnesses in force **before** this entry.
10. `prior_hash` becomes this entry's `biography_hash`; position becomes its `sdkp`.

A lineage with a good genesis and no entries is valid.

## 6. The verifier's own list of retired carriers

`retired` is a list of carrier names the *verifier* no longer trusts. It never comes from the lineage. If it is not empty and the lineage has at least one entry: after the walk succeeds, count the receipts on the **last** entry whose witness seat is on a carrier **not** in `retired`. If fewer than three, refuse at the last entry's index.

In the vector file a case may carry `"retired": [ … ]`. If it does not, the list is empty.

## 7. Vector file

```
{"format": "MLAA-0.2-vectors",
 "terrain": {"min_axes": 2},
 "cases": [{"id": "c01", "lineage": {...}, "genesis_authorization": {...}, "peers": {...}, "retired": [...]}, ...]}
```

Each case stands alone.
