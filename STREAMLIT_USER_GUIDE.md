# MissUse Streamlit Dashboard User Guide

> Archived guide. For the current hosted demo, open the [public Streamlit dashboard](https://missuse.streamlit.app/).

[한국어](#한국어) · [English](#english)

## 한국어

### 1. 대시보드의 목적과 실행

MissUse는 제한된 분석가 인력과 조사 시간을 고려하여 AWS CloudTrail 탐지 방식과 관제 운영 정책을 비교하는 연구용 의사결정 지원 도구입니다. 공유받은 Streamlit 앱 주소로 접속하면 왼쪽 사이드바에서 여섯 개 화면을 이용할 수 있습니다.

배포판에서는 사전에 검증된 연구 집계 결과를 조회하고, 합성 로그로 조사 큐 및 대응 워크플로를 시뮬레이션할 수 있습니다. 연구 데이터의 개별 원본 로그와 실제 조직 시스템에는 연결되지 않습니다.

직접 실행하려면 저장소를 다운로드한 후 Python 3.12 환경에서 다음 명령을 사용합니다.

```powershell
python -m pip install -r deployment/requirements.txt
python -m streamlit run deployment/app.py --server.address 127.0.0.1 --server.port 8515
```

브라우저에서 `http://127.0.0.1:8515/`에 접속합니다. 배포판 실행 경로는 `deployment/app.py`입니다.

### 2. 기본 탐색 순서

| 화면 | 활용 목적 |
|---|---|
| Overview / compare | 동일 연구 조건에서 탐지 접근법의 탐지·조사량·지연 지표 비교 |
| Enterprise decision | 기업의 운영 요구사항을 만족하는 후보 확인 |
| Queue simulator | 분석가 인력, 조사 비용, 큐 순서 및 운영 정책 변경 실험 |
| Evidence inspector | 가장 최근 시뮬레이션의 완료 증거와 조사 순서 확인 |
| SOC review | 경보 우선순위, 조사 상태 및 모의 대응 승인 확인 |
| Research evidence | 연구 근거, 모델 설명 및 재현성 정보 확인 |

권장 순서는 **Overview → Enterprise decision → Queue simulator → Evidence inspector → SOC review → Research evidence**입니다.

### 3. Evaluation cohort 선택

왼쪽 **Evaluation cohort**에서 연구 데이터 집단을 선택합니다.

| 데이터 집단 | 해석 범위 |
|---|---|
| Ariel · labeled test | 악성 라벨이 제공된 탐색적 평가 자료. 증거 발견 비율과 업무량 비교 가능 |
| BOTS v3 · confirmed case | 한 사건의 확인된 증거를 중심으로 평가. 전체 정상/악성 라벨은 불완전함 |
| WitFoo · unique events | 중복 제거한 외부 환경의 관제 업무량 비교 |
| WitFoo · all occurrences | 중복 발생을 포함한 외부 환경의 관제 업무량 비교 |

WitFoo의 탐지 정확도와 악성 증거 커버리지는 확인 가능한 라벨이 없어 `NA`로 표시됩니다. BOTS의 커버리지는 확인된 증거에 한정됩니다.

### 4. Overview / compare

1. 사이드바에서 **Overview / compare**와 비교할 데이터 집단을 선택합니다.
2. **Analyst capacity profile**에서 `standard`, `constrained`, `expanded` 중 하나를 선택합니다.
3. **Allowed lateness (minutes)**와 **Within-window evidence order**를 설정합니다. 처음에는 15분 및 Frozen event rule을 사용하면 기본 연구 조건을 조회할 수 있습니다.
4. **Admission policy**를 선택합니다. Frozen threshold는 고정 기준, Causal rolling threshold는 이전 관측을 활용하는 기준, Capacity-aware queue는 조사 용량을 고려한 정책입니다.
5. **Approaches**에서 비교할 접근법을 선택합니다. 모델명 앞의 `E_`는 이벤트 단위, `W5_`는 5분 윈도우 단위, `H_`는 결합 접근법을 뜻합니다.
6. 그래프, Matched-condition results 및 필요 시 **Download CSV**를 확인합니다.

주요 지표의 의미는 다음과 같습니다.

| 지표 | 해석 |
|---|---|
| Log review reduction | 전체 증거 중 완료 조사되지 않은 비율. 높을수록 검토량은 적지만 탐지 품질과 함께 봐야 함 |
| Confirmed coverage | 확인된 악성 증거 중 완료 조사된 비율. 사람이 실제로 악성이라고 판단한 비율과는 구분됨 |
| Coverage within deadline | 전체 확인 악성 증거 중 정해진 시간 안에 조사 완료된 비율 |
| Wait P95 | 시작된 조사 대상의 대기시간 95백분위 |
| Analyst hours | 설정된 조사 비용 모형에 따른 분석가 시간 |
| Unfinished leads / unresolved admitted | 미완료 또는 미해결 조사 대상의 양 |
| Baseline method / delta | 동일 조건의 단순 접근법과 비교한 차이 |

연구에서 실행하지 않은 세부 조건 조합은 경고와 함께 비어 있을 수 있습니다. 비교할 때 데이터 집단, 용량, 지연 허용과 증거 순서를 일치시키세요. 노동 비용을 입력하면 가정에 따른 비용 추정치를 추가로 볼 수 있습니다.

### 5. Enterprise decision

**WBS6 프리셋 재현**은 사이드바에서 Ariel을 선택하고, Enterprise decision에서 **Verified benchmark conditions**와 **Enterprise requirement profile**을 선택합니다. A 자원 제약형은 3/30, B 균형형은 1/30, C 신속 대응형은 0/30입니다. 각 프리셋은 해당 용량과 원래 평가의 여섯 필수 기준을 자동으로 적용합니다. 개별 기준 조정에는 **Custom requirements**를 사용합니다.


1. **Enterprise decision**으로 이동하고 Evidence source를 **Verified benchmark conditions**로 선택합니다.
2. 평가할 데이터 집단과 용량·지연·증거 순서 조건을 지정합니다.
3. 기업이 허용하는 최대 P95 대기시간, 미완료 대상 수 및 분석가 가동률을 입력합니다.
4. 필요한 경우 체크박스를 통해 미해결 비율 상한, SLA 이내 커버리지, 최소 확인 증거 커버리지, 시나리오 평균 커버리지 또는 공통 미지 유형 커버리지를 평가 조건으로 추가합니다.
5. **Requirement-by-requirement decisions**에서 후보별 충족·위반·판단 불가 항목을 확인하고 CSV를 다운로드합니다.

| 결과 | 의미 |
|---|---|
| Meets requirements (`feasible`) | 활성화된 요구사항의 근거가 모두 있고 모두 충족 |
| Fails requirements (`infeasible`) | 확인 가능한 요구사항 중 하나 이상 위반 |
| Insufficient evidence (`insufficient_evidence`) | 확인된 위반은 없지만 필요한 지표 일부가 제공되지 않음 |
| Pareto status | 충족 후보 사이에서 관측된 다중 목표의 지배 관계를 비교할 수 있는 상태 |

**예시:** WitFoo를 선택한 뒤 최소 확인 증거 커버리지를 요구하면 라벨 부족으로 해당 지표를 충족했다고 판단할 수 없습니다. 탐지 관련 요구를 해제하면 관제 용량과 시간 중심의 조건 평가가 가능합니다. 기업이 설정한 요구사항에 따라 충족 후보는 달라집니다.

### 6. Queue simulator

배포판에서 제공하는 합성 로그는 기능과 운영 가정의 효과를 이해하기 위한 예제입니다.

1. **Queue simulator**로 이동합니다.
2. **Approach**에서 예시 접근법(예: `H_demo`)과 Admission policy를 선택합니다.
3. **Queue ordering**에서 고정 점수 우선순위, FIFO, Causal relative urgency 또는 Relative urgency with frozen floor를 선택합니다.
4. 아래의 인력 및 비용 설정을 검토합니다.

| 입력 항목 | 의미 |
|---|---|
| Analyst slots | 동시에 활동할 수 있는 분석가 수 |
| Seconds to open a lead | 조사 대상 하나를 열고 조사에 착수할 때의 모형 비용 |
| Seconds per reviewed event | 개별 증거 검토에 드는 모형 비용 |
| Evidence review cap | 대상별 검토할 수 있는 최대 증거 수(0은 제한 없음) |
| Pending capacity (hours) | 대기 조사 업무량의 허용 한도 |
| Rolling target fraction | 롤링 정책의 목표 선정 비율 |
| Analyst availability | 연속 근무 또는 예시 교대 근무 일정 |
| Investigation cost variation | 고정 비용 또는 예시 ±50% 변동 비용 |

5. **Run chronological replay**를 눌러 조사 결과를 확인합니다.
6. 같은 합성 조건에서 분석가 수나 큐 순서를 하나씩 변경하고 다시 실행하여 차이를 비교합니다.

결과 화면에는 완료 조사 건수, 분석가 시간, 대기·진행 대상, 조사된 확인 증거, 백로그 그래프 및 CSV가 제공됩니다. 입력을 바꿔도 새 실행 버튼을 누르기 전까지 기존 결과가 남아 있을 수 있으므로 실행 조건 제목을 확인합니다. Save run은 현재 세션의 합성 결과를 보관하는 기능이며, Ariel/BOTS/WitFoo 연구 결과와 직접 비교되는 독립 데이터가 아닙니다.

### 7. Evidence inspector

1. Queue simulator에서 분석을 한 번 실행한 뒤 **Evidence inspector**로 이동합니다.
2. **Lead reference**로 전체 또는 특정 조사 대상을 선택합니다.
3. **Completed reviews**에서 완료된 증거를 확인합니다.
4. **Chronological queue trace**에서 Trace actions를 선택해 대상 시작, 증거 완료, 대상 완료 및 관측 종료 등 조사 과정을 확인합니다.
5. 원하는 CSV를 다운로드합니다.

대상에 포함된 증거와 실제 조사 완료된 증거는 다를 수 있습니다. 조사 완료 기록을 통해 큐 결과의 근거를 살펴보세요.

### 8. SOC review

1. Queue simulator에서 합성 예제를 실행했거나, SOC review의 **Start synthetic SOC demonstration** 버튼을 통해 예제를 시작합니다.
2. Organization review policy에서 Frozen reference bands 또는 Causal relative urgency를 선택합니다. Medium/High 기준과 지정 중요 서비스 설정을 검토합니다.
3. **High priority alerts**(전체 High)와 **Open high-priority alerts**(아직 검토가 필요한 High)를 구분하여 읽습니다.
4. **Priority filter**, **Review state** 및 Queue page로 조사 목록을 줄입니다.
5. **Inspect admitted lead**에서 대상을 선택하고 정책 근거, 관측된 서비스·행위와 관련 증거를 확인합니다. 검증된 개별 SHAP 설명이 제공되지 않는 합성 예제에서는 설명이 unavailable로 표시될 수 있습니다.
6. 완료된 단일 출처 참조 대상이 있는 경우 Response approval simulation에서 모의 조치 승인 흐름을 확인할 수 있습니다. 사유를 입력하고 request → approve/reject, 승인된 경우 restore로 이어지는 상태와 audit trail을 확인합니다.

High/Medium/Low는 우선 검토 순위를 나타냅니다. High는 실제 공격으로 확정된 사건이나 위험 확률을 뜻하지 않습니다. 모의 대응은 예시 데이터와 현재 세션에서만 동작하며 실제 AWS, IP 또는 방화벽을 변경하지 않습니다.

### 9. Research evidence

**Research evidence**에서 488개 주 평가 및 288개 민감도 실행의 연구 근거, 감사된 재현성 지표, 강의·문헌·사례 매핑, 우선순위 포화, 집계 SHAP 분석, 추가 모델 검증 및 운영 가정 민감도를 확인합니다. 각 자료의 라벨 범위와 실험 한계를 함께 읽으세요.

### 10. 문제 해결 및 결과 저장

- 조사 증거가 보이지 않으면 Queue simulator에서 실행한 뒤 다시 조회합니다.
- 평가 지표가 NA라면 해당 데이터 집단에서 확인되지 않은 지표일 수 있습니다.
- 빈 목록은 조건 조합 미실행 또는 필터 선택 결과일 수 있습니다. 기본 용량·15분 조건과 전체 필터를 다시 확인하세요.
- 새로고침이나 앱 재시작 전에 필요한 CSV를 저장하세요. 합성 시뮬레이션과 모의 승인 이력은 세션에 보관됩니다.

---

## English

### 1. Getting started

MissUse is a research decision-support dashboard for comparing AWS CloudTrail detection approaches and investigation policies under limited analyst capacity. Open the shared Streamlit app URL and use the sidebar to navigate the six views. The local public entry point presents archived aggregate research evidence and synthetic replay demonstrations. The separately hosted deployment is maintained elsewhere; see the synchronization status below.

To run the integrated public entry point locally in Python 3.12:

```powershell
python -m pip install -r deployment/requirements.txt
python -m streamlit run deployment/app.py --server.address 127.0.0.1 --server.port 8515
```

Open `http://127.0.0.1:8515/`. The hosted entrypoint is `deployment/app.py`.

### 2. Recommended workflow

| View | Purpose |
|---|---|
| Overview / compare | Compare detection coverage, workload, and latency under matched conditions |
| Enterprise decision | Evaluate candidates against organization-specific requirements |
| Queue simulator | Explore staffing, review costs, queue ordering, and admission policies |
| Evidence inspector | Inspect completed evidence reviews and the chronological trace |
| SOC review | Review priorities, investigation states, and simulated response approval |
| Research evidence | Examine supporting evidence, explanations, and reproducibility |

### 3. Choose an evaluation cohort

Use **Evaluation cohort** in the sidebar. Ariel is an exploratory labeled evaluation, BOTS v3 is a partial-label confirmed case, and WitFoo unique/all-occurrence cohorts provide independent workload evidence. WitFoo detection coverage is unavailable; its workload is still informative. Interpret BOTS coverage only with respect to confirmed evidence.

### 4. Overview / compare

1. Select a cohort, analyst capacity profile, allowed lateness and within-window evidence order. For the initial view, use standard capacity, 15 minutes and Frozen event rule.
2. Choose an admission policy (frozen, causal rolling or capacity-aware) and approaches. Prefixes `E_`, `W5_`, and `H_` identify event, five-minute window, and hybrid approaches respectively.
3. Read the matched-condition table and charts; download the comparison CSV if needed. Enter labor cost per analyst hour only if you want an illustrative cost estimate.

Log review reduction is one minus completed occurrence reviews divided by the evidence population. Confirmed coverage measures completed reviews of confirmed labeled evidence, not human identification. Deadline coverage includes all confirmed positives in the denominator. Queue wait P95 is conditional on started leads. Compare these metrics, modeled analyst hours, unresolved leads and simple-baseline differences together. Match conditions before comparing approaches. An unexecuted combination may show a warning and no result.

### 5. Enterprise decision

Choose **Verified benchmark conditions** and the relevant cohort and operational conditions. Set maximum P95 queue wait, unfinished leads and analyst utilization. Optionally enable total modeled analyst minutes, unresolved-fraction limits, SLA coverage, confirmed-evidence coverage, scenario macro coverage and common unfamiliar-type coverage.

| Result | Interpretation |
|---|---|
| Meets requirements (feasible) | Every active requirement is available and satisfied |
| Fails requirements (infeasible) | At least one observed requirement fails |
| Insufficient evidence | No observed failure but one or more required metrics are unavailable |
| Pareto status | Multi-objective comparison among feasible candidates with available objectives |

Inspect met, violated and unavailable requirements for each candidate and download the decision CSV. For example, an enabled confirmed-coverage requirement cannot be satisfied with unlabeled WitFoo evidence. Disabling detection requirements permits workload-only assessment. A feasible candidate depends on the selected enterprise requirements.

### 6. Queue simulator

Use the synthetic teaching fixture provided in the hosted demo. Select an approach (e.g., `H_demo`), admission policy and queue ordering. Set analyst slots, seconds per lead opening, seconds per reviewed event, per-lead review cap (0 means unlimited), pending capacity in hours, rolling target fraction, analyst availability and illustrative cost variation.

Click **Run chronological replay**. Read completed occurrences, analyst minutes, pending/active leads, evidence coverage, backlog progress, and deadline coverage. Change one assumption at a time and rerun to compare the examples. Export the replay summary if needed. The saved synthetic runs are session-local and should not be treated as additional real-cohort evidence.

### 7. Evidence inspector

Run a queue replay first. Open **Evidence inspector**, choose **Lead reference**, and inspect the completed reviews. Select trace actions to examine lead starts, evidence-review completions, lead completions and the observation horizon. Download reviewed evidence or the queue trace. Available window members and completed reviewed evidence are distinct quantities.

### 8. SOC review

Start the synthetic SOC demonstration or navigate from an existing synthetic replay. Review the organization priority policy and choose frozen or causal relative urgency. Inspect the total and open high-priority alert counts separately, filter by priority and review state, then select an admitted lead. Underlying observed fields and review context support examination; individual SHAP is explicitly unavailable where there is no verified explanation.

When a completed lead has a single source reference, the mock response approval workflow is available. Enter a justification and observe the request, approve/reject, or restore steps and the audit trail. These actions are session-local synthetic demonstrations with no connection to live infrastructure. High priority is a review-policy category rather than confirmation of malicious activity.

### 9. Research evidence and troubleshooting

Use **Research evidence** for archived audit, 488 primary conditions, 288 sensitivity conditions, literature and course mappings, aggregate explanations and operational sensitivity results. The Latest integrated verification panel shows the recorded regression, benchmark matching and replay results separately from the archived checks. The page lists missing WBS6 or V3 files while keeping available evidence visible.

If a view has no replay, run the synthetic simulator first. If a table is empty, check the selected combination and filters. NA indicates unavailable evidence. Download required CSVs before refreshing or restarting the app because synthetic replay and response history are session-local.


### 10. Final adoption and V3 evidence

Research evidence includes **Enterprise adoption examples and operational stress** and **V3 exploratory human and AI role-play study**. The first contains the 3/30, 1/30 and 0/30 archived eligibility examples, matched baseline differences and requirement sensitivity. The second keeps novice observations separate from synthetic repeated judgments. Unclear is follow-up work, not a correct detection. One local participant export was checked privately against a regenerated key; the remaining exports and original key were unavailable, so complete independent reconstruction was not possible.

In Enterprise decision choose Ariel, Verified benchmark conditions and an Enterprise requirement profile (A, B or C). Each preset applies the original capacity, timing and six WBS6 gates automatically. Select Custom requirements to set additional organizational constraints. A known failure overrides favorable metrics; missing required evidence remains reported even when another criterion fails. Feasible means illustrative pilot eligibility. Ratios of added evidence per added hour require both positive added evidence and positive added time.

The interface is English-only. Korean research reports and the original Korean guide above are preserved; a Korean interface is not implemented.

### 11. Repeatable recording sequence

Launch the final local app before recording. In Overview select Ariel, standard capacity, 15-minute lateness and frozen event-rule evidence order. Compare archived H_LR under frozen, rolling and capacity admission. In Queue simulator run the synthetic H_demo fixture with frozen admission; inspect its trace and completed evidence, then visit SOC review. The fixture has no verified fitted-model SHAP explanation. Return to Enterprise decision with archived conditions and compare B (1/30 pilot eligible) with C (0/30). Show the six gates and the baseline comparison. Download one decision CSV. In Research evidence show the adoption and separately labeled V3 panels. Keep raw-data bundles and participant inputs outside the recording package.

### 12. Hosted deployment status

On 2026-12-07 the separate `Banggusuek/missuse-streamlit-demo` repository's HEAD was `cc8f6dbf4c7c9b6d9d95128a5adce71cd4378753`. Its fetched app source lacked the integrated WBS6/V3 panels and evidence-cache stabilization. It is not the source verified here. No deployment was changed. The owner must synchronize the public files and verify the hosted app as described in deployment instructions. Use the local final version for recording until that check succeeds.

Final live-browser inspection reached the hosted Research Evidence view: HTTP 200, with WBS6 adoption and V3 study panels absent. The local integrated public entry point includes both and passed isolated browser and mobile checks. The deployed commit was not exposed by the page.
