# AgentChoice

**Paid consideration in autonomous consumer agents**

An exploratory research project on how advertisers can compete for a personal AI agent's limited evaluation capacity without overriding consumer interests.

**[Project site](https://miiikkee.github.io/agentchoice/)** · [One-page brief (PDF)](research/brief/one-pager.pdf) · [Full report, 8 pages (PDF)](research/brief/report.pdf) · [Report text (Markdown)](research/RESEARCH_MEMO.md)

## Findings

425 real model-driven simulation tasks (421 valid) across three experiments, using Claude Haiku 5.5 in a synthetic hotel market. A relevance floor excluded below-threshold paid offers and increased simulated paid selections from 7/75 to 10/75 in the controlled experiment, but consumer utility declined. Roughly 92% of excess regret relative to organic search came from within-pool decisions. A label-only diagnostic did not establish systematic sponsorship-label preference. These are exploratory findings, not evidence of actual sales, ROI or proven welfare gains.

## Reproduce the reported analysis

```bash
python3 audit.py
```

The audit uses only the Python standard library and the included exported CSVs. Full API logs for the 425 runs are not included. Original summary JSONs are provided for comparison. The sample counts are repeated LLM tasks, not 425 independent markets.

## Rerun the experiments

Use Python 3.12 or a compatible environment. Install Inspect AI and Anthropic, and configure `ANTHROPIC_API_KEY` privately. The exact package versions from the original local runs were not recorded in the provided artifacts. The runners use the working model ID and pricing configuration preserved from those experiments; review current model access and rates before running. Model outputs may vary across repeated calls and package/model versions.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r experiments/v2.3/requirements.txt
# Set ANTHROPIC_API_KEY in your environment (never commit credentials).
(cd experiments/v2.1 && python -m unittest -v && N=25 SEED=8100 RUN_ID=pilot25 bash run_pilot.sh && python analyze.py logs/pilot25)
(cd experiments/v2.2 && python -m unittest -v && N=25 SEED=8300 RUN_ID=controlled25 bash run_controlled.sh && python analyze_controlled.py logs/controlled25)
(cd experiments/v2.3 && python -m unittest -v && N=25 REPEATS=3 SEED=8300 RUN_ID=label25 bash run_counterfactual.sh && python analyze_counterfactual.py logs/label25)
```

Use fresh run IDs if rerunning. See each version's README for smoke tests and settings. The preserved directories contain historical experiment implementations rather than a production service.

## Repository layout

- `research/`: report text (Markdown), `brief/` HTML sources and PDFs, `archive/` earlier memo version
- `data/`: per-task exports and summaries for three experiments
- `experiments/v2.1/`: autonomous adoption and offline mechanism checks
- `experiments/v2.2/`: controlled consideration
- `experiments/v2.3/`: source-label counterfactual
- `audit.py`: independent descriptive analysis of the provided exports

Synthetic preferences, fixed relevance thresholds, simulated bids and a hand-designed utility function limit external validity. There was no real purchase or auction, and no advertiser willingness-to-pay measurement. AI-assisted implementation and writing; live experiments executed locally by the project author.
