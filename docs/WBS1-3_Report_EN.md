# MISS U’s | WBS 1–3 Research and Engineering Handoff

> Archived project document. The [assessment evidence index](../EVIDENCE.md) lists the public files and the integrated notebook. File paths quoted in the text refer to the original research workspace.

**Security Data Analysis · 1 December 2026 · Team review edition**  
Korean companion: [한국어 보고서](WBS1-3_Report_KO.md) · Reproduction guide

**Post-review follow-up (WBS 4).** The partial-label Top-K contract was subsequently corrected and the merged branch was independently replayed. See the [WBS 4 results and review](WBS4_Results_EN.md) and [operational protocol](WBS4_Protocol_EN.md). This report below preserves the original WBS 1–3 evidence and its then-current limitations.

## Executive summary

The team proposed an evaluation and selection framework for cloud security monitoring under different enterprise requirements. We therefore preserved the selected Ariel development baseline, reproduced the existing results, audited the implementation, demonstrated course methods within the development data, and transferred **95 frozen configurations** to labeled and operational cohorts. That creates a defensible research foundation for chronological investigation simulation in WBS 4.

The central evidence is a trade-off. In Ariel's labeled test, the selected five-minute LR captures all 14 positive windows at a 37-window budget. In BOTS, the same approach captures 0 of 2 confirmed positive windows at a 22-window budget, while a count baseline and full RF each capture both. On WitFoo unique events, frozen event LR flags 57.13% while RF flags 0.045%. The two external datasets have limited ground truth, so these results establish different evidence types and expose why deployment requirements, evidence coverage and investigation capacity must be evaluated together.

| Exit criterion | Result |
|---|---:|
| Historical Ariel configurations replayed | 95/95 |
| Historical thresholds agreeing within declared tolerance | 190/190 |
| Historical strict calibration alert counts agreeing | 186/190 |
| Historical metric cells agreeing | 4,269/4,275 |
| BOTS legacy runs, metric columns and saved model reloads | 42/42, 82/82, 18/18 |
| Historical regression checks | 42/42 |
| Actual-input parity and independent ranking checks | 58/58 and 285/285 |
| Audited reference calibration checks and test metric cells | 190/190 and 4,275/4,275 |

The technical scope of WBS 1–3 is complete. Team agreement on responsibilities and revised research scope remains pending. Interactive UI tests, a causal queue and workload simulation belong to WBS 4–5.

## 1. Decision records

Each decision was evaluated in relation to the research question, constraints, candidate approaches, measurable verification evidence and residual uncertainty.

| ID / question | Alternatives considered | Decision and rationale | Evidence / remaining limitation |
|---|---|---|---|
| D01 · What is the research contribution? | Maximize a model score; compare approaches under operating constraints | Retain baseline models and assess generalization, stability, evidence coverage and workload. The development set is too small for reliable model selection. | One positive window in original validation; scenarios correlated; WBS 4 is required for realistic costs. |
| D02 · What can qualify as an independent dataset? | Use provider dispositions as truth; discard external data; qualify each use | WitFoo supports operational transfer and data-quality evaluation. BOTS supports a confirmed-evidence case study. Ariel supports labeled metrics. | WitFoo has no independently verified attack labels; BOTS has two confirmed positives from one incident. |
| D03 · How should historical results be compared? | Use whatever library versions are installed; rebuild historical inputs and lock | Reconstruct the historical source/configuration, pinned environments and checksums; retain strict threshold semantics and report discrepancies. | 190/190 threshold matches, 186/190 strict alert count matches, 4,269/4,275 historical metric matches. |
| D04 · How should implementation fixes be validated? | Rewrite pipeline; targeted contract changes with parity checks | Correct six source modules, add regression fixtures and compare canonical events, windows, histories, scores and metrics before and after. | 42 executable tests and 58 actual checks passed; 14 original output-dependent tests remain outside executed scope. |
| D05 · How much optimization is justified? | Broad search, resampling and additional model variants; limited development-only demonstrations | Retain C=1 and seed 42. Demonstrate scaling, held-scenario folds, C sensitivity and seed sensitivity with no test-dependent selection. | D1 saw validation AP vary widely with C and held type; D2 showed alert instability. |
| D06 · How should an event/window comparison be fair? | Equal number of alerts; equal investigation work | Report member-level coverage and underlying occurrences; use equal analyst-time budgets in WBS 4. Preserve ungroupable event coverage. | A window can contain many events; containing a malicious event does not establish analyst discovery. |
| D07 · How should identical scores be handled? | Depend on input ordering; fixed rank with sensitivity interval | Use persisted label-free occurrence keys and report minimum, maximum and expected hits at the cutoff. | Ties and finite sample resolution remain visible; whole-archive Top-K is retrospective. |

