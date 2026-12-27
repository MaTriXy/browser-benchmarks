# What does a screenshot cost?

**New** · [Live website screenshots, pixel differences and Chromium repeat visits](websites/)

[InstaBox results](instabox/) · [Local ARM64 results](local/) · [Local HTTP control](http/) · [Fixture](fixture.html) · [Driver](driver.mjs) · [Memory sampler](run.py)

27 December 2026 · Blood Browser 0.1.1 · Lightpanda 1.0.11 · Chromium headless shell 151.0.7922.108 on [InstaBox](../cloud/host.txt) and 151.0.7922.34 on [ARM64](../local/).

The primary run used the same InstaBox agent-browser VM as the crawl, with four AMD EPYC vCPUs and 8 GB RAM. The local cross-check used Linux ARM64 in Docker on an Apple M1 Max, with a four-CPU quota and 8 GiB limit. Keep host results separate.

**InstaBox verdict** · Lightpanda returned PNGs fastest and used the least sampled memory in all 12 configurations. Its images showed mostly text on white. Blood was closest to Chromium and fastest within the 5% changed-pixel cutoff in every configuration. Both canvas readbacks passed on Blood and Chromium in all 36 trials each. Neither passed on Lightpanda in this fixture.

With one 4K tab, Blood went from **32.8 MiB before capture to 67.2 MiB peak** and still measured 67.2 MiB 200 ms later. With 25 tabs open, capturing the last tab peaked at **400.8 MiB** for Blood and **2,496.0 MiB** for Chromium. These are medians of three runs. We did not measure 25 simultaneous captures.

![Blood browser PSS before and during PNG capture](memory.svg)

## What the 30.94 MiB number meant

The [earlier crawl](../cloud/) followed 933 links with one active page and never requested a screenshot. Blood's 30.94 MiB was the median of three sampled process-group peaks during that crawl. The [live website test](../live/) compared extracted words to Chromium to check what a text agent could read. Neither test measured the memory cost of rendering a full screenshot.

A single tightly packed 3840 × 2160 RGBA8 surface would occupy 31.64 MiB (width × height × four bytes). An encoded PNG can be much smaller. Browser memory also includes executable pages, the DOM, scripts, decoded resources, temporary buffers and caches. The change in process memory cannot identify which allocations back a framebuffer or how long they live.

## Same page, same viewport

| Chromium headless shell | Blood Browser | Lightpanda |
|:---:|:---:|:---:|
| [![Chromium reference](instabox/shots/Chromium-1280-1-0.png)](instabox/shots/Chromium-1280-1-0.png) | [![Blood capture](instabox/shots/Blood-1280-1-0.png)](instabox/shots/Blood-1280-1-0.png) | [![Lightpanda capture](instabox/shots/Lightpanda-1280-1-0.png)](instabox/shots/Lightpanda-1280-1-0.png) |

Open any image for its original 720p PNG. The six panels exercise a PNG, inline SVG, CSS Grid, Canvas 2D, WebGL scissor clears with readback and a bundled Barlow web font under the [SIL Open Font License](OFL.txt). The raw probes report image width, grid geometry, canvas readbacks and a font API response. A positive API response alone cannot prove that the expected pixels appeared.

## Trial design

- One fresh browser per trial. Each engine ran once in each position across three rounds at 1280 × 720, 1920 × 1080 and 3840 × 2160 with 1, 5, 10 and 25 fixture pages. Each host contributes 108 trials. The first three cloud trials also served as the smoke test and were retained once.
- Puppeteer Core 25.13.0 creates pages sequentially at device scale 1, injects self-contained HTML, waits for load on each page and waits another 450 ms after the last. The count excludes any initial blank target. Only the last page is probed and captured. These are open tabs, with no guarantee that background pages retain their graphics contexts.
- Time covers one Puppeteer screenshot call through receipt of PNG bytes. Startup, loading, the probe, writing to disk and scoring are outside that timer. A fixed delay does not guarantee visual or GPU readiness. Three rounds provide descriptive medians only. Viewport and tab counts ran in fixed order, so cache warming and host load can influence timing.
- [Local](http/) and [InstaBox](instabox-http/) controls repeat the one-tab 720p check once per engine over loopback HTTP instead of setContent. The resulting images match the corresponding same-host captures pixel for pixel. The local control ran while the local series was active. Keep its timings separate. The cloud control ran after the main series.
- [Scoring](report.py) checks SHA-256, PNG decoding and dimensions. Each reference is Chromium at the same resolution, tab count, round and host. No resizing or alignment. Composite alpha over white, then compute grayscale SSIM using a 7 × 7 window and range 255. A pixel changes if any RGB channel differs by **more than 8** on a 0–255 scale. The CSV includes the full page and six equal rectangular crops, including labels and background. SSIM can reward uniform areas, especially at high resolution. A small pixel difference can still hide an important text error.
- The results tables separate raw time and memory leaders from a visual comparison. For the latter, we chose a threshold of at most 5% changed pixels in each round after inspecting the images. This threshold is descriptive. Chromium is the reference on this page, not a standards conformance oracle.

## Memory accounting

**PSS** sums Linux smaps_rollup proportional set size across browser processes. Shared pages contribute proportionally. The cloud sampler follows cgroup membership and the local sampler follows the browser process group. Both exclude the Node driver and Python sampler. We sample just before signaling capture, every 5 ms plus scan time while waiting for the result, immediately after and again 200 ms later. Peak includes the first and immediate post-capture samples. The sampling window includes the driver's file write and hashing. It can miss brief allocations. The raw samples field counts intermediate scans only.

**Cgroup v2** on InstaBox gives each browser a fresh 5 GiB limit with swap disabled. The kernel tracks memory charges, including some file cache and kernel memory. Shared pages may already be charged elsewhere. This is a different accounting basis from PSS. Raw cgLoadPeak covers launch through page preparation. We reset memory.peak on one file descriptor before capture and read that same descriptor afterward for cgPeak. The other cg fields are memory.current snapshots. Local Docker lacked writable cgroups, so those fields are empty. Neither method measures dedicated GPU memory. Chromium uses software graphics with SwiftShader enabled.

## Reproduce

Run only on an isolated machine with this trusted fixture. Chromium sandboxing is disabled. The InstaBox mode uses passwordless sudo to create a temporary cgroup, grant access to its controls, move the browser process into it and remove it afterward. Browsers run as the invoking user. Use a fresh directory per series because run.py resumes IDs already present in raw.jsonl.

For x86-64 Linux with the binaries from [cloud setup](../cloud/linux.sh), use a fresh visual subdirectory under the directory containing lp, package and chrome-headless-shell-linux64. Copy the files from this directory into it. Use a recent Linux kernel with writable per-descriptor memory.peak and a free port 9222.

```sh
cd visual
npm install --no-save puppeteer-core@25.13.0
python3 run.py --smoke
python3 run.py
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python report.py .
```

For ARM64 Docker, first run [prepare-local.sh](../local/prepare-local.sh) inside ../local. Then run bash local.sh here and score with python report.py output using the same Python dependencies. To reproduce the separate HTTP control in a fresh Linux run directory, use VIA_HTTP=1 python3 run.py --pss-only --smoke. Omit --pss-only for the InstaBox control. The control uses port 8888.

To regenerate the published reports, run python report.py instabox, python report.py local, python report.py http and python report.py instabox-http from this directory with [dependencies](requirements.txt) installed. Regenerate the memory chart with python3 chart.py. Run python3 check.py for a lightweight integrity check without third-party packages.
