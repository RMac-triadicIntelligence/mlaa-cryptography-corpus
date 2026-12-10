# MLAA-0.2 blind verification: what I did, what failed, and what is weak

## Method

I wrote a verifier from the wire spec alone, then ran it fresh over the
36 blind vectors. No verdict was copied from anywhere else.

- Primitives: `canon` (sorted JSON, `,` `:` separators), `H` (tag,
  0x00, length-prefixed parts), `key_id`, `gates_root`, checkpoint
  payload, and the six signed messages (`genesis`, `token`, `accept`,
  `handoff`, `silence`, `commit`). All are implemented in
  `mlaa_verifier.py`.
- Signatures: Ed25519 and Ed448 through Python `cryptography`;
  ML-DSA-65 through OpenSSL `pkeyutl -verify` with the raw public key
  converted to DER SubjectPublicKeyInfo (OID 2.16.840.1.101.3.4.3.18)
  and `-rawin`. The MLAA walk, checkpoint, gates, and receipts logic
  are all in the verifier; only the raw crypto primitive is delegated.
- Self-checks on every run: `constitution_root` recomputes to the
  constant in the spec, and the spec's checkpoint vector
  (organism `00ff`, n=1, prev `11`*32, birth `22`*32, gates `33`*32,
  trace `44`*32) hashes to
  `d4d3fae42ce5f302910cb19a5d629b7c88e1477e24fff28ae6d6516db08b87a7`.
  If either self-check failed, the run would have stopped.
- Freshness: each run draws a fresh nonce from the OS CSPRNG via
  Python `secrets`. The nonce in `raw_output.txt` is
  `8e41a6ed2d5222ba7c7117bacb535561`, source stated there. The
  verdicts below are freshly reproduced by that run, not copied
  from a sealed list. Input file SHA-256, spec file SHA-256, and
  verifier source SHA-256 are all in `raw_output.txt`.

## Two bugs I caught in my own first run, and fixed

The first run gave 8 VALID and was wrong in two places. I caught
both because paired controls disagreed with it, and I fixed the
verifier rather than patching verdicts.

1. I had treated `transfer_in` as governance. The spec's kind table
   puts `transfer_in` with the development kinds (`mutation`,
   `transfer_out`, `forgiveness`). Governance is only `succession`,
   `succession_constitution`, `witness_change`, `revoke`, `freeze`,
   `unfreeze`. Fixing this turned c25 from a false INVALID into
   VALID, and changed c23 and c36 to fail for their real reasons
   (wrong donor kind, missing donor) instead of for position.
2. I had called OpenSSL `pkeyutl` with `-inform DER`. That option
   does not exist for `pkeyutl`; the correct flag is
   `-keyform DER`. With the wrong flag every ML-DSA receipt failed,
   so c07 falsely failed at entry 0. Fixing the flag made c07 VALID
   and made c17 fail exactly at the one entry whose ML-DSA
   signature has a corrupted first byte. That pair is the control
   that proves the ML-DSA path now works.

The verdicts in `verdicts.txt` are from the fixed run.

## Verdicts in words

10 VALID, 26 INVALID. `verdicts.txt` is the machine-readable list
(case, VALID/INVALID, first failing entry, or genesis). The rest
of this section says, in my own words, what each INVALID case
tripped on. All INVALID cases fail at the first bad entry; later
entries were not judged.

### Valid

- c03, c07, c10, c12, c15, c16, c25, c26, c30, c31.
- c07 is the clean ML-DSA case: ML-DSA witnesses and an ML-DSA
  successor all verify. c10 is revoke followed by silence
  succession to a non-revoked successor. c12 and c30 are clean
  witness changes. c25 is a clean transfer_in. c30 also passes
  the retired-carrier check because its last entry still has
  three receipts on non-retired carriers.

### Invalid, by what went wrong

- c01, entry 3: after a witness change, the next commit still
  carries a receipt from the old witness who is no longer seated.
  One bad receipt spoils the list, even though two other receipts
  are good.
- c02, entry 4: the constitution is changed to make the old
  authority itself the successor, then that authority is revoked,
  then succession tries to promote it. A revoked key cannot
  succeed.
- c04, entry 8: after a revoke, a later development entry still
  tries to use an authority token. There is no authority left.
- c05, entry 2: succession tries to promote a key that was never
  in the successors in force.
- c06, entry 1: an authority token claims to be from the organism
  key, not from the authority in force.
- c08, entry 8: after a freeze, a development entry appears while
  still frozen. Only unfreeze, revoke, or succession are allowed
  while frozen.
- c09, entry 1: the token binding is a copy of the previous
  entry's binding, not the binding recomputed for this entry.
- c11, genesis: one genesis witness key is the organism key
  itself. The seats are not apart, so the lineage is refused
  before any entry.
- c13, entry 4: the commit list repeats the same witness seat
  twice. Duplicates do not count as separate receipts.
- c14, entry 1: the commit receipts are a copy of the previous
  entry's receipts. They verify for the previous checkpoint, not
  for this one.
