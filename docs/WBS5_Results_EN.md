# WBS 5 enterprise decision workbench — implementation and verification

> Archived project document. The [assessment evidence index](../EVIDENCE.md) lists the public files and the integrated notebook. File paths quoted in the text refer to the original research workspace.

**MISS U’s · Security Data Analysis · 1 December 2026**  
한국어 · Launch and reproduce

## 1. Objective

Translate the WBS 4 operational evaluation into an interactive enterprise decision workbench. The Streamlit interface uses frozen approach scores and verified aggregate evidence, while displaying data eligibility and uncertainty. The 95 historical configurations remain research evidence and the ten representative approaches support the operational comparison.

## 2. Deliverables

| WBS | Task | Deliverable |
|---|---|---|
| 5.1 | Seven-dimensional decision matrix and social contribution | 488-row `decision_matrix.csv`, `dimension_map.csv`, enterprise evaluation, social impact |
| 5.2 | Course, literature and case mapping | [14 PDF page positions and sample notebook cells](WBS5_Course_Mapping.md), literature and business case matrix |
| 5.3 | Interactive Streamlit workbench | `app.py`, `requirements-app.txt`, frozen-lead export, common CLI, queue trace and evidence inspector, launch guide |
| 5.4 | Data, engine, CLI and UI verification | WBS4 matching results, CLI parity, synthetic and actual-data fixtures, Streamlit AppTest |

## 3. Implementation

**Overview / compare.** Select cohort, capacity profile, allowed lateness, evidence order and admission policy. Inspect comparable results, evidence population and confirmed coverage, costs, delays, unfinished work and matched simple-baseline deltas, plus supporting score/feature drift and retrospective ranking. Distinguish labeled Ariel, BOTS confirmed evidence and unlabeled WitFoo.

**Queue simulator.** Reuse the WBS4 chronological scheduler with locally exported frozen leads. Adjust analyst slots, opening and event review costs, review depth, backlog hours, rolling target and FIFO versus frozen-percentile priority. Lateness and window ordering are fixed in each locally prepared export because altered closure rules require frozen rescoring. Synthetic fixture results are demonstration-only.

**Evidence inspector.** Inspect chronological admission, eviction, start and completion traces, and join completed occurrence keys to lead reference, ingestion, waiting, completion and review cost. The scheduler does not receive evaluation labels. Completed relevant evidence counts as discovery; a member is not reviewed twice. Local exports keep only the required replay metadata and are not committed.

**Enterprise decision.** Compare each approach against explicit minimum confirmed-evidence, scenario macro and common unfamiliar-type coverage, plus maximum backlog, queue wait and utilization. Known met, violated and unavailable requirements are displayed. The common unfamiliar-type grouping uses the reference LR positive-fit set as a shared population; the WBS3 actual-fit familiarity table remains a separate model-specific measure. Users can save custom local simulations and compare those with matched conditions.

## 4. Verification evidence

| Check | Outcome |
|---|---:|
| Verified WBS4 operational + sensitivity rows | 488 + 288 |
| Seven-dimensional decision matrix | 488 rows |
| Direct vs GitHub aggregate-archive layout | 12 DataFrames agree |
| Actual Ariel and WitFoo frozen-lead exports | 24,087 / 15,579 events |
| Actual replay vs WBS4 operational rows | 24/24 cases agree |
| Independent CLI vs shared engine | 37 summary fields and completed review order agree |
| New backend tests | 7/7 pass |
| Static Streamlit view execution | Five views complete in bare mode |
| Official Streamlit interaction tests | 3/3 pass |
| Scoped old and new regression | 60 pass; 14 prior artifact-dependent and 3 UI checks are separately scoped |

The original WBS5 checks exercised evidence availability, duplicate/unfinished reviews, FIFO/priority order, zero-review output, partial labels, matched baselines and unavailable decision criteria. The counts above describe that archived execution. Use the integrated workflow for current UI/browser verification and [numerical analysis](final_report.md#12-numerical-reproducibility) for archival versus same-run parity.

## 5. Contribution and follow-through

The workbench integrates cross-environment generalization, unfamiliar types, threshold stability, coverage and delays, analyst workload, evidence prioritization and simple baselines into a traceable comparison. Organizations can use the demonstrated workflow to examine policies under stated assumptions. TestOn reuse, scarce independent labeled samples and assumed review costs limit the conclusions; operational effectiveness requires independent validation.
