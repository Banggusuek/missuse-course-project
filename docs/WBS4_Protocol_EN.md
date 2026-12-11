# WBS 4 operational evaluation protocol

> Archived project document. The [assessment evidence index](../EVIDENCE.md) lists the public files and the integrated notebook. File paths quoted in the text refer to the original research workspace.

**MISS U’s · 1 December 2026 · exploratory follow-up evaluation**  
한국어 · [Prior report](WBS1-3_Report_EN.md)

## 1. Objective and evidence requirements

Preserve the 95 existing frozen configurations and their evidence. The original validation has one positive window, so LR is a reference configuration. Compare representative supervised, unsupervised and simple methods, including event/window combinations, under equal available analyst time. Ariel TestOn was already examined; subsequent results are exploratory. BOTS supports confirmed evidence from one incident, and unlabeled WitFoo supports workload evaluation.

| Topic | Evaluation contract |
|---|---|
| Partial-label Top-K | Common hit/tie ranking; `classification_topk` requires reliable binary truth and eligible cohorts; `confirmed_evidence_topk` reports confirmed coverage separately for BOTS. |
| Statistical robustness | Report scenario-level detection, macro and minimum coverage along with event micro coverage. Correlated events do not establish additional independent incidents. |
| Independent validation | Require independent environment, attributable labels and temporal provenance; otherwise limit the analysis to supported workload or confirmed-evidence claims. |
| Reproduction | Verify source and input fingerprints, run the 95-configuration protocol in a fresh output directory, and retain comparison results and unresolved numerical differences. |
| Transfer explanation | Compare training/evaluation categorical total variation, unknown categories, numerical distributions, missingness, score distribution and frozen thresholds. Examine existing IF ablations, type-specific scores and coverage; interpretations are observational. |

## 2. Frozen operational contract

`configs/wbs4.json` specifies the representative Event rule/LR/RF/IF, five-minute Window count/LR/RF/IF, and two hybrid methods (`H_rule_count`, `H_LR`). Eight frozen model bundles are hash-verified against the WBS 1–3 manifest. No external models are fitted. Window evidence order compares a chronological order with the frozen event rule score. Both hybrids combine their respective event and window leads within a single analyst capacity.

1. Preserve each occurrence key. Ariel and BOTS assume instantaneous log availability because an observed ingest time is unavailable. WitFoo uses the source ingest timestamp. Evaluate first-arrival unique IDs and occurrence-inclusive data separately within the qualified environment/stream.
2. Close a 5-minute event-time window at its end plus predeclared allowed lateness (15 minutes by default; 0 and 60 sensitivity). Only timely arrivals contribute to the score. Late evidence cannot modify a closed window; event and hybrid event paths can still process it. Window-only missing late and ungroupable members remain in the coverage denominator.
3. Scores are evaluated using frozen development calibration CDF percentiles for queue priority. Higher percentile, earlier available time and stable label-free lead key determine priority. The two hybrid score scales are calibrated separately. Same-time arrival batches use only strictly earlier score history.
4. Admission is chronological by availability. Analysts nonpreemptively open the highest-priority waiting lead and review evidence sequentially. Opening and each reviewed event consume time. Up to 20 actual evidence reviews per lead are allowed; already reviewed or concurrently reserved occurrence keys are skipped. Only completed relevant evidence reviews count as discovery.
5. Common observation horizon starts at first ingest and ends 185 minutes after final ingest (maximum 60-minute lateness, 5-minute window and 120-minute drain). The last-arrival time is used only to set the observation endpoint, never by queue decisions. In-progress and pending work are censored and counted. Continuously available analyst slots are an explicit scenario assumption.

| Admission | Definition |
|---|---|
| Frozen | Existing strict workload threshold calibrated on Ariel development data. |
| Rolling | Per-method score history of the previous 500 available scores; warm-up 100; 5% target with the frozen fallback. Equal-time batch scores are excluded from their own calibration. |
| Capacity | Admit incoming candidates to a bounded priority backlog; evict the lowest-priority pending leads when estimated pending work exceeds two hours of total analyst capacity. Active work is nonpreemptive. Estimate the opening cost plus capped review cost; actual work accounts for overlaps. |

| Profile | Analyst slots | Opening seconds | Seconds / reviewed event |
|---|---:|---:|---:|
| Constrained | 1 | 30 | 20 |
| Standard | 2 | 30 | 10 |
| Expanded | 4 | 15 | 5 |

Costs are assumptions, not measured SOC performance. Compare equal cohort/horizon/capacity/cost settings and report available and actual analyst-minutes, utilization, waiting time, peak backlog, incomplete/evicted leads and completed evidence reviews. For labeled evidence, decompose discovery latency into availability, queue wait and review elapsed time. Report conditional latency with coverage and censoring.

A supplemental exploratory sensitivity examines 100-event and unrestricted review depth, one-factor opening costs of 15/60 seconds and review costs of 5/20 seconds under standard capacity. Arrival bursts and frozen calibration-CDF saturation are also recorded.

## 3. Execution and deliverables

| WBS | Task | Exit criterion |
|---|---|---|
| 4.0 | Metric eligibility and frozen-reference replay | Label eligibility tests and actual reproduction status |
| 4.1 | Representative models and transfer diagnostics | Fit membership, feature/score drift, existing ablations |
| 4.2 | Causal availability/queue | Future invariance, late-event, batch, overlap and unfinished-work tests |
| 4.3 | Capacity and cost scenarios | Available versus actual analyst time |
| 4.4 | Event/Window/hybrid and within-window evidence ranking | Completed evidence coverage and cost |
| 4.5 | Frozen/rolling/capacity admission | Chronological comparison within common settings |
| 4.6 | Scenario-level and operational sensitivity | Lateness, occurrence/unique, macro coverage and variability |
| 4.7 | Enterprise requirements | Explicit coverage/workload/wait constraints and unavailable-evidence status |

Run `scripts/run_wbs4.py` and `scripts/analyze_wbs4.py` with the local frozen artifacts. The resulting aggregate tables and manifests support the WBS 5 requirements-based selection UI. Team adjustments after examining outcomes should be versioned in a new exploratory protocol.
