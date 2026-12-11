# Queue assumptions, review priority and investigation study

> Archived project document. The [assessment evidence index](../EVIDENCE.md) lists the public files and the integrated notebook. File paths quoted in the text refer to the original research workspace.

The follow-up compares operational assumptions and review priorities using frozen scores. Ariel and BOTS evidence coverage is exploratory, while WitFoo remains unlabeled.

The tables below preserve the archived operational execution. A same-model replay verifies all 162 conditions; 27 rows differ in workload/timing from those archived values, while confirmed coverage and deadline coverage agree. The LR numerical boundary effect is described in the [integrated numerical analysis](final_report.md#12-numerical-reproducibility).

## Operational assumptions and identification

The replay adds a duty schedule of four hours of work, a half-hour break, four additional working hours and 15.5 off-duty hours in each 24-hour period. It is anchored at the observation start, and all analysts use the same schedule. This is an illustrative sensitivity case, not a measured SOC staffing pattern. A pending queue persists across breaks, and an incomplete phase resumes in the next available interval. Available analyst minutes count only duty intervals.

The fixed opening and review costs are compared with deterministic, occurrence-key-based variation bounded within ±50% of each nominal cost. The review cost for the same occurrence is identical across candidate methods and policies. Lead-opening cost depends on the lead. The pending-work estimate uses a conservative review-cost bound when work varies. Actual human cost estimates must come from the participant study.

The confirmed coverage and latency fields describe completed evidence reviews. A completed review does not establish successful malicious-evidence identification. Sensitivity columns express expected identified coverage under hypothetical, constant conditional identification probabilities of 50%, 75%, and 100%. The participant study separately records inspected positive evidence and participant flags.

## Queue ordering effects and simpler alternatives

162 matched conditions span three cohorts, three existing methods (Hybrid LR, Hybrid rule/count, and Window count), two admission policies, three queue orderings (frozen, causal relative, and relative with a frozen floor), and three duty/cost profiles. The relative ordering uses strictly earlier admitted leads, including a consistent pre-update reference for simultaneous arrivals. Only queue ordering varies within each matched triple. The guarded policy prevents the relative priority from lowering the frozen normalized priority. It is a sensitivity comparator, not a proof of resistance to distribution shift.

The original continuous/fixed, frozen-order results agree with all 18 corresponding archived benchmark rows for eight operational metrics. Under the Ariel rolling Hybrid LR configuration:

| Duty/cost | Ordering | Confirmed review coverage | Within 60 min | Analyst minutes |
|---|---|---:|---:|---:|
| Continuous/fixed | Frozen | 10.17% | 9.86% | 844.0 |
| Continuous/fixed | Relative | 10.21% | 9.63% | 855.0 |
| Shift/fixed | Frozen | 9.67% | 0.00% | 771.8 |
| Shift/variable | Frozen | 9.67% | 0.00% | 765.5 |
| Shift/variable | Relative | 9.67% | 0.00% | 790.9 |

Across Ariel's 18 matched comparisons for relative ordering, confirmed coverage improved in two, decreased in two, and remained equal in fourteen. The observed range is −6.07 to +4.95 percentage points. Relative ordering is not universally beneficial. The guarded comparison changed coverage in two cases (small decreases), and was equal in sixteen. The study records 108 ordering comparisons across the cohorts. The 60-minute outcome is highly sensitive to the illustrative shift alignment; it is not an estimate of business-hour SOC effectiveness.

The reference-stability table records how frequently a high frozen priority is no longer a high relative priority in the observed replay. This demonstrates the possibility of relative-reference drift. We preserve the frozen score and compare guarded scheduling without asserting a guarantee against sustained malicious activity. No new attack activity is generated.

For Ariel rolling admission with the shift/variable cost assumptions and frozen ordering, Hybrid LR reviewed 250 confirmed events (9.67%) in 765.5 modeled minutes; Hybrid rule/count reviewed 110 (4.26%) in 461.3 minutes; Window count reviewed 106 (4.10%) in 299.6 minutes. The complex method obtains additional coverage at additional cost. Different organizations may prefer different cost/coverage trade-offs. BOTS has sparse confirmed evidence and WitFoo detection denominators are unavailable. The results do not justify universal superiority.

Evidence: `research/wbs7/evidence/feedback/operational_feedback.csv`, `urgency_outcomes.csv`, and `reference_stability.csv`.

## Human investigation V2

The protocol uses three 60-record disjoint forms, chronological presentation, simple rule-ranked presentation, and frozen LR-ranked presentation. Each form has the same aggregate label, positive-scenario, service/API and context-availability strata. This matches observable composition but cannot establish equal perceived difficulty. Six assignment slots balance condition order and form pairing if all six are used. With a smaller team, report the imbalance. Actual participant submissions are pending. The V1 page and evaluation route remain separate.

Per-record selection time, UI construction time, active detail review, first opening, final decision, number of openings/revisits, and hidden-tab time are measured. The evaluator reports both inspected positive evidence and correctly flagged positive evidence, open-level timing averages and within-participant differences among the three conditions. Browser dwell is a proxy for human effort. The total task deadline includes hidden time. The protocol prohibits AI and external assistance during tasks and breaks. The generated page contains no ground-truth labels or model numeric scores. A fictional interaction test verifies the 180-row CSV and separate timing fields without storing participant observations.

## Application behavior

The simulator exposes duty schedule, variable effort and real queue-order choices. The SOC view distinguishes High-priority history from actionable High alerts (Pending or In review), and exposes a review-state filter. Excluded and completed leads remain inspectable. The simulation's evidence review is distinct from analyst identification.

Individual grouped linear SHAP values are generated locally using the exact original frozen LR artifacts and training means. The script verifies the manifest, model file, feature-population alignment, original score parity and additive decomposition on the log-odds scale. Verified explanations cover 48,032 existing LR leads (Ariel 24,816, BOTS 6,994, WitFoo unique 16,222). Non-LR leads or bundles without verified explanations explicitly show unavailable. The original labels and scenarios are excluded from the SOC view. Only group contributions are attached to the local bundle. Neither explanation-rich bundles nor participant forms or answers are committed.

## Reproduction and remaining research

The archived `research/wbs7/evidence/feedback/verification.json` records the original branch's execution scope. Current integrated checks use the reproduction guide and study guide. All three feedback AppTest cases execute, including the actual explained Ariel view and validation of missing form settings. Real browser checks verify duty/cost replay against the shared engine, explanations, alert-state filters, state persistence and matched comparisons. The V2 Chromium check exercises all six assignments, timing/hidden-tab handling, Escape/revisits, decisions, early finish, timeout and export/evaluation. Its 1,080 rows are explicitly synthetic functionality checks, with no participant findings.

Actual participant CSV collection and interpretation remain pending. An independent labeled benchmark is still unavailable. Additional models remain development diagnostics, and the staffing, variable-effort and recognition probabilities remain sensitivity assumptions.
