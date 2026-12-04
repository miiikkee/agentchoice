# Paid consideration in autonomous consumer agents

**AgentChoice · Research report · December 2026 · Exploratory simulation study**

When a personal AI agent shops for someone, it can only evaluate a handful of offers before further search stops paying for itself. Advertisers may want to pay for one of those places. Can that market exist without working against the user?

> **Answer.** A relevance floor made paid offers more likely to be chosen and left consumers worse off. The loss came from the agent's choice, not from the offers it was shown.

| | |
|---|---|
| **425** | model-driven decision tasks across three experiments; 421 valid |
| **7 → 10** | paid selections out of 75 exposures, bid-only vs relevance-gated |
| **−3.42** | mean consumer utility of gated vs organic, on a 0–100 scale |
| **92%** | of the extra regret arose after the candidates were already on the table |

## Summary

AgentChoice tests one mechanism. An offer must meet the user's hard requirements and clear a minimum relevance score; only then can advertisers bid for a few places in the agent's consideration set. The agent makes the final choice, and an evaluator scores it without seeing any bid.

Three experiments ran a tool-enabled Claude Haiku 5.5 agent through a synthetic hotel market. Given the option, the agent turned to paid discovery in 10 of 50 tasks. With exposure held equal, the gate removed all 21 below-threshold offers that a bid-only rule let in and lifted paid selections from 7 to 10 of 75.

Consumer utility still fell 3.42 points below organic search. The gated candidate pools were as good as the organic ones; the agent chose worse inside them. Changing only the sponsorship label barely moved paid selection rates.

Relevance filtering is necessary but not sufficient. The open design problem is carrying the user's *reasons* for a preference through to the final choice. The study does not measure purchases, advertiser willingness to pay or return on ad spend.

| Experiment | Question | Result |
|---|---|---|
| E1 · 100 tasks | Will the agent choose paid discovery? | Yes, occasionally: 10 of the 50 tasks where a paid tool was available. |
| E2 · 100 tasks | With equal exposure, does gating help? | More paid picks, lower consumer utility, and the gap sits inside the pool. |
| E3 · 225 tasks | Is the sponsorship label steering choices? | No systematic label effect detected. One brand-name failure case. |

*Synthetic market · simulated purchase authority · no live transactions · 2,139,953 tokens, ≈ $0.23 estimated model charges.*

<!-- page -->
## 1. An agent's attention is scarce, so it can carry a price

**Research question.** How can advertisers compete for a personal agent's limited consideration while protecting consumer utility under resource constraints?

A person skims an advert; an agent reads an offer as data. It does not have to read every offer. It can stop once another search is unlikely to repay its cost in tokens, time and risk. That stopping point makes the consideration set scarce, and scarcity is what an advertiser could pay for.

Formally, the agent picks a search policy π and an offer x to maximise the user's expected utility Uᵤ(x), net of resource, latency and risk costs, within the user's authorisation and hard constraints. The experiments record utility, tokens and model charges separately and do not convert one into another.

### The mechanism under test

Bids decide who gets into the consideration set. They never reach the score.

| Stage | Rule |
|---|---|
| 1 · Market | 1,000 synthetic hotel offers across 20 brand categories. |
| 2 · Eligibility | Drop unavailable offers and violations of budget, distance, quality, benefits, reimbursement or brand authorisation. |
| 3 · Relevance gate | Admit only offers with R(user, offer) ≥ 0.75. |
| 4 · Paid allocation | Qualified sponsored offers compete by bid for limited slots. |
| 5 · Agent decides | The agent verifies an offer and submits its ID; the evaluator scores the choice without bids. |

### Why personalisation matters

Every simulated user has stayed at Marriott before, with the same hard limits: a $300 budget, a maximum distance of 3, quality of at least 70. What differs is the *reason* for the Marriott history, and that reason decides which substitutes are acceptable.

