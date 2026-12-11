# Reports and result tables

Start with the [integrated Jupyter Notebook](MISSUSE_Final_Integrated.ipynb) for the research decisions, implementation and rerun instructions. The [final report](docs/final_report.md) and [한국어 최종 보고서](docs/final_report_KO.md) summarize the results. The [AI-use statement](AI_Use.md) records how AI was used across the project.

These reports and CSVs document checkpoints from the research project. File paths quoted in the reports refer to the original project structure. The CSVs contain dataset summaries, experiment-level measurements and investigation-study aggregates. The notebook documents the input and access requirements for raw-data and individual-record audits.

| Stage | Reports and method notes |
| --- | --- |
| Scope and datasets | [Revised scope](docs/revised_project_description.md) · [Data audit](docs/data_audit.md) · [Original BOTS baseline](docs/legacy_baseline.md) · [BOTS case study](botsv3/BOTS_v3_Completion_Review_EN.md) |
| WBS 1–3 | [Research report](docs/WBS1-3_Report_EN.md) · [한국어 보고서](docs/WBS1-3_Report_KO.md) · [Evaluation protocol](docs/experiment_protocol.md) · [Model card](docs/model_card.md) |
| WBS 4 | [Operational protocol](docs/WBS4_Protocol_EN.md) · [Operational results](docs/WBS4_Results_EN.md) · [Independent validation data search](docs/WBS4_Independent_Data_Search.md) |
| WBS 5 | [Decision workbench](docs/WBS5_Results_EN.md) · [Workload and response workflow](docs/WBS55_Results_EN.md) · [Course-method mapping](docs/WBS5_Course_Mapping.md) · [Dashboard user guide](STREAMLIT_USER_GUIDE.md) · [Public dashboard](https://missuse.streamlit.app/) |
| WBS 6 | [Adoption decision](docs/WBS6_Evidence_Constrained_Model_Adoption_EN.md) · [한국어 실무 가이드](docs/WBS6_Enterprise_ML_Adoption_Practical_Guide_KO.md) |
| WBS 7 and review | [Follow-up analysis](docs/WBS7_Followup_EN.md) · [Feedback revisions](docs/Feedback_Revision_EN.md) · [한국어 피드백 반영 기록](docs/Feedback_Revision_KO.md) · [Human study](docs/WBS73_Human_Results_KO_EN.md) · [AI role-play study](docs/WBS73_Persona_Results_KO_EN.md) |

## Result CSVs

### Dataset coverage and audit

- [Dataset scenarios](results/benchmark/dataset_scenarios.csv) (13 data rows)
- [Window coverage](results/benchmark/window_coverage.csv) (9 data rows)
- [BOTS v3 label distribution](botsv3/results/label_distribution.csv) (5 data rows)
- [BOTS v3 missingness profile](botsv3/results/missingness_profile.csv) (27 data rows)
- [BOTS v3 window sensitivity](botsv3/results/window_sensitivity.csv) (9 data rows)
- [BOTS v3 evidence match audit](botsv3/results/evidence_match_audit.csv) (3 data rows)

### Model comparison and transfer

- [Test metrics](results/benchmark/test_metrics.csv) (95 data rows)
- [Ablation metrics](results/benchmark/ablation_metrics.csv) (7 data rows)
- [Transfer metrics](results/benchmark/transfer_metrics.csv) (2 data rows)
- [Calibration diagnostics](results/benchmark/calibration_diagnostics.csv) (190 data rows)
- [Domain shift](results/benchmark/domain_shift.csv) (6 data rows)
- [Fresh reproduction comparison](results/benchmark/fresh_reproduction_comparison.csv) (46 data rows)
- [Training scenario holdouts](results/feature_analysis/training_scenario_holdouts.csv) (9 data rows)
- [Unknown categories](results/transfer/unknown_categories.csv) (40 data rows)
- [BOTS v3 metrics](botsv3/results/model_training/metrics.csv) (42 data rows)
- [BOTS v3 matched window comparison](botsv3/results/model_training/matched_window_comparison.csv) (14 data rows)
- [BOTS v3 topk tie sensitivity](botsv3/results/model_training/topk_tie_sensitivity.csv) (126 data rows)

### Queue and operational evaluation

- [Standard comparison](research/wbs4/results/standard_comparison.csv) (120 data rows)
- [Scenario transfer](research/wbs4/results/scenario_transfer.csv) (20 data rows)
- [Deadline coverage](research/wbs5/evidence/deadline_coverage.csv) (180 data rows)
- [Dimension map](research/wbs5/evidence/dimension_map.csv) (7 data rows)
- [Parity checks](research/wbs5/evidence/parity_checks.csv) (24 data rows)
- [Wbs55 parity checks](research/wbs5/evidence/wbs55_parity_checks.csv) (24 data rows)
- [Reload checks](research/wbs4/reproduction/reload_checks.csv) (95 data rows)
- [Arrival bursts](research/wbs4/sensitivity/arrival_bursts.csv) (4 data rows)
- [Score saturation](research/wbs4/sensitivity/score_saturation.csv) (32 data rows)

### Adoption framework

- [Enterprise adoption matrix](research/wbs6/evidence/enterprise_adoption_matrix.csv) (90 data rows)
- [Balanced profile stress](research/wbs6/evidence/balanced_profile_stress.csv) (9 data rows)
- [Requirement sensitivity summary](research/wbs6/evidence/requirement_sensitivity_summary.csv) (45 data rows)
- [Queue accountability](research/wbs6/evidence/queue_accountability.csv) (90 data rows)
- [Cross environment adoption evidence](research/wbs6/evidence/cross_environment_adoption_evidence.csv) (16 data rows)

### Follow-up and investigation study

- [Novelty held summary](research/wbs7/evidence/novelty_held_summary.csv) (10 data rows)
- [Urgency comparison](research/wbs7/evidence/urgency_comparison.csv) (18 data rows)
- [Reference stability](research/wbs7/evidence/feedback/reference_stability.csv) (18 data rows)
- [Human condition summary](research/wbs7/evidence/study_v3/human_condition_summary.csv) (3 data rows)
- [Persona condition summary](research/wbs7/evidence/study_v3/persona_condition_summary.csv) (3 data rows)

