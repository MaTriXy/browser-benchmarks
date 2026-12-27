# Lightpanda vs Blood Browser vs Chromium

[![Browser Battle, a panda courier and a ruby knight facing off](media/battle.png)](https://raw.githubusercontent.com/MaTriXy/browser-benchmarks/main/media/browser-battle.mp4)

**[▶ Watch Browser Battle · 32 seconds](https://raw.githubusercontent.com/MaTriXy/browser-benchmarks/main/media/browser-battle.mp4)** · [Animated preview](#browser-battle) · [Graphics and animation source](media/)

**TL;DR** · Choose **Lightpanda** for fast crawling and low memory use. Choose **Blood Browser** when the text an agent reads needs to match what Chromium shows. Blood also had the lowest median shopping time, though the ranges overlap. **All three** completed the interactive checks.

26 December 2026 · [Lightpanda 1.0.11](https://github.com/lightpanda-io/browser/releases/tag/1.0.11) · [Blood Browser 0.1.1](https://github.com/context-dot-dev/blood-browser) · Chromium headless shell 151

[Live sites](#live-websites) · [Per-site winners](#per-site-winners) · [Controlled tests](#controlled-tests) · [Screenshots](#screenshot-memory-and-fidelity) · [Compatibility](#compatibility) · [Reproduce](#reproduce)

## Live websites

![Lightpanda leads on speed and memory. Blood matches Chromium at 90% word F1 or better on 15 of 15 sites.](media/live.png)

135 visits across 15 public pages on a free InstaBox AMD EPYC machine with 4 vCPUs and 8 GB RAM. Each browser visited each page three times in rotating order. All visits returned HTTP 200 and passed the basic content checks.

| Measure | Winner | Lightpanda | Blood | Chromium |
|---|---|---:|---:|---:|
| Load and read text (ms) | **Lightpanda** | 237 | 290 | 395 |
| Fastest pages | **Lightpanda** | 9 | 6 | 0 |
| Sum of page medians (s) | **Lightpanda** | 4.738 | 5.303 | 7.040 |
| Memory after load (MiB) | **Lightpanda** | 53.2 | 101.6 | 261.2 |
| Sites with lowest memory | **Lightpanda** | 15 | 0 | 0 |
| Word overlap with Chromium | **Blood** | 97.1% | 100.0% | Reference |
| Sites with ≥90% overlap | **Blood** | 11 | 15 | Reference |
| Successful visits | **Tie** | 45 | 45 | 45 |

We use the median of each site's three runs, then the median across sites. Time starts just before navigation and ends after the load event and first text extraction. One second later we sample proportional set size (PSS) and compare word counts using F1. The score penalizes extra and missing words. It ignores order and visual layout.

**Why the choice matters.** Lightpanda returned 949 extra words on Mozilla and missed 135 on Svelte relative to Chromium. On Apple it recovered all of Chromium's words and added 605. Page variants and timing can affect those differences. Blood reached at least 90% overlap on every page.

On the 11 sites where both alternatives reached 90% overlap in at least two matched rounds, the median times were **237 ms for Lightpanda**, 290 ms for Blood and 285 ms for Chromium. This check uses the later text sample.

[Methods](live/) · [135 visit records](live/trials.jsonl) · [Per-site results](live/sites.csv) · [Extra and missing words](live/quality.csv) · [Interactive report](live/report.html) (download and open locally)

## Per-site winners

Times are milliseconds. The last two columns show word overlap with Chromium. A one-millisecond lead on React is effectively a tie.

| Page | Fastest | Lightpanda | Blood | Chromium | Lightpanda F1 | Blood F1 |
|---|---|---:|---:|---:|---:|---:|
| [Hacker News](https://news.ycombinator.com/) | **Lightpanda** | 307 | 373 | 376 | 100.0% | 100.0% |
| [Wikipedia](https://en.wikipedia.org/wiki/Web_browser) | **Lightpanda** | 145 | 290 | 285 | 93.7% | 96.3% |
| [React](https://react.dev/) | **Lightpanda** | 314 | 315 | 395 | 88.4% | 99.8% |
| [GitHub](https://github.com/microsoft/playwright) | **Blood** | 673 | 494 | 631 | 90.4% | 100.0% |
| [MDN](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide/Introduction) | **Lightpanda** | 120 | 239 | 218 | 99.9% | 100.0% |
| [BBC](https://www.bbc.com/news) | **Blood** | 1387 | 1050 | 1149 | 99.9% | 99.4% |
| [Next.js](https://nextjs.org/docs) | **Lightpanda** | 283 | 587 | 516 | 93.0% | 100.0% |
| [Python](https://docs.python.org/3/tutorial/introduction.html) | **Lightpanda** | 75 | 102 | 188 | 97.1% | 100.0% |
| [Apple](https://www.apple.com/) | **Lightpanda** | 253 | 548 | 792 | 78.5% | 100.0% |
| [Cloudflare](https://blog.cloudflare.com/) | **Blood** | 237 | 229 | 281 | 98.0% | 100.0% |
| [Svelte](https://svelte.dev/) | **Blood** | 208 | 157 | 409 | 68.2% | 100.0% |
| [Mozilla](https://www.mozilla.org/en-US/firefox/new/) | **Lightpanda** | 107 | 290 | 853 | 49.7% | 100.0% |
| [TodoMVC](https://todomvc.com/examples/react/dist/) | **Blood** | 160 | 154 | 201 | 100.0% | 100.0% |
| [NASA](https://www.nasa.gov/) | **Blood** | 404 | 384 | 570 | 97.5% | 100.0% |
| [Rust](https://doc.rust-lang.org/book/) | **Lightpanda** | 65 | 91 | 176 | 98.1% | 100.0% |

## Controlled tests

![InstaBox 933-page crawl. Lightpanda leads in time and peak memory. Blood has the lowest estimated CPU time.](media/crawl.png)

The same [Lightpanda demo](https://github.com/lightpanda-io/demo/tree/eabe73fa9cf795cf48d8faaacc849489fd5bbe6e) runs on localhost for every engine. The Go crawler visits 933 distinct URLs sequentially. The Puppeteer script opens 100 fresh shopping contexts and checks price, image path, related products and reviews. Each cell summarizes three fresh browser runs. Timing includes driver startup and excludes browser startup.

The [published Blood benchmark](https://github.com/context-dot-dev/blood-browser/blob/a4840bca3cbe787b19ba0860cf8b912774caf823/docs/BENCHMARKS.md) uses this crawl. On our cloud host Blood completed it **3.20× as fast as Chromium** with **97.2% lower peak PSS**. The live test samples memory once and includes internet requests, so the two memory columns measure different things.

### InstaBox · AMD EPYC · Linux x86-64

[Setup and methodology](cloud/) · [Trials](cloud/raw.jsonl) · [Ranges](cloud/ranges.txt)

| Measure | Winner | Lightpanda | Blood | Chromium |
|---|---|---:|---:|---:|
| Crawl elapsed (s) | **Lightpanda** | 6.449 | 7.553 | 24.187 |
| Crawl CPU (s) | **Blood** | 6.50 | 2.89 | 35.89 |
| Crawl peak PSS (MiB) | **Lightpanda** | 26.70 | 30.94 | 1117.70 |
| Shop elapsed (s) | **Blood** | 2.041 | 1.759 | 11.651 |
| Shop CPU (s) | **Blood** | 1.24 | 1.04 | 15.43 |
| Shop peak PSS (MiB) | **Lightpanda** | 23.78 | 29.98 | 217.02 |

### Docker · Apple M1 Max · Linux ARM64

[Setup and methodology](local/) · [Trials](local/measured.jsonl) · [Ranges](local/ranges.txt)

| Measure | Winner | Lightpanda | Blood | Chromium |
|---|---|---:|---:|---:|
| Crawl elapsed (s) | **Lightpanda** | 3.539 | 4.564 | 13.909 |
| Crawl CPU (s) | **Blood** | 2.95 | 1.64 | 19.46 |
| Crawl peak PSS (MiB) | **Blood** | 31.75 | 27.59 | 961.96 |
| Shop elapsed (s) | **Blood** | 0.934 | 0.922 | 4.903 |
| Shop CPU (s) | **Blood** | 0.56 | 0.43 | 8.54 |
| Shop peak PSS (MiB) | **Lightpanda** | 28.51 | 32.77 | 215.96 |

**Uncertainty.** Winners are observed medians. The local shopping gap was only 12 ms. CPU estimates can miss short-lived work. Blood's cloud crawl recorded 0.63, 2.89 and 3.66 CPU seconds, and the VM lost about 15% of monitored CPU time to host contention. Treat the CPU ranking as provisional. The [local pilot](local/local.jsonl) missed exited workers and is excluded from the tables.

## Screenshot memory and fidelity

**Blood produced the closest match to Chromium.** Lightpanda used less memory, but its screenshots showed mostly text on white. The 30.94 MiB Blood result above covers a crawl without screenshots. Here we capture one 4K PNG of a page containing a bitmap, SVG, CSS Grid, Canvas 2D, WebGL and a web font.

InstaBox medians over three trials with one fixture tab. Memory columns show sampled browser PSS in MiB. Changed pixels differ from Chromium by more than 8 in at least one RGB channel.

| Browser | Before | Peak | 200 ms later | Capture ms | Changed pixels |
|---|---:|---:|---:|---:|---:|
| Lightpanda | 25.1 | 29.8 | 28.0 | 45.0 | 99.61% |
| Blood | 32.8 | 67.2 | 67.2 | 69.3 | 0.15% |
| Chromium | 219.4 | 387.7 | 355.6 | 354.2 | Reference |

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
