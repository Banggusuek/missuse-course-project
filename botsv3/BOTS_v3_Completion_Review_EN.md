# BOTS v3 incident and model case study

> Archived project document. The [assessment evidence index](../EVIDENCE.md) lists the public files and the integrated notebook. File paths quoted in the text refer to the original research workspace.

Security Data Analysis · Team MISS U's

## Experiment design

```mermaid
flowchart TD
    A[6,571 prepared CloudTrail events] --> B[Event F0]
    A --> C[423 matched principal windows]
    C --> D[First-event snapshot F1]
    C --> E[Full-window F1]
    B --> F[B0 / B1 / Isolation Forest]
    D --> F
    E --> F
    F --> G[Retrospective / Prior-only]
    G --> H[Validation alert budget and tie-aware Top-K]
    H --> I[Confirmed evidence and paired window comparison]
```

### Detection methods and analysis units

| Model | Event F0 | Window / snapshot F1 |
|---|---|---|
| B0 | Smoothed rarity of training service/API combination frequencies | Raw API call count |
| B1 | Call rarity plus error-outcome rarity | Mean empirical rank of call volume and error rate |
| IF | Seven one-hot categorical features and error indicator | Call volume, error rate, API/service/region/origin/client diversity |

Event F0 scores one event at a time. Full-window F1 aggregates five minutes of behavior for an identifiable principal. Snapshot F1 computes the same seven features using only the first observed event of each identical window. Equal earliest timestamps are resolved by event ID, and both window scores are treated as available at window end.

B0 excludes errors from fitting and scoring. B1 combines frequency and outcome rarity at event level and volume/error percentiles at window level. One-hot encoding is fitted on training data, and a fixed Missing category handles missing categorical values. Numeric scaling and historical F2 features are not implemented in the present Isolation Forest experiments. F2 remains a candidate for an independent experiment based only on earlier observations.

### Retrospective and Prior-only protocols

Retrospective excludes the incident holdout and assigns non-incident records chronologically to training, validation, and background evaluation. Records after the incident may be used for training. Prior-only uses only records before the earliest incident-related time block for training and calibration, approximating a pre-incident model deployment.

| Split | Retrospective Event | Prior-only Event | Retrospective Window/Snapshot | Prior-only Window/Snapshot |
|---|---:|---:|---:|---:|
| Training | 4,115 | 272 | 287 | 9 |
| Validation | 892 | 70 | 61 | 8 |
| Incident evaluation | 690 | 690 | 4 | 4 |
| Background evaluation | 874 | 5,539 | 71 | 402 |
| Total evaluation | 1,564 | 6,229 | 75 | 406 |

Prior-only has only 342 events and 17 windows before the earliest incident block. Its interpretation is restricted to sensitivity analysis. Incident holdout records are excluded from all fitting and threshold selection.

### Validation alert budget and Top-K ties

For n validation records, the budget is floor(0.01n). Use the (budget+1)-th largest validation score as the cutoff and alert only when `score > threshold`. Excluding all cutoff ties guarantees that the realized validation alert count does not exceed the budget. For n<100, the budget is zero and resolution is explicitly flagged; this does not establish a statistically stable 1% threshold. The realized validation alert rate under the legacy inclusive `score >= quantile(0.99)` rule is retained as a diagnostic.

Top-K reports the canonical order, the minimum and maximum possible confirmed detections, and the expectation under uniform permutations of the cutoff tie group. With A positives strictly above the cutoff, T tied records including P positives, and S remaining slots, the minimum is A+max(0,S-(T-P)), maximum A+min(S,P), and expectation A+SP/T. This is a combinatorial expectation over tie order, rather than an estimated attack detection probability. Confirmed rank intervals are also retained.

## Observed results

IF values are medians across five seeds. B0 and B1 have single deterministic results.

