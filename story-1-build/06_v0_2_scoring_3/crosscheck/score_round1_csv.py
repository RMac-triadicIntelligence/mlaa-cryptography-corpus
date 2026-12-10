#!/usr/bin/env python3
"""Score a Round 1 return given as CSV (case_id,verdict,refusal_index) and JSONL
against the private v0.2 answer key. A blank index on INVALID is a genesis refusal.
usage: score_round1_csv.py <verdicts.csv> <raw.jsonl> <ANSWER_KEY.json> <returned verifier source> <builder source files...>"""
import csv, json, re, sys

csv_path, raw_path, key_path, returned_source, *builder_sources = sys.argv[1:]
key = json.load(open(key_path))
rows = {r["case_id"]: r for r in csv.DictReader(open(csv_path))}
raw = {}
for line in open(raw_path):
    if line.strip():
        o = json.loads(line); raw[o["id"]] = o
verdict_ok = entry_ok = agree_raw = 0
lines = []
for cid in sorted(key):
    k = key[cid]
    want = "VALID" if k["valid"] else "INVALID"
    want_at = "" if k["valid"] else ("genesis" if k["refused_at_entry"] is None else str(k["refused_at_entry"]))
    r = rows.get(cid)
    got = r["verdict"] if r else "MISSING"
    got_at = "" if (r is None or got == "VALID") else (r["refusal_index"] or "genesis")
    v = got == want; e = v and got_at == want_at
    verdict_ok += v; entry_ok += e
    j = raw.get(cid)
    agree_raw += j is not None and j["verdict"] == got and (("" if j["refusal_index"] is None else str(j["refusal_index"])) == (r["refusal_index"] if r else None))
    lines.append(f"{cid:<5}{want:<9}{want_at or '-':<9}{got:<9}{got_at or '-':<9}{'ok' if e else ('VERDICT' if not v else 'ENTRY'):<8}{k['reason'] if not k['valid'] else '-'}")
print(f"cases in key: {len(key)}; cases returned: {len(rows)}")
print(f"verdict matches the key           : {verdict_ok}/{len(key)}")
print(f"verdict AND refusing entry match  : {entry_ok}/{len(key)}")
print(f"raw JSONL agrees with the CSV on every case: {agree_raw == len(key)}")
codes = set()
for path in builder_sources:
    codes |= set(re.findall(r'return False, "([a-z][a-z0-9-]+)"', open(path).read()))
codes |= {k["reason"] for k in key.values() if k.get("reason")}
codes = {c for c in codes if "-" in c}
text = open(returned_source).read() + open(raw_path).read() + open(csv_path).read()
reused = sorted(c for c in codes if c in text)
print(f"builder's hyphenated internal reason codes: {len(codes)}; appearing in the returned source or output: {len(reused)} {reused if reused else ''}")
print()
print(f"{'case':<5}{'key':<9}{'at':<9}{'return':<9}{'at':<9}{'score':<8}key reason (private)")
print("\n".join(lines))
