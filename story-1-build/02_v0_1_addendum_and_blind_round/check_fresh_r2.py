#!/usr/bin/env python3
"""Check the shipped fresh vectors r2 against their private key with every verifier at hand.

Usage (from this folder):
    python3 check_fresh_r2.py r1 blind_round_returns/chatgpt/mlaa_wire_verify.py
"""
import importlib.util
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(sys.argv[1]))
import mlaa_verify_independent as V2
import mlaa_walk as W

third = None
if len(sys.argv) > 2:
    spec = importlib.util.spec_from_file_location("third_verifier", sys.argv[2])
    third = importlib.util.module_from_spec(spec)
    sys.modules["third_verifier"] = third
    spec.loader.exec_module(third)

doc = json.load(open(os.path.join(HERE, "mlaa_fresh_vectors_r2.json"), encoding="ascii"))
key = json.load(open(os.path.join(HERE, "ANSWER_KEY_r2_keep_private.json"), encoding="ascii"))
terrain = W.TerrainRules(doc["terrain"]["min_axes"])
n = len(doc["cases"])
a = b = c = 0
for case in doc["cases"]:
    want = key[case["id"]]
    args = (case["lineage"], case["genesis_authorization"])
    ok, reason, index = W.walk(*args, terrain, case["peers"])
    a += (ok, reason, index) == (want["valid"], want["reason"], want["refused_at_entry"])
    ok2, _why, index2 = V2.verify_bundle(*args, case["peers"], 2)
    b += ok2 == want["valid"] and (ok2 or index2 == want["refused_at_entry"])
    if third is not None:
        ok3, index3 = third.verify(*args, 2, case["peers"])
        c += ok3 == want["valid"] and (ok3 or index3 == want["refused_at_entry"])
valid = sum(1 for v in key.values() if v["valid"])
print(f"fresh vectors r2: {n} cases; key holds {valid} valid, {n - valid} invalid")
print(f"reference walk matches key:  {a}/{n}")
print(f"second verifier matches key: {b}/{n}")
if third is not None:
    print(f"third verifier matches key:  {c}/{n}")
good = a == n and b == n and (third is None or c == n)
sys.exit(0 if good else 1)
