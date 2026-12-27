"""Build the public scorecard from the archived trials, offline."""

import csv
import json
from statistics import median
from pathlib import Path

NAMES = ["Lightpanda", "Blood", "Chromium"]


def read(path):
    return [json.loads(line) for line in Path(path).read_text().splitlines()]


def winner(vals, high=False):
    best = (max if high else min)(vals)
    return "Tie" if vals.count(best) > 1 else NAMES[vals.index(best)]


lines = []


def add(s):
    lines.append(s)


def row(title, vals, fmt, high=False, reference=False):
    cells = [format(v, fmt) for v in vals]
    if reference:
        cells.append("Reference")
    add(
        "| " + title + " | **" + winner(vals, high) + "** | " + " | ".join(cells) + " |"
    )


header = (
    "| Measure | Winner | Lightpanda | Blood | Chromium |\n|---|---|---:|---:|---:|"
)
raw = read("live/trials.jsonl")
sites = list(dict.fromkeys(r["site"] for r in raw))
lookup = {(r["site"], r["name"], r["round"]): r for r in raw}
assert len(raw) == len(lookup) == 135 and len(sites) == 15
for r in raw:
    assert (
        r["firstOK"] and r["ok"] and r["status"] == 200 and r["ms"] > 0 and r["pss"] > 0
    )
    assert r["f1"] == 2 * r["overlap"] / (r["terms"] + r["referenceTerms"])
    assert r["referenceTerms"] == lookup[r["site"], "Chromium", r["round"]]["terms"]
    if r["site"] == "TodoMVC":
        assert r["action"]


def sitevals(site, key):
    return [median(lookup[site, n, i][key] for i in range(3)) for n in NAMES]


def aggregate(key, fn=median):
    return [fn(col) for col in zip(*(sitevals(s, key) for s in sites))]


def counts(key):
    winners = [winner(sitevals(s, key)) for s in sites]
    return [winners.count(n) for n in NAMES]


add("""# Lightpanda vs Blood Browser vs Chromium

[![Browser Battle, a panda courier and a ruby knight facing off](media/battle.png)](https://raw.githubusercontent.com/MaTriXy/browser-benchmarks/main/media/browser-battle.mp4)

**[▶ Watch Browser Battle · 32 seconds](https://raw.githubusercontent.com/MaTriXy/browser-benchmarks/main/media/browser-battle.mp4)** · [Animated preview](#browser-battle) · [Graphics and animation source](media/)

**TL;DR** · Choose **Lightpanda** for fast crawling and low memory use. Choose **Blood Browser** when the text an agent reads needs to match what Chromium shows. Blood also had the lowest median shopping time, though the ranges overlap. **All three** completed the interactive checks.

26 December 2026 · [Lightpanda 1.0.11](https://github.com/lightpanda-io/browser/releases/tag/1.0.11) · [Blood Browser 0.1.1](https://github.com/context-dot-dev/blood-browser) · Chromium headless shell 151

[Live sites](#live-websites) · [Per-site winners](#per-site-winners) · [Controlled tests](#controlled-tests) · [Screenshots](#screenshot-memory-and-fidelity) · [Compatibility](#compatibility) · [Reproduce](#reproduce)

## Live websites

![Lightpanda leads on speed and memory. Blood matches Chromium at 90% word F1 or better on 15 of 15 sites.](media/live.png)

135 visits across 15 public pages on a free InstaBox AMD EPYC machine with 4 vCPUs and 8 GB RAM. Each browser visited each page three times in rotating order. All visits returned HTTP 200 and passed the basic content checks.
""")
add(header)
row("Load and read text (ms)", aggregate("ms"), ".0f")
row("Fastest pages", counts("ms"), "d", True)
row("Sum of page medians (s)", [v / 1000 for v in aggregate("ms", sum)], ".3f")
row("Memory after load (MiB)", aggregate("pss"), ".1f")
row("Sites with lowest memory", counts("pss"), "d", True)
row("Word overlap with Chromium", aggregate("f1")[:2], ".1%", True, True)
row(
    "Sites with ≥90% overlap",
    aggregate("f1", lambda vs: sum(v >= 0.9 for v in vs))[:2],
    "d",
    True,
    True,
)
row(
    "Successful visits",
    [sum(r["ok"] for r in raw if r["name"] == n) for n in NAMES],
    "d",
    True,
)
add("""
We use the median of each site's three runs, then the median across sites. Time starts just before navigation and ends after the load event and first text extraction. One second later we sample proportional set size (PSS) and compare word counts using F1. The score penalizes extra and missing words. It ignores order and visual layout.

**Why the choice matters.** Lightpanda returned 949 extra words on Mozilla and missed 135 on Svelte relative to Chromium. On Apple it recovered all of Chromium's words and added 605. Page variants and timing can affect those differences. Blood reached at least 90% overlap on every page.

On the 11 sites where both alternatives reached 90% overlap in at least two matched rounds, the median times were **237 ms for Lightpanda**, 290 ms for Blood and 285 ms for Chromium. This check uses the later text sample.

[Methods](live/) · [135 visit records](live/trials.jsonl) · [Per-site results](live/sites.csv) · [Extra and missing words](live/quality.csv) · [Interactive report](live/report.html) (download and open locally)

## Per-site winners

Times are milliseconds. The last two columns show word overlap with Chromium. A one-millisecond lead on React is effectively a tie.

| Page | Fastest | Lightpanda | Blood | Chromium | Lightpanda F1 | Blood F1 |
|---|---|---:|---:|---:|---:|---:|""")
for s in sites:
    url = lookup[s, NAMES[0], 0]["url"]
    times = sitevals(s, "ms")
    add(
        f"| [{s}]({url}) | **{winner(times)}** | "
        + " | ".join(map(str, times))
        + " | "
        + " | ".join(f"{v:.1%}" for v in sitevals(s, "f1")[:2])
        + " |"
    )