## 2. WBS 1 — Freeze the evaluation question and qualify data

### 2.1 Dataset roles

| Cohort | Event occurrences | Verified positive events | Permissible inference |
|---|---:|---:|---|
| Ariel base | 16,495 | 0 (source labels) | Normal-reference development |
| Ariel TrainOn labeled | 4,216 | 541 | Development and validation |
| Ariel TestOn | 24,087 | 2,585 | Labeled retrospective comparison |
| BOTS v3 | 6,571 | 2 | Confirmed-evidence coverage, rank and workload in one incident |
| WitFoo qualified occurrences | 34,484 | Unknown | External alert burden, duplicates, ingest timing and distribution shift |
| WitFoo unique | 15,579 | Unknown | Deduplicated operational benchmark |

WitFoo supplied 577,643 CloudTrail-related rows. Of these, 543,159 had no original CloudTrail payload, leaving 34,484 scoreable records (5.97%). All compatible rows came from one organization. Provider automated benign dispositions are proxy metadata, not independent ground truth. Filling the missing payload with arbitrary event IDs/times would change the research population and input semantics. We retained only the qualified cohort and preserved occurrence and unique-ID views separately.

For BOTS the evidence breakdown is 2 confirmed, 644 related, 1 misconfiguration, 5,924 unknown and zero verified benign. Any AP, FPR or precision calculated by converting unknown to benign would give a misleading estimate. The binary-metric interface explicitly gates partial/unlabeled sources.

WitFoo raw parquet hash and exact source qualification are documented in WitFoo qualification. The three Ariel archives have locked SHA-256 values. Evaluation contract specifies the representative 5-minute windows, 1/15-minute sensitivity, seed 42, strict `score > threshold` and target workload 5% / verified benign FPR 1%.

## 3. WBS 2 — Reproduce, audit and test the implementation

### 3.1 Reproduction strategy

The historical results and active implementation use separate source snapshots. Historical Ariel replay used source commit `048cc99a89ff8150fba915cbe100019f3bead51a`, pinned Python 3.12.10 with NumPy 2.4.4, pandas 3.0.2, SciPy 1.17.1, scikit-learn 1.9.1 and joblib 1.6.0. BOTS legacy replay used Python 3.9.13 and the legacy pinned requirements. Source fingerprints and comparison results are retained with the experiment evidence.

| Comparison | Verification and interpretation |
|---|---|
| Historical Ariel vs replay | 95 configurations, 190 thresholds within rtol 1e-8 / atol 1e-10, 186 strict alert counts, 4,269/4,275 metric cells. Six metric differences and four alert-count differences are retained in evidence. Near-cutoff floating-point changes can affect strict comparisons. |
| Historical BOTS vs replay | 42 runs, all 82 compared metric columns and 18 reload decisions match. |
| Replayed reference vs audited source | 95 reference bundles pass input/encoder/score checks; all 190 thresholds and calibration alert counts and 4,275 test metric cells agree. This establishes compatibility on the reconstructed reference. |

These are two separate comparisons with distinct reference points. Numerical tolerance is not used to silently alter alert decisions. The strict decision convention is preserved. See historical replay summary, completion checks, and dense audit evidence.

### 3.2 Why each implementation change was necessary

