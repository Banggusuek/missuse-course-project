# MISS U's | Security Data Analysis project

A hosted research-demonstration copy of the MISS U's Security Data Analysis team project, sourced from [8Magician8/MissUse](https://github.com/8Magician8/MissUse). It retains the team's frozen aggregate evidence and synthetic review workflow.


This standalone copy provides a Community Cloud entrypoint at `deployment/app.py` with a dedicated dependency file. It presents the repository's verified aggregate research comparisons, enterprise requirements, and a synthetic investigation queue and response demonstration. The hosted entrypoint disables server-local file path input and individual illustrative SHAP case exports. No locally generated event bundles, participant CSVs, answer keys, model binaries, credentials, or private configuration are added.

## Course assessment

Open the [assessment branch](https://github.com/Banggusuek/missuse-course-project/tree/course-assessment) for the integrated notebook, final report, AI-use statement and experiment results. The [public Streamlit dashboard](https://missuse.streamlit.app/) is the hosted demo. The [source code guide](https://github.com/Banggusuek/missuse-course-project/tree/course-assessment#streamlit-source-code) points to the dashboard entry point and its main modules.

We organized the assessment branch so the instructor could review the notebook, methods, and aggregate results without access to the private team repository. The AI-use statement records how we chose and verified the public files. [English](https://github.com/Banggusuek/missuse-course-project/blob/course-assessment/AI_Use.md#preparing-the-public-assessment-repository) · [한국어](https://github.com/Banggusuek/missuse-course-project/blob/course-assessment/AI_Use_KO.md#공개-평가-저장소-정리)

## User guide

- [Dashboard usage instructions (한국어 / English)](docs/STREAMLIT_USER_GUIDE.md)

## Deploy

A repository administrator can sign in at https://share.streamlit.io/ and authorize GitHub access to **Banggusuek/missuse-course-project**. Create an app using:

- Repository: `Banggusuek/missuse-course-project`
- Branch: `main`
- Main file path: `deployment/app.py`
- Python version: 3.12
- App URL: choose an available slug, e.g. `missuse-cloud-decision`.

The app owner can choose the appropriate app-sharing policy in Community Cloud after reviewing the hosted interface. The GitHub repository visibility and Streamlit app sharing settings should be managed according to the intended audience. See https://docs.streamlit.io/deploy/streamlit-community-cloud/share-your-app.

The public-facing controls use committed aggregate tables and synthetic data; response actions are session-local simulations. The hosted demo makes no operational performance guarantee. To run the full local application with private frozen exports, use the established local workflow from the research branch and bind the server to 127.0.0.1.

## Acceptance

Open the generated HTTPS URL. Confirm all six views render, compare the four research cohorts and verify that unknown detection evidence remains unavailable, run the synthetic replay and inspect its results, and confirm that the SOC mock response flow uses synthetic context. Neither local file path input nor real frozen replay uploads should be available. Verify from a separate signed-out browser if public sharing is selected.