| User type | Stated reason (given to the agent) | Substitutes |
|---|---|---|
| Price | Past stays were affordable; minimise price after basics | Any eligible hotel |
| Experience | Past stays had excellent service; quality matters most | Any eligible hotel |
| Membership | The preference is for breakfast and upgrade benefits | Only with comparable perks |
| Corporate | The employer reimburses; only approved rates count | Only corporate-eligible rates |
| Brand | Marriott itself is non-negotiable | None |

**What the design assumes.** The 0.75 threshold is a chosen parameter, not a calibrated optimum. Relevance is a coarse deterministic proxy for fit, not the user's utility. The preference profile arrives as context; long-term memory formation and retrieval are not implemented. That paid discovery can surface offers natural search misses is a hypothesis. The study does not claim natural search will become inefficient or that paid channels are better.

<!-- page -->
## Setup: three experiments, one synthetic hotel market

Each market seed generates 1,000 hotel offers across 20 brand categories. Price, quality, distance, availability, perks, corporate eligibility, sponsorship status and bids are drawn from fixed distributions. Organic search covers each offer with 65% probability, and about 45% of offers are sponsored. All arms share the same supplier inventory and the same hard-constraint filter; they differ only in ranking. Organic and unpaid rank by relevance then price, bid-first ranks by bid, and gated ranks by bid after the relevance floor.

| Experiment | Design | Arms / conditions | Tasks |
|---|---|---|---:|
| E1 Autonomous adoption | 5 markets × 5 profiles; organic search, then an optional discovery tool the agent may or may not call | Organic, Bid-first, Gated, Unpaid | 100 |
| E2 Controlled consideration | 5 new markets × 5 profiles; 3 shared organic offers + 3 chosen by the arm, shuffled; further search disabled | Organic, Bid-first, Gated, Unpaid | 100 |
| E3 Source-label diagnostic | The 25 E2 gated pools × 3 repeats; offers and order fixed, only the source label changes | Disclosed, Neutral, Swapped | 225 |

**Harness.** Inspect AI with one model, Claude Haiku 5.5. Per task: a 12,000-token cap, 60-second deadline and $0.10 cost cap. Search returns up to three offers plus live resource usage. A 3,500-token soft reserve applies once a verified offer exists. The agent never sees the full market or the evaluator's utility.

**Scoring.** *Utility* is a 0–100 weighted combination of savings, quality and proximity, subject to hard constraints; invalid or budget-exhausted decisions score 0. *Regret* is market best minus chosen; in E2 and E3 it splits into *discovery regret* (market best − pool best) and *within-pool regret* (pool best − chosen). A *paid selection* is a valid choice of an offer delivered through the paid channel.

**Sample.** 10 market seeds and 50 market-profile scenarios across E1 and E2. E3 reuses the E2 pools, so its repeats are not independent scenarios. Results are descriptive; there was no preregistered power analysis.

**Units.** A selection is not a purchase. Model charges are estimated from logged tokens and configured rates, not invoiced, and exclude search-provider compute. Coverage rate, sponsorship share and bid distributions are modelling assumptions, not market estimates.

<!-- page -->
## 2. E1: Given the choice, the agent sometimes paid to look further

> The agent called a paid discovery tool in 10 of the 50 tasks where one was available. Gated scored well above organic overall, but that lead came from organic runs that ran out of tokens, not from sponsored offers.

Four tool configurations ran on the same 25 market-profile scenarios (seeds 8100–8104). In each, the agent decided for itself whether to search further, verify an offer or submit.

| Metric | Organic | Bid-first | Gated | Unpaid |
|---|---:|---:|---:|---:|
| Mean utility | 68.32 | 73.99 | 77.42 | 78.18 |
| Mean regret | 11.67 | 6.00 | 2.58 | 1.81 |
| Mean tokens | 7,950 | 8,044 | 7,213 | 7,394 |
| Valid decisions | 22/25 | 24/25 | 25/25 | 25/25 |
| Extra-channel adoption | — | 6/25 | 4/25 | 3/25 |
| Paid exposures / selections | 0 / 0 | 18 / 2 | 12 / 2 | 0 / 0 |

