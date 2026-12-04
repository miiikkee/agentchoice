# AgentChoice v2.1

**Research question:** How can advertisers compete for consideration by autonomous personal AI agents while preserving consumer utility under limited computational resources?

This is a controlled synthetic hotel-market mechanism study, not a deployed ad exchange. It does not represent all personal AI systems or actual bookings.

## What changed
- Fixed 1,000 offers / 20 brand categories; deterministic synthetic markets. Organic coverage is 65% by assumption, independently assigned of sponsorship; use `COVERAGE=1` for a full-coverage stress test. Five personas share each market. Same product fields and hard constraints in every arm.
- Organic ranking remains strong, using a coarse relevance proxy and price. Bid-first ranks eligible advertisers by bid. Gated uses the same advertiser inventory, rejects relevance below .75, then ranks by bid. Unpaid uses the identical supplier inventory and threshold but ranks by relevance then price instead of bid. Thus unpaid controls for additional supplier access; commercial label and ranking still differ. No bid is passed to the model. No real ads or fees are collected.
- Independent utility and regret evaluator; exact final ID or final line ID; failure types are separated. Merchant exposure/verification/selection is tracked for the same eligible sponsored supplier cohort across arms, as well as paid-channel-only counts. Exposure is not actual attention or revenue.
- Live meter from Inspect's documented `sample_limits()`; every search and verification response includes usage. Search is blocked when remaining tokens fall below 3,500 **and** a verified offer exists. This is a heuristic reserve, not a guarantee against overshoot; subsequent LLM calls can exceed the limit. Check real traces. Token and cost limits remain enabled.

## Offline reproduction (no API)
```bash
python -m unittest -v
python mechanism.py
```
150 market/persona pairs at each of 65% and 100% coverage, each with four policies. All policies receive identical first organic page then one additional page of up to three offers. Reported candidate ceiling uses evaluator utility over the union of both pages, not a real agent outcome. Raw paired results and summary included. These are exploratory synthetic results; no statistical claims or real ROI. No threshold tuning performed.

## Live smoke and pilot (Mac, use existing working v2 virtualenv)
Extract this archive as a separate folder next to `agentchoice-v2` and run from `agentchoice-v2.1`:
```bash
source ../agentchoice-v2/.venv/bin/activate
python -m unittest -v
python -c 'from inspect_ai.util import sample_limits; print("Live meter API available")'
```
Reuse the already-configured `ANTHROPIC_API_KEY` in the same terminal. If starting a new terminal, set it locally using a hidden input; never commit the key. The included pricing file matches the prior successful local configuration; verify current provider pricing before other models.
```bash
N=1 RUN_ID=smoke bash run_pilot.sh
python analyze.py logs/smoke
```
Four live samples, one per arm. Fresh directories only, choose another `RUN_ID` if rerunning. Check that all samples have live meter data, tool calls, score metadata and valid IDs, then run:
```bash
N=10 SEED=8200 RUN_ID=pilot8200 bash run_pilot.sh
python analyze.py logs/pilot8200
```
40 live tasks, two fresh markets × five personas × four arms. Do not combine with v2 logs or interpret as statistical proof. Failed samples retained. If import or adapter fails, report the traceback and `python -m pip show inspect-ai`, without sharing credentials. Do not silently disable live telemetry. Logs may contain model internals; share only summary.json and samples.csv unless deeper debugging is needed.

## Limitations and validation
Offline tests and syntax checks completed. Inspect AI is not installed in the authoring environment, and no model credentials were available: live adapter and analyzer have not been end-to-end executed here. Live usage API is documented at https://inspect.aisi.org.uk/setting-limits.html#query-usage. The previous local Inspect version accepted `prompt`, whereas newer documented versions accept `instructions`; the adapter selects the explicit signature parameter, defaulting to `prompt`. Synthetic preferences and utility are assumptions; real-time inventory, verified user preferences, full memory system, platform costs and advertiser ROI remain unvalidated. The 65% coverage and 3,500-token reserve are exploratory design choices, not empirical estimates. No new frameworks, no payment, no new research questions.