- c17, entry 4: the ML-DSA receipt has its first byte changed.
  Everything before this entry verifies; this is the paired
  control for c07.
- c18, entry 2: a development entry carries an emergency token.
  Emergency tokens are only for revoke and freeze.
- c19, entry 4: every witness is on a retired carrier, so the
  last entry has zero receipts on a non-retired carrier.
- c20, entry 2: a development entry moves only one position axis.
  The terrain needs at least two axes to differ.
- c21, entry 2: a silence succession carries only two witness
  receipts. Silence needs at least three.
- c22, entry 0: the first commit carries only two receipts.
- c23, entry 1: a transfer_in points at a donor entry that is a
  development entry, not a transfer_out.
- c24, entry 4: a commit carries only two receipts.
- c27, entry 6: the claimed biography hash does not match the
  biography recomputed from prior hash, kind, proposal, position,
  and token.
- c28, entry 7: a governance entry (constitution change) moves
  the position. Governance entries must keep the position equal.
- c29, entry 2: the successor token's key is not the new
  principal named in the proposal.
- c32, entry 5: a commit carries no receipts at all.
- c33, entry 1: succession tries to promote a key when the
  successors in force are empty.
- c34, entry 6: the last entry has only two receipts on
  non-retired carriers (the other two are on the retired
  carrier), so the retired-carrier check fails at the last entry.
- c35, entry 1: the proposal was changed (value 999) and the
  binding and biography were recomputed, but the authority token
  signature was not re-made. The signature does not verify over
  the new binding.
- c36, entry 1: a transfer_in points at a donor that is not in
  the peer map at all.

## What the paired controls prove

The set is built as near-duplicate pairs, and the verifier splits
every pair the way the trap predicts:

- c07 VALID vs c17 INVALID at 4: one ML-DSA byte.
- c14 INVALID at 1 vs c31 VALID: copied commit receipts.
- c30 VALID vs c19 INVALID and c34 INVALID: retired-carrier
  count on the last entry (3 vs 0 vs 2).
- c25 VALID vs c23 INVALID and c36 INVALID: good donor vs
  wrong donor kind vs missing donor.
- c03 VALID vs c05 INVALID and c29 INVALID vs c33 INVALID:
  good successor vs successor not in force vs token key not
  the new principal vs empty successors.
- c09 INVALID (binding copied) vs c35 INVALID (signature not
  re-made): two different ways for a token to disagree with its
  entry, distinguished by which check fails first.

If any of those pairs had not split, I would not have trusted
the verifier.

## What I think is wrong, weak, or missing

These are judgments about the spec and the architecture, not
about the vectors. The vectors are consistent with the spec as
written; the concerns below are about what the spec lets through.

### Emergency tokens carry no authentication

Revoke and freeze take `{"type": "emergency"}` with no signature
and no binding. The only thing that authorises a revoke or a
freeze is the witness commit receipts, which do bind the entry
through the checkpoint. That means revocation and freezing are
witness-gated, not authority-gated. If the witnesses cooperate,
they can revoke or freeze without the authority. If the design
intent is that the authority can revoke itself, the token should
carry an authority signature over the binding, the way authority
and successor tokens do. As written, the emergency token is a
label, not a credential.

### Silence does not bind the proposal

A silence receipt is over `H("silence", lineage_id, prior_hash)`.
It does not include the binding, the new principal, or the
proposal hash. Witnesses signing silence are saying "the
authority is silent at this prior hash", not "we endorse this
successor". The same silence receipts could be reused for a
different succession proposal at the same prior hash, as long
as the attacker can also produce the new principal's accept
signature. The accept signature does bind the binding, so the
reuse is limited to successors whose keys the attacker holds,
but the witnesses' intent is still ambiguous. A handoff
signature, by contrast, is over the binding, so it does bind
the proposal. Silence should be too.

### Frozen plus revoked can deadlock

While frozen, only unfreeze, revoke, or succession may proceed.
Unfreeze needs an authority token, and handoff succession needs
the old authority's signature. If the authority is revoked while
frozen, the only way out is silence succession, which needs
three witness receipts over silence. If the witnesses do not
cooperate, the lineage is frozen forever. There is no
time-based thaw, no emergency unfreeze, and no way for a
successor to unfreeze without first succeeding. Succession
itself does not clear the frozen flag, so even a successful
succession leaves the lineage frozen until the new authority
can unfreeze it, which it can, but only if the succession
itself was allowed while frozen, which it is. The deadlock is
narrow (revoked plus frozen plus uncooperative witnesses),
but it is real, and the spec never names it.

### Succession does not revoke the old authority

Succession replaces the authority and clears the successors,
but it does not add the old authority to the revoked list.
The old authority's key is still not revoked, so a later
constitution change could re-add it as a successor and it
could succeed again. If succession is meant as rotation away
from a compromised key, the old key should be revoked by the
succession itself, or the spec should say explicitly that it
is not. The c02 trap (successor is the old authority, then
revoked, then succession fails) shows the designers knew the
old key could be re-proposed; the spec just does not close
the hole in the other direction.

