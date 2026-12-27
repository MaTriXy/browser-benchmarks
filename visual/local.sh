#!/usr/bin/env bash
# Run from visual/ after preparing ../local as described in README.md.
set -eu
mkdir -p output
docker run --rm --network none --cpus 4 --memory 8g \
  -v "$PWD/../local:/deps:ro" -v "$PWD:/src:ro" -v "$PWD/output:/tmp/visual" \
  -w /tmp/visual mcr.microsoft.com/playwright:v1.62.1-noble bash -ec '
    cp /src/{driver.mjs,fixture.html,tiles.png,*.woff2,run.py} .
    ln -s /deps/lp ../lp
    ln -s /deps/package ../package
    ln -s /deps/.cache/bb-bench/demo-*-*/node_modules ../node_modules
    export SHELL_BIN=/ms-playwright/chromium_headless_shell-1234/chrome-linux/headless_shell
    python3 run.py --pss-only "$@"
  ' bash "$@"
