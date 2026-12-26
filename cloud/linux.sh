#!/usr/bin/env bash
# Run in the same fresh directory as bench.py on x86_64 Linux with Node, Go, Git and Chrome runtime libraries.
set -euo pipefail
test "$(uname -m)" = x86_64
curl -fsSL https://raw.githubusercontent.com/context-dot-dev/blood-browser/a4840bca3cbe787b19ba0860cf8b912774caf823/bench/demo/deps.sh -o deps.sh
bash deps.sh
mkdir -p .cache/bb-bench
demo=$(cat "$HOME/.cache/bb-bench/demo-root")
ln -sfn "$demo" ".cache/bb-bench/$(basename "$demo")"
ln -sf crawler-bin "$demo/crawler-linux"
ln -sf serve-bin "$demo/serve-linux"
curl -fsSL https://github.com/lightpanda-io/browser/releases/download/1.0.11/lightpanda-x86_64-linux -o lp
chmod +x lp
tar -xzf "$(npm pack --silent @context-dot-dev/blood-browser-linux-x64@0.1.1)"
curl -fsSL https://storage.googleapis.com/chrome-for-testing-public/151.0.7922.108/linux64/chrome-headless-shell-linux64.zip -o shell.zip
unzip -qo shell.zip
export SHELL_BIN="$PWD/chrome-headless-shell-linux64/chrome-headless-shell"
{ uname -a; nproc; free -m; for f in /sys/fs/cgroup/{cpu.max,memory.max,cpu.stat}; do if test -r "$f"; then cat "$f"; fi; done; ./lp version; package/bin/blood-browser --version; "$SHELL_BIN" --version; node -v; go version; } | tee host.txt
python3 bench.py | tee raw.jsonl
cat /sys/fs/cgroup/cpu.stat >>host.txt
