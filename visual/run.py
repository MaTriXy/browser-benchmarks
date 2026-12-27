import json
import os
import select
import signal
import subprocess as sp
import sys
import tempfile
import time
import urllib.request
from pathlib import Path

os.environ["LIGHTPANDA_DISABLE_TELEMETRY"] = "true"
cg = Path("/sys/fs/cgroup")
bins = {
    "Blood": [
        "../package/bin/blood-browser",
        "--remote-debugging-port=9222",
        "about:blank",
    ],
    "Lightpanda": ["../lp", "serve", "--port", "9222"],
    "Chromium": [
        os.environ.get(
            "SHELL_BIN", "../chrome-headless-shell-linux64/chrome-headless-shell"
        ),
        "--no-sandbox",
        "--remote-debugging-port=9222",
        "--enable-unsafe-swiftshader",
        "--use-angle=swiftshader",
        "about:blank",
    ],
}


def sample(group, pid):
    total = 0
    if group:
        ids = (group / "cgroup.procs").read_text().split()
    else:
        ids = [p.name for p in Path("/proc").glob("[0-9]*")]
    for k in ids:
        try:
            p = Path("/proc") / k
            if (
                not group
                and int((p / "stat").read_text().rsplit(")", 1)[1].split()[2]) != pid
            ):
                continue
            total += int((p / "smaps_rollup").read_text().split("Pss:")[1].split()[0])
        except (OSError, IndexError):
            pass
    return round(total / 1024, 3)


def mem(group, field="current"):
    if group:
        return round(int((group / ("memory." + field)).read_text()) / 1048576, 3)


def trial(engine, w, h, n, r, site=None):
    id = f"{engine}-{w}-{n}-{r}"
    row = dict(id=id, engine=engine, w=w, h=h, tabs=n, round=r)
    if site:
        id = f"{site}-{engine}-{r}"
        row.update(id=id, site=site)
    group = None if "--pss-only" in sys.argv else cg / ("visual-" + str(os.getpid()))
    if group:
        sp.run(["sudo", "-n", "mkdir", str(group)], check=True)
        sp.run(
            [
                "sudo",
                "-n",
                "chown",
                str(os.getuid()),
                *[
                    str(group / name)
                    for name in (
                        "memory.peak",
                        "memory.max",
                        "memory.swap.max",
                        "cgroup.kill",
                    )
                    if (group / name).exists()
                ],
            ],
            check=True,
        )
        (group / "memory.max").write_text(str(5 * 1024**3))
        if (group / "memory.swap.max").exists():
            (group / "memory.swap.max").write_text("0")

    def join():
        if group:
            sp.run(
                ["sudo", "-n", "tee", str(group / "cgroup.procs")],
                input=str(os.getpid()).encode(),
                stdout=sp.DEVNULL,
                check=True,
            )

    with tempfile.TemporaryDirectory() as tmp:
        cmd = bins[engine].copy()
        if engine == "Chromium":
            if site:
                cmd = [
                    arg
                    for arg in cmd
                    if arg
                    not in (
                        "--no-sandbox",
                        "--enable-unsafe-swiftshader",
                        "--use-angle=swiftshader",
                    )
                ]
            cmd.insert(1, "--user-data-dir=" + tmp)
        b = sp.Popen(
            cmd,
            start_new_session=True,
            preexec_fn=join,
            stderr=sp.DEVNULL,
            stdout=sp.DEVNULL,
        )
        client = None
        try:
            for _ in range(160):
                try:
                    urllib.request.urlopen(
                        "http://127.0.0.1:9222/json/version", timeout=0.25
                    ).read()
                    break
                except OSError:
                    time.sleep(0.04)
            else:
                raise RuntimeError("browser startup")
            client = sp.Popen(
                ["node", "websites/site.mjs", site, id]
                if site
                else ["node", "driver.mjs", str(w), str(h), str(n), id],
                stdin=sp.PIPE,
                stdout=sp.PIPE,
            )

            def receive(timeout):
                if not select.select([client.stdout], [], [], timeout)[0]:
                    raise TimeoutError("driver")
                msg = json.loads(client.stdout.readline())
                row.update(msg)
                if "error" in msg:
                    raise RuntimeError(msg["error"])

            receive(35 if site else 90)
            row["before"] = sample(group, b.pid)
            row["cgBefore"] = mem(group)
            if group:
                row["cgLoadPeak"] = mem(group, "peak")
                peak = open(group / "memory.peak", "r+")
                peak.write("0")
                peak.flush()
            high = row["before"]
            count = 0
            client.stdin.write(b"1")
            client.stdin.flush()
            start = time.monotonic()
            while not select.select([client.stdout], [], [], 0.005)[0]:
                high = max(high, sample(group, b.pid))
                count += 1
                if time.monotonic() - start > 30:
                    raise TimeoutError("screenshot")
            receive(2)
            if group:
                peak.seek(0)
                row["cgPeak"] = round(int(peak.read()) / 1048576, 3)
                peak.close()
            row["cgAfter"] = mem(group)
            row["after"] = sample(group, b.pid)
            row["peak"] = max(high, row["after"])
            row["samples"] = count
            time.sleep(0.2)
            row["settled"] = sample(group, b.pid)
            row["cgSettled"] = mem(group)
            client.stdin.write(b"1")
            client.stdin.flush()
            client.wait(timeout=5)
        except Exception as e:
            row["error"] = str(e)
        finally:
            if client and client.poll() is None:
                client.kill()
                client.wait()
            if group:
                row["oom"] = "oom_kill 0" not in (group / "memory.events").read_text()
                (group / "cgroup.kill").write_text("1")
            else:
                try:
                    os.killpg(b.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
            b.wait()
            if group:
                for _ in range(100):
                    try:
                        sp.run(["sudo", "-n", "rmdir", str(group)], check=True)
                        break
                    except sp.CalledProcessError:
                        time.sleep(0.02)
    return row


if "--websites" in sys.argv:
    base = Path("websites")
    (base / "shots").mkdir(exist_ok=True)
    dst = base / "raw.jsonl"
    done = (
        {json.loads(s)["id"] for s in dst.read_text().splitlines()}
        if dst.exists()
        else set()
    )
    names = list(bins)
    for r in range(3):
        for i, site in enumerate(json.loads((base / "sites.json").read_text())):
            for j in range(3):
                engine = names[(i + j + r) % 3]
                if f"{site}-{engine}-{r}" in done:
                    continue
                row = trial(engine, 1280, 800, 1, r, site)
                with dst.open("a") as f:
                    print(json.dumps(row), file=f)
                print(
                    row["id"],
                    row.get("status"),
                    row.get("title"),
                    row.get("chars"),
                    row.get("peak"),
                    row.get("error"),
                    flush=True,
                )
    sys.exit()

Path("shots").mkdir(exist_ok=True)
dst = Path("raw.jsonl")
done = (
    {json.loads(s)["id"] for s in dst.read_text().splitlines()}
    if dst.exists()
    else set()
)
names = list(bins)
for r in range(3):
    for n in [1, 5, 10, 25]:
        for w, h in [(1280, 720), (1920, 1080), (3840, 2160)]:
            for engine in names[r:] + names[:r]:
                if f"{engine}-{w}-{n}-{r}" in done:
                    continue
                row = trial(engine, w, h, n, r)
                print(
                    row["id"],
                    row.get("dimensions"),
                    row.get("ms"),
                    row.get("error"),
                    flush=True,
                )
                with dst.open("a") as f:
                    print(json.dumps(row), file=f)
            if "--smoke" in sys.argv:
                sys.exit()
