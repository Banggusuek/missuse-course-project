# Course-method mapping and evidence / 강의자료 활용 위치

> Archived project document. The [assessment evidence index](../EVIDENCE.md) lists the public files and the integrated notebook. File paths quoted in the text refer to the original research workspace.

This mapping carries forward the 14 PDFs and notebook cell references reviewed in the research strategy. The workbench displays the result of the fixed research pipeline. The lecture mapping distinguishes executed techniques from optional methods considered during planning.

| Course PDF (page positions) | Notebook/example location | Project adoption and evidence |
|---|---|---|
| `0_Course Introduction.pdf`, pp. 10–12 | — | Group research scope, learning outcomes and deliverable structure. WBS 1–5 and the reproducibility guide. |
| `2_Data Analysis Process-1 (1).pdf`, pp. 3–5, 7–11, 13–14, 20–22 | `2_simple EDA.ipynb`, cells 5–16 | Data qualification, missingness, sample counts and the development/test division. WBS 1/3 external qualification and app cohort denominators. |
| `4_Generalization_Overfitting_Underfitting.pdf`, pp. 3–5, 7 | `3_2_ML_Classfication_cancer_kNN.ipynb`, cells 7, 20–21 | Generalization gap, actual-positive-fit familiarity and scenario variability. D0/D1 and WBS 3–4. |
| `5_Preprocessing_Oversampling and Undersampling (1)(1).pdf`, pp. 2–5 | `5_Preprocessing_Oversampling and Undersampling.ipynb`, cells 15–22, 28–30, 37–41, 50–51 | Imbalance and train-only resampling principle. Existing balanced weights kept; new synthetic oversampling was deferred because it does not add independent scenarios. |
| `7_Preprocessing_Scaling.pdf`, pp. 2, 4–6 | `7_Preprocessing_Scaling.ipynb`, cells 7–8, 23–25 | Fit the preprocessing pipeline on training data only. `src/missuse/models.py`, frozen encoder and D1. |
| `9_Linear Modeling_Logistic Regression.pdf`, pp. 4–6 | `9_Linear Modeling_Logistic Regression.ipynb`, cells 5, 9–13, 18–21, 25 | Logistic scoring, regularization and threshold selection. D1 C={0.1,1,10} and fixed LR reference. |
| `10_Decision_Tree_Classification.pdf`, pp. 10, 16–20, 22–24 | `10_Decision Tree_Classification.ipynb` | Tree impurity, complexity control and feature contribution concepts; RF reference and existing ablations. No additional standalone tree selected. |
| `12_Model Evaluations.pdf`, pp. 2, 4–11 | `9_Linear Modeling_Logistic Regression.ipynb`, cells 9–13 | Classification metrics on reliable labels, error cost, threshold and business metric. WBS 4–5 coverage, latency, capacity and requirement status. |
| `13_Decision Tree_Ensemble_RandomForest.pdf`, pp. 4, 6–11 | — | Ensemble bagging and complexity. Frozen RF reference and seed sensitivity D2. |
| `14_Decision Tree_Ensemble-GradientBoosting.pdf`, pp. 3–8 | `14_Decision Tree_Ensemble-GradientBoosting.ipynb`, cells 4, 7–9, 11 | Sequential loss reduction and model complexity considered; additional boosting deferred to keep the representative experiment bounded. |
| `15_Model Explanation Technique_SHAP values.pdf`, pp. 2–6 | `15_Model Explanation Technique_SHAP Value.ipynb`, cells 11, 16–17, 19 | Attribution principles. Existing feature ablations and score distributions explain observations descriptively; within-window evidence ordering is an investigation policy. No new SHAP experiment is claimed. |
| `16_Model Improvement_Cross Validation, Grid Search, and Pipeline.pdf`, pp. 3–4, 6–7, 9–16, 18 | `16_1_Model Improvement_Cross Validation.ipynb`, cells 4, 9, 22, 24, 36, 40; `16_2_Model Improvement_Grid Search.ipynb`, cells 22–23, 29; `16_3_Model Improvement_Pipeline.ipynb`, cells 5, 12, 33, 39 | Whole-type holdout and bounded C comparison, pipeline separation, repeated seeds. D1/D2 and model freeze. |
| `17_Unsupervised Learning_Clustering.pdf`, pp. 2–6, 9–12 | `17_Unsupervised Learning_Clustering.ipynb`, cells 7, 13, 18, 21–22 | k-means/DBSCAN and population profiling considered. New clustering variants deferred; operational comparison remains the main contribution. |
| `18_Anomaly Detection (1).pdf`, pp. 4, 6–12, 14–18 | `18_Anomaly Detection (1).ipynb`, cells 9, 11, 32, 40; cells 24–26 for tree visualization | Isolation Forest, anomaly score direction, normal-reference fit and seed stability. WBS 2–4 frozen IF and comparison to simple baselines. |

### Execution crosswalk

- WBS 1–3: [bilingual handoff](WBS1-3_Report_EN.md), `research/wbs123/evidence/course_results/`, `src/missuse/models.py`.
- WBS 4: [research results](WBS4_Results_EN.md), `research/wbs4/` evidence and `src/missuse/operations.py`.
- WBS 5: reproduction guide, `app.py`, `src/missuse/app_data.py`, `src/missuse/app_simulation.py`, `src/missuse/decision.py`. The app reuses fixed scores and implemented policies without model retraining.

강의자료의 핵심 ML 학습·평가 원칙(EDA, 학습 전용 전처리, 데이터 분리, regularization, ensemble, IF, threshold 및 지표)은 연구 코드와 실험 근거에 대응한다. 탐지 점수의 해석과 실제 분석가의 증거 검토는 별개의 연구 단계이며, 운영 평가에 필요한 추가 가정은 WBS 4에서 명시했다. 강의에서 소개한 모든 모델을 새로 학습하지 않았고, 추가 모델보다 검증셋의 독립성 및 비교 조건을 우선했다.
