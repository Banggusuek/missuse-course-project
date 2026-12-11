# Budget-Aware Detection of Suspicious AWS Activity Using Machine Learning and Behavioral Analysis

> Archived project document. The [assessment evidence index](../EVIDENCE.md) lists the public files and the integrated notebook. File paths quoted in the text refer to the original research workspace.

Security Data Analysis · Team MISS U's

## Abstract

We examine how to prioritize suspicious CloudTrail activity when an analyst can investigate only a small queue. On Ariel's 729 eligible five-minute identity windows, the original development-selected Logistic Regression model ranks all 14 positive windows within 37 reviews, compared with ten for volume and one for full-window Isolation Forest. First-event Random Forest also finds all 14, so aggregation is useful for some models without being necessary for this coverage. Additional feature comparisons show that volume explains part of LR's performance, diversity adds signal, and the full representation relies on contextual information; security-specific features are not required for its top-budget result. Transfer to BOTS fails for the original model, while several simpler or semantic representations prioritize both confirmed windows. A complementary queue reserves seven of 37 leads for ungroupable events and adds coverage of one scenario unavailable to principal windows. These are controlled, previously examined datasets. An hourly quota simulation and 776 later chronological operational conditions expose arrival, review-depth and backlog limits. A six-view workbench links the benchmark to matched enterprise requirements, explanations and simulated response. Additional novelty and urgency comparisons are exploratory. A V3 study of three novice users and a separate six-role AI simulation examine assisted review. A six-criterion adoption framework evaluates 90 matched conditions and 1,350 requirement-variation judgments, making explicit the limits of model procurement and shift-based operations.

## Reader's guide — the research in one flow

**Research question:** When analyst time is limited, which AWS detection approach delivers enough reviewed malicious evidence, within the required time and workload, to justify an enterprise pilot?

| Step | Why the research proceeded this way | What to take away |
|---|---|---|
| Data and representation (Sections 1–4) | Incomplete labels in BOTS and the difference between an individual event and an identity window require explicit data qualification. | Ariel is the main labeled benchmark; BOTS supports limited confirmed-evidence evaluation; WitFoo supports external workload analysis. Some events cannot be represented in a window. |
| ML and benchmark (Sections 5–9) | A single positive validation window gives weak model-selection evidence. Compare fixed models and simple controls, with correct preprocessing and evaluation. | At 37 window reviews, LR/RF include 14/14 positive windows, count 10/14 and IF 1/14. Transfer results and threshold stability restrict the interpretation. |
| Operational evaluation (Sections 10–11) | A ranked window may contain many events, and alerts arrive when analysts may already be busy. | Actual evidence-review depth, workload, latency, exclusions, and unfinished investigations determine operational performance. |
| Human investigation (Section 11) | Early review feedback identified missing context. Improve the task and distinguish direct identification from uncertain evidence. | Three novice participants and separate AI role-play demonstrate descriptive evidence-retention trade-offs. |
| Enterprise adoption (Sections 11–13) | Different organizations require different time and coverage bounds. Compare the ML candidate with a matched simple baseline. | Four contribution areas are measurable: investigation accountability, additional operational value, pilot eligibility under six gates, and responsible resource allocation. |

### Terms to know before reading the results

| Term | Meaning in this project |
|---|---|
| Event / window / hybrid | Individual CloudTrail record / five-minute eligible identity activity / combined investigation strategy. |
| AP | Average Precision, a ranking measure calculated from reliable binary labels. |
| Top-K | The highest-ranked fixed number of records or windows; a 5% window budget selects 37 of 729 windows. |
| Frozen threshold / rolling threshold | A cutoff calibrated on development scores / an adaptive cutoff derived from previously available scores. |
| Positive evidence reviewed | A labeled positive occurrence that has completed modeled review; a separate human judgment is needed to establish identification. |
| Unresolved admitted ratio | Capacity-excluded plus unfinished leads divided by admitted leads. |
| Pilot eligible | All illustrative enterprise gates pass; prospective deployment validation remains necessary. |

### Course learning

Security Data Analysis connects data qualification, train-only preprocessing, supervised and anomaly models, feature ablation and evaluation under imbalance. The project applies those concepts through the fixed benchmark and then examines the costs of acting on its scores. The [course mapping](WBS5_Course_Mapping.md) supplies topic references. Detailed personal CERT homework measurements and prior-experience claims are omitted because original supporting coursework was unavailable; CERT findings are not CloudTrail evidence.

## 1. Security problem and research questions

[CloudTrail records](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/cloudtrail-event-reference-record-contents.html) provide API, identity, time and request-outcome context for AWS activity. A high request count can reflect bulk abuse, inventory collection or normal automation. Conversely, a single credential request or policy change may matter even when its surrounding activity is unremarkable. The practical question is how to spend limited investigation capacity across these different behaviors.

The original proposal focused on IAM credential misuse. That motivation remains relevant, but Ariel's positive population mainly consists of S3 activity. We therefore study suspicious AWS activity more broadly and examine the small IAM/STS cohort separately. The original proposal and appendix are retained unchanged.

The four research questions are:

1. **Representation:** How do individual events, identity windows and simple feature groups differ at a fixed review budget?
2. **Generalization:** How stable are those results across scenario types, thresholds and environments?
3. **Operational effectiveness:** Which labeled evidence is actually reviewed when leads arrive chronologically under finite capacity?
4. **Enterprise adoption:** Which matched configurations satisfy an organization's explicit workload, latency, coverage and accountability requirements? The contribution lies in matched comparisons, explicit investigation budgets and an evidence-linked application, rather than a new learning algorithm. Simple controls remain serious alternatives throughout.

## 2. Related work and existing approaches

