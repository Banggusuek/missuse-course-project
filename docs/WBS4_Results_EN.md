# WBS 4 operational research results

> Archived project document. The [assessment evidence index](../EVIDENCE.md) lists the public files and the integrated notebook. File paths quoted in the text refer to the original research workspace.

**MISS U’s · 1 December 2026 · exploratory operational evaluation**  
한국어 · [Protocol](WBS4_Protocol_EN.md)

## 1. Summary

WBS 4 evaluates eight frozen representative methods/baselines and two hybrids in **488 primary simulations and 288 review-cost/depth sensitivity simulations** on four cohorts. It measures completed evidence review and capacity-constrained backlog within common analyst-time horizons. The results are exploratory; an independent labeled validation benchmark remains unavailable.

## 2. Metric correction and reproduction

`topk()` requires reliable binary labels; `classification_topk()` additionally checks cohort eligibility. `confirmed_evidence_topk()` reports count, tie bounds and confirmed evidence coverage without classification precision/recall. BOTS callers use the confirmed-evidence contract. For four representative window methods, both paths agree with their respective WBS 1–3 outputs on actual data.

All 38 tracked source, script, config and test blobs matched the merged head `1d54037aca004c7101071bd8a93073be91df3ab0`. A fresh independent output directory was used to fit, freeze and score all 95 configurations with the pinned Python 3.12.10 numerical environment. All reload/decision checks and 285 independent rank reconstructions completed. The published comparison matches 4,269/4,275 cells; the audited WBS 1–3 reference matches **4,275/4,275**. All 190 fresh calibration thresholds, strict alert counts and cutoff tie counts also agree with the audited reference. The existing reproduction script returned an error at its final published-exactness comparison. The revised comparison explicitly distinguishes the audited acceptance reference from the original published comparison, preserves each discrepancy and retains the declared numerical tolerance.