add("""
## Controlled tests

![InstaBox 933-page crawl. Lightpanda leads in time and peak memory. Blood has the lowest estimated CPU time.](media/crawl.png)

The same [Lightpanda demo](https://github.com/lightpanda-io/demo/tree/eabe73fa9cf795cf48d8faaacc849489fd5bbe6e) runs on localhost for every engine. The Go crawler visits 933 distinct URLs sequentially. The Puppeteer script opens 100 fresh shopping contexts and checks price, image path, related products and reviews. Each cell summarizes three fresh browser runs. Timing includes driver startup and excludes browser startup.

The [published Blood benchmark](https://github.com/context-dot-dev/blood-browser/blob/a4840bca3cbe787b19ba0860cf8b912774caf823/docs/BENCHMARKS.md) uses this crawl. On our cloud host Blood completed it **3.20× as fast as Chromium** with **97.2% lower peak PSS**. The live test samples memory once and includes internet requests, so the two memory columns measure different things.""")
for folder, filename, title in [
    ("cloud", "raw", "InstaBox · AMD EPYC · Linux x86-64"),
    ("local", "measured", "Docker · Apple M1 Max · Linux ARM64"),
]:
    records = read(f"{folder}/{filename}.jsonl")
    assert len(records) == 18 and all(
        x["ok"] and (x["task"] != "crawl" or x["visits"] == 933) for x in records
    )
    add(
        f"\n### {title}\n\n[Setup and methodology]({folder}/) · [Trials]({folder}/{filename}.jsonl) · [Ranges]({folder}/ranges.txt)\n"
    )
    add(header)
    for task, label in [("crawl", "Crawl"), ("shop", "Shop")]:
        for key, unit in [
            ("seconds", "elapsed (s)"),
            ("cpu", "CPU (s)"),
            ("peakMiB", "peak PSS (MiB)"),
        ]:
            vs = []
            for n in NAMES:
                rs = [x for x in records if x["engine"] == n and x["task"] == task]
                assert sorted(x["round"] for x in rs) == [0, 1, 2]
                vs.append(median(x[key] for x in rs))
            row(label + " " + unit, vs, ".3f" if key == "seconds" else ".2f")
add("""
**Uncertainty.** Winners are observed medians. The local shopping gap was only 12 ms. CPU estimates can miss short-lived work. Blood's cloud crawl recorded 0.63, 2.89 and 3.66 CPU seconds, and the VM lost about 15% of monitored CPU time to host contention. Treat the CPU ranking as provisional. The [local pilot](local/local.jsonl) missed exited workers and is excluded from the tables.

## Screenshot memory and fidelity

**Blood produced the closest match to Chromium.** Lightpanda used less memory, but its screenshots showed mostly text on white. The 30.94 MiB Blood result above covers a crawl without screenshots. Here we capture one 4K PNG of a page containing a bitmap, SVG, CSS Grid, Canvas 2D, WebGL and a web font.

InstaBox medians over three trials with one fixture tab. Memory columns show sampled browser PSS in MiB. Changed pixels differ from Chromium by more than 8 in at least one RGB channel.

| Browser | Before | Peak | 200 ms later | Capture ms | Changed pixels |
|---|---:|---:|---:|---:|---:|""")
visual = read("visual/instabox/raw.jsonl")
with open("visual/instabox/scores.csv") as f:
    changes = {r["id"]: float(r["full_diff_pct"]) for r in csv.DictReader(f) if r["status"] == "ok"}
