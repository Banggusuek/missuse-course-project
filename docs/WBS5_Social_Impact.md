# Social impact and organizational use cases / 사회적 기여

## Contribution

Cloud security teams have to balance the detection of relevant evidence with finite analyst time, queue delay and organizational resource constraints. This project offers a transparent framework for evaluating whether a detection and investigation approach meets a particular organization's needs. It compares simple baselines, fixed supervised and unsupervised methods, and hybrid policies under the same observation and budget assumptions. The workbench exposes scenario coverage, actual completed evidence reviews, workload, delays and missing ground truth together.

## Evidence-based scenarios

| Scenario | Research experiment and action | What can be concluded |
|---|---|---|
| Small SOC with limited analysts | Use the constrained capacity profile and explicit wait/backlog constraints. Compare frozen, rolling and capacity-aware admission, reporting admitted leads and completed reviews. | Estimate workload feasibility under declared assumptions and identify the measurements needed for a deployment decision. |
| Cloud organization receiving delayed and repeated signals | WitFoo unique and occurrence cohorts show substantially different arrival volume; 15-minute allowed lateness retains 13,227 of 15,142 groupable unique events, versus 573 at zero additional allowance. | Assess data availability and duplicate handling before setting a monitoring policy. The unlabeled cohort does not establish detection accuracy. |
| Financial services with an internal risk-governance process | The OCC's Capital One notice cites deficiencies in risk assessment before cloud migration and remediation. An organization can use the workbench to document acceptance criteria, evidence sources and unresolved requirements. | Illustrative governance scenario; the $80 million penalty is a historical fact and no monetary savings are attributed to this project. [OCC notice](https://occ.gov/news-issuances/news-releases/2020/nr-occ-2020-101.html) |
| Rapid incident investigation | Cloudflare's 2023 incident report describes prompt investigation and independent forensic analysis. The workbench models time to available lead, waiting and completed evidence review. | Compare policies using an organization-defined investigation-time target; no retrospective causal claim about the historical incident. [Cloudflare report](https://blog.cloudflare.com/thanksgiving-2023-security-incident/) |

## Concrete empirical rationale

In the exploratory Ariel standard profile, Window LR reviewed 137 confirmed positives at a 20-event limit and 2,473 at unrestricted review. Analyst time increased from 191.83 to 1,382.33 minutes, and unrestricted-review conditional detection latency P95 was 430.03 minutes. This illustrates that a window containing relevant activity can still require significant analyst effort before evidence is actually discovered. In WitFoo unique, frozen Event LR admitted 8,900 leads while a causal rolling policy admitted 388; independent malicious ground truth is unavailable. Both observations support enterprise requirement-based comparison, with unknowns preserved rather than converted to false-positive estimates.

## 사회적 의미

관제 인력과 조사 시간이 제한된 조직이 ML 기반 클라우드 보안 탐지 방식을 도입하기에 앞서, 필요한 성능·업무량·지연 조건을 검증할 수 있게 한다. 과도한 경보나 조사 지연을 사전에 발견하고, 근거가 부족한 평가 항목을 명시해 조직이 검증 비용과 보안 자원을 합리적으로 배분할 수 있도록 지원한다. 실제 침해사고의 예방 효과는 별도 현장 연구가 필요한 가설이며, 본 연구의 실험 결과는 탐색적 비교와 의사결정 지원 방법의 실증으로 해석한다.
