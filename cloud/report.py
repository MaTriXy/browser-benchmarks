import json
import statistics as stats
import sys
from pathlib import Path

data = [json.loads(l) for l in Path(sys.argv[1]).read_text().splitlines()]
assert len(data) == 18 and all(x["ok"] for x in data)
html = """<!DOCTYPE html><html><head><meta charset=utf-8><style>
body{margin:0;font:14px var(--font-sans,system-ui);color:var(--foreground,inherit)}
section{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:22px}
h3{margin:6px 0 14px;font-size:16px}p{font-size:12px;opacity:.75;margin:8px 0}
.row{display:grid;grid-template-columns:84px 1fr 76px;gap:6px;align-items:center;height:24px;font-size:13px}
i{display:block;height:9px;border-radius:2px}b{text-align:right;font-variant-numeric:tabular-nums;font-weight:500}
label{display:block;font-weight:600;font-size:12px;margin-top:13px}
</style></head><body>"""
html += "<p>" + sys.argv[2] + " · Median of 3 runs · Lower is better</p><section>"
for task, title in [
    ("crawl", "933 pages · sequential crawl"),
    ("shop", "100 shopping sessions"),
]:
    html += "<div><h3>" + title + "</h3>"
    for metric, label, unit in [
        ("seconds", "Elapsed time", "s"),
        ("cpu", "Browser CPU time¹", "s"),
        ("peakMiB", "Peak browser memory · PSS", "MiB"),
    ]:
        html += f"<label>{label}</label>"
        vals = {}
        spans = {}
        for name in ["Lightpanda", "Blood", "Chromium"]:
            rows = [x for x in data if x["engine"] == name and x["task"] == task]
            assert sorted(x["round"] for x in rows) == [0, 1, 2]
            v = [x[metric] for x in rows]
            vals[name] = stats.median(v)
            spans[name] = (min(v), max(v))
            print(
                task,
                metric,
                name,
                *[round(x, 3) for x in [min(v), stats.median(v), max(v)]],
            )
        for (name, v), color in zip(
            vals.items(),
            [
                "var(--chart-1,#208bb2)",
                "var(--chart-2,#ef8850)",
                "var(--muted-foreground,#888)",
            ],
        ):
            html += f'<div class="row"><span>{name}</span><i style="width:{100 * v / max(vals.values())}%;background:{color}"></i><b>{v:.2f} {unit}</b></div>'
        if metric == "seconds":
            html += (
                "<p>Elapsed range · "
                + " · ".join(
                    f"{k} {lo:.2f}–{hi:.2f} s" for k, (lo, hi) in spans.items()
                )
                + "</p>"
            )
    html += "</div>"
html += "</section><p>¹ CPU estimates include an unusually low Blood crawl reading (0.63 s). Host contention affected timings.</p></body></html>"
Path("comparison.html").write_text(html)
