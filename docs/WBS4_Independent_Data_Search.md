# Independent labeled dataset search update — 1 December 2026

> Archived project document. The [assessment evidence index](../EVIDENCE.md) lists the public files and the integrated notebook. File paths quoted in the text refer to the original research workspace.

The inclusion criterion remains independent AWS CloudTrail event ground truth with a temporal population, validated positives and negatives, compatible raw fields, traceable source revision, and no overlap with existing data. Partial positive-only evidence can be used for a separately described case, and proxy labels can support workload research. Neither qualifies as a fresh binary-classification test.

| Candidate | Evidence and decision |
|---|---|
| Ariel Cloud Log Sampling | Official release contains full event labels and train/test partitions. Already the primary benchmark, so not independent. [Dataset documentation](https://github.com/ArielCyber/cloud_log_sampling) |
| WitFoo Precinct6 100M | Larger public production SOC corpus. The source explicitly describes automated correlation outputs rather than independent investigation labels; large size does not solve label independence. Potential supplementary workload study only. [Provider methodology](https://www.witfoo.com/research/precinct-6-dataset/) · [dataset card](https://huggingface.co/datasets/witfoo/precinct6-cybersecurity-100m/blob/main/README.md) |
| Public CloudTrail/Azure-style sample | Provider-neutral synthetic data rather than provider-exported logs; useful for software fixtures, not compatible independent detection truth. [Dataset description](https://databasesample.com/datasets/cloudtrail-and-azure-activity-style-cloud-audit-events) |
| Public security-event collections | Scenario-specific positive evidence may be available, but complete record-level verified benign ground truth and an independent temporal denominator were not established. No expansion of binary evaluation at present. |

**Decision:** no new suitable independent labeled benchmark has been verified. Preserve the current data eligibility limits and continue qualification in parallel. Research on the operational framework does not depend on a new dataset becoming available.
