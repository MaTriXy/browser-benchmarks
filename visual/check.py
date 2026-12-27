"""Validate the published matrix without image-analysis dependencies."""

import csv
import hashlib
import json
import struct
from pathlib import Path
from itertools import product

for suite in ("local", "http", "instabox", "instabox-http"):
    folder = Path(__file__).parent / suite / "raw.jsonl"
    base = folder.parent
    expected = set(
        product(
            ["Blood", "Lightpanda", "Chromium"],
            [1280, 1920, 3840],
            [1, 5, 10, 25],
            range(3),
        )
    )
    if base.name.endswith("http"):
        expected = {k for k in expected if k[1:] == (1280, 1, 0)}
    with (base / "scores.csv").open() as f:
        scores = list(csv.DictReader(f))
    for line, score in zip(folder.read_text().splitlines(), scores, strict=True):
        r = json.loads(line)
        key = r["engine"], r["w"], r["tabs"], r["round"]
        expected.remove(key)
        assert r["id"] == score["id"] == "-".join(map(str, key))
        if "error" in r:
            assert score["status"] == "failed"
            continue
        assert r["pages"] == r["tabs"]
        assert r["peak"] >= max(r["before"], r["after"]) > 0 and r["ms"] > 0
        if suite.startswith("instabox"):
            assert not r["oom"] and r["cgPeak"] > 0 and r["cgLoadPeak"] > 0
        data = (base / "shots" / (r["id"] + ".png")).read_bytes()
        assert (
            len(data) == r["bytes"] and hashlib.sha256(data).hexdigest() == r["digest"]
        )
        assert list(struct.unpack(">II", data[16:24])) == r["dimensions"]
        if score["status"] == "ok":
            assert r["dimensions"] == [r["w"], r["h"]]
            assert (
                -1 <= float(score["full_ssim"]) <= 1
                and 0 <= float(score["full_diff_pct"]) <= 100
            )
            if r["engine"] == "Chromium":
                assert (
                    float(score["full_ssim"]) == 1
                    and float(score["full_diff_pct"]) == 0
                )
    assert not expected
    print(base.name, len(scores), "visual trials verified")

base = Path(__file__).parent / "websites"
sites = json.loads((base / "sites.json").read_text())
expected = {
    f"{site}-{engine}-{i}"
    for site, engine, i in product(sites, ["Blood", "Lightpanda", "Chromium"], range(3))
}
with (base / "scores.csv").open() as f:
    scores = list(csv.DictReader(f))
for line, score in zip(
    (base / "raw.jsonl").read_text().splitlines(), scores, strict=True
):
    r = json.loads(line)
    expected.remove(r["id"])
    assert r["id"] == score["id"] and r["url"] == sites[r["site"]]
    if "digest" in r:
        data = (base / "shots" / (r["id"] + ".png")).read_bytes()
        assert hashlib.sha256(data).hexdigest() == r["digest"]
        assert list(struct.unpack(">II", data[16:24])) == r["dimensions"]
    if score["diff"]:
        assert score["eligible"] == "True" and 0 <= float(score["diff"]) <= 100
        assert (base / "diff" / (r["id"] + ".png")).is_file()
    if "error" in r:
        assert score["eligible"] == "False"
assert not expected
print(len(scores), "live website trials verified")
