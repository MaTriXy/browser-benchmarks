# Live website benchmark • 26 December 2026

InstaBox free agent-browser machine, AMD EPYC x86-64, 4 vCPUs and 8 GB. Lightpanda stable 1.0.11, Blood Browser 0.1.1, Chromium headless shell 151.0.7922.108. Node 22.23.5 and Puppeteer Core 25.13.0 from the pinned Lightpanda demo. This is a live internet test. The previous 933-page test served small fixtures from localhost.

## Measurements

- Three rounds of 15 public URLs with three browsers. One browser ran at a time. Each site saw each browser in first, second and third position once. Every visit used a new process and a 1280 × 800 viewport. No cache warming, login, ad blocking or consent interaction. Default user agents were retained.
- Time begins immediately before navigation and ends after reading title, body.innerText and link count following the browser's load event. It excludes startup, connecting Puppeteer, opening a blank tab, the second sample and the optional interaction. Different engines can fire load at different points. Navigation timeout was 12 seconds.
- A successful visit must return expected text at both samples, pass a minimum length and challenge check and have no reported HTTP error. TodoMVC must also accept a locally typed task after Enter. The product-specific terms and minimum lengths are in live.mjs. These checks cannot confirm that an entire page rendered correctly.
- One second after the initial extraction we read the text again and sample memory. PSS sums proportional resident memory of the browser process group using Linux smaps_rollup. It accounts for shared pages proportionally. This is a single sample, not peak memory. The driver is excluded.
- For the second text sample we lowercase and tokenize Unicode letters and numbers, keeping repetitions. Word F1 = twice the count of shared word occurrences divided by the sum of both word counts. Precision measures the share of the candidate's words found in Chromium and recall the share of Chromium's words recovered. The comparison ignores word order, layout and images. Chromium is a reference, not ground truth. Content can vary by time, user agent, ads or experiments. A lower score may mean additional text, missing text or different versions.
- Only same-site, same-round successful triples enter speed comparisons. Each site needs at least two triples. The primary statistic is the median of per-site medians, weighting sites equally. A stricter comparison also requires both alternatives to have at least 90% word F1 in each qualifying round. Text quality is sampled later than speed, so the stricter analysis does not prove the text was complete at the first read. quality.csv considers available valid comparisons individually.
- Differences between the browsers include different amounts of work, network delays, content variants and CPU contention on a free shared VM. Three rounds provide a spot check. Results do not predict full visual fidelity, authenticated flows or high-concurrency throughput.

## Reproduction

For a fresh equivalent Linux machine use the included setup script in an empty directory with Node, npm, Go, Git, Python, curl, unzip and Chrome runtime libraries. The script downloads the versions used in this run. Do not run two copies concurrently, as all engines bind to loopback port 9222.

```sh
bash setup.sh
node live.mjs > live.log
python3 score.py
python3 report.py
python3 quality.py
```

Start each run in a clean directory because the driver appends records. The included trials.jsonl contains per-visit counters, timings, status, titles and errors without the underlying website text. Run report.py and quality.py directly to regenerate the tables from it. The optional score.py stage needs the local word lists produced by live.mjs. This repository omits those lists.

## Findings

All 135 navigations reported HTTP 200 and passed the basic content checks. All nine TodoMVC interactions succeeded. Lightpanda had the lowest median latency on nine sites and Blood on six. The sum of the 15 per-page medians was 4.738 seconds for Lightpanda, 5.303 for Blood and 7.040 for Chromium. These sums exclude the one-second verification delay and startup.

Blood scored at least 90% median word F1 on all 15 pages. Lightpanda fell below 90% on React, Apple, Mozilla and Svelte. It reported 949 extra words on Mozilla and missed 135 on Svelte relative to Chromium. The stricter matched subset retained 11 sites and yielded 237 ms for Lightpanda, 290 ms for Blood and 285 ms for Chromium. Results differ from the synthetic crawl because these tests include internet requests, third-party assets and page scripts.
