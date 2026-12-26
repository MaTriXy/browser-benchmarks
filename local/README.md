# Lightpanda and Blood Browser

The local run used an Apple M1 Max running ARM64 Linux in Docker, with a quota of four CPUs and an 8 GiB memory limit. These are shared resources. The container had loopback networking only. Versions were Lightpanda stable 1.0.11, Blood Browser 0.1.1 and Chromium headless shell 151.0.7922.34. The original [Blood results](https://github.com/context-dot-dev/blood-browser/blob/a4840bca3cbe787b19ba0860cf8b912774caf823/docs/BENCHMARKS.md) used x86, eight cores, different Chromium flags and patch 108.

## What counts

- Each browser ran once in each position across three rounds per workload. Every trial started with a fresh browser. The stopwatch ran from launching the client to its exit, after the browser was ready. The server, browser startup and browser teardown are outside the timer. Each result is the median of three complete trials.
- The unmodified Go crawler followed links with one active page. A pass required 933 distinct visits, 933 reported URLs, exit code zero and no ERROR entries. It did not verify every page's visual appearance or text.
- The unmodified Puppeteer client created 100 fresh contexts sequentially. It checked a price, an image path, three related products and three reviews. The internal client timer is also in the raw logs.
- The browser's process group is measured separately from the client and server. Linux PSS divides shared pages among users. We sum it across live processes roughly every 20 ms plus sampling overhead and keep the peak. CPU seconds sum user and system ticks, including waited-for children, at the end minus the start. Sampling can miss short-lived processes and split processes during exit. Use the estimates for broad differences.
- The first pilot (local.jsonl, initial.py) missed exited workers in CPU totals. Use measured.jsonl for all comparisons. No trials were removed from the second batch.
- A separate synthetic Puppeteer probe checks a two-column CSS grid, hidden text, an asynchronous button and whether screenshot bytes are returned. Byte counts do not establish pixel accuracy. One page cannot establish general compatibility.

## Repeat

From a fresh directory with the scripts, run the following on an ARM64 Mac with Docker, Node, Go, Git, timeout and Python 3.

```sh
bash prepare-local.sh
bash local.sh > measured.jsonl
bash fidelity.sh > fidelity.jsonl
python3 report.py measured.jsonl 'Local Linux ARM64 · 4 CPU quota · 8 GiB'
```

For x86_64 Linux, see the [cloud instructions](../cloud/). The synthetic tests disable Chromium sandboxing. Run them only with the trusted local demo in an isolated environment.

Both paths use the [demo code](https://github.com/lightpanda-io/demo/tree/eabe73fa9cf795cf48d8faaacc849489fd5bbe6e) and [933-page site](https://github.com/lightpanda-io/demo/tree/2236c4023dea4a00de0951822e9bf21adf672de1/public/amiibo) pinned by Blood.
