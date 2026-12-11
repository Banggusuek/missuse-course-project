# MissUse WBS 7.3 다중 관제 역할 모의 실험

> Archived project document. The [assessment evidence index](../EVIDENCE.md) lists the public files and the integrated notebook. File paths quoted in the text refer to the original research workspace.

## 실험 목적과 방법

기존 V3의 관제 사전지식이 없는 팀원 3명의 사용자 실험을 보완하기 위해, AI가 서로 다른 관제 직무 관점을 가진 6개 역할로 판단을 제출하는 블라인드 모의 실험을 추가했다. 각 역할은 독립적인 대화 환경에서 지정된 입력만 열람하고, 정답과 다른 역할 판단을 제공받지 않았다. 각 역할은 기존 V3의 3개 조건을 각 12건씩 모두 검토했다. 관측된 필드와 이전 이력은 동일한 구성으로 제공했으며 Rule 및 ML 조건의 자동화 단서는 해당 조건에만 제공했다. 정답 대조는 판단을 저장한 후 수행했다. 6개 Slot을 모두 사용했으며, 정확히 216개의 판단(조건별 72개)이 검증되었다. 36개의 고유 로그가 각각 조건별로 두 번 등장한 반복 판단이다.

| Slot | 역할 |
|---|---|
| 1 | L1 alert triage analyst |
| 2 | L2 escalation analyst |
| 3 | IAM security analyst |
| 4 | Cloud infrastructure analyst |
| 5 | Detection engineering analyst |
| 6 | SOC shift lead |

모든 로그를 검토하도록 설계했으므로 실제 사용자 시간 제한과 업무량 실험을 재현하지 않는다. 모의 소요시간은 기록하거나 생성하지 않았다. 판단 규칙은 Flag(추가 조사 요청), Unclear(근거 부족), Skip(추가 조사 요청하지 않음)으로 일치시켰다. Flag 적중은 데이터셋 악성 라벨 기준의 사후 집계이며 실제 사고 확정이나 차단 결과가 아니다.

## 집계 결과

| 지표 | 일반 로그 | Rule 지원 | ML 지원 |
|---|---:|---:|---:|
| 전체 판단 | 72 | 72 | 72 |
| 악성 라벨 판단 대상 | 18 | 18 | 18 |
| 악성 Flag | 15 | 15 | 15 |
| 정상 Flag | 4 | 4 | 5 |
| 전체 Flag | 19 | 19 | 20 |
| 악성 Unclear | 1 | 1 | 1 |
| 정상 Unclear | 7 | 7 | 5 |
| 악성 Skip | 2 | 2 | 2 |
| 전체 후속 조사 후보 (Flag 또는 Unclear) | 27 | 27 | 26 |
| 악성 Flag 비율 | 83.3% | 83.3% | 83.3% |
| Flag 정밀도 | 78.9% | 78.9% | 75.0% |
| 후속 조사 후보에 포함된 악성 비율 | 88.9% | 88.9% | 88.9% |
| 후속 조사 후보 정밀도 | 59.3% | 59.3% | 61.5% |

## 역할별 악성 Flag 건수 (각 조건 악성 라벨 3건)

| 역할 | 일반 로그 | Rule 지원 | ML 지원 |
|---|---:|---:|---:|
| L1 triage | 3 | 3 | 3 |
| L2 escalation | 3 | 3 | 3 |
| IAM | 2 | 2 | 2 |
| Cloud infrastructure | 1 | 1 | 1 |
| Detection engineering | 3 | 3 | 3 |
| SOC shift lead | 3 | 3 | 3 |

각 역할의 조건별 악성 Flag 건수는 동일했다. ML 지원의 전체 Flag는 1건 증가했고, 판단 보류 후보는 2건 감소했다. 판단 보류를 후속 조사에 포함하는 가정에서는 같은 악성 후보 포함 비율에서 전체 후보가 27건에서 26건으로 변했다. 차이는 작고 후속 조사 비용을 측정하지 않았으므로 관제 업무량 감소를 주장할 수 없다.

## 실제 초보 사용자 실험과 비교

| 평가(각 실험 내 조건별 라벨 기준) | 일반 로그 | Rule 지원 | ML 지원 |
|---|---:|---:|---:|
| 실제 팀원 악성 Flag | 2/9 (22.2%) | 3/9 (33.3%) | 3/9 (33.3%) |
| AI 모의 역할 악성 Flag | 15/18 (83.3%) | 15/18 (83.3%) | 15/18 (83.3%) |
| 실제 팀원 악성 Flag 또는 Unclear | 5/9 (55.6%) | 7/9 (77.8%) | 9/9 (100%) |
| AI 모의 역할 악성 Flag 또는 Unclear | 16/18 (88.9%) | 16/18 (88.9%) | 16/18 (88.9%) |

팀원 실험에서 ML은 모든 악성 라벨 로그를 추가 조사 또는 판단 보류 후보로 유지했다. AI 역할 모의 실험에서는 세 방식의 악성 Flag 및 후속 조사 포함 비율이 동일했다. AI 역할의 절대 수치와 실제 초보자의 수치에는 실험 방식, 인지 능력, 시간 제한 및 입력 방식의 차이가 있으므로 관제 전문가의 성과나 경험 수준의 인과효과를 의미하지 않는다. 팀원 실험에서는 AI 사용을 허용했으나 실제 사용량은 측정되지 않았다.

## 연구에 활용할 결과

- 초보 참가자 연구에서는 ML의 조사 누락 완화 가능성이 관찰됐다. 별도 모의 실험에서는 추가 경보가 상세 증거를 해석하는 AI 분석 역할의 악성 Flag 건수를 높이지 않았다.
- 경보 제공의 증분 효과는 제공되는 조사 문맥과 판단 주체에 의존할 수 있다. 실제 숙련 분석가 실험을 수행하기 전에는 경험 수준이 그 차이를 일으켰다고 주장할 수 없다.
- 역할별 판단 차이는 존재했으나 각 역할은 하나의 Slot만 수행했다. 직무 특성, 로그 세트 및 순서의 개별 영향은 분리할 수 없다. 동일한 기반 AI의 역할 지시 변형으로, 6명의 실제 전문 분석가 표본이나 216개의 독립 로그가 아니다.
- 연구 표본의 악성 라벨 비율은 선별된 설계에 의해 결정되었고 실제 관제 환경의 기초 발생률을 나타내지 않는다. 모의 실험의 결과는 재현 가능한 추가 분석 자료로 분리해 보관하며, 인간 실험의 표본 수나 통계적 검정에 합산하지 않는다.

## English summary

Six blinded AI role-play reviewers completed the three existing V3 conditions, yielding 216 judgments on 36 unique records. Every condition contained 72 repeated judgments, including 18 positive-label judgments. All conditions flagged 15 of 18 positives (83.3%) and retained 16 of 18 as either Flag or Unclear (88.9%). ML-assisted review yielded 20 flags and 26 potential follow-up candidates, versus 19 flags and 27 potential candidates for chronological and rule-assisted review. The simulated role-play did not show an incremental improvement in positive-record flagging from ML cues. The human novice study showed a different pattern, with fewer positive records skipped under ML assistance. AI role-play judgments were not observations from professional analysts, and no human timing or workload effect was measured. Treat the two experiments as distinct exploratory evidence.