| Module | Observed issue → solution | Verification |
|---|---|---|
| `behavior.py` | Overlapping semantic categories could select the wrong broad category. Correct precedence and isolate actor histories by dataset/stream. | Synthetic classification and cross-stream tests; zero changed classifications in the evaluated real cohorts. |
| `data.py` | Shared actor/time could merge independent histories; exact repeated records could be mistaken for conflicting data. Make the input/label contract explicit, distinguish event IDs and occurrences, and isolate window groups. | Real input, window and past-history parity checks; duplicate/label/stream fixtures. |
| `models.py` | Missing category and unseen category could be treated inconsistently between fit and transform. Align representation and retain distinct unknown category. | Missing/unseen fixtures and frozen fit encoder comparisons. |
| `metrics.py` | Ranking needed aligned finite 1-D scores and unique keys. Binary metrics needed label eligibility checks. | Rank/tie fixtures, partial-label guard and 285 independent score/rank reconstructions. |
| `investigation.py` | Looking up evidence by event ID could lose repeated occurrences. Use occurrence membership for evidence details. | Synthetic repeated-event coverage and actual output membership checks. |
| `monitor.py` | Invalid score shape could produce inconsistent export/UI payloads. Validate score vectors before export. | Synthetic failure cases and static HTML/CSV parity for four methods (22,431 occurrence links). |

The compatibility constraint was intentional. Changing all features and retraining would make it difficult to attribute whether differences arose from a bug fix, changed data, a new model or a new threshold. The audit fixed specific contracts while preserving the previously trained bundles. A later retraining study would need a new protocol and separate results.

