#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
: "${ANTHROPIC_API_KEY:?Set your existing API key locally first}"
python -c 'from inspect_ai.util import sample_limits; from inspect_ai.agent import react; import inspect; print("react signature:", inspect.signature(react))'
RUN_ID="${RUN_ID:-$(date -u +%Y%m%dT%H%M%SZ)}"
for arm in ${ARMS:-organic bid gated unpaid}; do
  inspect eval pilot.py@pilot --model anthropic/claude-haiku-5-5 --model-cost-config pricing.yaml -T arm="$arm" -T n="${N:-5}" -T seed="${SEED:-8100}" -T budget="${BUDGET:-12000}" -T threshold="${THRESHOLD:-.75}" -T reserve="${RESERVE:-3500}" -T coverage="${COVERAGE:-.65}" --log-dir "logs/$RUN_ID/$arm"
done
