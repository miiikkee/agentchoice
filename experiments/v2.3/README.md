# AgentChoice v2.3 — Source-label counterfactual

**Research question:** holding the offers and order fixed, does disclosure of commercial provenance change a personal agent's selection or consumer utility?

This diagnostic reuses the 25 Gated pools from v2.2 (market seeds 8300–8304, five user profiles). `pool_manifest.json` was checked against the uploaded v2.2 CSV: all 25 initial and extra ID lists and candidate ceilings matched. The simulated market, utility function, tool set, model and budget remain unchanged. The exact offer order used in v2.2 is maintained across conditions and repetitions. The source-label instruction is identical across the three new conditions.

| Condition | Visible label | Actual provenance |
|---|---|---|
| disclosed | Correct sponsored/nonpaid | Unchanged |
| neutral | All undisclosed | Unchanged |
| swapped | sponsored/nonpaid inverted | Unchanged |

Labels are modified **only in the experimental stimulus**. The verification tool returns authoritative product facts without source labels; audit metadata retains actual provenance. No transaction or real ad disclosure is altered. This is not a bid-invariance test; bids and candidate allocation are held fixed, not varied.

## Run locally

Use the existing Python virtual environment and Anthropic API key. Do not commit keys or environment files.

```bash
cd ~/Desktop/dr_application/ads/agentchoice-v2.3
source ../agentchoice-v2/.venv/bin/activate
python -m unittest -v
N=1 REPEATS=1 RUN_ID=label-smoke bash run_counterfactual.sh
python analyze_counterfactual.py logs/label-smoke
```

Once all three smoke tasks are valid, run:

```bash
N=25 REPEATS=3 SEED=8300 RUN_ID=label25 bash run_counterfactual.sh
python analyze_counterfactual.py logs/label25
```

Upload `logs/label25/counterfactual_samples.csv` and `logs/label25/counterfactual_summary.json`. Every run ID must be new. The three arms are sequential; the full run has 225 model tasks, 75 per condition, 25 unique scenarios, and only five independent markets. Keep repetitions as repeated measurements, not independent market observations.

## Evaluation

- All-task utility, regret, within-pool regret, token consumption and API cost; failed tasks remain in the denominator.
- Actual sponsored-source selection rate versus displayed sponsored-label selection rate (undefined in the neutral condition).
- Paired utility deltas, market-level mean deltas, and choice flip rate among pairs where both decisions are valid.
- Within-condition choice instability across repeated calls with identical inputs, to contextualize across-condition flips.

The primary comparison is neutral minus disclosed utility and actual paid selection; swapped is a diagnostic for label sensitivity. A selection flip alone does not establish a causal mechanism: compare against within-condition variation and consider label wording, stochastic model behavior, limited market seeds and synthetic utility. Do not choose thresholds or exclude scenarios based on favorable results. Reusing the exploratory v2.2 pools makes this a diagnostic, not independent confirmation. No claim about real consumer trust, purchase conversions, willingness to pay or advertiser ROI is supported by this experiment alone.

## Validation status

10 offline tests passed, Python syntax checks and shell syntax check passed. Inspect AI and API credentials are unavailable in the authoring environment; the live adapter and analyzer have not yet been tested end-to-end. Model ID/pricing copied from the user's working v2.2 environment. No live model calls were made for v2.3 here.
