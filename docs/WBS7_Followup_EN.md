# WBS 7 and additional operational research

> Archived project document. The [assessment evidence index](../EVIDENCE.md) lists the public files and the integrated notebook. File paths quoted in the text refer to the original research workspace.

## Decision summary

The WBS4 investigation framework and fixed scoring configurations support an extension focused on alert fatigue, interpretable ranking, course methods and measured student review effort. WBS7 does not promote a new benchmark winner. All TestOn evidence is exploratory.

| Workstream | Outcome | Remaining evidence |
|---|---|---|
| Independent labeled validation | Updated candidate review and eligibility decision | A fresh independently verified binary CloudTrail cohort remains unavailable |
| Risk-priority saturation | Causal relative urgency implemented and evaluated in nine matched replays | Operational impact on human decisions |
| Priority rationale | Frozen tier, relative percentile, prior reference count and explicitly designated critical service rationale in SOC review | Organization-specific severity validation |
| WBS7.1 | Exact linear SHAP decomposition for two frozen LR models, six illustrative grouped cases and exploratory familiarity aggregates | Independent scenario replication |
| WBS7.2 | Fixed Decision Tree and Gradient Boosting course demonstration, two units each | No model promotion; small validation sample |
| WBS7.3 | Participant study tool, two matched forms and paired analysis | Actual participant submissions |
| Portability | Isolated archive-only backend verification | Teammate computer and official updated UI interaction test |

## 1. Independent dataset qualification

Continue using the original eligibility criteria: independent environment, attributable labels, eligible CloudTrail fields, temporal provenance, redistributable license and sufficient independent scenarios. The renewed metadata search identified the following:

| Candidate | Assessment |
|---|---|
| Ariel Cloud Log Sampling | Already used in model development and evaluation; no independent holdout. |
| WitFoo Precinct6 | Source correlation engine produces proxy labels; workload only. |
| Ahmed et al., *Retrieval-Augmented Large Language Model for AWS Cloud Threat Detection and Modelling* (2026) | 200 sampled records with expert annotations. The availability statement requires reasonable request; raw inputs, coverage and independent scenario identities were not obtained. Candidate for later qualification, not an executed evaluation. |
| *Measuring Attack Observability in Cloud Telemetry Logs: A Cross-Platform Analysis*, Zenodo 19228517 | Public redacted cloud telemetry, CC BY 4.0 metadata. Event-level verified binary truth and independent benign denominator are not established in the record metadata. Not qualified for binary validation. |
| Synthetic cloud audit log and network-flow corpora | Generated or semantically mismatched inputs; unsuitable for a fresh real CloudTrail detection benchmark. |

Decision: retain WitFoo as unlabeled operational evidence and BOTS as a limited confirmed-evidence case. Do not use the candidate search to select or tune a model. No newly qualified independent labeled evaluation was performed.

