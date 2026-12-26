#!/usr/bin/env bash
# macOS arm64 with Docker, Go, Git, npm and timeout.
set -euo pipefail
curl -fsSL https://raw.githubusercontent.com/context-dot-dev/blood-browser/a4840bca3cbe787b19ba0860cf8b912774caf823/bench/demo/deps.sh -o deps.sh
HOME="$PWD" bash deps.sh
(
 cd "$(cat .cache/bb-bench/demo-root)"
 export GOOS=linux GOARCH=arm64 CGO_ENABLED=0
 (cd chromedp && go build -o ../crawler-linux crawler/main.go)
 (cd runner && go build -o ../serve-linux main.go)
)
curl -fsSL https://github.com/lightpanda-io/browser/releases/download/1.0.11/lightpanda-aarch64-linux -o lp
chmod +x lp
tar -xzf "$(npm pack --silent @context-dot-dev/blood-browser-linux-arm64@0.1.1)"
