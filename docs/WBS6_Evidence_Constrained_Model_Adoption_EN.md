# Evidence- and capacity-constrained adoption decision

> Archived project document. The [assessment evidence index](../EVIDENCE.md) lists the public files and the integrated notebook. File paths quoted in the text refer to the original research workspace.

Source: the frozen 488-row WBS5 decision matrix (`research/wbs5/evidence/decision_matrix.csv`). This supplemental analysis filters Ariel, 15 minutes of allowed lateness, frozen event-rule within-window evidence order, and three recorded analyst capacity profiles. Within each profile, all 30 approach/policy combinations are evaluated using the same six non-compensatory criteria; no refitting or tuning is performed. Thresholds are illustrative enterprise requirements constructed for explanation, not externally validated universal thresholds; the observed test archive was previously examined. The resource budget is total modeled analyst effort over the same replay, not a per-day estimate.

| Gate | Metric | Direction |
|---|---|---|
| Resources | Total modeled analyst minutes | Maximum |
| Responsiveness | P95 queue wait, conditional on started leads | Maximum |
| Evidence | Confirmed evidence completion coverage | Minimum |
| Deadline | Unconditional confirmed evidence completed within 60 minutes | Minimum |
| Scenario | Macro scenario coverage | Minimum |
| Unresolved workload | (Evicted + unfinished admitted leads) / admitted leads | Maximum |

Each required metric must satisfy its limit. An observed failure is FAIL; otherwise a required unavailable metric is INSUFFICIENT. All observed passes yield PILOT_ELIGIBLE; independent labeled external evidence is unavailable, so production evidence remains insufficient. An organization can substitute its own requirements and add unfamiliar-scenario coverage. Thresholds, capacity and individual evidence-review assumptions must be frozen before prospective validation.

## Illustrative enterprise requirements and results

| Profile | Capacity | Minutes max | Wait P95 max | Confirmed coverage min | 60-min coverage min | Macro coverage min | Unresolved max | Eligible |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| A Resource-constrained | 1 analyst | 360 | 90 | 5% | 3% | 15% | 10% | 3/30 |
| B Balanced | 2 analysts | 900 | 90 | 10% | 8% | 35% | 10% | 1/30 |
| C Latency-critical | 4 analysts | 1800 | 60 | 50% | 30% | 50% | 10% | 0/30 |

The recorded capacity profiles also change opening/review cost, so differences across profiles do not isolate staffing alone. Among the eligible candidates, minimizing modeled effort yields A Window LR rolling (137/2585 completed confirmed evidence, 312.83 min, P95 wait 67.12 min); B Hybrid LR rolling (263/2585, 844.00 min, P95 66.20 min). C is a no-go under these illustrative requirements. Even expanded frozen Hybrid LR completes 1785/2585 (69.05%) and 36.52% within 60 minutes, but its conditional P95 wait is 237.86 minutes. A lower latency and high coverage are distinct requirements.

## Baseline value of more complex models

The comparator is the same-unit simple baseline with identical capacity and policy. A Window LR rolling completes 137 vs 106 evidence occurrences, with 312.83 vs 557.83 analyst minutes: 31 additional occurrences and 245.00 modeled minutes saved (43.9%). B Hybrid LR rolling completes 263 vs 112 occurrences with 844 vs 468 minutes: 151 additional occurrences at 376 additional minutes (24.10 additional completed labeled evidence occurrences per extra modeled analyst hour). The ratio is meaningful only when both increments are positive; for a dominance case report the two deltas directly. These quantities describe completed evidence, not incidents or harm averted. A candidate must first meet all hard requirements, with other required metrics and unmeasured implementation costs considered before adoption.

## Security and social insight

Standard Hybrid LR capacity-aware replay reports zero unfinished leads, but 21,046 of 24,816 admitted leads were capacity-evicted. The unresolved admitted fraction is 84.81%. A zero backlog alone would materially overstate operational success. Combining unresolved workload with unconditional deadline coverage blocks that interpretation. This is an actionable model-selection criterion: a policy that discards workload can be rejected even when the active backlog is empty. The analysis links resource allocation to risk-relevant evidence access while preserving the possibility of a no-go decision. The social impact is helping resource-constrained organizations avoid misleading procurement and capacity choices, not a quantified real-world reduction in breaches or economic loss.

See `enterprise_adoption_matrix.csv` for all 90 evaluated combinations and criterion-level outcomes. Data, code and model decisions remain frozen. No production validation or prospective incident prevention is claimed.
