import csv
import json
from pathlib import Path
from statistics import median

data = [json.loads(line) for line in Path("trials.jsonl").read_text().splitlines()]
names = ["Lightpanda", "Blood", "Chromium"]
sites = list(dict.fromkeys(x["site"] for x in data))
by = {(x["site"], x["round"], x["name"]): x for x in data}
assert len(by) == len(data)


def usable(x):
    return x.get("firstOK") and x.get("ok") and x.get("action", True)


def rounds(s, strict=False):
    return [
        i
        for i in range(3)
        if all(
            usable(by.get((s, i, n), {}))
            and (not strict or by[s, i, n].get("f1", 0) >= 0.9)
            for n in names
        )
    ]


def med(s, n, key, rs):
    vals = [by[s, i, n][key] for i in rs if key in by[s, i, n]]
    return median(vals) if vals else None


def score(s, n):
    return med(
        s,
        n,
        "f1",
        [
            i
            for i in range(3)
            if by.get((s, i, n), {}).get("ok") and "f1" in by[s, i, n]
        ],
    )


def wins(n):
    return sum(
        med(s, n, "ms", rounds(s)) == min(med(s, t, "ms", rounds(s)) for t in names)
        for s in common
    )


common = [s for s in sites if len(rounds(s)) >= 2]
print(len(data), "visits")
for n in names:
    rows = [x for x in data if x["name"] == n]
    print(
        n,
        "valid at load",
        sum(bool(usable(x)) for x in rows),
        "final text",
        sum(bool(x.get("ok")) for x in rows),
        "wins",
        wins(n),
        "actions",
        [x.get("action") for x in rows if x["site"] == "TodoMVC"],
    )
    print(
        "failed",
        [(x["site"], x.get("error", "content")[:55]) for x in rows if not usable(x)],
    )
for strict in [False, True]:
    subset = [s for s in sites if len(rounds(s, strict)) >= 2]
    print("strict", strict, subset)
    if not subset:
        continue
    for n in names:
        print(
            n,
            {
                k: median(med(s, n, k, rounds(s, strict)) for s in subset)
                for k in ["ms", "pss", "f1"]
            },
            "F1>=.9",
            sum(med(s, n, "f1", rounds(s, strict)) >= 0.9 for s in subset),
        )
with open("sites.csv", "w") as out:
    w = csv.writer(out, lineterminator="\n")
    w.writerow(
        [
            "site",
            "url",
            "browser",
            "paired_rounds",
            "median_ms",
            "median_pss_mib",
            "median_word_f1",
            "passes",
            "attempts",
        ]
    )
    for s in sites:
        rs = rounds(s)
        print(
            s,
            len(rs),
            [(n, med(s, n, "ms", rs), round(score(s, n) or 0, 3)) for n in names],
        )
        for n in names:
            group = [x for x in data if x["site"] == s and x["name"] == n]
            w.writerow(
                [
                    s,
                    group[0]["url"] if group else "",
                    n,
                    len(rs),
                    med(s, n, "ms", rs),
                    med(s, n, "pss", rs),
                    med(s, n, "f1", rs),
                    sum(bool(usable(x)) for x in group),
                    len(group),
                ]
            )
if len(data) != 135:
    raise ValueError("Expected 135 trials")
html = """<!doctype html><html><head><meta charset="utf-8"><style>
body{font:13px var(--font-sans,system-ui);margin:0}p{opacity:.77;font-size:12px;line-height:1.5}section{display:grid;grid-template-columns:repeat(3,1fr);gap:15px}h3{font-size:14px;margin:5px 0 10px}.bar{margin:6px 0;font-variant-numeric:tabular-nums;display:flex;align-items:center;gap:6px}.bar i{height:9px;display:block;border-radius:3px}.key{display:flex;gap:15px;flex-wrap:wrap;margin:8px 0 14px}.key i{display:inline-block;width:9px;height:9px;border-radius:50%;margin-right:5px}
table{border-collapse:collapse;width:100%;font-variant-numeric:tabular-nums;font-size:12px}td,th{text-align:right;padding:6px 1px;border-bottom:1px solid var(--border,#aaa5)}td:first-child,th:first-child{text-align:left}strong{color:var(--success,#16804c)}@media(max-width:530px){section{grid-template-columns:1fr}td,th{font-size:11px}}
</style></head><body>"""
colors = [
    "var(--chart-1,#3b82f6)",
    "var(--chart-2,#0d9488)",
    "var(--muted-foreground,#888)",
]
html += (
    '<div class="key">'
    + "".join(
        f'<span><i style="background:{c}"></i>{n}</span>' for n, c in zip(names, colors)
    )
    + "</div><section>"
)
for k, title, unit in [
    ("ms", "Load + text", " ms"),
    ("pss", "Memory after load", " MiB"),
    ("f1", "Word overlap", "%"),
]:
    html += f"<div><h3>{title}</h3>"
    vals = [median(med(s, n, k, rounds(s)) for s in common) for n in names]
    for c, v in zip(colors, vals):
        val = f"{100 * v:.1f}" if k == "f1" else f"{v:.0f}"
        html += f'<div class="bar"><i style="background:{c};width:{68 * v / max(vals)}%"></i>{val}{unit}</div>'
    html += "</div>"
html += f"</section><p>Medians across {len(common)} sites with at least two successful rounds for all three browsers. Word overlap compares visible text with Chromium one second after extraction.</p>"
html += """<style>button{font:inherit;color:inherit;padding:6px 11px;cursor:pointer;border:1px solid var(--border,#9995);border-radius:6px;background:transparent}button[aria-pressed=true]{background:var(--secondary,#8882);font-weight:600}nav{display:flex;gap:6px;margin:12px 0 6px}</style><nav>"""
metrics = [("ms", "Time · ms"), ("pss", "Memory · MiB"), ("f1", "Overlap · %")]
for k, label in metrics:
    html += f'<button type="button" data-key="{k}" aria-pressed="{str(k == "ms").lower()}">{label}</button>'
html += "</nav>"
for key, label in metrics:
    html += (
        f'<div id="{key}" '
        + ("hidden" if key != "ms" else "")
        + "><table><tr><th>Site</th><th>Lightpanda</th><th>Blood</th><th>Chromium</th><th>Rounds</th></tr>"
    )
    for s in sites:
        rs = rounds(s)
        html += "<tr><td>" + s + "</td>"
        vals = [med(s, n, key, rs) for n in names]
        for v in vals:
            val = "—"
            if len(rs) >= 2:
                val = (
                    f"{100 * v:.1f}%"
                    if key == "f1"
                    else (f"{v:,.0f}" if key == "ms" else f"{v:,.1f}")
                )
                if key != "f1" and v == min(vals):
                    val = "<strong>" + val + "</strong>"
            html += "<td>" + val + "</td>"
        html += f"<td>{len(rs)}/3</td></tr>"
    html += "</table></div>"
html += """<p>Bold marks the lowest median for time or memory. A dash means fewer than two matched runs passed the checks. Memory is sampled PSS. Word overlap uses F1 and ignores order.</p>
<script>const buttons=document.querySelectorAll('button');for(const b of buttons)b.onclick=()=>{for(const x of buttons){x.setAttribute('aria-pressed',String(b===x));document.getElementById(x.dataset.key).hidden=x!==b}}</script></body></html>"""
Path("report.html").write_text(html)