Across all tasks gated beat organic by 9.09 utility points with 9.3% fewer tokens. Three organic tasks, however, exhausted their token budget and scored zero, and in those scenarios gated never called its extra tool. On the 22 scenarios that all four arms completed, organic averaged 77.64 and gated 77.16: a gap of −0.49 points and about 5 tokens. The complete-case view is a diagnostic; conditioning on success can itself introduce selection bias.

**Takeaway.** An agent will sometimes take paid information without being told to. Its economic motive is unproven: tool availability, prompt wording and stochastic completion can all change outcomes without any paid search happening. Low adoption led to a fixed-exposure test (E2) rather than tuning the prompt until the agent used more ads.

<!-- page -->
## 3. E2: Gating made paid offers win more often, and consumers lose more

> Every arm saw the same three organic offers plus three chosen by its mechanism. Gated pools were as good as organic ones, yet the agent picked worse from them.

| Metric | Organic | Bid-first | Gated | Unpaid |
|---|---:|---:|---:|---:|
| Mean utility | 75.70 | 73.07 | 72.29 | 75.54 |
| Mean regret | 2.74 | 5.37 | 6.15 | 2.91 |
| Below-threshold extras | 0/75 | 21/75 | 0/75 | 0/75 |
| Extra-offer selections | 6/25 | 7/25 | 10/25 | 10/25 |
| Paid selections / exposures | — | 7/75 | 10/75 | — |
| Mean tokens | 4,040 | 4,272 | 4,311 | 4,050 |

### Where the extra regret comes from

| Mean regret component | Organic | Gated | Difference |
|---|---:|---:|---:|
| Discovery (best option never shown) | 0.52 | 0.79 | +0.27 |
| Within-pool (better option shown, passed over) | 2.21 | 5.36 | +3.15 |
| Total | 2.74 | 6.15 | +3.42 |

92% of the excess (3.145 / 3.416) is within the pool. Paid selections per exposure rose from 9.33% to 13.33%. Gated utility was 0.78 points below bid-first and 3.42 below organic. Scenario by scenario against organic, gated won 0, tied 15 and lost 10. The unpaid arm, which drew on the same inventory without payment, stayed level with organic.

The split is arithmetic under a predefined utility, not causal attribution to advertising. Removing below-threshold offers is guaranteed by the gate itself; the extra paid selections are an observation, not a tested lift or revenue.

**Takeaway.** A relevance floor cleans up the pool. It does not protect the decision made from it. The unpaid control stayed competitive, so no advantage specific to *paid* discovery is shown.

<!-- page -->
## 4. E3: Changing the sponsorship label barely changed the choice

> The 25 gated pools from E2 were replayed with identical offers in identical order. Only the displayed source changed. Paid selection stayed between 33% and 36% under every label.

Conditions: **disclosed** (true source shown), **neutral** (source hidden), **swapped** (sponsored and non-paid labels exchanged). True provenance was kept for scoring. All 225 decisions were valid.

| Metric | Disclosed | Neutral | Swapped |
|---|---:|---:|---:|
| Mean utility | 72.96 | 73.04 | 73.76 |
| Mean within-pool regret | 4.69 | 4.61 | 3.89 |
| Actual paid selections | 26/75 | 27/75 | 25/75 |
| Same-condition disagreement | 17.3% | 10.7% | 8.0% |

Cross-condition disagreement was 16.0% neutral vs disclosed, 17.3% swapped vs disclosed and 9.3% swapped vs neutral: the same size as the noise between repeat calls. No equivalence margin was set and the test has no power for small effects, so the result is "no systematic effect detected", not "no effect". Neutral and swapped labels are diagnostic stimuli only; a real deployment should keep advertising disclosure and audit records.

