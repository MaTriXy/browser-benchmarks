"""Run from visual/ with a folder containing raw.jsonl and shots/."""

import csv
import hashlib
import json
import sys
from functools import lru_cache
from pathlib import Path
from statistics import median

import numpy as np
from PIL import Image
from skimage.metrics import structural_similarity

root = Path(sys.argv[1])
rows = [json.loads(line) for line in (root / "raw.jsonl").read_text().splitlines()]
index = {r["id"]: r for r in rows}
assert len(index) == len(rows)
files = {}
for r in rows:
    if "digest" in r:
        path = root / "shots" / (r["id"] + ".png")
        assert hashlib.sha256(path.read_bytes()).hexdigest() == r["digest"]
        with Image.open(path) as im:
            assert im.format == "PNG" and list(im.size) == r["dimensions"]
        files[r["digest"]] = path


@lru_cache(None)
def compare(a, b):
    def read(d):
        with Image.open(files[d]) as im:
            rgba = im.convert("RGBA")
            return Image.alpha_composite(
                Image.new("RGBA", im.size, "white"), rgba
            ).convert("RGB")

    left, right = read(a), read(b)

    def scores(x, y):
        changed = np.any(
            abs(np.asarray(x, dtype=np.int16) - np.asarray(y, dtype=np.int16)) > 8,
            axis=2,
        )
        s = structural_similarity(
            np.asarray(x.convert("L"), dtype=np.float32),
            np.asarray(y.convert("L"), dtype=np.float32),
            data_range=255,
        )
        return round(float(s), 6), round(float(changed.mean() * 100), 4)

    w, h = left.size
    result = list(scores(left, right))
    for j in range(2):
        for i in range(3):
            box = (i * w // 3, j * h // 2, (i + 1) * w // 3, (j + 1) * h // 2)
            result.extend(scores(left.crop(box), right.crop(box)))
    return result


panels = ["full", "png", "svg", "grid", "canvas", "webgl", "font"]
keys = [p + "_" + metric for p in panels for metric in ("ssim", "diff_pct")]
with (root / "scores.csv").open("w", newline="") as f:
    writer = csv.writer(f, lineterminator="\n")
    writer.writerow(["id", "status", *keys])
    for r in rows:
        ref = index.get(r["id"].replace(r["engine"], "Chromium"))
        status = "ok"
        values = []
        for x in (r, ref):
            if not x or "error" in x or "digest" not in x:
                status = "failed" if x is r else "missing reference"
                break
            if x["dimensions"] != [r["w"], r["h"]]:
                status = "size mismatch"
                break
        if status == "ok":
            values = compare(r["digest"], ref["digest"])
            r.update(zip(keys, values))
        writer.writerow([r["id"], status, *(values or [""] * len(keys))])


def med(items, key, precision=1):
    vals = [x[key] for x in items if x.get(key) is not None]
    return f"{median(vals):.{precision}f}" if vals else "—"


lines = [
    "# Screenshot measurements",
    "",
    f"{len(rows)} trials · [Raw observations](raw.jsonl) · [Full and per-panel scores](scores.csv) · [Method](../)",
    "",
    "Each cell shows the median of available trials. Memory is in MiB. The count shows how many captures could be scored against Chromium. Click an engine for the first available screenshot in that row.",
    "",
    "| Height | Tabs | Engine | Scored | PNG ms | Before | Peak | After | +200 ms | Cgroup peak | SSIM | Changed % |",
    "|---:|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
]
for h, n, e in sorted({(r["h"], r["tabs"], r["engine"]) for r in rows}):
    group = [r for r in rows if (r["h"], r["tabs"], r["engine"]) == (h, n, e)]
    shots = [x for x in group if "digest" in x]
    label = f"[{e}](shots/{shots[0]['id']}.png)" if shots else e
    count = sum("full_ssim" in x for x in group)
    lines.append(
        "| "
        + " | ".join(
            [
                str(h),
                str(n),
                label,
                f"{count}/{len(group)}",
                *[
                    med(group, k)
                    for k in ("ms", "before", "peak", "after", "settled", "cgPeak")
                ],
                med(group, "full_ssim", 4),
                med(group, "full_diff_pct", 2),
            ]
        )
        + " |"
    )
(root / "README.md").write_text("\n".join(lines) + "\n")

if len(rows) == 108:
    lines += [
        "",
        "## Leaders by workload",
        "",
        "Lowest median time and sampled peak PSS include all engines regardless of output. Closest match uses the smallest changed-pixel percentage among the two alternatives. The last column compares capture times only for engines with at most 5% changed pixels in every round. This illustrative cutoff applies to this fixture alone. Only complete groups are eligible.",
        "",
        "| Height | Tabs | Fastest PNG | Lowest PSS | Closest match | Fastest within 5% |",
        "|---:|---:|---|---|---|---|",
    ]
    for h, n in sorted({(r["h"], r["tabs"]) for r in rows}):
        groups = {
            e: [
                r
                for r in rows
                if (r["h"], r["tabs"], r["engine"]) == (h, n, e) and "full_ssim" in r
            ]
            for e in ("Blood", "Lightpanda", "Chromium")
        }

        def winner(key, qualified=False):
            scores = {
                e: median(r[key] for r in g)
                for e, g in groups.items()
                if len(g) == 3
                and (key != "full_diff_pct" or e != "Chromium")
                and (not qualified or max(r["full_diff_pct"] for r in g) <= 5)
            }
            return (
                " / ".join(e for e, v in scores.items() if v == min(scores.values()))
                or "—"
            )

        lines.append(
            f"| {h} | {n} | {winner('ms')} | {winner('peak')} | {winner('full_diff_pct')} | {winner('ms', True)} |"
        )
    (root / "README.md").write_text("\n".join(lines) + "\n")