These test totals describe the original evidence release. Current artifacts and browser checks use the integrated reproduction workflow; numerical reference differences are detailed in the [main report](final_report.md#12-numerical-reproducibility). The original evidence ledger retains its execution scope.

### 3.3 Course-method demonstration and repeated validation

| Diagnostic | Purpose and procedure | Decision |
|---|---|---|
| D0 (6 rows) | LR, RF and IF for event and window units; report fit and validation AP under existing training contract. | Preserve the selected baseline and report diagnostic gaps. |
| D1 (12 rows) | Original split plus three held-type folds; leakage-safe train-only scaling/encoding; LR C in {0.1, 1, 10}. | Original validation has one positive window and AP=1 at all three C values; held-type A AP is 0.3333 / 0.0026 / 0.0014. C=1 retained. |
| D2 (12 rows) | RF and IF seeds 11, 42, 101; compare validation AP and alert counts at own and seed-42 thresholds. | No best seed selection from tiny validation; report stability. IF AP 0.0270, 0.1429, 0.0286 and seed-42 threshold alerts 76, 52, 84. |

Course linkages from the previously reviewed syllabus materials:

| Course material and location | Application |
|---|---|
| `2_Data Analysis Process-1 (1).pdf`, pp. 3–5, 7–11, 13–14, 20–22; `2_simple EDA.ipynb`, cells 5–16 | Dataset qualification and missingness analysis |
| `4_Generalization_Overfitting_Underfitting.pdf`, pp. 3–5, 7 | Generalization gap and small validation limits |
| `7_Preprocessing_Scaling.pdf`, pp. 2, 4–6; `7_Preprocessing_Scaling.ipynb`, cells 7–8, 23–25 | Train-only scaling |
| `9_Linear Modeling_Logistic Regression.pdf`, pp. 4–6; corresponding notebook cells 5, 9–13, 18–21, 25 | LR and regularization |
| `13_Decision Tree_Ensemble_RandomForest.pdf`, pp. 4, 6–11; `18_Anomaly Detection (1).pdf`, pp. 4, 6–12, 14–18 | RF and IF comparisons |
| `12_Model Evaluations.pdf`, pp. 2, 4–11 | Confusion-matrix, recall, FPR, precision, AP and ranking |
| `16_Model Improvement_Cross Validation, Grid Search, and Pipeline.pdf`, pp. 3–4, 6–7, 9–16, 18; corresponding CV notebook cells 4, 9, 22, 24, 36, 40; Grid Search cells 22–23, 29; Pipeline cells 5, 12, 33, 39 | Restricted C comparison, whole-type folds and preprocessing isolation |

Oversampling and extensive grid search were considered. They could alter the class distribution or encourage selection on correlated positive samples; the project currently has only a few independent scenario blocks. The evidence supports retaining current configurations and treating repeatability as a diagnostic. Course results.

## 4. WBS 3 — Generalization, transfer and stability

### 4.1 Unfamiliar attack types (Ariel, event Top-5%)

Membership definitions matter. Archive exposure includes types present somewhere in TrainOn; actual positive-fit membership identifies types learned from positive training rows. For supervised models, the latter is the primary comparison. IF and simple baselines do not fit positive attack examples, so we record `no_positive_fit`.

| Model | Archive seen | Archive unseen | Positive fit seen | Positive fit unseen |
|---|---:|---:|---:|---:|
| LR | 654/675 (96.89%) | 86/1,910 (4.50%) | 533/552 (96.56%) | 207/2,033 (10.18%) |
| RF | 657/675 (97.33%) | 81/1,910 (4.24%) | 535/552 (96.92%) | 203/2,033 (9.99%) |

Window containment, event prioritization and scenario memberships have different denominators. The full window LR contains 2,473/2,585 positive event occurrences at Top-5%, but 112 of the total positive events could not be grouped into principal windows. The event LR finds 740/2,585, including 81 of these 112. For the 8 IAM/STS positives, full window LR contains 8 and event LR selects zero. These findings justify retaining an event path and evaluating the original IAM research focus as a subgroup. Containment is reported separately from the actual evidence an analyst reviews. Generalization summary.

### 4.2 BOTS — external confirmed evidence and workload

At the retrospective Top-5% window budget (22 reviewed leads):

| Approach | Confirmed positive windows contained | Confirmed ranks | Underlying occurrences |
|---|---:|---|---:|
| Count | 2/2 | 2, 13 | 3,203 |
| Full LR | 0/2 | 59, 63 | 1,078 |
| Full RF | 2/2 | 3, 4 | 1,454 |

Both positives belong to one known incident. These results support a concrete transfer case and illustrate the different cost of reviewing each lead. They cannot establish a population-level superiority claim or a false-positive rate. At the cutoff, the displayed hit counts are unchanged across tie permutations for these three methods. Granular tie bounds and evidence category counts are preserved in the aggregate evidence.

### 4.3 WitFoo — external operational workload

Frozen thresholds calibrated to the Ariel development workload target of 5%, applied without external fitting:

| Model / unit | WitFoo unique alerts | Observed alert fraction |
|---|---:|---:|
| Event LR | 8,900 / 15,579 | 57.13% |
| Event RF | 7 / 15,579 | 0.045% |
| Event IF | 9 / 15,579 | 0.058% |
| Window Count | 265 / 948 | 27.95% |
| Window Full LR | 127 / 948 | 13.40% |
| Window First RF | 284 / 948 | 29.96% |

Threshold transfer can dramatically change analyst burden. Ground truth is unavailable here, so every cell describes alert volume. Exact duplicates account for 18,905/34,484 (54.82%) occurrences. For the same full-window LR, occurrence-inclusive scoring flags 270/948 (28.48%) and deduplicated scoring flags 127/948 (13.40%). At the retrospective 48-window budget, count contains 7,874 underlying events, IF 2,260, LR 4,788 and RF 5,264. Equal lead count is a poor proxy for equal investigation capacity. Input-category drift and the score distribution should accompany workload results.

### 4.4 Threshold and ranking stability

The common protocol reports both fixed threshold targets and retrospective Top-K fractions. The 2,908 threshold/ranking rows, 789 partial-label/absolute-budget tie rows and 380 distribution rows document sample resolution, realized selection rate, score cutoffs, unknown input categories and sensitivity. A strict threshold can select fewer than the target due to ties. Prospective budget policies require a chronological queue; they cannot use the final archive's Top-K membership.

## 5. Research assessment and operational follow-up

| Review dimension | Judgment and evidence | Follow-through |
|---|---|---|
| Effectiveness | Pass for reproducibility, targeted audit and descriptive comparisons. All intended 95 configurations and four evaluation cohorts were covered. | Retain traceable aggregate outputs and lock. |
| Methodological rationality | Pass with limitations. Train/validation separation, frozen external transfer, proper label eligibility, preserved baselines and sensitivity analysis are appropriate. | Keep historical TestOn usage and scenario dependence explicit; no prospective holdout claim. |
| Optimization adequacy | Pass for course demonstration. One positive window and three held-type folds do not support a reliable optimum. | Preserve C=1; additional variants require independent evidence and a new protocol. |
| Reproducibility | Pass relative to reconstructed reference, with historical numerical deviations and a limited test suite stated above. | Regenerate bundles locally; verify inputs, records and environment. |
| Operational validity | Conditional; retrospective Top-K and completed-window modeling still use ex-post availability information. | Implement causal ingest-based eligibility, queue and evidence review in WBS 4. |
| Generalization claim | Conditional. Ariel labeled familiarity analyses, BOTS single incident and WitFoo unlabeled operational evaluation answer complementary questions. | If independently labeled data can be qualified, evaluate the frozen methods there. Avoid blocking WBS 4. |
| Production readiness | Pending. Arbitrary analyst review-time assumptions and no interactive validation. | Scenario sensitivity, standard UI and browser checks, and WBS 5 enterprise profiles. |

**Necessary operational contract amendments**

1. Process logs by observed ingestion time; for datasets without this field, label the event-time assumption. WitFoo unique-event first ingestion delay has median 7.30 minutes and P95 171.65 minutes. A nominal five-minute event-time window is not necessarily available five minutes later. The previous `max(window end, last observed ingest)` value is retrospective. Define a causal watermark/allowed lateness and explicit late-arrival policy before simulation.
2. Give each analyst a fixed time budget and chronologically maintained backlog. Count opening and reviewed-event costs, e.g. `t_open + t_event × reviewed events`, using a range of assumed cost parameters. Report queue waiting, review completion, unresolved backlog, latency and coverage at a fixed observation horizon. Keep right-censored observations visible.
3. Deduplicate only identities observed by decision time, retaining provenance and the first ingestion time. Exact duplicates and genuinely repeated operations require different accounting. Ensure online window identifiers depend on dataset, organization, stream, principal and boundaries consistently; the current retrospective compatibility IDs conditionally disambiguate collisions.
4. Evaluate event prioritization within selected windows using relevant evidence rank and recall at a review budget in labeled data; BOTS reports confirmed evidence only. Count actual reviewed occurrences and unique evidence. Retain the event path for ungroupable records.
5. Display a multi-criteria enterprise decision matrix: detection coverage, workload, latency, threshold stability, generalization, and unknown label eligibility. Compare simple baselines against ML; do not average incomparable raw model scores or rank candidates on unlabeled accuracy.

These revisions respond directly to the research project's operational contribution. In a small SOC with a fixed shift roster, a threshold producing 57% event alerts may overwhelm review capacity, while a low alert rate might omit relevant evidence. A large burst of duplicate collection can also change prioritization. The proposed simulation enables organizations to estimate these risks before deployment, and to compare feasible approaches under explicitly stated assumptions. The results should support human investigation and resource allocation, with trade-offs and uncertainty presented transparently.

## 6. Handoff and review checklist

| WBS | Status / team action |
|---|---|
| 1 | Evaluation scope, data qualification and protocol complete; confirm roles and scope with team/instructor. |
| 2 | Historical replay, targeted audit, frozen configuration and course demonstration complete; review six code changes and regression suite. |
| 3 | Aggregate evaluation and sensitivity exports complete; review the label eligibility and conclusions. |
| 4 | Pending: chronological queue, cost and evidence prioritization, ingest/late arrival policy, common evaluation horizons. |
| 5 | Pending: enterprise model selection dashboard and Streamlit, interactive validation and communication of contribution. |

Reviewers can start with reproduction instructions and evidence map, WBS status, audit decisions and verification totals. Reproducing the full experiment uses externally obtained source archives and local model files; the GitHub contribution contains code, exact aggregate evidence, manifests and documentation. No raw external payloads, notebook record dumps or binary trained models are included.
