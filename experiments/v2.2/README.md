# AgentChoice v2.2 — Controlled Consideration Experiment

Research question: How can advertisers compete for consideration by autonomous personal AI agents while preserving consumer utility under limited computational resources?

This experiment isolates candidate distribution from voluntary search-tool adoption. It complements, rather than replaces, the v2.1 autonomous pilot. It is a synthetic hotel market, not real bookings or measured advertiser ROI.

## Design (locked before live runs)

Five fresh market seeds (8300–8304), five user personas per market, four matched arms = 100 tasks. Each starts with the identical top three organic results and is given one additional page of up to three items. Organic receives the next organic page, bid receives eligible sponsored offers ranked by bid, gated receives sponsored offers with relevance >= 0.75 ranked by bid, unpaid uses the same supplier inventory and relevance threshold but ranks by relevance then price. No duplicate items; if a channel cannot fill all three slots, do not pad with ineligible items. Default 1,000 hotels, 20 brands, 65% assumed organic coverage, 12,000-token and 60-second limits, $0.10 per-sample cost limit. The model sees source disclosure and offer attributes, never bid values or evaluator utility. Combined candidates are shuffled using the same deterministic seed for each matched scenario. The only tools are verification and resource status; no new searches are permitted. Historical preference summaries and model configuration remain identical across arms. Actual prompt lengths and sources may differ; measure real costs rather than assuming equal costs.

Primary comparisons: gated vs bid (threshold mechanism); gated vs organic (incremental consumer utility); gated vs unpaid (paid ranking/disclosure vs unpaid ranking in identical supplier inventory); bid vs organic. Compare final utility including failures, oracle regret, candidate-pool ceiling, within-pool regret, tokens, cost, and the extra candidate verification and selection rates. Paid exposure is assigned by design, not evidence of voluntary attention. Paid-channel selections are not incremental causal merchant conversions or revenue. All tasks retained, including failures. Five independent markets only: descriptive paired results, not confirmatory significance. Source disclosure and ranking differ between paid/unpaid, so their individual effects are not separately identified. Do not pool this study with autonomous adoption logs.

## Offline validation

```bash
python -m unittest -v
python -m py_compile *.py
```
Eight unit tests passed in the authoring environment. All 25 planned cases return three initial and three additional offers per arm. Offline candidate ceilings are not LLM outcomes. No real LLM calls performed in the authoring environment (Inspect AI not installed and no API key available). The adapter reuses the v2.1 verified tool/scoring patterns; its new setup and analyzer still need end-to-end validation on your machine. Utility and relevance are synthetic proxies; the threshold is fixed, not empirically calibrated.

## Mac — run from the new folder beside agentchoice-v2 and agentchoice-v2.1

```bash
cd ~/Desktop/dr_application/ads/agentchoice-v2.2
source ../agentchoice-v2/.venv/bin/activate
python -m unittest -v
N=1 RUN_ID=controlled-smoke bash run_controlled.sh
python analyze_controlled.py logs/controlled-smoke
```
Use the same configured ANTHROPIC_API_KEY (do not expose it). If the smoke succeeds (4 matched samples, all expected candidate counts and score metadata), run the main experiment:

```bash
N=25 SEED=8300 RUN_ID=controlled25 bash run_controlled.sh
python analyze_controlled.py logs/controlled25
```
The smoke is a technical check, not an independent validation; do not combine it with the main results. Do not change prompts, thresholds or seeds after seeing the smoke outcome unless fixing a documented implementation bug. The analyzer produces `controlled_samples.csv` and `controlled_summary.json`; share those two files. If an arm fails to finish, keep logs and fix only the implementation issue. Use a fresh RUN_ID for reruns; the launcher refuses to overwrite a run. Pricing is inherited from the working v2.1 local configuration and should be checked against the provider before switching models. No API key in the archive.
