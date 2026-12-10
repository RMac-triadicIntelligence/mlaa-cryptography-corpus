#!/bin/sh
# usage: score_part_a.sh <unpacked Grok Expert return> <unpacked v0.2 package>
D="$1"; P="$2"
echo "expected battery output sha256 (builder, Python 3.13.18): e1b8199879e5bb9938f245327a76e6afcdeae021e599e4f619d34833ab570ca9"
echo "returned out.txt sha256                                 : $(sha256sum "$D/out.txt" | cut -c1-64)"
echo "returned environment                                    : $(cat "$D/python_version.txt"), cryptography $(grep '^Version' "$D/pip_cryptography.txt" | cut -d' ' -f2), $(cat "$D/mla_dsa_status.txt")"
echo "harness line in returned out.txt                        : $(grep -m1 'HARNESS' "$D/out.txt")"
for f in mlaa2_battery.py mlaa2_live.py mlaa2_reference.py mlaa2_verify_independent.py mlaa2_walk.py kernel/humble_seed_v0_7_1.py; do
  a=$(sha256sum "$D/src/$f" | cut -c1-64); b=$(sha256sum "$P/$f" | cut -c1-64)
  [ "$a" = "$b" ] && echo "unpacked source identical to the v0.2 package           : $f" || echo "DIFFERENT: $f"
done
