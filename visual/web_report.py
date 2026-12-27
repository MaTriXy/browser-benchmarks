"""Score full viewport PNGs. Run from visual/."""

from pathlib import Path
from statistics import median
import hashlib
import json
import csv
import numpy as np
from PIL import Image
from itertools import product
from pixels import read, scores

base = Path("websites")
sites = json.loads((base / "sites.json").read_text())
engines = ["Chromium", "Blood", "Lightpanda"]
rows = [json.loads(line) for line in (base / "raw.jsonl").read_text().splitlines()]
records = {r["id"]: r for r in rows}
assert len(records) == len(rows)
assert set(records) == {
    f"{site}-{e}-{i}" for site, e, i in product(sites, engines, range(3))
}


def path(r):
    return Path("shots") / (r["id"] + ".png")


def eligible(r):
    return (
        r.get("status") == 200
        and not any(r.get(k) for k in ["wall", "navigation", "error", "oom"])
        and r.get("chars", 0) > 200
        and r.get("dimensions") == [1280, 800]
        and r["host"] == sites[r["site"]].split("/")[2]
    )


(base / "diff").mkdir(exist_ok=True)
for r in rows:
    if r.get("digest"):
        f = base / path(r)
        assert hashlib.sha256(f.read_bytes()).hexdigest() == r["digest"]
        assert list(read(f).size) == r["dimensions"]
    r["eligible"] = eligible(r)
    r["reference"] = (
        f"{r['site']}-Chromium-{(r['round'] + int(r['engine'] == 'Chromium')) % 3}"
    )
    ref = records[r["reference"]]
    if eligible(r) and eligible(ref):
        left, right = read(base / path(r)), read(base / path(ref))
        r["ssim"], r["diff"] = scores(left, right)
        mask = np.any(
            abs(np.asarray(left, dtype=np.int16) - np.asarray(right, dtype=np.int16))
            > 8,
            axis=2,
        )
        assert round(float(mask.mean() * 100), 4) == r["diff"]
        chart = Image.fromarray(mask.astype("uint8"))
        chart.putpalette([20, 30, 50, 245, 75, 90])
        chart.save(base / "diff" / (r["id"] + ".png"), bits=1)
(base / "values.js").write_text(
    "const values = "
    + json.dumps({r["id"]: r["diff"] for r in rows if "diff" in r}, indent=2)
    + ";\n"
)
keys = "id eligible reference ssim diff domMs readMs ms before peak settled cgLoadPeak cgPeak chars hebrew links images decoded consent wall".split()
with (base / "scores.csv").open("w", newline="") as f:
    writer = csv.DictWriter(
        f, fieldnames=keys, extrasaction="ignore", lineterminator="\n"
    )
    writer.writeheader()
    writer.writerows(rows)


def med(g, key, n=1):
    vals = [r[key] for r in g if key in r]
    return f"{median(vals):.{n}f}" if vals else "—"


lines = [
    "# Live viewport results",
    "",
    f"{sum(r['eligible'] for r in rows)}/{len(rows)} visits passed the basic page checks. Each value is the median of the matching visits with a score. Click a round number for the original PNG. Chromium rows compare different rounds on the same browser.",
    "",
    "| Site | Engine | PNGs | Scored | Changed % | SSIM | DOM ms | PNG ms | Before MiB | Peak MiB | Body chars |",
    "|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|",
]
for site, e in product(sites, engines):
    g = [records[f"{site}-{e}-{i}"] for i in range(3)]
    links = " · ".join(f"[{r['round'] + 1}]({path(r)})" for r in g if r.get("digest"))
    g = [r for r in g if "diff" in r]
    lines.append(
        "| "
        + " | ".join(
            [
                site,
                e,
                links,
                str(len(g)),
                med(g, "diff", 2),
                med(g, "ssim", 3),
                med(g, "domMs", 0),
                med(g, "ms"),
                med(g, "before"),
                med(g, "peak"),
                med(g, "chars", 0),
            ]
        )
        + " |"
    )
lines.extend(
    [
        "",
        "## First round",
        "",
        "| Site | Chromium | Blood | Lightpanda |",
        "|---|---|---|---|",
    ]
)
for site in sites:
    cells = [site]
    for e in engines:
        r = records[f"{site}-{e}-0"]
        cells.append(
            f"[![{site} {e}]({path(r)})]({path(r)})"
            if r.get("digest")
            else "No capture"
        )
    lines.append("| " + " | ".join(cells) + " |")
(base / "results.md").write_text("\n".join(lines) + "\n")