| Protocol / unit | B0 confirmed detections / alerts | B1 confirmed detections / alerts | IF median detections / alerts |
|---|---:|---:|---:|
| Retrospective Event | 0/0 | 1/18 | 0/0 |
| Retrospective Window | 1/3 | 2/3 | 1/1 |
| Retrospective Snapshot | 0/0 | 0/0 | 0/0 |
| Prior-only Event | 0/0 | 2/687 | 0/0 |
| Prior-only Window | 2/29 | 2/19 | 2/26 |
| Prior-only Snapshot | 0/0 | 1/5 | 0/0 |

### Tie sensitivity and calibration diagnostics

Of 126 Top-K evaluations, 50 (39.7%) had different attainable minimum and maximum detections. For example, Retrospective Snapshot B0's top 5% contains four of 75 windows. Canonical ordering includes both confirmed windows, but all scores are tied. The attainable range is 0–2 detections and the uniform-tie expectation is approximately 0.107. Reporting only the canonical order could overstate this result.

| Validation unit | n | Integer 1% budget | Interpretation |
|---|---:|---:|---|
| Retrospective Event | 892 | 8 | Maximum realized alert rate ≈0.785% |
| Retrospective Window/Snapshot | 61 | 0 | Insufficient resolution |
| Prior-only Event | 70 | 0 | Insufficient resolution |
| Prior-only Window/Snapshot | 8 | 0 | Insufficient resolution |

All 42 runs respected the validation budget, but 35 had a zero budget due to limited sample size. The legacy inclusive quantile diagnostic reached 100% on newly added snapshot controls. Conservative cutoff exclusion guarantees the observed validation cap, while test distribution shift and statistical uncertainty remain. Prior-only Event B1 alerted on 687 of 6,229 evaluation records (11.03%). Fixed Top-K budgets and tie intervals are therefore reported alongside threshold-based alerts.

### Matched comparison of aggregation

Compare the same 75 (Retrospective) or 406 (Prior-only) windows. IF values are medians across five seeds.

| Protocol | First-event snapshot | Full window | Change |
|---|---:|---:|---:|
| Retrospective IF threshold detections | 0 | 1 | +1 |
| Retrospective IF top-5% expected detections | 1.027 | 2.000 | +0.973 |
| Prior-only IF threshold detections | 0 | 2 | +2 |
| Prior-only IF top-5% expected detections | 0.103 | 2.000 | +1.897 |

The matched window experiment indicates improved detection and ranking of confirmed evidence when multiple observations from the entire window are used. The deterministic first-event selection, correlated positive windows from one incident, and inherent F0/F1 feature differences limit interpretation. Broader effects require independent incidents and datasets.

### Research interpretation

- Retrospective full-window B1 detected both confirmed windows among three alerts. This motivates examining the competitiveness of simple statistical baselines and the contribution of error-rate features.
- Event IF detected no confirmed attacks at the fixed threshold under either protocol. Separate fixed-budget rankings and quantitative evaluation in Ariel are required.
- Prior-only has extremely small validation samples. Interpret its results as a limited sensitivity analysis.
- The two confirmed events represent one independent incident, with no verified benign events. Unknown alerts cannot establish false positives, so BOTS precision, FPR, AP, and ROC-AUC are not calculated.

## Reproduction and result files

Follow `README.md` to decompress the input CSV and run notebook 02. The Korean and English code cells are identical. Detailed execution generates model and ranking files, and representative IF uses seed 42.

| Result file (`results/model_training/`) | Content |
|---|---|
| metrics.csv | Results of 42 model runs |
| seed_aggregate.csv | Seed summaries |
| calibration_diagnostics.csv | Alert budget, validation resolution, and legacy comparison |
| topk_tie_sensitivity.csv | Exact tie bounds and expectations at top 1%, 5%, and 10% |
| matched_window_comparison.csv | Differences between full-window and single-event snapshot |
| run_manifest.json | Run configuration, threshold operator, and model hashes |

Source · https://github.com/ArielCyber/cloud_log_sampling

[Integrated Ariel comparison and transfer results](../docs/final_report.md).
