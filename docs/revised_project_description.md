# Budget-Aware Detection of Suspicious AWS Activity Using Machine Learning and Behavioral Analysis

> Archived project document. The [assessment evidence index](../EVIDENCE.md) lists the public files and the integrated notebook. File paths quoted in the text refer to the original research workspace.

Security Data Analysis · Team MISS U's

Cloud security analysts cannot investigate every API request. High activity volume may indicate abuse or legitimate automation, while a single credential or policy operation may deserve attention. This project asks which ranking methods provide useful security coverage at a limited investigation capacity.

We compare volume, API rarity and security-operation rules with Logistic Regression, Random Forest and Isolation Forest. Individual-event models preserve records without usable principals. Five-minute identity windows capture volume, diversity, request outcomes, operation composition and client context. Matched first-event and event-aggregation controls examine whether collecting more behavior improves ranking. Fixed feature-group comparisons and past-only history explore what the learned representation contributes.

Ariel supplies a controlled labeled benchmark. BOTS v3 supplies a separate partial-label incident case with two confirmed events and no verified benign population. The original IAM credential-misuse motivation remains part of the research, but most Ariel positives concern broader S3/API activity. The original proposal and appendix are retained in the repository root.

The evaluation emphasizes actual positive counts at fixed review capacities, scenario coverage, unfamiliar behavior, automation-proxy false alerts and cross-environment ranking. Additional comparisons on previously examined evaluation data are exploratory. A standalone offline application links individual events and behavioral windows to the same underlying evidence, making their coverage and workload trade-offs inspectable.

The contribution is an experimental and practical comparison of investigation strategies. Standard algorithms are used without claiming algorithmic novelty. The report explains both the supervised advantage within Ariel and its failure to retain that advantage on the BOTS case.
