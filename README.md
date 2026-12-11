# MISS U's | Course assessment

[Open the notebook on GitHub](MISSUSE_Final_Integrated.ipynb) · [Download the notebook](https://raw.githubusercontent.com/Banggusuek/missuse-streamlit-demo/course-assessment/MISSUSE_Final_Integrated.ipynb) · [AI use and representative interactions](AI_Use.md)

Open `MISSUSE_Final_Integrated.ipynb` and choose **Run All**. The notebook combines the research decisions, implementation, outputs and required supporting evidence. It verifies its embedded files and prepares them in a temporary directory when run.

## Project links

- [GitHub source repository](https://github.com/8Magician8/MissUse) (private repository, access requires permission)
- [Public Streamlit dashboard](https://missuse.streamlit.app/)

## Reports and research evidence

| What to review | Where to start |
| --- | --- |
| Overall findings and limitations | [Final report in English](docs/final_report.md) · [한국어 최종 보고서](docs/final_report_KO.md) |
| Why the design changed | [Data audit](docs/data_audit.md) · [Evaluation protocol](docs/experiment_protocol.md) · [Feedback and resulting revisions](docs/Feedback_Revision_EN.md) |
| Results and supporting CSVs | [Evidence index by research stage](EVIDENCE.md) |
| Investigation studies | [Human study](docs/WBS73_Human_Results_KO_EN.md) · [AI role-play study](docs/WBS73_Persona_Results_KO_EN.md) |
| Streamlit walkthrough | [Dashboard user guide](STREAMLIT_USER_GUIDE.md) |

The CSVs are archived research results and dataset summaries. Use the notebook to see which analyses it recalculates.

## Environment

Use a Python 3.12 Jupyter kernel. Install these versions in the environment you select as the kernel:

```bash
python -m pip install numpy==2.4.4 pandas==3.0.2 scipy==1.17.1 scikit-learn==1.9.1 matplotlib==3.10.8 joblib==1.6.0 psutil==7.2.2 nbformat==5.10.4 nbclient==0.10.4 ipykernel==7.2.0
```

## Reproduction

| Mode | Instructions | Scope |
|---|---|---|
| Archive-only | Run all cells with the default settings. | Checks prepared BOTS evidence, runs the synthetic queue and recalculates adoption requirement variations. Displays archived benchmark, transfer, queue and study results. |
| Raw Ariel | Set `DOWNLOAD_ARIEL = True` in the notebook setup cell. To use an existing copy, set `MISSUSE_ARIEL_DATA_ROOT` to its parent project directory, with files under `ariel/data/raw`. | Downloads the three archives from the pinned public revision if needed, verifies their hashes, reconstructs the split and features, and refits 11 representative configurations and selected diagnostics. |

The full 95-configuration benchmark and the full real-cohort replays are computational experiments reported with their archived results. Section 3 explains numerical agreement and differences between the published and audited references. Section 9 identifies which results are recalculated.

### Optional inputs

- **BOTS raw audit** requires the original CloudTrail export. The public notebook provides prepared labels and aggregate evidence. Use `MISSUSE_BOTS_CSV` with the exact authorized export to repeat raw checks. Label regeneration also requires the authorized CTF question, answer, and hint CSVs via `MISSUSE_CTF_DIR`.
- **WitFoo raw audit** requires the pinned `signals.parquet` and `pyarrow==26.0.1`. Set `MISSUSE_WITFOO_PARQUET` to that file. The default path uses the archived workload evidence.
- **V3 and AI role-play rescoring** requires the authorized source records and organizer key. Set `MISSUSE_STUDY_DIR` to the directory described in Section 8. The notebook contains the evaluators and aggregate results. Individual records and the organizer key are kept separately.

The setup cell prints `ROOT`, where the embedded modules, source data, archived results and checksum manifest can be inspected during the kernel session. The GitHub repository and Streamlit dashboard are supplemental project references. The public notebook runs its default analysis with the embedded materials. The course submission package provides the raw BOTS export for the instructor.