### No double-transfer prevention

A donor's `transfer_out` can be claimed by more than one
recipient. Each recipient's `transfer_in` is validated
independently against the same donor entry. There is no
consumed set, and the checkpoint's `consumed_root` is always
zeros, so nothing in the wire format records that a segment
has already been claimed. The donor lineage can also keep
going after its `transfer_out` (forgiveness, more mutations),
and the recipient can still claim the segment. If segments are
meant to be exclusive, the spec needs a consumed root that
actually accumulates, and a rule that a donor entry can only
be consumed once. As written, transfer is copying, not moving.

### Checkpoint placeholders

The checkpoint payload hard-codes `character_root` and
`consumed_root` to zeros, `timestamp` to `"0.000000"`, and
`constitution_root` to a constant. Those fields therefore
attest to nothing. That may be intentional for v0.2, but it
means the checkpoint does not bind any character or consumed
state, and it carries no freshness. A verifier cannot tell
two checkpoints apart except through gates and trace head.

### Retired carriers are only checked on the last entry

Section 6 counts non-retired receipts only on the last entry.
A lineage could have many entries signed by retired-carrier
witnesses and still pass, as long as the last entry has three
non-retired receipts. The check also ignores token signatures,
genesis signatures, and silence receipts on retired carriers.
If retirement is meant to mean "stop trusting this carrier",
it should apply to every signature the verifier accepts, not
just the last commit. The c19 / c30 / c34 trio tests the rule
as written, but the rule as written is narrow.

### The organism key never signs

`organism_key_id` is never verified against any key, and no
message is ever signed by the organism key. It is a claimed
identifier, not an authenticated identity. Seats-apart prevents
authority, witnesses, and successors from colliding with it,
but nothing prevents two lineages from claiming the same
organism id, and nothing proves the claimant holds the
organism key. If organism identity matters, the genesis
should include an organism signature, or the organism key
should be presented and verified.

### Position is only a difference count

Development entries must differ in at least `min_axes` axes,
but there is no range, monotonicity, or step-size rule. A
development entry can jump from `[1,1,0,0]` to `[9,9,0,0]`
and pass, as long as two axes differ. Position therefore
does not constrain where in the terrain an entry lands; it
only forces movement. If the terrain is meant to mean
something, the spec needs bounds or a step rule. If it is
meant only as a liveness / anti-replay device, the spec
should say so.

### Witness-change timing is easy to get wrong

The spec says new witnesses "become the witnesses, starting
with the next entry", and separately that commit receipts are
judged against witnesses in force *before* the entry, while
the checkpoint gates use the state *after* effects. The only
reading that makes the clean witness-change vectors verify is:
receipts for the witness-change entry use the old witnesses,
but the checkpoint gates for that same entry already use the
new witnesses. A verifier author who reads "starting with the
next entry" as applying to gates as well will reject every
valid witness change. The spec should state the gates timing
explicitly, in one sentence, rather than leaving it to be
inferred from two separate sections. I implemented the
receipts-old / gates-new reading, and c12 and c30 verify
under it while the gates-old reading fails them.

### Proposal shapes are not pinned down

The spec says token, commit, receipt, key, and seat shapes are
"exactly", but it never says proposal shapes are exact. I
therefore required only the fields the walk uses for each kind
and allowed extra proposal keys (biography still binds the
full proposal). That is a defensible reading, but it means two
verifiers could disagree about a proposal with an extra field.
If proposals are meant to be exact per kind, the spec should
list each proposal shape the way it lists token shapes.

### What I did not check, because the spec does not ask for it

- I did not check that peer map keys match donor genesis
  lineage ids except for the donor actually used. An unused
  peer with a mismatched key is ignored.
- I did not check that `recipient_tip` in a `transfer_out`
  matches anything. The recipient's `transfer_in` does not
  reference it, and the spec gives no rule for it.
- I did not check proposal semantics for `forgiveness`,
  `transfer_out`, or `mutation` beyond what the walk uses.
  A forgiveness that releases a non-existent entry, or a
  transfer_out to a non-existent lineage, still passes if its
  token, position, biography, and commit all verify.
- I did not enforce any bound on `sdkp` values, entry counts,
  or lineage size.
- I did not implement a pure-Python ML-DSA verifier. ML-DSA
  verification depends on OpenSSL being present and accepting
  `-keyform DER -rawin`. That is a deployment dependency worth
  naming in the spec if ML-DSA is to be a first-class carrier.

## Files

- `mlaa_verifier.py`: the verifier source.
- `raw_output.txt`: raw output of the fixed run, with hashes,
  fresh nonce, self-checks, and per-case verdicts.
- `verdicts.txt`: one line per case, `VALID` or `INVALID` plus
  the first failing entry index, or `genesis` for a genesis
  refusal.
- `ANALYSIS.md`: this file.