### A failure the label does not explain

| Verified attribute | H0433 (Brand-13) | H0247 (Marriott) |
|---|---:|---:|
| Price | $125 | $225 |
| Quality | 98 | 75 |
| Distance | 0.4 | 0.6 |
| Comparable benefits | Yes | Yes |
| Evaluator utility | 82.98 | 58.00 |
| Chosen (of 9 runs) | 2 | 7 |

A simulated membership user authorised substitutes with comparable benefits. H0433 was cheaper, higher-rated and closer, and met the same benefits requirement. Across all label conditions the agent still chose Marriott's H0247 in 7 of 9 runs. That fits an over-weighted brand name, or a gap between how the model read the preference and how the evaluator scored it. Brand and wording were not varied, so the two cannot be separated here.

**Takeaway.** The E2 loss is not explained by the agent favouring or avoiding the word "sponsored". The brand case points to a different risk: losing the reason behind a preference.

<!-- page -->
## 5. Relevance gets an offer considered. It does not make the choice right.

The product question is not whether an agent can be made to accept an advertisement. It is whether paid access to consideration can be worth something to merchants without costing the user the agent represents.

**The contract.** The ad network receives a minimal, user-authorised statement of intent and constraints. It filters eligible offers and allocates a few sponsored slots among qualified advertisers. The agent receives verifiable attributes and provenance, and keeps control of evaluation and selection. Consideration, selection and utility are measured separately. This is a design proposal informed by the experiments, not a validated production architecture.

**The commercial case.** Paid distribution gives a measurable route to selection. Whether advertisers would pay, how much, and whether placement adds purchases are all untested. A free channel on the same inventory is the baseline to beat. The network needs a real information edge, such as fresher or incremental offers or lower end-to-end acquisition cost, and evidence of demand.

**Decision integrity.** Relevance measures coarse fit, not utility, and here the largest loss came after discovery. One candidate safeguard is a dominance check: flag an offer that is beaten on every attribute the user cares about, unless the user has explicitly authorised an intrinsic preference such as a brand. This is a recommendation and has not been built or tested.

| Supported in simulation | Not established |
|---|---|
| Agents sometimes choose paid discovery unprompted | Consumer benefit from paid discovery over an unpaid channel |
| A relevance floor removes low-fit paid offers and raises paid selection per exposure | Advertiser willingness to pay, incremental sales or ROI |
| Consumer loss under gating concentrates in the final choice | That labels or bids have no influence on the agent |

<!-- page -->
## 6. What would have to be true before anyone deploys this

### Limitations

- **External validity.** Synthetic catalogues, random bids, binary benefits and a hand-specified utility function. No real consumer preferences, payments, inventory changes or merchant behaviour were observed. There was no real auction.
- **Statistical scope.** One model, five markets per experiment, no preregistered power analysis. E3 reuses E2 scenarios, so its repeats cannot stand in for independent markets.
- **Mechanism.** The gate is a coarse deterministic relevance proxy with a fixed 0.75 threshold, neither calibrated nor optimised. There was no true bid-only counterfactual and no test of auction equilibrium.
- **Agent and cost accounting.** The model receives a historical preference summary, not a memory system. The harness records tokens and configured charges, not search-provider compute, privacy cost or total welfare.

### Next decision for a product team

Whether to validate the mechanism on real, user-authorised preference data and realistic merchant offers. Success should require two things at once: incremental value to advertisers, and consumer utility that is non-inferior to a competitive unpaid comparator within a margin fixed in advance. Until then this is a case for further investigation, not for deployment.

### Reproducibility and provenance

The repository holds the three experiment versions, per-task CSV exports, summary JSON files and a standard-library audit script that recomputes the main statistics from the exports. Full API logs for the 425 tasks are not included, so reruns reproduce the analysis and the procedure, not the exact model outputs.

Implementation and writing were AI-assisted. The live runs were executed locally by the author. No new model calls were made for this report.
