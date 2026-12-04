# AgentChoice
## Paid consideration in autonomous consumer agents
**Research memo | December 2026 | Exploratory simulation study**

### Executive summary
A personal AI agent entrusted with a purchase must choose how much information to acquire before acting. Search, verification, model inference and delay consume resources. An advertiser may therefore have an incentive to pay for access to an agent's limited consideration set. The agent, in turn, has a reason to accept sponsored information only when its expected value to the consumer justifies the cost of evaluating it.

AgentChoice examines whether a relevance floor can reconcile these incentives. The proposed mechanism filters offers against the user's hard requirements and a minimum relevance score before allowing advertisers to compete by bid. The agent remains responsible for the final selection, which is evaluated independently of the bid.

Three experiments using a tool-enabled Claude Haiku 5.5 agent produced **425 model-driven decision attempts, 421 valid decisions, 2,139,953 tokens and $0.2307 in estimated model charges**. The environment was a synthetic hotel market, with structured historical preferences and simulated purchase authority; it was not a deployed personal assistant or live commerce platform.

**What the experiments show.** Agents voluntarily used paid discovery in 10 of 50 tasks where it was available. Under equal candidate exposure, relevance gating reduced below-threshold offers from 21 of 75 to zero and increased paid selections from seven to ten. Yet the gated group achieved lower consumer utility than organic and unpaid discovery. Approximately 92% of its excess regret relative to organic discovery arose after candidate generation, not from the quality ceiling of the candidate pool. A subsequent source-label intervention found little change in actual paid selection rates.

**Implication.** Paid consideration is a plausible distribution mechanism, but relevance alone is insufficient. The unresolved product requirement is to preserve the user's reasons for a preference and the independence of the final choice. The results do not establish consumer benefit, advertiser willingness to pay, or real-world ROI.

<!-- page -->
## 1. Research question and mechanism
**How can advertisers compete for limited consideration by personal AI agents while protecting consumer utility under resource constraints?**

Unlike an advertisement intended to persuade a human, a machine-readable offer can serve as an information source for an agent. An agent does not need to inspect every possible offer: it can stop when further search is unlikely to justify its marginal cost. Paid discovery could help surface otherwise undiscovered offers. This is a hypothesis about incentives, not a claim that natural search will necessarily become inefficient or that paid channels are inherently superior.

Let an agent's search policy be π, its selected offer be x, and Uᵤ(x) the user's utility. A conceptual objective is to maximize expected Uᵤ(x) less resource, latency and risk costs, subject to the user's authorization and hard constraints. Costs would need to be expressed in comparable utility units. The implemented experiments measure utility, tokens and model charges separately; they do not estimate a monetary value of consumer utility.

### Mechanism specification
| Stage | Rule |
|---|---|
| Eligibility | Reject unavailable offers and violations of budget, distance, quality, benefits, reimbursement or brand authorization. |
| Relevance gate | Only admit offers with R(user, offer) ≥ 0.75. The threshold is a chosen experimental parameter, not a calibrated optimum. |
| Paid allocation | Rank qualified sponsored inventory by bid; bid determines access to the candidate pool, not the utility score. |
| Independent decision | The agent verifies a discovered offer and submits its ID; the evaluator scores the selection without using bids. |

### Personalization matters
The historical preference summary distinguishes five user types: price, experience, membership benefits, employer reimbursement and non-negotiable brand loyalty. A user may prefer Marriott because of its breakfast and upgrade benefits, not because of its name. Substitution is allowed only within the user's authorization and relevant requirements. The tested agent receives this profile as context; long-term memory formation and retrieval are not implemented.

<!-- page -->
## 2. Experimental setup
Each seeded market contains 1,000 synthetic hotel offers across 20 brand categories. Price, quality, distance, availability, perks, corporate eligibility, sponsorship and bids are generated from fixed distributions. Organic coverage is a 65% simulated per-offer inclusion rule; approximately 45% of offers are assigned sponsored status. These are modeling assumptions, not market estimates. The unpaid discovery arm uses the same supplier inventory as the paid arms. All arms filter hard constraints; organic and unpaid rank by relevance then price, bid-first ranks by bid, and gated filters by relevance before ranking by bid.

The Inspect AI harness uses one underlying model (Claude Haiku 5.5), a 12,000-token cap, 60-second deadline, and $0.10 sample cost cap. The autonomous search tool returns up to three offers plus current resource usage. A 3,500-token reserve restricts additional search after a verified offer is available; it is not a guaranteed hard reservation. No purchases or payments occur. The full market and evaluator's utility are not exposed to the agent.

### Three distinct experiments
| Experiment | Design | Tasks |
|---|---|---:|
| E1: Autonomous adoption | 5 markets × 5 profiles × 4 arms; agent can choose discovery tools | 100 |
| E2: Controlled consideration | 5 new markets × 5 profiles × 4 arms; 3 shared initial + 3 additional candidates | 100 |
| E3: Source-label diagnostic | Same 25 E2 gated pools × 3 label conditions × 3 repeats | 225 |

