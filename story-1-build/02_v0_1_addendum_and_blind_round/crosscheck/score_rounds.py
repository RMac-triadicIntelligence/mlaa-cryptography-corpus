"""Score the two blind-round returns against the private answer key."""
import json, sys
key = json.load(open(sys.argv[1]))
chatgpt = [json.loads(l) for l in open(sys.argv[2])]
print("=== 2. ChatGPT vs answer key")
ok = 0
for row in chatgpt:
    k = key[row["id"]]
    good = (row["verdict"] == "VALID") == k["valid"] and row["refusal_index"] == k["refused_at_entry"]
    ok += good
    if not good: print("  MISMATCH", row, k)
print(f"  verdict AND refusing entry match: {ok}/{len(chatgpt)}")

# Grok Expert's table, transcribed from the pasted message
grok = {
 "v01": ("VALID", None, "ok"), "v02": ("INVALID", 1, "token-missing"), "v03": ("INVALID", 5, "biography-hash"),
 "v04": ("INVALID", None, "genesis-not-external"), "v05": ("INVALID", 1, "token-unbound"), "v06": ("INVALID", 5, "token-unbound"),
 "v07": ("INVALID", 1, "transfer-cross-hash"), "v08": ("INVALID", 1, "transfer-donor-missing"), "v09": ("VALID", None, "ok"),
 "v10": ("VALID", None, "ok"), "v11": ("INVALID", 1, "token-not-external"), "v12": ("INVALID", 1, "token-signature"),
 "v13": ("INVALID", 2, "terrain"), "v14": ("INVALID", 2, "succession-not-external"), "v15": ("INVALID", None, "genesis-authorization"),
 "v16": ("INVALID", 3, "token-key"), "v17": ("INVALID", 1, "token-unbound"), "v18": ("VALID", None, "ok"),
}
print("=== 3. Grok Expert (pasted table) vs answer key")
v = r = 0
for vid, (verdict, idx, reason) in sorted(grok.items()):
    k = key[vid]
    v += (verdict == "VALID") == k["valid"] and idx == k["refused_at_entry"]
    r += reason == k["reason"]
print(f"  verdict AND refusing entry match: {v}/18")
print(f"  reason label identical to the reference walk's internal reason code: {r}/18")
labels = sorted({x[2] for x in grok.values()})
print(f"  distinct labels used: {len(labels)} -> {', '.join(labels)}")
