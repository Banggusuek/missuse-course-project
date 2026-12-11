# WBS 5.5 — SOC review workload and response decision enhancement

> Archived project document. The [assessment evidence index](../EVIDENCE.md) lists the public files and the integrated notebook. File paths quoted in the text refer to the original research workspace.

**MISS U’s · 2 December 2026 · WBS5 follow-up**

The goal is to improve the research workbench around log-review reduction, timely confirmed-evidence discovery, policy-based review priority and a simulated approval workflow.

| Task | Delivered |
|---|---|
| 5.5.1 Metrics and local context | 488-row enriched decision matrix; 180 matching Ariel/BOTS runs with unconditional deadline coverage at 15/30/60/120/240 minutes. |
| 5.5.2 Enterprise policy | Frozen percentile bands and organizationally designated critical services; High/Medium/Low/Unknown review priority. |
| 5.5.3 SOC review | Color and in-app alert, priority filters, admitted lead status, local observational context and member-review state. |
| 5.5.4 Simulated response | Explicit reason, request, approval/rejection and restore, with downloadable session audit. |
| 5.5.5 Decision and verification | Deadline and unresolved-admission constraints, nondominated feasible candidates, actual parity and regression checks. |

## Metrics

Log reduction is one minus completed occurrence reviews divided by the entire occurrence evidence population. Event, window and hybrid leads have different units, so underlying reviewed occurrences supply the common denominator. Unresolved admitted leads are capacity exclusions plus pending plus active leads. Threshold rejection is separate, and excluded leads are not automatically false negatives. The full-scan comparison applies the assumed per-occurrence review cost without an opening overhead; labor cost is user-entered and purely modeled. Coverage per analyst-hour uses confirmed evidence, and missing truth remains NA.

Deadline coverage divides confirmed positives actually reviewed within the specified time from event occurrence by all confirmed positives, including unreached evidence. Conditional detection latency P95 remains separate. BOTS has two confirmed positives in one incident; WitFoo detection truth is unavailable. The new deadline table covers 180 original 15-minute-lateness, event-score-order rows, and other conditions are unavailable.

### Representative Ariel results

Standard analyst capacity, 15-minute allowed lateness, event-score order, 20-evidence cap, existing frozen models.

| Method / policy | Log reduction | Confirmed coverage | Within 60 min | Unresolved admitted fraction | Analyst hours |
|---|---:|---:|---:|---:|---:|
| Event LR / frozen | 89.37% | 49.21% | 8.70% | 43.91% | 28.45 |
| Event LR / rolling | 95.52% | 5.84% | 5.34% | 0% | 11.98 |
| Event LR / capacity | 84.15% | 18.34% | 8.70% | 84.15% | 42.42 |
| Window LR / frozen | 96.12% | 5.30% | 5.30% | 0% | 3.20 |
| Hybrid LR / frozen | 86.21% | 50.14% | 11.06% | 42.08% | 30.30 |
| Hybrid LR / rolling | 92.43% | 10.17% | 9.86% | 0% | 14.07 |

The deadline runner verifies review counts, confirmed positive hits and modeled analyst minutes against all 180 original rows before producing new coverage metrics. This makes the trade-off between review reduction, total coverage and deadline coverage visible.

## Policy and simulated response

`SOC review` shows actual admitted leads from the selected local replay. It exposes only observed context and policy priority, never benchmark ground-truth labels. The frozen percentile band is a relative ranking proxy; it is not a calibrated probability of harm. A designated critical service elevates a tier. Source/principal are pseudonymous local references, and the synthetic fixture uses documentation-only IPs. The color and alert overlay do not change the original chronological scheduler.

With illustrative .95 high priority, standard H_LR rolling displays High for 1,031/1,133 Ariel leads (~91%), 438/438 BOTS leads and 435/435 WitFoo unique leads. This indicates potential percentile saturation in the evaluated context, so the dashboard explicitly warns when most admitted leads are High. It is not evidence of independently verified threat severity.

The mock source-reference workflow requires a completed lead, a single source reference, an explicit reason, request and approval/rejection. Restore is supported. The resulting session audit can be exported. No network or cloud resources are modified. Real analyst judgment and response-time improvements remain unmeasured; an operational user study would be needed for such claims.

## Verification

The archived WBS5.5 verification covers 488 decision conditions, 180 deadline rows, three local cohort context checks, 24 actual replay parity cases plus 42 CLI summary fields and review-order parity. Five backend tests and 65 scoped regression checks passed. Five Streamlit AppTest interactions passed in the Windows environment, including the alert and mock response approval/restore, unlabeled SLA eligibility, actual local replay parity and the evidence inspector. These counts describe the archived execution; use the reproduction guide for current checks.
