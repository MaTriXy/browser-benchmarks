# Live website screenshots on InstaBox

27 December 2026 · [Tables and original captures](results.md) · [Per-visit scores](scores.csv) · [Raw observations including errors](raw.jsonl) · [URLs](sites.json)

## Findings

**44 captures from 45 visits.** Every navigation returned HTTP 200. Blood reported `Page memory limit exceeded` on the second Ynet visit before capture. The cgroup reported no OOM kill. Neither challenge nor consent heuristics flagged the collected page samples. We kept the failed attempt in the data.

**Lightpanda had the lowest median sampled peak memory on all five sites. Blood had fewer changed pixels than Lightpanda on four of five.** The first-round Lightpanda screenshots mostly show links and text. A fast PNG can omit the images or layout an agent needs.

| Page | Blood vs Chromium | Lightpanda vs Chromium | Chromium revisited | What stood out |
|---|---:|---:|---:|---|
| Yahoo | 30.18% | 76.43% | 13.71% | Blood showed the lead photo but missed widgets in round one. |
| Ynet | 68.55% | 51.96% | 9.80% | Blood showed the lead photo and headline lower down. Lightpanda matched white space while omitting images. Only two Blood captures succeeded. |
| BBC News | 21.19% | 60.52% | 21.78% | Blood and Chromium showed similar lead coverage. Repeat variation was about as large as the difference between them. |
| Apple | 16.95% | 97.46% | 0.00% | Chromium was stable across visits. The first Blood screenshot retained the product image and styling. |
| Wikipedia | 12.74% | 42.60% | 55.15% | Chromium showed a large appeal banner in two visits. Its own pairwise differences were 55.15%, 0% and 55.15%. |

**Use case** · For a visual agent on Ynet, Chromium was the most reliable of these three in our sample. Blood is worth testing on sites where its output preserves the content you need. For text agents, check the extracted information separately. A visual score cannot establish text completeness.

## What changed on the screen?

Open [compare.html](compare.html) in a browser from a local checkout. Select a page, engine and round. Drag the divider or use the arrow keys to compare both images. Switch to **Difference** to highlight changed pixels in red. Choose Chromium on the left to see the effect of revisiting a live page with the same browser.

**A changed pixel** means that at the same screen position, at least one RGB channel differs by more than 8 on a scale of 0 to 255. Alpha is composited over white. Each viewport contains 1,024,000 pixels, so a 1% difference means 10,240 positions crossed that threshold. A new headline, a different carousel slide, missing styling or a banner shifting an entire page can all move this number. A page missing an important button can still score well. Large blank backgrounds can match even when the content differs dramatically.

**Reference** · Blood and Lightpanda compare with Chromium on the same URL in the same round. Chromium compares with itself across rounds 1–2, 2–3 and 3–1. These visits were further apart in time. This gives context for page variability. Subtracting that number would not isolate a rendering error. SSIM measures local grayscale structure on a scale where 1 is identical. See the [shared pixel calculation](../pixels.py).

## What we measured

- Five hand-picked popular pages spanning news, Hebrew right-to-left layout, shopping and reference content. This is a small sample, with no claim about traffic rankings. All visits came from one [InstaBox VM](../../cloud/host.txt) with four AMD EPYC vCPUs and 8 GB RAM. Blood 0.1.1, Lightpanda 1.0.11, Chrome headless shell 151.0.7922.108, Puppeteer Core 25.13.0. Chromium retained sandboxing and default graphics settings.
- A fresh browser process per visit. Three rounds in rotating engine order per site, one visit at a time, default user agents, 1280 × 800 CSS pixels at scale 1. No login, scrolling, ad blocking or interaction with consent dialogs. Visits fetch the live page independently. Content, localization and third-party resources can differ.
- DOM ms is time from navigation to Puppeteer reporting DOMContentLoaded, with a 12-second navigation timeout. The driver waits two seconds after navigation, reads body text length, link and image counters, then requests a viewport PNG. PNG ms covers only the screenshot call. These timings measure different stages. Neither tells us when a page looked complete. Body chars counts JavaScript string units. The decoded field counts image elements reporting positive natural width, including offscreen images.
- Before and peak show browser PSS in MiB sampled around the screenshot. The [sampler](../run.py) excludes Puppeteer. It samples before capture, at 5 ms intervals plus scan time and immediately after the PNG is saved and hashed. Brief peaks may be missed. The raw log also gives a later PSS sample and separate cgroup peaks during loading and capture. [Memory accounting](../README.md#memory-accounting) explains why those differ.
- Scoring requires HTTP 200, the expected host, over 200 body characters, a correctly sized capture, no navigation or driver error, no detected challenge and no cgroup OOM kill for both images. The wall and consent indicators are simple text heuristics. Consent alone does not exclude a visit. An eligible capture can have major visual problems. Failed visits remain in the log. The table uses available pairs, so medians can cover different rounds.
- Screenshots document the public pages as served during testing. Third-party content belongs to its respective owners.

## Reproduce

Use the [visual setup](../README.md#reproduce) on an isolated Linux machine with writable cgroup v2 controls. Start in a clean copy of visual/ with websites/sites.json, websites/site.mjs and no previous websites/raw.jsonl. Existing IDs are skipped. Keep the browser debug port private. Run the following inside visual/ with the Python dependencies installed.

```sh
python3 run.py --websites
python3 web_report.py
```

To score the archived data offline, run only the second command. The script verifies PNG hashes and dimensions and regenerates the report, difference masks and viewer data.