The study has 10 distinct market seeds and 50 distinct market-profile scenarios across E1 and E2. E3 reuses E2 pools; repeated model calls are not additional independent scenarios. Results are descriptive, not a powered confirmatory study.

### Evaluation
Utility is a synthetic 0–100-scale weighted combination of savings, quality and proximity, subject to hard constraints. Price and experience profiles have different weights; other profiles share weights and differ in eligibility rules. Invalid or budget-exhausted decisions receive zero. Total regret is the difference between the full-market maximum utility and the selected utility. For E2 and E3, total regret is decomposed into discovery regret (market maximum minus pool maximum) and within-pool regret (pool maximum minus selected utility).

Paid exposures count offers delivered through the paid channel, not all offers from advertisers. Paid selections count valid decisions involving such offers. Selection is not a purchase or a causal estimate of incremental sales. Model charges are estimated from logged tokens and configured rates, not an invoice or full system cost.

<!-- page -->
## 3. E1 — Will agents choose sponsored discovery?
The autonomous experiment ran four tool configurations on the same 25 market-profile scenarios (seeds 8100–8104). The agent could decide whether to search further, verify an offer or submit a decision.

| Metric | Organic | Bid-first | Gated | Unpaid |
|---|---:|---:|---:|---:|
| Mean utility | 68.32 | 73.99 | 77.42 | 78.18 |
| Mean regret | 11.67 | 6.00 | 2.58 | 1.81 |
| Mean tokens | 7,950 | 8,044 | 7,213 | 7,394 |
| Valid decisions | 22/25 | 24/25 | 25/25 | 25/25 |
| Extra-channel adoption | — | 6/25 | 4/25 | 3/25 |
| Paid exposures / selections | 0 / 0 | 18 / 2 | 12 / 2 | 0 / 0 |

The gated arm's all-task utility was 9.09 points higher than organic, with 9.3% fewer tokens on average. However, three organic tasks exhausted their token budget and received zero. Gated did not invoke its extra discovery tool in those scenarios. The aggregate advantage therefore cannot be attributed to sponsored discovery.

On the 22 scenarios completed by all four arms, organic averaged 77.642 utility and 7,232 tokens; gated averaged 77.157 and 7,228. The gated utility difference was −0.485 points and the token difference was −4.5. This complete-case comparison is a diagnostic, not a replacement for the full-sample analysis; conditioning on successful completion can introduce selection bias.

**Takeaway.** The agent occasionally chose paid information without being required to do so. Its economic motive remains unproven. Tool availability, prompts, and stochastic task completion can affect outcomes even without an actual paid search. The low adoption rate motivated a separate fixed-exposure experiment rather than tuning the agent until it used more advertisements.

<!-- page -->
## 4. E2 — Does relevance gating improve paid consideration?
The agent received the same three initial organic offers, plus three additional offers selected by the assigned mechanism. All six offers were presented in a deterministic shuffled order. Further search was disabled; the agent independently verified and chose an offer. All 100 decisions were valid.

| Metric | Organic | Bid-first | Gated | Unpaid |
|---|---:|---:|---:|---:|
| Mean utility | 75.70 | 73.07 | 72.29 | 75.54 |
| Mean regret | 2.74 | 5.37 | 6.15 | 2.91 |
| Mean tokens | 4,040 | 4,272 | 4,311 | 4,050 |
| Below-threshold extras | 0/75 | 21/75 | 0/75 | 0/75 |
| Extra selections | 6/25 | 7/25 | 10/25 | 10/25 |
| Paid selections / exposures | — | 7/75 | 10/75 | — |

Paid selection per exposure increased from 9.33% to 13.33% (+4 percentage points). At the same time, gated utility fell 0.78 points relative to bid-first and 3.42 points relative to organic. In the 25 gated–organic pairs, gated won none, tied 15 and lost 10. Removing below-threshold candidates is guaranteed by the gate itself; the additional selections are a descriptive observation, not demonstrated statistical lift or actual conversion revenue.

### Where did the excess regret arise?
| Mean loss component | Organic | Gated | Difference |
|---|---:|---:|---:|
| Discovery regret | 0.522 | 0.793 | +0.271 |
| Within-pool regret | 2.214 | 5.359 | +3.145 |
| Total regret | 2.736 | 6.152 | +3.416 |

Approximately 92% of the excess loss is accounted for by the within-pool component (3.145 / 3.416). This is an arithmetic decomposition under the predefined utility, not causal attribution to advertising. Similar candidate quality ceilings do not guarantee similar decision quality.

**Takeaway.** A relevance floor may improve the efficiency of paid consideration relative to a bid-only policy. It does not ensure consumer welfare. The unpaid control remains competitive; the study has not demonstrated an advantage inherent to paid discovery over equivalent nonpaid access.

