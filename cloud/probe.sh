set -euo pipefail
ln -sfn "$(cat "$HOME/.cache/bb-bench/demo-root")/node_modules" node_modules
export LIGHTPANDA_DISABLE_TELEMETRY=true
export SHELL_BIN="$PWD/chrome-headless-shell-linux64/chrome-headless-shell"
node fidelity.mjs | tee fidelity.jsonl
