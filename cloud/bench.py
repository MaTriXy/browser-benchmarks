import glob
import json
import os
import re
import signal
import subprocess as sp
import tempfile
import time
import urllib.request
from pathlib import Path

root = Path.cwd()
os.environ["LIGHTPANDA_DISABLE_TELEMETRY"] = "true"
os.chdir(next(root.glob(".cache/bb-bench/demo-*-*")))
server = sp.Popen(["./serve-linux", "-serve"], stdout=sp.DEVNULL, stderr=sp.DEVNULL)
base = "http://127.0.0.1:1234"


def ready(url):
    for i in range(200):
        try:
            return urllib.request.urlopen(url, timeout=0.5).read()
        except OSError:
            time.sleep(0.03)
    raise TimeoutError(url)


def sample(pid):
    cpu = pss = 0
    for f in glob.glob("/proc/[0-9]*/stat"):
        try:
            fields = Path(f).read_text().rsplit(")", 1)[1].split()
            if int(fields[2]) != pid:
                continue
            cpu += sum(
                map(int, fields[11:15])
            )  # User and system ticks, including reaped children.
            pss += int(
                re.search(
                    r"Pss:\s+(\d+)", Path(f).with_name("smaps_rollup").read_text()
                )[1]
            )
        except (OSError, TypeError):
            pass
    return cpu / os.sysconf("SC_CLK_TCK"), pss / 1024


def run(name, task, i):
    with tempfile.TemporaryDirectory() as d:
        cmds = {
            "Blood": [
                str(root / "package/bin/blood-browser"),
                "--remote-debugging-port=9222",
                "about:blank",
            ],
            "Lightpanda": [str(root / "lp"), "serve", "--port", "9222"],
            "Chromium": [
                os.getenv(
                    "SHELL_BIN",
                    "/ms-playwright/chromium_headless_shell-1234/chrome-linux/headless_shell",
                ),
                "--no-sandbox",
                "--disable-gpu",
                "--remote-debugging-port=9222",
                "--user-data-dir=" + d,
                "about:blank",
            ],
        }
        b = sp.Popen(
            cmds[name], start_new_session=True, stdout=sp.DEVNULL, stderr=sp.DEVNULL
        )
        try:
            ws = (
                json.loads(ready("http://127.0.0.1:9222/json/version")).get(
                    "webSocketDebuggerUrl"
                )
                or "ws://127.0.0.1:9222"
            )
            cmd = (
                ["node", "puppeteer/cdp.js"]
                if task == "shop"
                else ["./crawler-linux", "--pool", "1", "--cdp", ws, base + "/amiibo/"]
            )
            with tempfile.TemporaryFile() as log:
                c0, peak = sample(b.pid)
                start = time.monotonic()
                client = sp.Popen(
                    cmd,
                    stdout=log,
                    stderr=log,
                    env=dict(os.environ, BROWSER_ADDRESS=ws, RUNS="100", BASE_URL=base),
                )
                while client.poll() is None:
                    peak = max(peak, sample(b.pid)[1])
                    if time.monotonic() - start > 120:
                        client.kill()
                    try:
                        client.wait(timeout=0.02)
                    except sp.TimeoutExpired:
                        pass
                wall = time.monotonic() - start
                cpu, end = sample(b.pid)
                log.seek(0)
                s = log.read().decode(errors="replace")
            urls = re.findall(r"\bfetch url=(\S+)", s)
            ok = client.returncode == 0 and (
                ("total runs 100" in s)
                if task == "shop"
                else len(set(urls)) == len(urls) == 933
                and "ERROR" not in s
                and "urls=933" in s
            )
            print(
                json.dumps(
                    {
                        "engine": name,
                        "task": task,
                        "round": i,
                        "ok": ok,
                        "seconds": wall,
                        "cpu": cpu - c0,
                        "peakMiB": max(peak, end),
                        "visits": len(set(urls)),
                        "detail": s[-200 if ok else -900 :],
                    }
                ),
                flush=True,
            )
        finally:
            if b.poll() is None:
                os.killpg(b.pid, signal.SIGKILL)
            b.wait()


try:
    ready(base + "/campfire-commerce/")
    names = ["Blood", "Lightpanda", "Chromium"]
    for task in ["shop", "crawl"]:
        for i in range(3):
            for name in names[i:] + names[:i]:
                run(name, task, i)
finally:
    server.terminate()
    server.wait()