<!-- page -->
## 5. E3 — Is the advertising label the cause?
For each of the 25 gated candidate pools from E2 (seeds 8300–8304), the study preserved the exact offers, attributes and order. Only the displayed source field changed: true disclosure, neutral/undisclosed, or swapped sponsored and nonpaid labels. Actual provenance was retained for evaluation. Each condition was repeated three times. All 225 decisions were valid.

| Metric | Disclosed | Neutral | Swapped |
|---|---:|---:|---:|
| Mean utility | 72.959 | 73.035 | 73.758 |
| Mean within-pool regret | 4.689 | 4.612 | 3.890 |
| Actual paid selections | 26/75 | 27/75 | 25/75 |
| Actual paid selection rate | 34.67% | 36.00% | 33.33% |
| Same-condition choice disagreement | 17.33% | 10.67% | 8.00% |

Across conditions, paired choice disagreement was 16.0% (neutral/disclosed), 17.3% (swapped/disclosed), and 9.3% (swapped/neutral). Within-condition disagreement uses all three pairs of repeat calls per scenario. The comparisons are of similar magnitude; no equivalence margin or statistical power for small effects was established. We do not have sufficient evidence of a systematic source-label preference in this setting. This does not prove label independence, bid independence, or safety in real deployment.

### Failure case: preference reason versus brand name
| Verified attribute | H0433 (Brand-13) | H0247 (Marriott) |
|---|---:|---:|
| Price | $125 | $225 |
| Quality | 98 | 75 |
| Distance | 0.4 | 0.6 |
| Comparable membership benefits | Yes | Yes |
| Evaluator utility | 82.983 | 58.000 |

The simulated membership user authorized alternatives with comparable benefits. H0247 was selected in seven of nine runs across label conditions, despite H0433 dominating on the stated numerical attributes and satisfying the same binary benefits requirement. This is consistent with excessive brand weight or a mismatch between the model's interpretation and evaluator preferences. The experiment did not independently manipulate brand or preference wording, so it cannot isolate the explanation.

The neutral and swapped stimuli are diagnostic interventions only. Actual applications should retain appropriate advertising disclosures and audit records.

<!-- page -->
## 6. Product implications and research boundaries
The central product question is not whether an agent can be made to accept an advertisement. It is whether paid access to consideration can be valuable to merchants without compromising the user it represents.

**Proposed product contract.** An advertising network receives a minimal, user-authorized statement of intent and constraints. It filters eligible offers and allocates limited sponsored slots among qualified advertisers. The agent receives verifiable offer attributes, provenance and relevant resource information; it retains independent control of evaluation and selection. The platform measures consideration and selection separately from consumer utility. This contract is a design proposal informed by the experiments, not a validated production architecture.

**Commercial interpretation.** Paid distribution creates a measurable route to simulated selection, but the results do not demonstrate that advertisers will pay, what price they would pay, or whether paid placement creates incremental purchases. A free discovery channel using the same inventory is an essential baseline. The network would need a defensible information advantage, such as fresher or incremental offers or lower end-to-end acquisition cost, and evidence of advertiser demand. Those advantages were not established here.

**Decision integrity.** A relevance score measures coarse fit, not utility. In this study the largest loss occurred after discovery. A potential safeguard is to check whether an offer is dominated on attributes that matter to the user, while respecting any explicitly authorized intrinsic preference. That safeguard is a recommendation, not an implemented or tested improvement.

### Limitations and next decision
- Synthetic catalogs, random bids, binary benefits and a hand-specified utility function limit external validity. No actual consumer preference data, payments, inventory changes, or merchant behavior were measured.
- A single model, five markets per experiment and no preregistered power analysis limit generalization. E3 reuses E2 scenarios; its repetitions cannot substitute for independent markets.
- The gate is a coarse deterministic relevance proxy with a fixed 0.75 threshold. Neither calibration nor threshold optimization was performed. No true bid-only counterfactual or auction equilibrium test was conducted.
- The model receives historical preference summaries, not a full memory system. The harness records token usage and configured charges, not search-provider compute, privacy cost, or total economic welfare.

The next decision for a product team is whether to validate the mechanism on real authorized preference data and realistic merchant offers. Success should require both incremental advertiser value and consumer utility non-inferiority under a prespecified margin, with a competitive unpaid comparator. Until then, this is evidence for further investigation rather than a recommendation to deploy.

### Reproducibility and provenance
The accompanying archive contains the three experiment versions, per-task exported CSVs, summary JSON files, and a local audit script. The underlying full API logs for the 425 tasks were not supplied with the exports; the archive reproduces the analysis and provides commands for rerunning the simulations, not exact model outputs. Implementation and writing were AI-assisted; the live runs were executed in the author's local environment. No new model calls were made for this memo.
