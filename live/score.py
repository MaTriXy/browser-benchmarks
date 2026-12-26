import json
from collections import Counter
from pathlib import Path

rows = [
    json.loads(line)
    for line in Path("live-data.jsonl").read_text().splitlines()
    if line.endswith("}")
]
refs = {
    (r["site"], r["round"]): Counter(r.get("words", []))
    for r in rows
    if r["name"] == "Chromium" and r["ok"]
}
with open("trials.jsonl", "w") as out:
    for r in rows:
        a = Counter(r.pop("words", []))
        b = refs.get((r["site"], r["round"]))
        if a and b:
            n = sum((a & b).values())
            r["overlap"] = n
            r["terms"] = sum(a.values())
            r["referenceTerms"] = sum(b.values())
            r["f1"] = 2 * n / (r["terms"] + r["referenceTerms"])
        print(json.dumps(r), file=out)