Sources: [Ariel](https://github.com/ArielCyber/cloud_log_sampling), [WitFoo dataset documentation](https://huggingface.co/datasets/witfoo/precinct6-cybersecurity), [Ahmed et al., paper and availability statement](https://www.open-access.bcu.ac.uk/16916/1/TSP_CMC_77606.pdf), [Zenodo metadata](https://doi.org/10.5281/zenodo.19228517).

## 2. Relative urgency and policy saturation

The frozen calibration percentile can be saturated among admitted leads. The optional SOC display uses a midrank against the preceding 500 admitted leads, with a 100-lead reference warmup. Equal scores receive a midrank, and simultaneous arrivals share the strictly past reference. Warmup retains the frozen tier. Organization-designated critical services retain their explicit one-tier promotion in either mode. Frozen context remains visible when relative urgency is selected, allowing review of the original model score and the display rationale. Relative urgency is conditional on the admitted population and the selected admission policy. The reference is chronological, including previously observed admissions that may later be evicted or become redundant. It does not change the underlying investigation scheduler or the response workflow.

| Cohort, hybrid LR / rolling admission | Leads | Frozen High | Relative High | Relative reference available |
|---|---:|---:|---:|---:|
| Ariel | 1,133 | 1,031 (91.0%) | 204 (18.0%) | 91.2% |
| BOTS v3 | 438 | 438 (100%) | 124 (28.3%) | 77.2% |
| WitFoo unique | 435 | 435 (100%) | 116 (26.7%) | 77.0% |

Priority saturation comparison

All nine cohort/method/admission conditions were evaluated with both display policies. The admitted count, completed occurrence reviews, confirmed evidence coverage when available and modeled analyst minutes were identical within each pair. The relative policy improves visual differentiation in this replay; the experiment cannot establish improved detection, reduced analyst time or calibrated severity. The originally reported Ariel count of 1,033 has been corrected to 1,031 in the WBS5.5 report. See [aggregate results](../research/wbs7/evidence/urgency_comparison.csv).

## 3. WBS 7.1 — fixed-model explanations

The model files and development membership were checked against the frozen manifest. For a linear model, the exact interventional SHAP contribution on the decision log-odds scale is `phi_j = beta_j * (x_j - mean_fit_j)`; the base value is `intercept + beta @ mean_fit`. The background is the original fit partition, using the frozen encoder and scaling. Group sums are shown at the categorical-context and numeric-behavior level to support review; grouping can cancel contributions and does not estimate causal effects. The local model is not changed.

| Unit | Validation rows / positive | Mean absolute grouped contribution, categorical | Numeric | Max reconstruction error |
|---|---:|---:|---:|---:|
| Event LR | 5,191 / 4 | 2.5695 | 0.6876 | 1.07e-14 |
| Window LR | 1,415 / 1 | 0.3935 | 2.0181 | 3.55e-15 |

The already examined TestOn positive cohort is explained separately. Seen positives comprise 552 events across two scenario types, unseen positives 2,033 across eight. The grouped categorical contribution differs across these populations, including in the scenario-macro aggregation. This is consistent with the WBS4 observation that context varies with familiarity, while the explanations do not identify a unique causal reason for the generalization gap. No model selection or tuning uses these results. Groups · Illustrative reconstruction cases · Exploratory familiarity aggregates.

## 4. WBS 7.2 — bounded course exercise

Decision Tree and Gradient Boosting are fitted on the original development fit partition with balanced training weights, frozen encoded features, seed 42 and declared fixed settings. Only original development validation is scored for this comparison.

| Model | Event train AP | Event validation AP | Window train AP | Window validation AP |
|---|---:|---:|---:|---:|
| Decision Tree | .9065 | 1.0000 | .1818 | .03125 |
| Gradient Boosting | .9298 | 1.0000 | 1.0000 | 1.0000 |

There are four validation positive events and one window, so these AP values are extremely sensitive to the ranking of very few independent observations. They provide a course-method demonstration without justifying additional model selection. The established reference configurations remain unchanged. Optional clustering, resampling and covariance exercises were deferred in accordance with the comparison-led research scope. Evidence.

### 4.1 Project-specific novelty detection extension

To address scarcity of positive labels, two normal-only learning approaches were added as fixed diagnostic candidates. PCA reconstruction uses the mean squared residual from a linear representation with at most 20 components and fit-only scaling. Local Outlier Factor (LOF) estimates local density deviations, using novelty mode and scoring only unseen calibration and evaluation data. LOF has a fixed-seed reservoir of up to 4,096 normal training observations to bound compute cost; encoding and scaling are fitted on the entire normal training population.

Isolation Forest, Logistic Regression, and the existing simple event-rule/window-count baselines provide comparisons. The original development split and three complete held-scenario-block development folds were evaluated for both event and five-minute window units. Fit, calibration, and evaluation occurrences are disjoint, calibration contains only known normal observations, and each held scenario type is excluded from the supervised fit. The strict calibration threshold targets a 5% benign alert budget. Fixed Top-5% ranking and tie bounds provide an additional common-budget comparison. TestOn and external cohorts remain outside this model-development exercise.

The table reports an equally weighted mean across the three held development folds. Their positive event counts are 18, 519, and 4, while positive window counts are 1, 5, and 1. Top-5% recall refers to the ranking budget; FPR refers to applying the frozen benign-calibration threshold to each evaluation split.

| Unit | Method | Mean AP | Mean Top-5% recall | Mean FPR |
|---|---|---:|---:|---:|
| Event | Simple rule | .0941 | 0.0% | 0.53% |
| Event | Isolation Forest | .1268 | 2.5% | 5.07% |
| Event | LOF | .1335 | 11.4% | 7.08% |
| Event | PCA | .0905 | 4.7% | 7.54% |
| Event | Logistic Regression | .6595 | 57.9% | 9.83% |
| Window | Simple count | .8921 | 100% | 2.93% |
| Window | Isolation Forest | .2844 | 93.3% | 3.65% |
| Window | LOF | .0172 | 0.0% | 2.31% |
| Window | PCA | .1654 | 100% | 3.12% |
| Window | Logistic Regression | .5513 | 66.7% | 1.44% |

PCA's window-level ranking provides complementary evidence to normal-only IF, yet the simple count baseline also covers every positive window at the same ranking budget and achieves higher AP. LOF improves event-level ranking relative to IF in these folds with higher FPR. These findings reinforce the value of a simple baseline and evaluation under both review budget and threshold transfer conditions. The window results describe containment; actual reviewed malicious evidence requires the operational queue and evidence-level assessment. Given the limited number of held scenarios and positive windows, no candidate is promoted to the WBS4/5 representative operating configurations.

Two complete runs reproduced all 800 condition-level values other than host timings. The held-fold aggregate includes macro tie bounds. Both PCA and the simple count baseline retain 100% Top-5% window coverage under the tie bounds for the seven positive windows.

References: [scikit-learn LOF novelty example](https://scikit-learn.org/stable/auto_examples/neighbors/plot_lof_novelty_detection.html), [Principal Component Reconstruction Error](https://scholar.afit.edu/facpub/2113/). 40 diagnostic rows · [Held-fold aggregate](../research/wbs7/evidence/novelty_held_summary.csv).

## 5. WBS 7.3 — paired review study

The participant tool generates two local forms of 60 distinct reviewed records each, including six source-labeled positives per form sampled across the same three scenario types. It assigns chronological review versus fixed model rank review through four counterbalanced order/form assignments, hides evaluation labels and scenario labels, records unique opened records, flag/skip decisions and elapsed task time (maximum five minutes). Both conditions have access to the full sampled population. The organizer's answer key is stored separately and the collection page works offline. The evaluation computes paired participant-level differences in opened records, time, flagged confirmed evidence coverage and benign flags. The sample is deliberately balanced across forms and exploratory; it cannot estimate real SOC prevalence or workforce cost.

Forms generated from the local frozen Ariel export contain 54 negative and six positive records each. Actual browser checks exercise all four assignments, label separation, record inspection, flag/skip, early completion, automatic timeout, CSV export and evaluation. Their 480 exported rows and eight task summaries are explicitly synthetic functionality checks. Actual participant observations have not been collected. Distribute participant pages only to consenting teammates, assign anonymous slots 1–4 in rotation, retain a separate answer key and collect each participant CSV. Interpret eventual observations as a small usability pilot, alongside operational replay and separately from professional analyst measurements.

## 6. Reproduction and team handoff

See WBS7 README for local launch, study collection, and results reproduction. The archive-only layout is tested with the same pinned Python 3.12 numerical and Streamlit environment. It excludes local models and raw exports. A teammate's machine and real participant timing remain independent acceptance steps.