These numerical counts describe the original WBS4 execution. The current replay has the inverse published/audited match pattern; see the [integrated numerical analysis](final_report.md#12-numerical-reproducibility) and current reproduction workflow. Original tables, hashes and model configurations remain frozen.

## 3. Evidence explaining transfer differences

| Event model | Actual positive-fit membership | Scenario types | Positive events | Micro coverage | Macro scenario coverage | Mean scenario unknown-row rate |
|---|---|---:|---:|---:|---:|---:|
| LR | Seen | 2 | 552 | 96.56% | 92.53% | 0% |
| LR | Unseen | 8 | 2,033 | 10.18% | 29.45% | 22.0% |
| RF | Seen | 2 | 552 | 96.92% | 98.41% | 0% |
| RF | Unseen | 8 | 2,033 | 9.99% | 29.45% | 22.0% |

At event Top-5%, minimum unseen-type coverage is zero for both models. Different micro and macro values reflect unequal within-type counts. Unseen input categories co-occur with the familiarity gap; this observational evidence does not identify a unique cause. Correlated malicious events within a scenario are not independent attacks; report scenario-level variation and denominators.

| Event LR category | Ariel unknown rate | BOTS unknown rate | WitFoo unique unknown rate |
|---|---:|---:|---:|
| API pair | 2.5% | 63.9% | 79.5% |
| Region | near zero | 83.6% | 70.9% |
| Service | 0% | 37.7% | 10.3% |

WitFoo unique API-pair total variation from fit is approximately 0.916. Existing frozen W5 IF ablations on the retrospective WitFoo cohort also have differing alert rates (full 33.86%, volume 19.41%, VDO 40.82%). Removing exact API from Event IF reduces unknown-row rate from 94.58% to 87.50%, with alert fraction remaining around 0.06%. Prior LR feature ablations on BOTS at retrospective Top-5% include full 0/2 and volume 2/2 confirmed evidence; only one incident is known. Together, the evidence motivates feature-shift and score-distribution analysis, without establishing a universal model winner.

## 4. Chronological evaluation example

Ariel standard capacity, two analysts, 30 seconds to open a lead, ten seconds per evidence review, 15-minute allowed lateness, cap of 20 reviewed events per lead. All methods have the same observation horizon and available analyst time.

| Method / policy | Completed positive reviews | Macro scenario coverage | Consumed analyst-minutes | Final pending | Queue wait P95 (min) |
|---|---:|---:|---:|---:|---:|
| Event LR / frozen | 1,272 | 53.5% | 1,706.85 | 2,002 | 605.90 |
| Event LR / rolling | 151 | 24.5% | 718.67 | 0 | 51.16 |
| Window LR / frozen | 137 | 15.5% | 191.83 | 0 | 2.24 |
| Hybrid LR / frozen | 1,296 | 66.9% | 1,817.85 | 1,949 | 605.71 |
| Hybrid LR / rolling | 263 | 39.5% | 844.00 | 0 | 66.20 |
| Hybrid LR / capacity | 549 | 38.5% | 2,398.17 | 0 | 171.32 |

Window containment and actual evidence discovery differ. Frozen Window LR reviews 137 positives at depth 20, 609 at depth 100, and 2,473 (95.67%) at unrestricted depth. Corresponding analyst-minutes are 191.83, 537.83 and 1,382.33. Unrestricted review has conditional positive latency P95 of 430.03 minutes. A retrospective 14/14 positive-window hit count is insufficient to infer actual investigation outcomes.

The frozen event-rule evidence order, compared with chronological order at identical cost, improves Window LR positive reviews from 133 to 137 and macro coverage from 12.5% to 15.5%; Hybrid LR from 1,293 to 1,296 and 63.9% to 66.9%. This modest change gives an operational comparison of ordering policies. Evidence importance and loss magnitude are not measured here.

For BOTS standard frozen, Window Count/LR/RF/IF each review 1/2 confirmed events, while Event LR/RF and Hybrid LR review 0/2. Event Rule reviews six events and finds 1/2. Interpret as a single-incident case.

## 5. External workload, lateness, duplicate sensitivity

WitFoo unique Event LR admits 8,900 leads with frozen thresholds and 388 with rolling thresholds; analyst-minutes change from 5,933.3 to 258.7 and queue wait P95 from 230.2 to 10.9 minutes. Event RF admits 7 vs 408. Rolling policies change workload but WitFoo provides no independent detection truth. On Ariel Hybrid, rolling decreases coverage relative to frozen while reducing backlog and workload.

| WitFoo unique (15,142 groupable events) | Timely members | Late members | Windows |
|---|---:|---:|---:|
| 0 min allowed lateness | 573 | 14,569 | 79 |
| 15 min | 13,227 | 1,915 | 643 |
| 60 min | 13,596 | 1,546 | 720 |

Longer allowance retains evidence while delaying eligibility. Peak hourly arrivals are 12,079 occurrence records versus 1,293 unique events. Ariel has only 20 active hours across a 1,106-hour span, demonstrating why mean utilization can obscure workload bursts and backlog. Report P95 wait and pending investigations alongside utilization.

## 6. Cost and enterprise decision requirements

For standard frozen Hybrid LR, reducing open cost from 30 to 15 seconds reduces final pending from 1,949 to 764; increasing to 60 seconds yields 2,814. Increasing review cost from ten to twenty seconds reduces reviewed positives from 1,296 to 965. Results depend materially on cost assumptions. Organization-specific measured values should supersede the illustrative scenarios when available.

`decision.py` evaluates user-defined minimum coverage and maximum backlog, queue wait and utilization, with explicit feasibility, infeasibility and insufficient-evidence status. For the illustrative balanced SOC requiring macro coverage 35% and wait P95 at most 60 minutes, Hybrid LR rolling meets coverage (39.5%) but not the wait requirement (66.20 minutes). Unlabeled external cohorts support operational feasibility only; detection requirements remain insufficiently evidenced. This matrix supports WBS 5's requirements-based selection, including interactive adjustment of capacity and costs.

## 7. Remaining evidence

- Independent labeled incidents are needed to assess detection generalization beyond these previously examined populations.
- Organization-specific observations are needed to replace assumed costs and staffing schedules with measured values.