[AWS GuardDuty's IAM documentation](https://docs.aws.amazon.com/guardduty/latest/ug/guardduty_finding-types-iam.html) describes findings based on individual requests or nearby sequences and considers identity, location and API context. This motivates examining both individual operations and behavioral groups. We do not reproduce or compare with GuardDuty's proprietary detector.

Sommer and Paxson's [*Outside the Closed World*](https://www.icir.org/robin/papers/oakland10-ml.pdf) discusses why operational intrusion detection is harder than recognizing patterns in a closed benchmark, including the diversity of legitimate activity and the interpretation of anomalies. Pendlebury and colleagues' [TESSERACT study](https://www.usenix.org/conference/usenixsecurity19/presentation/pendlebury) demonstrates the consequences of temporal and distributional bias in malware evaluation. Their application differs from CloudTrail, but the concerns motivate our archive audit and separate transfer analysis.

[Saito and Rehmsmeier](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0118432) explain how precision-recall views expose the burden of positive predictions in imbalanced problems. We use average precision and actual detections at limited review capacities, retain ROC-AUC as a supplementary measure, and avoid centering accuracy. The [Ariel release](https://github.com/ArielCyber/cloud_log_sampling/tree/18d3f248f4def592f4e86152c3fcb54506fbcbf6) supplies labeled real CloudTrail events from a deployed application with simulated users and controlled attacks. The [BOTS v3 exercise](https://github.com/splunk/botsv3) provides a different AWS incident setting with incomplete labels.

Our windows and identity histories implement a small form of user and entity behavior analysis. Fixed rules describe potentially sensitive operations; frequency rarity emphasizes uncommon APIs; supervised classifiers learn supplied attack/benign distinctions; and IF estimates unusual behavior from a benign reference. Comparing their queues at a stated capacity connects these approaches to alert prioritization and analyst workload. The study evaluates those alternatives together without claiming the first behavioral AWS detector or a comparison with commercial product effectiveness.

## 3. Data and preparation

| Population | Events | Positive events | Five-minute principal windows | Positive windows |
|---|---:|---:|---:|---:|
| Ariel benign base, before deduplication | 16,495 | 0 | 2,662 | 0 |
| Ariel labeled development | 4,216 | 541 | 389 | 7 |
| Ariel official test | 24,087 | 2,585 | 729 | 14 |
| BOTS case | 6,571 | 2 confirmed | 423 | 2 confirmed |

Ariel's supplied labels permit binary benchmark metrics. They do not establish a representative sample of production incidents. Nine duplicate base records are removed before development splitting. Eight official test duplicates remain separate occurrences. No event IDs or normalized content fingerprints overlap across the archives, but the official split is non-prospective: labeled development was collected later than much of test, and the base overlaps the test period. The release lacks verified independent attack-execution identifiers.

We group only identifiable principals or role sessions, including account context and preserving session distinctions. Account-only, anonymous, service and unresolved records stay in the event population with their exclusion reason. The test windows contain 22,431 events, including 2,473 positives. The other 1,656 records include 112 positives; all 25 `AnonymousS3PentestWeirdAPIs` events fall outside window coverage. An artificial shared anonymous identity would conceal this limitation.

BOTS has two confirmed attack events from one incident, 644 related candidates, one misconfiguration and 5,924 unknown events. None are independently verified benign. We report confirmed ranks and descriptive workload, without calculating BOTS precision, FPR, F1 or AP by treating unknowns as negatives. Raw and prepared input hashes are checked. The original CTF answer files are not redistributed, so the prepared labels and evidence ledger can be inspected but their original construction cannot be rerun from this repository alone. Further schema and routing details are in the [data audit](data_audit.md).

## 4. Representation and methods

Event models use service/API pairs, operation families, identity type, region, origin category, client family, event type and request outcomes. Identifiers support grouping and evidence links rather than prediction. All vocabularies, frequency references, imputation and scaling are fitted on the permitted training population.

Window groups are V: log volume and timing; D: diversity and dominant-operation proportions; O: error rates and categories; S: operation-family shares; A: all-member SDK/service context; C: first-event categorical context; and H: past-only history. The original S taxonomy combines object operations. An additional semantic taxonomy separates data reads, writes and deletions, credential management, policy modification, identity management, privilege changes, role sessions, security/logging changes, discovery and resource changes. These labels describe potential impact, not malicious intent.

Original history observes each window's first API, origin category and region. Complete-member history instead tracks the proportions of APIs, service/API pairs, exact pseudonymous sources, origin categories, regions and clients not previously seen for the identity. It also records prior events/windows, elapsed time, and deviations in volume, error rate and operation composition. Profiles are isolated by archive and fold; windows update them only after their features have been calculated. Cold-start novelty is zero, support is explicit, and deviations require three prior windows. This short dataset cannot establish a mature identity baseline.

Baselines include raw volume, smoothed API rarity, API-plus-error rarity, fixed operation rules and the original percentile volume/error score. Two additional transparent window scores use robust log-volume plus authorization-error rate and log-volume plus security severity. The first is non-saturating beyond the training maximum. Both are retained regardless of their outcome.

The fixed learners are balanced LR with C=1 and standard scaling; RF with 200 trees and a five-observation minimum leaf; and IF with 100 trees and automatic subsampling. IF uses five seeds; the representative seed is 42. IF learns from benign base data, whereas supervised learners also use labeled development. The [scikit-learn implementation](https://scikit-learn.org/stable/modules/generated/sklearn.ensemble.IsolationForest.html) ranks short isolation paths as anomalous. Unusual benign categorical combinations can therefore compete with attacks; high anomaly scores need not indicate security relevance.

## 5. Experimental design and development evidence

The reference study retains the original archive splits, features, model settings and 95 scoring configurations. Benign base development uses complete fifteen-minute time blocks. Supervised fitting contains 15,511 events, 537 positive events, six positive windows and two positive scenario types. Validation contains 5,191 events but only four positives in one window, all from `MassGetSingleBucket`. LR was selected by development AP, with expected budget hits as a tie-breaker. Perfect AP on this validation set is weak selection evidence.

The additional protocol compares 14 fixed LR representations before additional scoring. These comparisons use previously examined Ariel and BOTS populations and are exploratory. The original full model remains the reference; a stronger secondary result is not substituted for the original selection.

For three additional scenario-type diagnostics, we exclude complete labeled fifteen-minute blocks containing the withheld type from fitting. Benign base-validation blocks are split chronologically into separate calibration and evaluation populations. Calibration has 2,453 benign events and 728 windows. The diagnostic evaluations contain respectively 18, 519 and four positive events in one, five and one positive windows, each in one attack-containing time block. Their full population counts and remaining fit types are in development_partitions.csv. Time blocks are not verified independent executions.

This also corrects the original event diagnostic, whose benign calibration population was reused in evaluation. The corrected diagnostic thresholds use separate benign blocks. In the `AnonymousS3Calls` diagnostic, event LR flags 233/2,720 benign evaluation events, an 8.57% rate despite a 1% calibration target; this separate-population result is not a production estimate. Window-feature comparisons produce 56 development rows across the original split and three holdouts. Full LR's AP is 1.0 on the original validation set, 0.0026 when withholding `AnonymousS3Calls`, 0.6513 when withholding `MassGetMultipleBuckets`, and 1.0 when withholding `MassGetSingleBucket`. Volume-only LR has AP 1.0, 0.6764 and 1.0 in those three holdouts; semantic LR has 1.0, 0.4563 and 1.0. No stable universal winner emerges, and sparse positive groups do not justify tuning more configurations.

Top-budget ranking uses K=ceil(qN) and a persisted, label-free occurrence key for ties. Exact minimum, maximum and expected hits at tied boundaries accompany canonical counts. Validation thresholds use a different rule: score strictly greater than the (floor(qN)+1)-th largest calibration score. That constrains validation alerts, not future alert rates. Event and window budgets are different units. Window containment of an event is reported separately from direct event selection. Average precision is the non-interpolated AP statistic, rather than trapezoidal PR area.

## 6. Reference benchmark

| Method | AP | Hits in 8 reviews | Hits in 37 reviews | Hits in 73 reviews |
|---|---:|---:|---:|---:|
| Call volume | 0.5971 | 5/14 | 10/14 | 10/14 |
| First-event LR | 0.3660 | 3/14 | 11/14 | 13/14 |
| Maximum-event LR | 0.5806 | 5/14 | 13/14 | 13/14 |
| Full-window LR | 0.7194 | 6/14 | 14/14 | 14/14 |
| First-event RF | 0.5402 | 4/14 | 14/14 | 14/14 |
| Full-window RF | 0.7683 | 6/14 | 14/14 | 14/14 |
| Full-window IF, seed 42 | 0.0696 | 0/14 | 1/14 | 6/14 |

Primary precision-recall comparison

LR benefits from aggregate representation relative to its informative first-event and maximum-event controls. RF achieves the same 37-review coverage with the first event, so the data does not establish that aggregation is generally necessary. IF's richer representation is particularly weak: volume-only IF finds ten windows at the same budget, whereas full IF finds one. Full IF varies from zero to two hits across seeds, which is algorithm variation rather than uncertainty across independent incidents. Adding features can make benign diversity more anomalous without improving attack prioritization.

Detection across investigation budgets

Window length changes both the population and workload. At the original 5% budgets, LR finds 38/39 positive one-minute windows in 85 reviews, 14/14 five-minute windows in 37 reviews, and 7/8 fifteen-minute windows in 18 reviews. At an equal absolute capacity of 37, the counts become 24/39, 14/14 and 8/8, covering 3,610, 6,546 and 7,453 underlying events. These denominators describe different windows and cannot be compared as identical attack units. Longer windows also delay completion by up to their duration. Five minutes remains the primary benchmark width.

## 7. What explains supervised ranking?

| Fixed LR representation | AP | Positive windows in 37 reviews |
|---|---:|---:|
| Volume/timing only, V | 0.6005 | 10/14 |
| V + diversity | 0.7022 | 11/14 |
| V + outcomes | 0.5544 | 10/14 |
| V + security families | 0.4504 | 12/14 |
| V + diversity + outcomes | 0.6893 | 11/14 |
| Full V/D/O/S/A/C | 0.7194 | 14/14 |
| Full without security families | 0.7286 | 14/14 |
| Full without region information | 0.7194 | 14/14 |
| Full without client/automation information | 0.7180 | 14/14 |
| Full numeric features without categorical context | 0.5147 | 11/14 |
| Full plus original first-observation history | 0.5485 | 13/14 |
| Generic behavior plus semantic families | 0.6482 | 12/14 |
| Enhanced semantics/composition with categorical context | 0.7617 | 14/14 |
| Enhanced representation plus complete-member history | 0.7102 | 12/14 |

Fixed LR feature comparisons

Volume explains a substantial share of the original result, but does not explain all four extra hits. Diversity improves AP and adds one hit. Outcome features alone add no hits and reduce AP. Security families add two hits when combined with volume, yet removing them from the full model retains all 14 and improves AP slightly. This shows conditional contributions and redundancy, not a necessary security-feature explanation for the full model.

Removing all categorical context reduces coverage to 11 windows and AP to 0.5147. Removing region alone changes neither AP nor coverage; the region categories and region-diversity feature have zero coefficients in this fitted reference model. Region therefore contributes no score term here and cannot explain this model's transfer failure. Removing client and automation features also has little Ariel effect. These comparisons support a role for the joint representation and environmental context, without isolating one causal shortcut. Correlation, scaling and one-hot encoding make coefficient magnitude an unsuitable causal importance measure. Development-fitted LR coefficients are retained as descriptive model diagnostics.

The enhanced representation improves AP in this examined cohort but adds no 37-budget hits. Neither history representation improves the full model's top-budget result. Complete-member history reduces the enhanced model from 14 to 12 hits; the available short, generated activity streams provide limited evidence for longitudinal modeling. We therefore retain history as an exploratory diagnostic rather than a recommended improvement.

The reserved unknown-category columns have zero training observations and zero learned LR coefficients. Reserving them prevents accidental encoding ambiguity, but does not teach the model that an unseen category is suspicious. Other encoded features can still change when known categories disappear. Train-fitted rarity supplies a more direct, transparent signal for previously uncommon service/API pairs.

## 8. Unfamiliar behavior, sensitive actions and aggregation

At the global event capacity of 1,205 records, event LR selects 654/675 positives from types present in labeled development, but only 86/1,910 from the seven unfamiliar types. RF selects 657/675 and 81/1,910. API rarity selects 305 unfamiliar events, compared with 86 for LR. However, unfamiliar-type macro recall is 0.1381 for rarity, 0.1961 for LR and 0.2598 for rules: more pooled hits do not necessarily mean more balanced scenario coverage. `MassGetSingleBucket` is familiar to the archive but absent from supervised positive fitting. The scenario tables separately identify archive familiarity and actual fit membership; IF and benign rarity references contain no fitted positive scenarios.

Familiar and unfamiliar direct event detection

The root `GetFederationToken` event illustrates why direct detection and containment differ. Its LR event rank is 22,258, API-rarity rank 1,382 and rule rank 197. Rules therefore include it in the global queue; LR and rarity do not. Its 615-event window ranks 11th under full-window LR and eighth without security families, and also contains a mass-deletion scenario. The window hit does not establish recognition of the credential event. The persistence-chain IAM actions share a 368-event window ranked 27th by full LR and sixth without security families. Removal improves the rank in both examples, giving no support for claiming that security shares drove their detection.

The IAM/STS-only cohort contains 1,441 events, including eight positives. Within its separate 73-review capacity, rarity and RF select all eight; LR selects seven; rules select three. At the global 1,205-event budget, rules directly select four of these eight, while LR, RF and rarity select none. The scoped results concern a different, preselected population and do not establish better overall recall. There are too few credential-related observations to estimate general credential-compromise detection.

For size-stratified aggregation, the test contains 161 singleton windows with no positives, 302 windows of 2–5 events with two positives, 141 of 6–50 events with two positives, and 125 larger windows with ten positives. At the same global 37-window capacity, maximum-event LR selects 18 large windows and finds nine large positives; mean-event LR selects 14 and finds all ten; full-window LR selects 15 and finds all ten. Across all sizes, mean LR finds 14 positives but its AP of 0.4822 trails maximum LR's 0.5806; the 90th-percentile aggregation finds only seven, with AP 0.4464. Better coverage at one budget is not uniformly better ranking. The complete predefined first/max/mean/90th-percentile comparisons are in size_aggregation.csv. Maximum aggregation supplies more chances for an extreme score in larger windows; broad size strata reduce but do not eliminate this confound. With no positive singletons, the data cannot compare positive detection quality for that group. Mean aggregation is an exploratory result, not a newly selected primary method.

## 9. Automation and cross-environment behavior

Automation-proxy interpretation changes the conclusion. With a first-event SDK/service definition, there are 619 benign windows: LR flags 22 and volume flags 26. With the stricter requirement that every member is SDK/service, there are 508 benign windows: LR flags 20, volume one and IF four. Thus the earlier four-alert reduction does not establish a general reduction of false alerts on automation. An SDK identifies a client style rather than a benign intention; Ariel's supplied benign labels, separately, permit the false-alert counts.

False alerts under two automation definitions

The original Ariel LR ranks the confirmed BOTS windows 59th and 63rd of 423. Volume ranks them second and thirteenth. Every fixed transfer sensitivity is reported, including failures:

| Ariel-trained representation | Confirmed BOTS ranks | Hits in 22 reviews |
|---|---|---:|
| Original full LR | 59, 63 | 0/2 |
| Without region | 59, 63 | 0/2 |
| Without client/automation | 58, 70 | 0/2 |
| Without security families | 5, 29 | 1/2 |
| Without categorical context | 6, 66 | 1/2 |
| Volume-only LR | 2, 13 | 2/2 |
| V + diversity LR | 3, 5 | 2/2 |
| V + outcomes LR | 1, 4 | 2/2 |
| V + security LR | 9, 74 | 1/2 |
| V + diversity + outcomes LR | 4, 50 | 1/2 |
| Original history LR | 136, 145 | 0/2 |
| Generic behavior plus semantic families | 8, 22 | 2/2 |
| Enhanced semantics/composition with context | 4, 5 | 2/2 |
| Enhanced plus complete-member history | 3, 7 | 2/2 |

Confirmed-window ranks across transfer representations

Semantic features appear more portable than the original full representation in this case, but region removal alone is ineffective. The enhanced model also retains categories and finds both, so category removal is not a complete explanation. The two additional transparent window baselines each find 10/14 Ariel positives and both BOTS windows. These comparisons strengthen the relevance of simple methods while falling short of a general transfer claim: BOTS contributes two events from one previously examined incident, and the semantic representation loses two Ariel hits.

## 10. Complementary investigation and operational limits

The offline investigation application provides event and principal-window paths, method and budget controls, search, identity-coverage filters, sortable rows, benchmark labels and CSV export. A window opens all member occurrences; an event opens its window where one exists or explains its routing exclusion. Both paths refer to the same evidence rather than inventing separate incident judgments. The BOTS view keeps partial labels visible. Its scores are ranking values, rather than probabilities of compromise.

Five fixed allocation strategies share 37 lead slots. Mixed policies reserve approximately one fifth of slots for events, rounded to seven of 37. Event occurrences already contained in selected windows are skipped, with the event quota backfilled. Unique underlying events are counted by occurrence key, retaining the official duplicate occurrences. A slot does not imply equal effort across event and window investigations.

| Strategy | Window / event leads | Unique underlying events | Positive events contained | Positive windows touched | Scenario types |
|---|---:|---:|---:|---:|---:|
| Window only | 37 / 0 | 6,546 | 2,473 | 14 | 9 |
| Event rarity only | 0 / 37 | 37 | 16 | 7 | 2 |
| Security-rule reserve | 30 / 7 | 6,546 | 2,473 | 14 | 9 |
| Rarity reserve | 30 / 7 | 6,546 | 2,473 | 14 | 9 |
| Ungroupable-rarity reserve | 30 / 7 | 6,546 | 2,480 | 14 | 10 |

The ungroupable reserve adds seven positive events and the otherwise excluded scenario type. Its boundary tie contains 12 supplied positives, giving seven hits under every ordering of that tie. The general rule and rarity reserves add no positive coverage. Rarity backfilling avoids 93 already contained occurrences. Positive-window “touched” means at least one member is reviewed; an event-only touch is not a complete-window investigation. The same unique-event total in the mixed queues occurs because the displaced seven window leads are singletons, not because a workload reduction is guaranteed. The expanded event path makes all 112 positives outside windows available for ranking; seven are selected by this particular allocation, not all 112.

At illustrative one-minute event and five-minute window costs, window-only effort is 185 minutes and each mixed strategy 157 minutes. At one/two minutes it is 74 versus 67; at two/ten it is 370 versus 314. These are explicit assumptions, not analyst observations or financial savings. Case selections and actual records are described in the investigation cases.

Whole-archive top K assumes knowledge of the complete scored population. In the additional hourly simulation, completed windows receive ceil(5%) quotas in each occupied UTC hour, without carryover. LR finds only 2/14 positives in 47 leads, while volume finds 3/14. Event LR finds 303 positives in 1,212 leads, compared with 740 in the whole-archive 1,205-event queue. Per-hour rounding and attack concentration make these capacities and rankings different; a globally useful ranking need not allocate sufficient reviews during an attack-heavy hour. The simulation retains the non-prospective archive-trained model, assumes event availability, and does not establish production performance or measure CloudTrail delivery lag.

Frozen thresholds also drift. The original validation 5% threshold generates 193 test alerts for count and 72 for LR, rather than 37. Separately calibrated 1% benign-FPR thresholds generate 148 and 51 alerts. Their intended rates are not preserved under this population shift. Observed five-minute containment waits range from 27 to 299 seconds for detected scenarios; these omit delivery delay and should not be read as online response times.

The retained reference runtime measurements separate normalization, feature construction and scoring. The revised pipeline measurements process the actual 24,087 events, construct complete-member behavior/history, score the three practical event methods and window LR, and export the offline application. A warmup and three repeats give a median of 36.96 seconds, ranging from 35.54 to 37.58 seconds; feature preparation dominates elapsed time. Peak sampled process RSS is 610,971,648 bytes, and the four saved bundles in this run total 17,287 bytes. Hardware/software context is recorded. RSS includes resident libraries, models and data; the two runtime suites cover different scopes. The application retains event coverage outside windows and requires no AWS credentials, remote service or database.

## 11. Operational evaluation, explanations and investigation study

The chronological evaluation extends the whole-archive comparison to eight fixed event/window methods and two hybrids, with 488 primary and 288 cost/depth sensitivity conditions across Ariel, BOTS and two WitFoo views. The scheduler receives available evidence, scores and stable occurrence keys. Labels are joined only after review. Equal-time batches share the same past-only cutoff; stable keys resolve queue order. Window availability includes closure/lateness, and hybrid queues suppress overlapping evidence at review time.

Frozen admission retains development thresholds. Rolling admission uses the previous 500 scores after a 100-observation warmup, with a 5% strict-above-cutoff rule. Capacity admission bounds pending estimated work and evicts lower-priority leads. Each result distinguishes admission, review start/completion, pending work, eviction and unfinished work at the horizon. A completed lead is not an independently adjudicated incident.

The archived Ariel standard profile assumes two analysts, 30 seconds to open a lead, ten seconds per inspected event and a 20-event cap. At 15-minute lateness with event-score evidence ordering:

| Method / admission | Reviewed occurrences | Confirmed positives reviewed | Modeled analyst minutes |
|---|---:|---:|---:|
| Event LR / frozen | 2,560 | 1,272 | 1,706.85 |
| Event LR / rolling | 1,078 | 151 | 718.67 |
| Window LR / frozen | 935 | 137 | 191.83 |
| Window LR / rolling | 856 | 137 | 170.17 |
| Hybrid LR / frozen | 3,321 | 1,296 | 1,817.85 |
| Hybrid LR / rolling | 1,824 | 263 | 844.00 |
| Hybrid LR / capacity | 4,759 | 549 | 2,398.17 |

These are frozen historical measurements. Current numerical replays can differ as described below. Frozen Event LR leaves 2,002 pending leads and frozen Hybrid LR leaves 1,949. Capacity Hybrid LR evicts 21,046 leads. Changing review depth also changes the question: unlimited frozen Window LR reviews all 2,473 window-contained positives at about 1,382 minutes, but its conditional positive-latency P95 is about 430 minutes; depth 100 reviews 609 at about 538 minutes. Lower workload alone can reflect missed or deferred evidence. Deadline coverage therefore uses all confirmed positives as its denominator and reports unavailable evidence explicitly.

WitFoo unique Event LR generates 8,900 frozen leads versus 388 rolling leads, about 5,933 versus 259 modeled minutes. These quantities describe workload on the qualified transport, without a verified detection denominator. BOTS supports confirmed-evidence coverage only. Neither external cohort supplies an enterprise effectiveness estimate.

The enterprise decision method evaluates explicit coverage, latency, backlog, utilization and generalization requirements on matched conditions. Each criterion can be met, failed or unknown. Any known failure makes the candidate fail while unknown criteria remain reported. A candidate passes only when every required criterion is supported and met. Pareto comparisons expose workload/coverage trade-offs without collapsing unknown evidence or assumed costs into an accuracy claim. Detailed findings remain in the [operational report](WBS4_Results_EN.md), enterprise method and [deadline/SOC report](WBS55_Results_EN.md).

The six Streamlit views connect these comparisons to chronological replay, evidence inspection, SOC review and research evidence. Critical-service designation and simulated response request, rejection, approval and restoration are session-local policy demonstrations. They do not change AWS resources or establish incident truth. Archived comparisons and supplied local replays are labeled separately; the synthetic fixture is teaching data.

Additional fixed Decision Tree and Gradient Boosting comparisons use the original development split. Event Tree and both Gradient Boosting representations achieve validation AP 1.0; Window Tree is 0.03125. Only four validation-positive events in one positive window make these weak selection evidence, so the operating models remain unchanged. Linear SHAP covers four model/cohort groups and six actual cases; its additivity check has maximum observed error below 9e-15. Contributions explain the fitted score rather than causal attack factors. PCA and LOF novelty diagnostics, IF and transparent controls add 40 condition rows and ten held-fold summaries. Results vary across the three sparse scenario-block holdouts; no general improvement is established. See the [additional comparison report](WBS7_Followup_EN.md).

Frozen percentile bands saturate: archived rolling Hybrid LR marks 1,031/1,133 Ariel leads High, all 438 BOTS leads High and all 435 WitFoo unique leads High. Causal relative urgency reduces the High share to roughly 18%, 28% and 27%, using past available observations and showing reference availability. It is a display and review-priority aid; admission, model scores and detection coverage do not improve merely because tiers spread out.

The student paired-review implementation prepares two disjoint 60-record forms, each with six positives, and four counterbalanced raw/prioritized assignments. Participant HTML excludes organizer labels; anonymous CSVs record timing, opened records and flag/skip dispositions. The evaluator rejects incomplete, duplicate and inconsistent submissions. Automated browser observations test mechanics only and are explicitly synthetic. This V1 protocol is historical; the completed V3 study is reported below. Assumed professional review costs have not been empirically validated by this study.

### Duty hours, queue ordering and the revised review study

The [feedback evaluation](Feedback_Revision_EN.md) separately tests actual queue ordering under three duty/cost profiles: continuous fixed effort, synchronized daily shifts with a half-hour break, and shifts with deterministic per-key effort variation within +/-50%. It uses 162 matched conditions across Ariel, BOTS and WitFoo unique, three existing methods, two admission policies and frozen/causal/guarded ordering. The guarded comparator prevents relative priority from lowering frozen priority; it does not establish resistance to distribution shift. Completed evidence review remains distinct from successful analyst identification. Columns using 50%, 75% or 100% conditional identification are hypothetical sensitivity calculations.

Unlike the earlier display-tier comparison, changing queue ordering can change completed evidence. In the archived Ariel comparisons, relative ordering improves coverage in two conditions, reduces it in two and leaves fourteen unchanged, with changes from -6.07 to +4.95 percentage points. Shift alignment strongly affects deadline outcomes. The current same-model replay preserves confirmed and deadline coverage across all 162 conditions, with 27 workload/timing rows differing from the archived numerical realization. The original evidence remains unchanged.

The revised V2 study adds a simple rule-ranked condition to chronological and LR-ranked review. Three disjoint 60-record forms match observable label/scenario, service/API and context-availability strata. Six assignments balance condition order and form/condition pairing when all slots are used. Matching observed composition does not establish equal perceived difficulty. Timing separates selection, detail construction, active review and hidden-tab intervals; inspected-positive coverage is distinct from correctly flagged evidence. V1 remains available for historical reproduction and its observations must not be mixed with V2. V2 was a pilot; V3 used fresh forms and its observations are analyzed separately.

The app exposes duty/cost and queue-order controls, retains their state across views and keeps differently configured saved runs in separate matched comparisons. SOC review counts unresolved High alerts separately from priority history, supports review-state filters and shows per-lead grouped linear SHAP only when the local export passes model/score/additivity checks. These are explanations of the fitted LR score, without a causal or incident-certainty interpretation.

### V3 novice-user review and AI role-play

The final V3 study compares chronological, Rule-assisted and ML-assisted workflows using three disjoint matched forms of 12 records, with an eight-minute maximum per condition. Fresh records exclude the V2 target event IDs. All workflows provide sanitized observed fields and earlier actor/source activity; the assisted workflows add their respective alert cues and explanations. There is no verified organizational authorization registry. The supplied study report describes three novice team members completing all conditions in assignment slots 1, 4 and 5. Individual assignments and prior experience could not be independently checked from the available aggregates. AI tools and external research were freely permitted, but actual use was not measured. The sample is enriched and exploratory; it cannot estimate production prevalence or professional analyst performance.

| Condition | Confirmed evidence opened | Positive Flag | Positive Unclear | Positive Skip | Benign Flag | Total elapsed seconds |
|---|---:|---:|---:|---:|---:|---:|
| Chronological | 9/9 | 2 | 3 | 4 | 5 | 852.56 |
| Rule-assisted | 9/9 | 3 | 4 | 2 | 4 | 1340.22 |
| ML-assisted | 9/9 | 3 | 6 | 0 | 4 | 1117.95 |

Rule and ML had identical direct positive and benign flag counts. ML had 16.6% less total observed time than Rule; early task termination and individual differences limit this comparison. If Unclear must receive follow-up, the confirmed evidence retained is 5/9, 7/9 and 9/9, with 14, 13 and 16 total candidates respectively. Unclear requires further investigation and is distinct from identification. These are descriptive novice-user findings and not statistical or causal estimates. The [aggregate results](../research/wbs7/evidence/study_v3/human_condition_summary.csv) and [study report](WBS73_Human_Results_KO_EN.md) preserve the interpretation; individual responses and answer keys are excluded from public artifacts. One local V3 participant export was located and checked privately with the regenerated public study key. The other exports and original organizer key were unavailable, so this does not independently reconstruct the three-person aggregates; label-dependent partial results remain conditional on key equivalence.

Six separate AI role-play reviewers covered the six assignments and gave 216 judgments on 36 unique records. Each condition has 72 repeated judgments, 18 positive-label judgments and 15 positive Flags. All three retained 16/18 positives when Unclear is included. ML resulted in 26 combined follow-up candidates against 27 for each alternative. All roles viewed every record; no human timing was measured. This is a separate simulated judgment exercise, not six expert SOC participants. Original role-play input and decision JSON were unavailable, so the reported six-reviewer/36-record design is supported by the supplied study documentation; only the aggregate counts and rates could be independently checked. [Aggregate results](../research/wbs7/evidence/study_v3/persona_condition_summary.csv) and [role-play report](WBS73_Persona_Results_KO_EN.md).

### Enterprise adoption and operational accountability

We translate the fixed research evidence into six non-compensatory enterprise requirements: total modeled analyst minutes, P95 wait for started leads, confirmed-evidence coverage, unconditional deadline coverage, scenario macro coverage and unresolved admitted fraction. A violation cannot be offset by another favorable score. Unknown required evidence remains unknown. A pass supports exploratory pilot eligibility; independent labeled prospective validation is still unavailable.

| Illustrative organization | Analyst slots | Time budget (minutes) | P95 wait max | Coverage min | 60-min coverage min | Macro min | Unresolved max | Eligible / 30 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Resource constrained | 1 | 360 | 90 | 5% | 3% | 15% | 10% | 3 |
| Balanced | 2 | 900 | 90 | 10% | 8% | 35% | 10% | 1 |
| Latency critical | 4 | 1800 | 60 | 50% | 30% | 50% | 10% | 0 |

The eligible methods are Window LR with frozen or rolling admission and Window RF with rolling admission for the resource-constrained profile, and Hybrid LR with rolling admission for the balanced profile. These are illustrative requirements, not recommended production cutoffs; the profiles also differ in assumed review cost. The resource-constrained least-effort eligible candidate completes 137 confirmed occurrences versus 106 for its matched same-unit simple baseline, saving 245 modeled minutes. The balanced eligible candidate completes 263 versus 112 at 376 additional minutes, or 24.1 additional confirmed occurrences per added modeled analyst hour. These are completed evidence occurrences, not incidents prevented or economic loss avoided. No candidate meets the latency-critical profile. Across the 90 matched conditions, 22 of the 84 conditions with zero unfinished leads have capacity exclusions. This demonstrates why an unresolved-admitted measure must include both capacity exclusions and unfinished work; pre-admission rejection and unconditional evidence coverage remain separate measures. Specifically, standard-profile capacity Hybrid LR admits 24,816 leads and evicts 21,046, with zero unfinished: 21,046 / 24,816 = 84.81% unresolved admitted. Threshold-rejected leads are outside this denominator.

The 15 requirement variations per profile produce 1,350 re-evaluations, not independent model tests. Both resource-constrained LR candidates and the balanced Hybrid LR candidate pass 11/15 variations. No candidate passes the jointly tightened criteria; the latency-critical profile also has no match under joint relaxation. Reusing nine WBS7 duty/cost/order conditions shows that the balanced candidate passes all three continuous fixed conditions and fails all six shift conditions. Its illustrative score-ordered 60-minute coverage changes from 9.86% to 0%, although 250 vs 263 confirmed occurrences are ultimately reviewed. This motivates testing actual shifts, review effort and service deadlines before deployment.

The [practical guide](WBS6_Enterprise_ML_Adoption_Practical_Guide_KO.md), [English adoption results](WBS6_Evidence_Constrained_Model_Adoption_EN.md), and reproduction evidence document the adoption gate, marginal baseline value, and audit fields. The decision process is consistent with the organization-specific risk prioritization direction of [NIST CSF 2.0](https://doi.org/10.6028/NIST.CSWP.29), [SP 1301 Organizational Profiles](https://csrc.nist.gov/pubs/sp/1301/final), and [SP 800-61r3](https://csrc.nist.gov/pubs/sp/800/61/r3/final); these references do not prescribe our thresholds or establish novelty. Social contribution lies in making procurement decisions, uncovered workload and missing evidence visible to resource-constrained organizations. Actual prevention of breaches or social harm needs prospective field validation.

## 12. Numerical reproducibility

Two historical references remain distinct: the published benchmark and the audited WBS1-3 result. Earlier WBS4's numerical realization matched all 4,275 audited cells and 4,269 published cells. The current pinned Windows realization matches all 4,275 published cells and 4,269 audited cells. This is not a reference swap: both tables and every per-cell difference are preserved.

| Audited metric | Archived | Current realization |
|---|---:|---:|
| Event LR ROC-AUC | 0.9197479088356136 | 0.9197353149821699 |
| Event LR 10% maximum tie hits | 1,745 | 1,746 |
| Event LR 10% expected tie hits | 1,168.828664230613 | 1,169.0746753246754 |
| Event LR 10% cutoff ties | 2,463 | 2,464 |
| One-minute max-event LR AP | 0.443885122903552 | 0.4431256615828887 |
| One-minute max-event LR ROC-AUC | 0.9345405203069438 | 0.9346341006924948 |

The data archives, split membership, original feature/configuration definitions and strict threshold/sorting semantics are checked independently. The package labels agree (Python 3.12.10, NumPy 2.4.4, pandas 3.0.2, SciPy 1.17.1 and scikit-learn 1.9.1), but those labels do not pin the BLAS CPU dispatch, reduction path or original fitted numerical state. The earlier coefficient audit found that all 13 inspected local Event LR fits shared coefficient-byte SHA-256 `8dc4371c6f4a1f288b4070a228b25c96a4bd0572a7ac1a3607830fff89dacae7`, intercept -8.708433296653107 and 210 features. None has the archived model-file hash. Different serialization hashes alone do not prove coefficient differences, but archived calibration values also differ: Event LR workload threshold is 0.002318921044363371 versus local 0.0023189210062527182. Fourteen workload/FPR calibration records differ across event and matched LR representations; for example Event LR's benign-calibration alert count is 36 archived versus 39 local. Exact original coefficients and row scores are unavailable, so the original fitting divergence cannot be reconstructed conclusively from manifests alone.

A controlled experiment holds current coefficients, preprocessing, rows and cutoffs fixed and changes only arithmetic reduction. The affected benign occurrence is `3f37e20539002786059903a8ea1c12996cf9ca337088db4aa0b14c00cc8e2f99:00000000`, timestamp 2026-02-17 23:01:55 UTC. Its native score and cutoff are both `0x1.2ff213c489ab7p-9`. At this arrival the rolling policy has only 18 preceding observations, so it uses its frozen warmup cutoff. Fortran-layout scoring produces `0x1.2ff213c489ae7p-9`, 48 representable steps higher, while the cutoff stays fixed. Row-dot and compensated-sum diagnostics also cross it. Strict greater-than admission changes from false to true. Event LR rolling admissions become 1,078 instead of 1,077; the 55 window admissions make Hybrid LR 1,133 instead of 1,132. This demonstrates the exact one-lead mechanism in the available model, without proving that the unavailable archived model crossed this same occurrence.

The maximum fixed-model Event LR probability change for native versus Fortran layout is 2.78e-15. The affected warmup score is approximately 0.002319, so saturation near probability one is not the complete explanation. Large exact tie groups elsewhere explain ranking/AP/AUC changes. Row-dot scoring recovers the archived one-minute max-event AP but not its ROC-AUC. Controlled OpenBLAS Nehalem/Sandybridge dispatch produces 1,079 Event LR rolling admissions, demonstrating another numerical realization without recovering the full archive. Stable sorting cannot repair changed input score equalities.

The full current operational replay differs from the archive in 31/488 primary and 46/288 sensitivity rows. Confirmed coverage and all 1,220 scenario rows agree. Maximum observed primary differences are six reviewed occurrences, five modeled analyst minutes and about 3.33 minutes of a conditional latency statistic. The benchmark's main five-minute coverage comparison, transfer failure and workload/latency trade-offs remain supported. Exact workloads and marginal requirement thresholds must be evaluated against the chosen run, rather than mixing archival and current scores.

The final integrated rerun reproduced these discrepancy counts: 31/488 primary rows, 46/288 sensitivity rows and 27/162 feedback rows differ numerically from the archive; all 1,220 scenario rows and confirmed-coverage comparisons agree. Reapplying the adoption gates to the freshly generated matrix preserves the same four eligible method/policy configurations. For balanced rolling Hybrid LR, current modeled time is 843.3333 minutes rather than archived 844.0; the current matched increment is 375.3333 minutes and 24.1385 additional positive occurrences per added modeled hour, versus archived 376 minutes and 24.0957. The report's earlier operational and adoption tables describe archived conditions. These small numerical differences are retained separately and do not justify changing scoring, tolerances or historical expectations.

Changing score rounding, epsilon ties or compensated reduction would introduce a new scoring convention and would not reconstruct missing archival coefficients. The frozen scorer and strict comparisons therefore remain unchanged. `scripts/trace_numerics.py` makes the arithmetic experiment repeatable and exports local score/history traces. The default reproduction and archival UI test remain strict. An explicit functional-completion option accepts only the documented six-cell profile while recording historical exactness as false. Current operational parity additionally requires a checksummed same-run CSV and matching model-lock/protocol provenance. No historical expected values or tolerances are changed.

## 13. Conclusions and limitations

Supervised ranking is useful within Ariel at the examined investigation capacity, and LR benefits from collective representation relative to its first-event control. RF's equally complete first-event coverage prevents a general claim that aggregation is necessary. IF does not provide competitive ranking with the full representation, and its volume-only sensitivity shows that more context can hurt one-class anomaly detection.

The LR ablations attribute part of the improvement to volume and diversity, while contextual categories contribute to the joint representation. Security shares are neither necessary for full top-budget coverage nor evidence that individual credential actions drove the score. History adds no reliable benefit in these short streams. Unfamiliar-type detection remains poor for the supervised event models, and the macro analysis prevents a large scenario from determining the entire conclusion.

Cross-environment performance is not supported for the original model. Several simpler and semantic representations improve ranks in the single BOTS case, with trade-offs on Ariel and no independent confirmation. Rules and rarity remain useful for individual operations; volume remains an effective transfer reference. The dual-path application demonstrates an additional coverage opportunity for records that cannot be grouped into principals. It does not establish measured analyst efficiency.

The main limits are the small number of independent positive groups, non-prospective archives, controlled workload/attack generation, incomplete incident labels in BOTS, overlapping scenarios within windows, limited longitudinal context and previously examined evaluation sets. WitFoo adds an external workload corpus, but no independently labeled third detection benchmark was available; it does not resolve the shortage of independent low-volume credential incidents. New independent incident evidence would be needed to confirm the exploratory feature and queue findings. Within the available evidence, the practical recommendation is to retain complementary event, behavioral and transparent baseline views and assess realized workload before transfer. Use explicit non-compensatory requirements, unresolved workload accounting, marginal baseline value and operational stress tests to reject or defer unsupported adoption decisions. The novice and AI role-play results support further human-factors work, without establishing professional SOC performance. The hosted demo presents aggregate evidence and synthetic workflows; actual response actions are simulated.

## Reproduction and supporting material

The [README](../README.md) gives the primary commands; the reproduction guide explains outputs and the separate historical BOTS environment. The [reference protocol](experiment_protocol.md) and additional protocol specify comparisons. The final integrated notebook is [`MISSUSE_Final_Integrated.ipynb`](../MISSUSE_Final_Integrated.ipynb). Earlier executed notebooks are in `ariel/`, bilingual original work in `botsv3/`, reference results in `results/benchmark/`, and exploratory results in `results/feature_analysis/`, `results/transfer/` and `results/investigation/`. Earlier project revisions remain available through commit `048cc99a89ff8150fba915cbe100019f3bead51a`. The historical integration checks describe the earlier team's verification and are not fresh results. The independently executed final notebook and repository checks are recorded in Final Reproducibility Verification, with machine-readable commands and outcomes under `verification/`. The integrated notebook retrains representative models and analyzes the complete archived evidence; the separate canonical runner fits all 95 configurations. The primary submitted notebook contains fresh raw-Ariel outputs and also supports archive-only execution. Windows is the verified platform.

The submission feedback follow-up adds three WBS6 Enterprise Decision presets and labels the latest
committed verification separately from historical counts. The Korean report now follows the four
research questions and keeps the archived and fresh values separate. See the release verification for the scope of these changes.
