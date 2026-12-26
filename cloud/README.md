# InstaBox browser comparison

Free agent-browser template 2026-12-26.t4e5a40ad, AMD EPYC x86_64, four online vCPUs, 8 GB plan.

Copy the scripts in this directory into a fresh folder on that template. Run only in an isolated environment with trusted fixtures because this demo disables Chromium sandboxing.

```sh
bash linux.sh
bash probe.sh
python3 report.py raw.jsonl 'InstaBox · AMD EPYC · 4 vCPU · 8 GB'
```

The initial host inventory stopped because the VM has no cpu.max or memory.max at its cgroup root. The bundled script handles their absence. We resumed after dependency installation and ran the full suite. The optional load.txt log was recorded separately beginning during shopping trial seven. Columns are Unix time, number of completed trials, and the first line of Linux /proc/stat. The eighth CPU counter is steal time. A high value means the hypervisor scheduled other work while the VM was waiting for a CPU. It limits comparisons of small time differences.

Browser and client versions appear in host.txt. Each workload ran three times per browser in rotating order. The browser was fresh and ready when timing began. The elapsed time includes starting the driver and excludes browser startup. CPU seconds cover browser process group user and system time including reaped children. Peak MiB is the maximum sum of proportional set size across the live browser process group, sampled about every 20 ms plus overhead. Short peaks may be missed. Driver and fixture server are excluded from browser resource totals.

The Go crawler followed links on localhost with one page at a time. A pass requires 933 unique visits, 933 total visits, a 933-URL completion message and no logged errors. The Puppeteer client created 100 fresh contexts and checked product price, image path, three related items and three reviews. The separate synthetic probe checks a 180 px CSS grid track, hidden text, an async button and screenshot availability. It does not score image fidelity.

[Blood methods](https://github.com/context-dot-dev/blood-browser/blob/a4840bca3cbe787b19ba0860cf8b912774caf823/docs/BENCHMARKS.md) · [Lightpanda demo](https://github.com/lightpanda-io/demo/tree/eabe73fa9cf795cf48d8faaacc849489fd5bbe6e) · [Fixture](https://github.com/lightpanda-io/demo/tree/2236c4023dea4a00de0951822e9bf21adf672de1/public/amiibo)

## Findings

All 18 trials passed. Median crawl times were 6.45 s for Lightpanda, 7.55 s for Blood and 24.19 s for Chromium. Blood's median peak PSS was 97.2% below Chromium. Blood's second crawl recorded only 0.63 CPU seconds compared with 2.89 and 3.66. We kept all three observations but treat CPU savings as approximate. About 15% of the VM's aggregate CPU time was stolen during the monitored interval. Three rounds with overlapping time ranges do not establish a universal ranking.

The shopping task was fastest by median in Blood. All browsers handled the button and excluded hidden text. Lightpanda measured the 180 px grid column as 392 px, while Blood and Chromium returned 180 px.
