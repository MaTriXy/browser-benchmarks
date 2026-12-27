#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
python3 results.py
(cd live && python3 report.py >summary.txt && python3 quality.py)
(cd local && python3 report.py measured.jsonl 'Local Linux ARM64 · 4 CPU quota · 8 GiB' >ranges.txt)
(cd cloud && python3 report.py raw.jsonl 'InstaBox · AMD EPYC · 4 vCPU · 8 GB' >ranges.txt)
git diff --exit-code -- README.md live/ local/ cloud/
python3 visual/check.py
