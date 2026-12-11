# MissUse WBS 7.3 V3 참가자 실험 결과

> Archived project document. The [assessment evidence index](../EVIDENCE.md) lists the public files and the integrated notebook. File paths quoted in the text refer to the original research workspace.

## 실험 조건 및 자료 검증

- 참가자 3명 모두 세 조건을 완료했다(균형 배정). 실제 제출 CSV의 108개 과제별 로그 관측을 별도 보관 중인 V3 정답 자료와 대조했다. 평가 코드는 3명 완료, 0명 미완료로 판정했다.
- 참가자는 보안관제 경험이나 사전지식이 없는 팀원이다(팀 책임자 확인). 모집된 전문 관제 분석가 표본이 아니다.
- 각 사람은 시간순, Rule 지원, ML 지원을 각각 12개 로그와 최대 8분의 조건에서 수행했다. 세 조건에서 각 36개 로그 판단, 각 조건에 데이터셋 악성 라벨 9건이 포함되었다. 참가자별로 각 조건의 표본은 서로 달랐으며, 순서 및 표본 배정은 세 참가자 사이에 균형을 맞췄다.
- AI, 검색 및 참고자료 사용을 허용했다. 실제 도구 사용 여부와 사용량은 측정하지 않았다. 이전 V2 경험의 학습 효과도 가능하다.

## 정량 결과

| 지표 | 시간순 | Rule 지원 | ML 지원 |
|---|---:|---:|---:|
| 검토 대상으로 제공된 로그 | 36 | 36 | 36 |
| 열람한 서로 다른 로그 | 33 | 33 | 32 |
| 데이터셋 악성 라벨 로그 열람 | 9/9 | 9/9 | 9/9 |
| 악성 라벨 Flag | 2/9 (22.2%) | 3/9 (33.3%) | 3/9 (33.3%) |
| 정상 라벨 Flag | 5 | 4 | 4 |
| 전체 Flag | 7 | 7 | 7 |
| 전체 Unclear | 7 | 6 | 9 |
| 악성 라벨 Unclear | 3 | 4 | 6 |
| 악성 라벨 Skip | 4 | 2 | 0 |
| 총 조사 소요시간(초) | 852.56 | 1340.22 | 1117.95 |
| 참가자별 평균 소요시간(초) | 284.19 | 446.74 | 372.65 |
| 참가자별 중앙값 소요시간(초) | 317.65 | 475.49 | 331.04 |
| 전체 상세기록 열기(반복 포함) | 54 | 60 | 44 |
| 이력 조회 횟수 | 22 | 31 | 25 |
| CloudTrail 필드 조회 횟수 | 12 | 11 | 13 |

Flag는 참가자가 추가 조사 필요성을 직접 표시한 결과다. Unclear는 근거 부족으로 판단을 보류한 결과다. 데이터셋의 악성 라벨은 사후 평가의 기준이며 실제 사고 확정 결과가 아니다. 단순 Flag의 정밀도는 시간순 2/7, Rule과 ML 각각 3/7이다.

### 후속 조사 후보에 판단 보류를 포함한 경우(별도 민감도 분석)

| 지표 | 시간순 | Rule 지원 | ML 지원 |
|---|---:|---:|---:|
| 전체 Flag 또는 Unclear | 14 | 13 | 16 |
| 악성 라벨 Flag 또는 Unclear | 5/9 (55.6%) | 7/9 (77.8%) | 9/9 (100%) |
| 정상 라벨 Flag 또는 Unclear | 9 | 6 | 7 |

ML 조건에서는 악성 라벨 로그가 모두 추가 조사 또는 판단 보류 상태로 남았다. 그러나 Unclear 6건의 악성 여부는 참가자가 식별하지 못했다. 이를 악성 탐지율 100%로 표현할 수 없다. 또한 모든 Unclear를 후속 조사로 이관한다면 ML 조건이 Rule보다 3건 더 많은 후보를 생성한다. 후속 조사 비용은 이번 실험에서 측정되지 않았다.

## 조건별 비교

ML과 Rule은 악성 Flag 3건, 정상 Flag 4건으로 동일하다. Rule 대비 ML의 총 측정 시간은 222.27초(16.6%) 낮았다. 참가자별 ML−Rule 소요시간 차이의 중앙값은 −77.81초였다. 시간순 조건의 조기 종료 사례가 있어 소요시간을 판단 결과와 함께 해석한다. 개별 참가자의 결과는 로컬에 보관한다.

## 해석 및 한계

1. 이 실험은 관제 경험과 사전지식이 없는 참가자가 각 조사 지원 화면을 사용할 때 나타난 행동과 판단을 평가한 탐색적 사용성 실험이다. 전문 SOC 분석가의 탐지·조사 성능을 추정할 수 없다.
2. ML은 Rule과 동일한 악성 Flag 및 정상 Flag 결과에서 관측 조사 시간이 더 짧았으며, 악성 라벨 로그를 Skip으로 분류하지 않았다. 초보 사용자가 불확실한 증거를 후속 조사 대상으로 유지하는 데 도움이 될 가능성을 관찰했다. 다만 판단 보류가 증가했으므로 후속 조사 부담이 감소했다고 주장할 수 없다.
3. 모든 조건에서 악성 라벨 9건이 열람되었음에도 Flag 결과는 2~3건에 그쳤다. 단순 경보 또는 설명만으로 초보 사용자가 악성 여부를 정확히 판단하기에는 어려움이 남는다. 실제 IAM 권한과 정상 사용자의 업무 맥락이 없으므로 이를 모델의 한계만으로 귀속할 수 없다.
4. 참가자 3명, 악성 라벨 9건/조건, 선별된 연구 표본을 사용했다. 악성 여부와 경보 특성을 고르게 배정했으며, 일반 클라우드 로그의 유병률 또는 실운영 성능을 추정하지 않는다. 표본 수가 적고 반복 관측이므로 통계적 유의성과 인과효과를 주장하지 않는다. AI 사용 여부/량, 개인별 전공지식 차이, V2 선행 경험, 표본 난이도, 개인별 조기 종료의 효과를 분리할 수 없다.
5. WBS4의 시뮬레이션 결과와 별개의 관찰 근거로 함께 보고한다. WBS7.3의 목표는 UI를 통한 초보자 조사 지원과 사용자 행동을 탐색하는 것으로 정의한다. 결과를 모델 단독 분류 성능 또는 실제 사고 대응 성공률로 해석하지 않는다.

## English summary for the team

All three novice participants completed the three V3 conditions. Across 36 records per condition, all nine dataset-positive records were opened in every condition. Chronological review, rule-assisted review, and ML-assisted review escalated 2, 3, and 3 positive records respectively, with 5, 4, and 4 benign-record flags. Total observed task durations were 852.56, 1,340.22 and 1,117.95 seconds. ML-assisted review took 16.6% less total time than rule-assisted review with identical flag counts. It also left all nine dataset-positive records either flagged or unclear, compared with five and seven for chronological and rule-assisted review. Unclear means evidence was insufficient, so this is potential follow-up coverage rather than confirmed detection. If all unclear cases are routed for follow-up, ML produces 16 candidates compared with 13 for rules. Participants had no prior SOC experience or knowledge, and AI assistance was freely permitted but not measured. These results describe exploratory novice-user behavior and cannot establish professional SOC performance, causal AI effects, or operational workload reduction.
