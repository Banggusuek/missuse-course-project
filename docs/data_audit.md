# Dataset suitability and preprocessing

> Archived project document. The [assessment evidence index](../EVIDENCE.md) lists the public files and the integrated notebook. File paths quoted in the text refer to the original research workspace.

The Ariel Cloud Log Sampling release is pinned at `18d3f248f4def592f4e86152c3fcb54506fbcbf6`. Archive hashes and source URLs are in `results/benchmark/data_manifest.json`. The download script checks each pinned SHA-256 and ZIP integrity, then reads the single safe JSON member without extraction.

| Archive | Events | Supplied attacks | Principal events |
|---|---:|---:|---:|
| Benign base | 16,495 | 0 | 14,593 |
| Labeled development | 4,216 | 541 | 2,605 |
| Official test | 24,087 | 2,585 | 22,431 |

The audit finds nine exact duplicate base records and eight exact duplicate test records, without conflicting event-ID content or labels. Base is deduplicated before splitting; the official test retains every occurrence. Occurrence keys preserve duplicate records in score exports and window membership. No event IDs or normalized content fingerprints overlap across archives. These checks do not establish independent workload generation or independent attack executions.

The official split is non-prospective: labeled development is collected in April 2026, later than much of the test population. The benign base overlaps the test period. Anonymized principal identifiers do not establish real-world actor continuity. Scenario types and complete time blocks are observable grouping units; the release does not provide verified independent execution identifiers.

Identity grouping uses account context and a principal ARN, or a principal-ID fallback. Assumed-role sessions remain separate. Anonymous, account-only, service and unresolved records retain their routing reason and remain in event monitoring. They are not assigned one artificial principal. The five-minute test population contains 729 windows, 14 positive and 715 benign, containing 2,473 of 2,585 positive events. The remaining 112 positive events require the event path. All 25 `AnonymousS3PentestWeirdAPIs` events are outside principal-window coverage.

Missing values are normalized before feature preparation. Error categories distinguish authorization, capacity, configuration and other failures; absence of an API error does not establish success. BOTS `requestParameters` and policy fields are unusable, and its sparse `readOnly` and MFA values cannot support complete read/write or MFA comparisons. Data-operation semantics therefore come from documented service/API families, rather than interpreting missing flags as false.

BOTS contains 6,571 events, including two confirmed attack events, 644 related candidates, one misconfiguration and 5,924 unknown records. Its 423 principal windows contain both confirmed events. The raw LF checkout must reconstruct the published CRLF hash; the decompressed prepared data must match its historical manifest. Label evidence and confidence remain separate from scores. CTF answer inputs are not redistributed, so downstream reproduction checks the supplied prepared data and evidence ledger; it does not regenerate the original labels.

The original feature taxonomy and first-observation history remain available for reference comparisons. The additional operation taxonomy separates credential management, policy changes, identity changes, role sessions, logging/security changes, object reads including metadata reads, writes and deletions, discovery and resource changes. Categories describe potential impact, not malicious intent. Complete-member history uses only earlier completed windows in the same archive/fold. Novelty is zero at cold start, support is explicit, and volume/error/composition deviations require three prior windows. Exact-source novelty uses pseudonymous normalized sources and is distinct from coarse origin-category novelty. The gap feature is log(1 + seconds from the previous window end to the current window start), rather than an observed log-delivery or session duration.

The full audit, routing counts, field coverage, temporal spans and scenario counts are in `results/benchmark/audit.json`, `window_coverage.csv` and `dataset_scenarios.csv`.
