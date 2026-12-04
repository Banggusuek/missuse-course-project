"""Read verified aggregate evidence and construct matched-condition comparisons."""
from pathlib import Path
from zipfile import ZipFile
import hashlib
import io
import json

import pandas as pd
from .soc import efficiency


def read_evidence(root, relative):
    root=Path(root);relative=Path(relative).as_posix()
    direct=root/relative
    if direct.is_file():return direct.read_bytes()
    with ZipFile(root/'aggregate_tables.zip') as archive:
        return archive.read(relative)


def _csv(root,relative,expected=None):
    content=read_evidence(root,relative)
    if expected and hashlib.sha256(content).hexdigest()!=expected:
        raise ValueError(f'Evidence hash mismatch: {relative}')
    return pd.read_csv(io.BytesIO(content))


def load_evidence(repo):
    repo=Path(repo);w4=repo/'research/wbs4';w3=repo/'research/wbs123/evidence'
    main=json.loads(read_evidence(w4,'results/manifest.json'))
    sensitivity=json.loads(read_evidence(w4,'sensitivity/manifest.json'))
    old=json.loads(read_evidence(w3,'final_results/evaluation_manifest.json'))
    def load_w4(name,folder='results'):
        manifest=main if folder=='results' else sensitivity
        return _csv(w4,f'{folder}/{name}',manifest['output_hashes'][name])
    def load_w3(name):
        return _csv(w3,f'final_results/{name}',old['outputs'][name])
    tables={
        'operations':load_w4('operational_metrics.csv'),
        'scenario':load_w4('scenario_metrics.csv'),
        'population':load_w4('population.csv'),
        'feature_drift':load_w4('feature_drift.csv'),
        'score_drift':load_w4('score_drift.csv'),
        'familiarity':load_w4('familiarity_diagnostics.csv'),
        'sensitivity':load_w4('sensitivity_metrics.csv','sensitivity'),
        'bursts':load_w4('arrival_bursts.csv','sensitivity'),
        'historical':load_w3('audited_ariel_test_metrics.csv'),
        'generalization':load_w3('generalization_summary.csv'),
        'fit_membership':load_w3('fit_membership.csv'),
        'stability':load_w3('stability_metrics.csv'),
        'reproduction':json.loads(read_evidence(w4,'reproduction/reproduction_review.json')),
        'verification':json.loads(read_evidence(w4,'verification.json')),
    }
    if len(tables['operations'])!=main['runs'] or len(tables['sensitivity'])!=sensitivity['runs']:
        raise ValueError('Evidence row count does not agree with manifest')
    sla=repo/'research/wbs5/evidence/deadline_coverage.csv'
    if sla.exists():
        manifest=json.loads(sla.with_suffix('.json').read_text(encoding='utf-8'))
        tables['deadline']=_csv(sla.parent,sla.name,manifest['sha256'])
    return tables


def label_basis(cohort):
    if cohort=='ariel_test':return 'Labeled exploratory benchmark'
    if cohort=='bots':return 'Two confirmed positives; one incident'
    if cohort.startswith('witfoo'):return 'Unlabeled operational workload'
    return 'Synthetic demonstration'


def baseline_for(method):
    if method.startswith('E_'):return 'E_rule'
    if method.startswith('W5_'):return 'W5_count'
    if method.startswith('H_'):return 'H_rule_count'
    raise ValueError(f'Unexpected representative method: {method}')


def reference_familiar_types(fit_membership):
    """Shared positive-fit reference used only to define common scenario groups."""
    rows=fit_membership.loc[fit_membership.method.isin(['E_LR_42','W5_full_LR_42']),'positive_fit_types'].dropna()
    return {v for entry in rows for v in str(entry).split(';') if v}


def common_unfamiliar(scenarios,reference_types):
    if scenarios.empty:return dict(common_unfamiliar_types=0,common_unfamiliar_macro_coverage=float('nan'))
    group=scenarios.loc[~scenarios.scenario.isin(reference_types)]
    return dict(common_unfamiliar_types=group.scenario.nunique(),common_unfamiliar_macro_coverage=group.coverage.mean())


def decision_matrix(operations,scenarios=None,reference_types=None,deadline=None):
    """The baseline has exactly the same workload, timing and policy assumptions."""
    rows=operations.copy()
    rows['label_basis']=rows.cohort.map(label_basis)
    rows['baseline_method']=rows.method.map(baseline_for)
    rows['unfinished_leads']=rows.pending_leads+rows.active_leads
    rows['admitted_fraction']=rows.admitted_leads/rows.candidate_leads
    key=['cohort','policy','capacity_profile','lateness_minutes','evidence_order']
    values=['analyst_minutes','confirmed_coverage','macro_scenario_coverage','wait_p95_minutes','unfinished_leads','reviewed_occurrences']
    baseline=rows[key+['method']+values].rename(columns={'method':'baseline_method',**{c:'baseline_'+c for c in values}})
    matched=rows.merge(baseline,on=key+['baseline_method'],how='left',validate='many_to_one')
    for column in values:
        matched['delta_'+column]=matched[column]-matched['baseline_'+column]
    if scenarios is not None and reference_types is not None:
        unseen=scenarios.loc[~scenarios.scenario.isin(reference_types)]
        grouped=unseen.groupby(key+['method']).agg(common_unfamiliar_types=('scenario','nunique'),common_unfamiliar_macro_coverage=('coverage','mean')).reset_index()
        matched=matched.merge(grouped,on=key+['method'],how='left',validate='one_to_one')
    if deadline is not None:
        cols=[c for c in deadline if c.startswith('coverage_within_')]
        matched=matched.merge(deadline[key+['method']+cols],on=key+['method'],how='left',validate='one_to_one')
    return efficiency(matched)
