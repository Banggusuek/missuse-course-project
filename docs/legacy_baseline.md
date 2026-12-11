# Original BOTS case study

> Archived project document. The [assessment evidence index](../EVIDENCE.md) lists the public files and the integrated notebook. File paths quoted in the text refer to the original research workspace.

The bilingual BOTS notebooks retain the original evidence-based partial labels and 42 model configurations. Event F0, first-event window snapshots and full five-minute windows are evaluated under retrospective and prior-only protocols, using volume/frequency baselines, an outcome-aware baseline and five Isolation Forest seeds. The integrated Ariel comparison is in the [final report](final_report.md).

| Historical method | Event score | Window score |
|---|---|---|
| B0 | Smoothed service/API rarity | Raw call count |
| B1 | API plus outcome rarity | Mean empirical volume/error percentile |

The percentile score saturates beyond its fitting range and may create large ties. The legacy encoder ignores unseen categories within a field; current Ariel models reserve an explicit unsupported unknown category. Neither behavior establishes that unfamiliar categories are suspicious.

All 42 runs reproduced their checked non-timing metrics in Python 3.9.13 with the pinned historical dependencies. Eighteen saved bundles reproduced scores and decisions after reload. Results are in `results/benchmark/legacy_regression.json`, `legacy_regression.csv` and `legacy_reload.csv`. This verifies downstream experiments using the supplied prepared data; authorized CTF answer inputs are required to regenerate the original labels.

A separate 42-run sensitivity excludes entire incident time blocks from fitting and calibration, because excluding only evidence-bearing principal windows can leave other actors' same-block activity in the reference. Retrospective seed-42 full-window IF captures both confirmed windows in two threshold alerts, and B1 captures both in three. The changed evaluation cohort prevents interpreting this as an ordinary classification improvement. Prior-only fitting has just nine windows and eight calibration windows, insufficient for a stable 1% threshold.

Unknown, related and misconfiguration records retain their evidence category. Alert counts describe unresolved workload rather than false positives. Frozen Ariel transfer uses no BOTS observations or labels for fitting or threshold selection.
