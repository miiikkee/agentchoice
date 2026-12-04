#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
: "${ANTHROPIC_API_KEY:?Set your existing API key locally first}"
RUN_ID="${RUN_ID:-controlled_$(date -u +%Y%m%dT%H%M%SZ)}"
[[ ! -e "logs/$RUN_ID" ]] || { echo "Run directory already exists; choose a fresh RUN_ID."; exit 1; }
for arm in organic bid gated unpaid; do
  inspect eval controlled_pilot.py@controlled --model anthropic/claude-haiku-5-5 --model-cost-config pricing.yaml -T arm="$arm" -T n="${N:-25}" -T seed="${SEED:-8300}" -T budget="${BUDGET:-12000}" -T threshold="${THRESHOLD:-.75}" -T reserve="${RESERVE:-3500}" -T coverage="${COVERAGE:-.65}" --log-dir "logs/$RUN_ID/$arm"
done
