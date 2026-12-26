import csv
import json
from collections import defaultdict
from pathlib import Path
from statistics import median

rows = [json.loads(l) for l in Path("trials.jsonl").read_text().splitlines()]
groups = defaultdict(list)
for r in rows:
    if r.get("f1") and r.get("ok") and r.get("firstOK") and r.get("action", True):
        groups[r["site"], r["name"]].append(r)
with open("quality.csv", "w") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(
        [
            "site",
            "engine",
            "visits",
            "precision",
            "recall",
            "f1",
            "words",
            "reference_words",
            "extra_words",
            "missing_words",
            "links",
            "status",
        ]
    )
    for (site, name), rs in groups.items():
        if name == "Chromium":
            continue

        def ratio(key, rs=rs):
            return round(median(r["overlap"] / r[key] for r in rs), 4)

        def m(k, rs=rs):
            return round(median(r[k] for r in rs), 4)

        w.writerow(
            [
                site,
                name,
                len(rs),
                ratio("terms"),
                ratio("referenceTerms"),
                m("f1"),
                m("terms"),
                m("referenceTerms"),
                median(r["terms"] - r["overlap"] for r in rs),
                median(r["referenceTerms"] - r["overlap"] for r in rs),
                m("links"),
                ",".join(str(r["status"]) for r in rs),
            ]
        )