for name in NAMES:
    group = [x for x in visual if x["engine"] == name and x["tabs"] == 1 and x["h"] == 2160]
    assert len(group) == 3
    values = [f"{median(x[key] for x in group):.1f}" for key in ("before", "peak", "settled", "ms")]
    diff = median(changes[x["id"]] for x in group)
    label = "Reference" if name == "Chromium" else f"{diff:.2f}%"
    add("| " + " | ".join([name, *values, label]) + " |")
add("""
[Live screenshots of Yahoo, Ynet, BBC, Apple and Wikipedia](visual/websites/) · [Controlled screenshots](visual/) · [All 12 InstaBox workloads and winners](visual/instabox/) · [Local ARM64 comparison](visual/local/)

## Compatibility

| Check | Winner | Evidence |
|---|---|---|
| CSS grid width | **Blood and Chromium** | Both measured the expected 180 px. Lightpanda reported 392 px on both hosts. |
| Hidden text and async click | **Tie** | All three excluded the hidden price and displayed the purchase confirmation. |
| Screenshot API | **Tie** | All three returned bytes. See the [pixel comparison](visual/) for differences in output. |
| TodoMVC interaction | **Tie** | All nine visits added a task with Enter. |

[Cloud probe](cloud/fidelity.jsonl) · [Local probe](local/fidelity.jsonl) · [Test page and probe](cloud/fidelity.mjs)

## Browser Battle

[![Animated preview of the speed round](media/preview.gif)](https://raw.githubusercontent.com/MaTriXy/browser-benchmarks/main/media/browser-battle.mp4)

[Watch all four rounds with sound](https://raw.githubusercontent.com/MaTriXy/browser-benchmarks/main/media/browser-battle.mp4) · [Round-by-round results](media/)

## Reproduce

Run `python3 results.py` with Python 3.11+ from the repository root to verify the saved trials and rebuild this page offline. Run `bash verify.sh` to rebuild every report and check for changes. No browser downloads are needed for the offline checks.

For new measurements, copy the scripts from [live](live/), [cloud](cloud/) or [local](local/) into a fresh directory and follow that folder's instructions. Use a disposable machine. The synthetic Chromium scripts disable sandboxing for the local fixtures. The live suite leaves Chromium sandboxing enabled.

To contribute a run, include browser builds, hardware, commands, URLs or fixture revisions, all attempts including failures, and the timing and memory definitions. Keep different environments separate. Exclude credentials, page bodies and downloaded binaries.

## License

**Free for noncommercial use with attribution.** For commercial licensing, [contact Yossi Elkrief](https://github.com/MaTriXy).

- **Code** — The benchmark scripts, report generators and animation source use the [PolyForm Noncommercial License 1.0.0](LICENSE). When sharing any part of the software, include the license text or its URL and pass along the [required credit](NOTICE). See the license for permitted uses, including its provisions for certain organizations.
- **Content** — Original documentation, report content, charts, artwork, video and soundtrack are available under [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/) to the extent covered by rights we hold. When sharing or adapting them, credit Yossi Elkrief, link to the source and license, and indicate changes.
- **Measurements** — If you publish your own runs or cite individual facts, please use the citation below and include the test conditions. These terms do not restrict use of uncopyrightable facts. Third-party software, fonts and fixtures retain their own licenses.

> Browser Benchmarks by Yossi Elkrief (MaTriXy) · [Source](https://github.com/MaTriXy/browser-benchmarks) · [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/) (content)
""")
for folder in ["local", "cloud"]:
    probe = read(f"{folder}/fidelity.jsonl")
    assert len(probe) == 3 and {r["name"]: r["width"] for r in probe} == dict(
        zip(NAMES, [392, 180, 180])
    )
    assert all(
        r["click"] == "Purchased"
        and r["text"] == "Price\n$15"
        and r["screenshotBytes"] > 0
        for r in probe
    )
Path("README.md").write_text("\n".join(lines))
