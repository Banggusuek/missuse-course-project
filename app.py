"""MISS U's local, evidence-based cloud security evaluation workbench."""
from pathlib import Path
from zipfile import BadZipFile
import os
import sys

import pandas as pd
import streamlit as st

ROOT=Path(__file__).resolve().parent
HOSTED_DEMO=os.environ.get('MISSUSE_HOSTED_DEMO')=='1'
sys.path.insert(0,str(ROOT/'src'))
from missuse.app_data import common_unfamiliar,decision_matrix,label_basis,load_evidence,reference_familiar_types
from missuse.app_simulation import decoded_bundle,load_bundle,replay,sample_bundle
from missuse.decision import evaluate_requirements
from missuse.operations import Capacity,CostVariation,WorkSchedule
from missuse.soc import DEADLINES,ReviewPolicy,efficiency,pareto_candidates,review_queue,response_transition


st.set_page_config(page_title="MISS U's | Model decision workbench",layout='wide')
st.markdown('''<style>
.block-container {max-width: 1450px; padding-top: 2rem;}
[data-testid="stMetric"] {border: 1px solid rgba(128,145,165,.24); border-radius: 10px; padding: .85rem 1rem;}
[data-testid="stSidebar"] {border-right: 1px solid rgba(128,145,165,.2);}
.stMultiSelect button[aria-label="Clear all"] {display: none;}
@media (max-width: 640px) {
  .stMarkdown table {display: block; max-width: 100%; overflow-x: auto;}
  .stMarkdown table th, .stMarkdown table td {min-width: 10rem;}
}
</style>''',unsafe_allow_html=True)

COHORTS={'ariel_test':'Ariel · labeled test', 'bots':'BOTS v3 · confirmed case',
         'witfoo_unique':'WitFoo · unique events', 'witfoo_occurrences':'WitFoo · all occurrences'}
POLICIES={'frozen':'Frozen threshold','rolling':'Causal rolling threshold','capacity':'Capacity-aware queue'}


@st.cache_data(show_spinner=False)
def evidence_tables(root,deadline_version=None):
    return load_evidence(Path(root))


def number(value,pattern='.2f'):
    return 'NA' if pd.isna(value) else format(value,pattern)


def widget_default(key,value):
    # Restored widget state supplies the value; avoid a second competing default.
    return None if key in st.session_state else value


def clear_selection(key):
    st.session_state[key]=[]


def select_many(label,options,*,key,clear_label,default=None):
    selected=st.multiselect(label,options,default=widget_default(key,default),key=key)
    # The native clear icon does not clear selections in the pinned frontend.
    st.button(clear_label,key=key+'_clear',on_click=clear_selection,args=(key,),disabled=not selected)
    return selected


def display(frame,columns=None):
    data=frame if columns is None else frame[[c for c in columns if c in frame]]
    st.dataframe(data,hide_index=True,width='stretch')


def download(frame,name,key):
    st.download_button('Download CSV',frame.to_csv(index=False).encode('utf-8'),name,mime='text/csv',key=key)


def context_message(cohort):
    if cohort=='ariel_test':st.caption('Exploratory labeled benchmark; the test archive was previously examined. Scenario types are correlated groups.')
    elif cohort=='bots':st.info('Two confirmed positives from one incident. Coverage means confirmed evidence coverage; classification precision, FPR and AP are unavailable.')
    else:st.info('Independent operational workload only. Detection accuracy and malicious evidence coverage are unavailable for this unlabeled cohort.')


def choose_condition(matrix,cohort,prefix):
    selected=matrix.loc[matrix.cohort.eq(cohort)]
    a,b,c=st.columns(3)
    profile=a.selectbox('Analyst capacity profile',['standard','constrained','expanded'],key=prefix+'_profile',required=True)
    lateness=b.selectbox('Allowed lateness (minutes)',[15,0,60],key=prefix+'_lag',required=True)
    order=c.selectbox('Within-window evidence order',['event_score','chronological'],format_func=lambda x:'Frozen event rule' if x=='event_score' else 'Chronological',key=prefix+'_order',required=True)
    subset=selected.loc[selected.capacity_profile.eq(profile)&selected.lateness_minutes.eq(lateness)&selected.evidence_order.eq(order)]
    if subset.empty:st.warning('This exact combination was not executed in WBS 4. Choose standard capacity for sensitivity conditions, or use the live simulator.')
    return subset


def overview(tables,matrix,cohort):
    st.header('Compare detection approaches')
    st.caption('Committed research evidence. Local replay outcomes are shown in Queue simulator and saved custom comparisons; numerical refitting can change strict score ties.')
    context_message(cohort)
    subset=choose_condition(matrix,cohort,'overview')
    if subset.empty:return
    cost=st.number_input('Labor cost per analyst hour (optional currency units)',min_value=0.,value=0.,step=5.,key='overview_labor_cost')
    if cost>0:
        subset=subset.assign(modeled_labor_cost=subset.analyst_hours*cost)
        subset['cost_per_confirmed']=subset.modeled_labor_cost/subset.confirmed_reviewed.replace(0,float('nan'))
    policy=st.selectbox('Admission policy',['frozen','rolling','capacity'],format_func=POLICIES.get,key='overview_policy',required=True)
    subset=subset.loc[subset.policy.eq(policy)]
    if subset.empty:st.warning('That policy was not evaluated for this sensitivity combination.');return
    methods=select_many('Approaches',subset.method.tolist(),default=subset.method.tolist(),key='overview_methods',clear_label='Clear approaches')
    subset=subset.loc[subset.method.isin(methods)]
    cols=st.columns(4)
    cols[0].metric('Compared approaches',len(subset))
    cols[1].metric('Available analyst minutes',number(subset.available_analyst_minutes.iloc[0],',.0f') if len(subset) else 'NA')
    cols[2].metric('Evidence population',number(subset.evidence_population.iloc[0],',.0f') if len(subset) else 'NA')
    cols[3].metric('Confirmed positives',number(subset.confirmed_total.iloc[0],',.0f') if len(subset) else 'NA')
    if subset.empty:return
    left,right=st.columns(2)
    with left:
        st.subheader('Log review reduction')
        st.bar_chart(subset,x='method',y='log_reduction_rate',horizontal=True)
        st.caption('1 − completed occurrence reviews / evidence population. Lower review volume alone does not establish detection quality.')
    with right:
        st.subheader('Coverage and workload')
        if subset.confirmed_coverage.notna().any():
            st.scatter_chart(subset,x='log_reduction_rate',y='confirmed_coverage',color='method')
            st.caption('Only completed confirmed evidence reviews count; latency is conditional on discovery.')
        else:
            st.bar_chart(subset,x='method',y='admitted_fraction',horizontal=True)
            st.caption('Observed admission fraction; no inference about detection accuracy.')
    st.subheader('Matched-condition results')
    display(subset,['method','policy','evidence_population','reviewed_occurrences','log_reduction_rate','confirmed_reviewed','confirmed_total','confirmed_coverage','missed_confirmed_evidence','coverage_within_60m',
                    'macro_scenario_coverage','common_unfamiliar_macro_coverage','analyst_hours','modeled_full_scan_hours','modeled_time_reduction','confirmed_per_analyst_hour','wait_p95_minutes','detection_latency_p95_minutes','admitted_leads','threshold_rejected','unfinished_leads','capacity_evicted','evicted_fraction','unresolved_admitted_fraction','peak_pending','pending_estimated_minutes','baseline_method','delta_analyst_minutes','delta_confirmed_coverage'])
    st.caption('Full-scan hours assume one review per occurrence at the selected unit cost, without lead-opening overhead. Capacity-excluded and unfinished admitted leads remain visible. Queue wait P95 is conditional on a started lead; deadline coverage includes every confirmed positive in its denominator.')
    deadline_cols=[c for c in subset if c.startswith('coverage_within_')]
    if deadline_cols and subset[deadline_cols].notna().any().any():
        curve=subset.melt(id_vars='method',value_vars=deadline_cols,var_name='deadline',value_name='coverage').dropna()
        curve['minutes']=curve.deadline.str.extract(r'(\d+)').astype(int)
        st.subheader('Confirmed evidence discovered by deadline');st.line_chart(curve,x='minutes',y='coverage',color='method')
    elif deadline_cols:st.caption('Deadline coverage is unavailable for this cohort / condition.')
    if cost>0:display(subset,['method','modeled_labor_cost','cost_per_confirmed'])
    download(subset,'matched_comparison.csv','overview_csv')
    with st.expander('Scenario familiarity and variability'):
        if cohort=='ariel_test':
            display(tables['familiarity'])
            keys=['cohort','method','policy','capacity_profile','lateness_minutes','evidence_order']
            scenario=tables['scenario'].merge(subset[keys],on=keys,how='inner')
            display(scenario,['method','scenario','positive_events','reviewed_positive','coverage','scenario_detected'])
            st.caption('The familiarity table concerns retrospective event Top-5%; the scenario table concerns completed chronological reviews.')
        else:st.write('Scenario familiarity requires independently labeled data; external cohorts do not supply that evidence.')
    with st.expander('Cross-environment feature and score drift'):
        display(tables['score_drift'].loc[tables['score_drift'].cohort.eq(cohort)&tables['score_drift'].method.isin(methods)])
        shift=tables['feature_drift'].loc[tables['feature_drift'].cohort.eq(cohort)&tables['feature_drift'].method.isin(methods)]
        display(shift,['method','feature','kind','unknown_rate','total_variation','training_median','evaluation_median','evaluation_missing'])
        st.caption('Distributions and unknown categories are descriptive evidence, with no causal attribution.')
    with st.expander('Threshold calibration and retrospective Top-K evidence'):
        old=tables['stability'].loc[tables['stability'].cohort.eq(cohort)&tables['stability'].method.isin(methods)&tables['stability'].policy.isin(['workload','top_5pct'])]
        columns=['method','policy','population','selected_units','selected_rate','cutoff_ties','calibration_n','calibration_alerts','confirmed_units','confirmed_total_units']
        if cohort=='ariel_test':columns.extend(['positive_units','recall','fpr'])
        display(old,columns)
        st.caption('Retrospective ranking is a supporting benchmark, distinct from chronological queue outcomes.')


def simulator(tables,cohort):
    st.header('Investigation queue simulator')
    st.write('Replay fixed, already computed scores with custom analyst time, admission and evidence review rules.')
    if HOSTED_DEMO:
        source='Synthetic demonstration'
        st.info('Hosted demo: the simulator uses a synthetic fixture. Real frozen-lead replays remain available in the committed aggregate comparison.')
    else:
        source=st.radio('Simulation source',['Synthetic demonstration','Local frozen-lead export'],index=widget_default('sim_source',0),horizontal=True,key='sim_source')
    if source=='Local frozen-lead export':
        default=ROOT/'local/wbs5/ariel_15_explained.json'
        if not default.exists():default=ROOT/'local/wbs5/ariel_15_context.json'
        path=st.text_input('Local JSON export path',value=widget_default('bundle_path',os.getenv('MISSUSE_LIVE_BUNDLE',str(default) if default.exists() else '')),key='bundle_path')
        if st.button('Load local export',key='load_bundle'):
            try:
                payload=load_bundle(Path(path));decoded_bundle(payload)
                st.session_state['local_payload']=payload
                st.session_state.pop('replay_result',None)
                st.success('Local frozen-lead export validated.')
            except (OSError,ValueError,KeyError,TypeError) as exc:
                st.session_state.pop('local_payload',None)
                st.session_state.pop('replay_result',None)
                st.session_state['response_history']=[]
                st.error(f'Cannot load the export: {exc}')
        payload=st.session_state.get('local_payload')
        if payload is None:
            st.info('Create a local export with scripts/prepare_wbs5_live.py. Choose a cohort and 0-, 15-, or 60-minute lateness when preparing the export.')
            return
    else:
        payload=sample_bundle()
        st.warning('Synthetic teaching fixture. The simulation below is not part of the research results.')
    st.caption(f"Cohort: {payload['cohort']} · {payload['label_basis']} · fixed allowed lateness: {payload['lateness_minutes']} min · evidence order: {payload['evidence_order']}")
    methods=list(payload['base_leads'])+list(payload['hybrid_methods'])
    method_key='sim_method_'+payload['cohort']
    with st.form('simulation_form'):
        a,b,c=st.columns(3)
        method=a.selectbox('Approach',methods,index=widget_default(method_key,0),key=method_key,required=True);policy=b.selectbox('Admission policy',list(POLICIES),index=widget_default('sim_policy',0),format_func=POLICIES.get,key='sim_policy',required=True)
        order_names={'score':'Frozen percentile priority','fifo':'First in, first out','causal':'Causal relative urgency','guarded':'Relative urgency with frozen floor'}
        priority=c.selectbox('Queue ordering',list(order_names),index=widget_default('sim_priority',0),format_func=order_names.get,key='sim_priority',required=True)
        a,b,c=st.columns(3)
        analysts=a.number_input('Analyst slots',min_value=1,max_value=16,value=widget_default('sim_analysts',2),step=1,key='sim_analysts')
        opening=b.number_input('Seconds to open a lead',min_value=0.,max_value=600.,value=widget_default('sim_open',30.),step=5.,key='sim_open')
        review=c.number_input('Seconds per reviewed event',min_value=1.,max_value=600.,value=widget_default('sim_review',10.),step=1.,key='sim_review')
        a,b,c=st.columns(3)
        depth=a.number_input('Evidence review cap (0 = unlimited)',min_value=0,max_value=10000,value=widget_default('sim_depth',20),step=1,key='sim_depth')
        backlog=b.number_input('Pending capacity (hours)',min_value=.25,max_value=24.,value=widget_default('sim_backlog',2.),step=.25,key='sim_backlog')
        target=c.number_input('Rolling target fraction',min_value=.01,max_value=.5,value=widget_default('sim_target',.05),step=.01,key='sim_target')
        a,b=st.columns(2)
        duty=a.selectbox('Analyst availability',['continuous','shift'],index=widget_default('sim_duty',0),format_func=lambda x:'Continuous' if x=='continuous' else '8 duty hours/day with a 30-minute break',key='sim_duty',required=True)
        jitter=b.selectbox('Investigation cost variation',[0.,.5],index=widget_default('sim_cost_variation',0),format_func=lambda x:'Fixed costs' if x==0 else 'Illustrative +/-50% key-based variation',key='sim_cost_variation',required=True)
        st.caption('Shift and variable effort are sensitivity assumptions. The shift is anchored to replay start; actual analyst timing is measured separately in the user study.')
        run=st.form_submit_button('Run chronological replay',type='primary')
    if run:
        if any(value is None for value in (method,policy,priority,analysts,opening,review,depth,backlog,target,duty,jitter)):
            st.session_state.pop('replay_result',None)
            st.error('Complete all replay settings before running.');return
        try:
            cap=Capacity(int(analysts),float(opening),float(review),int(depth) or None,float(backlog))
            schedule=WorkSchedule() if duty=='continuous' else WorkSchedule(intervals=((0.,14400.),(16200.,30600.)))
            with st.spinner('Replaying lead availability and completed evidence review…'):
                result=replay(payload,method,policy,cap,priority,target=float(target),schedule=schedule,cost_variation=CostVariation(jitter,jitter))
            st.session_state['replay_result']={'summary':result[0],'trace':result[1],'details':result[2],'scenarios':result[3],'payload':payload,
                'cohort':payload['cohort'],'method':method,'policy':policy,'priority':priority,'source':source,
                'settings':dict(analysts=int(analysts),open_seconds=float(opening),review_seconds=float(review),review_limit=int(depth),
                    backlog_hours=float(backlog),rolling_target=float(target),lateness_minutes=payload['lateness_minutes'],evidence_order=payload['evidence_order'],
                    observation_start=payload['start'],observation_end=payload['horizon'],duty=duty,cost_variation=jitter)}
            st.session_state['response_history']=[]
        except (ValueError,AssertionError,KeyError) as exc:st.error(f'Replay failed validation: {exc}')
    result=st.session_state.get('replay_result')
    if not result or result['source']!=source:return
    s=result['summary'];trace=result['trace']
    st.subheader(f"{result['method']} · {POLICIES[result['policy']]} · {result['cohort']}")
    cols=st.columns(4);cols[0].metric('Reviewed occurrences',s['reviewed_occurrences']);cols[1].metric('Analyst minutes',number(s['analyst_minutes']))
    cols[2].metric('Pending / active',f"{s['pending_leads']} / {s['active_leads']}");cols[3].metric('Confirmed evidence reviewed',number(s['confirmed_coverage'],'.1%'))
    st.caption('Completed review coverage describes access to labeled evidence. Successful analyst identification requires a separate observed decision.')
    st.subheader('Backlog and review progress')
    timeline=trace.groupby('time_utc',as_index=False).last()
    st.line_chart(timeline,x='time_utc',y=['pending','active','completed_reviews'])
    display(pd.DataFrame([s]))
    extra=efficiency(pd.DataFrame([s])).iloc[0]
    cols=st.columns(3);cols[0].metric('Log review reduction',number(extra.log_reduction_rate,'.1%'));cols[1].metric('Unresolved admitted',number(extra.unresolved_admitted_fraction,'.1%'));cols[2].metric('Coverage within 60 min',number(s.get('coverage_within_60m',float('nan')),'.1%'))
    download(pd.DataFrame([s]),'replay_summary.csv','live_summary')
    if st.button('Save run for custom comparison',key='save_replay'):
        record={**result['settings'],**s,'cohort':result['cohort'],'method':result['method'],'policy':result['policy'],'priority':result['priority'],
                'label_basis':label_basis(result['cohort']),'unfinished_leads':s['pending_leads']+s['active_leads']}
        if result['cohort']=='ariel_test':record.update(common_unfamiliar(result['scenarios'],reference_familiar_types(tables['fit_membership'])))
        record.update(efficiency(pd.DataFrame([record])).iloc[0].to_dict())
        saved=st.session_state.setdefault('saved_replays',[]);saved.append(record)
        st.success('Run added to the session’s comparison records.')
    saved=st.session_state.get('saved_replays',[])
    if saved:
        with st.expander('Saved custom runs'):
            display(pd.DataFrame(saved),['cohort','method','policy','priority','analysts','open_seconds','review_seconds','review_limit','lateness_minutes','confirmed_coverage','analyst_minutes','unfinished_leads'])
            if st.button('Clear saved runs',key='clear_replays'):st.session_state['saved_replays']=[];st.rerun()
    st.caption('Evidence inspector uses this completed replay. Change the form and run again to update it.')


def inspector():
    st.header('Evidence inspector')
    result=st.session_state.get('replay_result')
    if not result:st.info('Run an investigation queue replay to inspect completed evidence and the actual review sequence.');return
    st.caption(f"{result['cohort']} · {result['method']} · {POLICIES[result['policy']]}")
    if result['cohort']=='synthetic_demo':st.warning('Synthetic demonstration only.')
    else:context_message(result['cohort'])
    details=result['details'];trace=result['trace']
    if details.empty:st.info('No evidence reviews completed within the observation horizon.')
    else:
        selected=st.selectbox('Lead reference',['All']+details.lead_key.unique().tolist(),key='inspect_lead',required=True)
        filtered=details if selected=='All' else details.loc[details.lead_key.eq(selected)]
        st.subheader('Completed reviews')
        display(filtered,['tie_key','lead_key','timestamp','ingest_time','lead_available_at','lead_started_at','review_completed_at','queue_wait_minutes','latency_minutes','review_seconds','evidence_status','scenario'])
        download(filtered,'reviewed_evidence.csv','review_details')
    st.subheader('Chronological queue trace')
    options=trace.action.unique().tolist()
    actions=select_many('Trace actions',options,default=[a for a in ['lead_started','review_completed','lead_completed','horizon'] if a in options],key='trace_actions',clear_label='Clear trace actions')
    filtered=trace.loc[trace.action.isin(actions)]
    display(filtered,['time_utc','action','lead_key','member_key','worker','pending','active','completed_reviews','pending_estimated_minutes'])
    download(filtered,'queue_trace.csv','queue_trace')


def soc_workbench():
    st.header('SOC review and response workbench')
    st.caption('Replay-based operator view · policy priority, alert state and simulated response. Research ground-truth labels are excluded from this view.')
    result=st.session_state.get('replay_result')
    if not result or 'payload' not in result:
        st.info('Run a local frozen-lead replay in Queue simulator to view its admitted leads and observed context.')
        if st.button('Start synthetic SOC demonstration',key='soc_demo'):
            payload=sample_bundle();s,t,d,sc=replay(payload,'H_demo','frozen',Capacity(2,5,8,20))
            st.session_state['replay_result']=dict(summary=s,trace=t,details=d,scenarios=sc,payload=payload,cohort='synthetic_demo',method='H_demo',policy='frozen',priority='score',source='Synthetic demonstration',settings=dict(analysts=2,open_seconds=5.,review_seconds=8.,review_limit=20,backlog_hours=2.,rolling_target=.05,lateness_minutes=0,evidence_order='event_score',observation_start=payload['start'],observation_end=payload['horizon']))
            st.session_state['response_history']=[];st.rerun()
        return
    payload=result['payload'];s=result['summary']
    if payload['cohort']=='synthetic_demo':st.warning('Synthetic teaching fixture. Displayed addresses are documentation-only examples.')
    else:st.caption('Observed service, operation, and region; source/principal identifiers are pseudonymous local references.')
    with st.expander('Organization review policy',expanded=True):
        basis=st.radio('Review priority basis',['frozen','causal'],index=widget_default('soc_priority_basis',0),format_func=lambda x:'Frozen reference bands' if x=='frozen' else 'Causal relative urgency',horizontal=True,key='soc_priority_basis')
        a,b=st.columns(2);medium=a.slider('Medium priority percentile',0.,.99,widget_default('soc_medium',.80),.01,key='soc_medium');high=b.slider('High priority percentile',.01,1.,widget_default('soc_high',.95),.01,key='soc_high')
        services=sorted({r['service'] for r in payload['events'] if r.get('service') not in (None,'','Missing')})
        if 'soc_critical' in st.session_state:
            st.session_state['soc_critical']=[s for s in st.session_state['soc_critical'] if s in services]
        critical=select_many('Designated critical services (raise one priority level)',services,key='soc_critical',clear_label='Clear critical services')
        st.caption('Percentile thresholds are illustrative policy choices. The frozen score is a ranking value; policy tier is a review priority and has no calibrated probability of harm.')
        if basis=='causal':st.caption('Relative urgency compares with up to 500 earlier admitted leads after 100 observations. Simultaneous arrivals share the same historical reference. This display policy is separate from the queue ordering selected in the simulator.')
    try:policy=ReviewPolicy(high,medium,tuple(critical),basis=basis)
    except ValueError as exc:st.error(str(exc));return
    cache_key=(id(result),policy,2);cached=st.session_state.get('soc_queue_cache')
    if cached is None or cached[0]!=cache_key:
        cached=(cache_key,review_queue(payload,result['method'],result['trace'],policy));st.session_state['soc_queue_cache']=cached
    queue=cached[1]
    extra=efficiency(pd.DataFrame([s])).iloc[0]
    c=st.columns(5);c[0].metric('Log review reduction',number(extra.log_reduction_rate,'.1%'));c[1].metric('High priority alerts',int(queue.alert.sum()));c[2].metric('Open high-priority alerts',int(queue.actionable_alert.sum()));c[3].metric('Unresolved admitted leads',int(extra.unresolved_admitted));c[4].metric('Modeled analyst hours',number(extra.analyst_hours))
    if basis=='causal' and len(queue):
        st.caption(f'Frozen High: {queue.frozen_tier.eq("High").mean():.1%} · Relative High: {queue.alert.mean():.1%} · Relative reference available: {queue.causal_percentile.notna().mean():.1%}')
    if queue.actionable_alert.any():st.error(f'{int(queue.actionable_alert.sum())} High-priority leads still require attention under the selected display policy.')
    if len(queue) and queue.alert.mean()>=.80:
        st.warning(f'{queue.alert.mean():.1%} of admitted leads are High. This policy may provide little prioritization within the queue; review the organizational criteria before deployment.')
    st.subheader('Admitted lead review queue')
    levels=select_many('Priority filter',['High','Medium','Low','Unknown'],default=['High','Medium','Low','Unknown'],key='soc_levels',clear_label='Clear priority filter')
    statuses=['Pending','In review','Completed','Capacity excluded','Redundant']
    selected_statuses=select_many('Review state',statuses,default=statuses,key='soc_statuses',clear_label='Clear review states')
    visible=queue.loc[queue.level.isin(levels)&queue.status.isin(selected_statuses)].copy()
    visible['tier_order']=visible.level.map({'High':0,'Medium':1,'Low':2,'Unknown':3})
    visible['display_priority']=visible.causal_percentile.fillna(visible.priority)
    visible=visible.sort_values(['requires_attention','tier_order','display_priority','available_at','lead_key'],ascending=[False,True,False,True,True])
    colors={'High':'#c62828','Medium':'#a96500','Low':'#157347','Unknown':'#56616c'}
    page_count=max(1,(len(visible)+99)//100)
    if st.session_state.get('soc_page',1)>page_count:st.session_state['soc_page']=1
    page=st.number_input('Queue page (100 leads per page)',1,page_count,1,step=1,key='soc_page')
    page_rows=visible.iloc[(page-1)*100:page*100]
    columns=['level','actionable_alert','status','lead_key','priority','member_count','services','operations','source_ref','reason']
    if basis=='causal':columns[1:1]=['frozen_tier','causal_percentile','prior_leads']
    shown=page_rows[columns]
    st.dataframe(shown.style.map(lambda v:f'color: {colors.get(v,"#56616c")}; font-weight: 700',subset=['level']),hide_index=True,width='stretch')
    download(visible,'review_priority_queue.csv','soc_queue_csv')
    if visible.empty:return
    lead_key=st.selectbox('Inspect admitted lead',page_rows.lead_key.tolist(),key='soc_lead',required=True)
    record=visible.loc[visible.lead_key.eq(lead_key)].iloc[0]
    st.write('Policy rationale',record.reason);st.write('Observed service / operation',record.services or 'Unavailable',record.operations or 'Unavailable')
    st.write('Frozen reference tier',record.frozen_tier)
    if basis=='causal':st.write('Relative urgency reference',f'{record.prior_leads} earlier leads',number(record.causal_percentile,'.1%'))
    explanation=payload.get('lead_explanations',{}).get(lead_key)
    with st.expander('Individual model explanation',expanded=True):
        if explanation:
            st.caption('Frozen LR grouped linear SHAP on the log-odds scale; contributions explain the model score, not actual malicious intent.')
            display(pd.DataFrame([{'group':name,'contribution_log_odds':value} for name,value in explanation['contributions'].items()]))
            st.write('Base log-odds',number(explanation['base']),'Model log-odds',number(explanation['value']))
        else:st.info('Verified per-lead SHAP is unavailable for this method or local export. No explanation is inferred from the score.')
    members=result['details'];reviewed=members.loc[members.lead_key.eq(lead_key)] if 'lead_key' in members else pd.DataFrame()
    chosen=next((lead for rows in payload['base_leads'].values() for lead in rows if lead['key']==lead_key),None)
    if chosen:
        member_keys=set(chosen['members']);available=pd.DataFrame([event for event in payload['events'] if event['tie_key'] in member_keys])
        available['review_completed']=available.tie_key.isin(set(members.tie_key)) if 'tie_key' in members else False
        st.write('Available occurrence context',len(available))
        # Render only observational columns; never expose benchmark truth in operator review.
        display(available.head(100),['tie_key','timestamp','ingest_time','service','api','region','source_ref','principal_ref','review_completed'])
    with st.expander('Completed reviews assigned to this lead'):
        display(reviewed,['tie_key','timestamp','ingest_time','service','api','region','source_ref','principal_ref','review_completed_at'])
    st.subheader('Response approval simulation')
    st.caption('Source-reference mock block and restore actions are recorded in the session. They do not alter AWS resources, firewalls or replay metrics.')
    source=record.source_ref
    history=st.session_state.get('response_history',[])
    if not source or record.source_count!=1:st.info('A single observed source reference is required for this mock response.')
    elif record.status!='Completed':st.info('Complete evidence review before requesting a simulated response.')
    else:
        previous=[x for x in history if x['source_ref']==source];state=previous[-1]['state'] if previous else 'None'
        st.write('Source reference',source);st.write('Response state',state)
        actions={'None':['request'],'Restored':['request'],'Pending approval':['approve','reject'],'Simulated blocked':['restore']}[state]
        with st.form('soc_response_form'):
            action=st.selectbox('Response action',actions,key='soc_action',required=True);reason=st.text_input('Analyst justification',key='soc_reason')
            if st.form_submit_button('Record simulated response'):
                try:st.session_state['response_history']=response_transition(history,lead_key,source,action,reason);st.rerun()
                except ValueError as exc:st.error(str(exc))
    if history:
        st.subheader('Response audit trail');display(pd.DataFrame(history));download(pd.DataFrame(history),'simulated_response_audit.csv','soc_response_csv')


def enterprise(matrix,cohort):
    st.header('Enterprise decision criteria')
    st.caption('Verified benchmark conditions use the committed research evidence. Saved local simulations use the loaded export and its replay settings.')
    context_message(cohort)
    saved=st.session_state.get('saved_replays',[])
    modes=['Verified benchmark conditions']+(['Saved local simulations'] if any(r['cohort']==cohort for r in saved) else [])
    mode=st.radio('Evidence source',modes,horizontal=True,key='decision_source')
    if mode=='Saved local simulations':
        frame=pd.DataFrame(saved);frame=frame.loc[frame.cohort.eq(cohort)]
        for name,default in [('duty','continuous'),('cost_variation',0.)]:
            if name not in frame:frame[name]=default
            else:frame[name]=frame[name].fillna(default)
        condition_fields=['analysts','open_seconds','review_seconds','review_limit','backlog_hours','rolling_target','lateness_minutes','evidence_order','observation_start','observation_end','priority','duty','cost_variation']
        frame['condition_id']=frame[condition_fields].astype(str).agg(' | '.join,axis=1)
        selected=st.selectbox('Matched custom condition',frame.condition_id.unique().tolist(),key='custom_condition',required=True)
        subset=frame.loc[frame.condition_id.eq(selected)].copy()
    else:subset=choose_condition(matrix,cohort,'decision')
    if subset.empty:return
    st.write('Specify the organization’s own requirements. Every condition is evaluated individually; unavailable evidence is explicit.')
    a,b,c=st.columns(3)
    max_wait=a.number_input('Maximum queue wait P95 (min)',min_value=0.,value=60.,key='req_wait')
    max_pending=b.number_input('Maximum unfinished leads',min_value=0,value=100,key='req_pending')
    max_util=c.slider('Maximum analyst utilization',0.,1.,.90,step=.05,key='req_util')
    limit_unresolved=st.checkbox('Limit unresolved admitted fraction (includes capacity exclusions)',value=False,key='req_unresolved_active')
    max_unresolved=st.slider('Maximum unresolved admitted fraction',0.,1.,.10,.05,key='req_unresolved')
    require_deadline=st.checkbox('Require confirmed-evidence coverage within an SLA',value=False,key='req_deadline_active')
    deadline=st.selectbox('SLA minutes',list(DEADLINES),index=2,key='req_deadline',required=True);sla=st.slider('Minimum SLA coverage',0.,1.,.25,.05,key='req_sla')
    require_coverage=st.checkbox('Require minimum confirmed-evidence coverage',value=True,key='req_coverage_active')
    coverage=st.slider('Minimum confirmed-evidence coverage',0.,1.,.35,step=.05,key='req_coverage')
    require_macro=st.checkbox('Require minimum scenario macro coverage',value=cohort=='ariel_test',key='req_macro_active')
    macro=st.slider('Minimum macro scenario coverage',0.,1.,.35,step=.05,key='req_macro')
    require_unseen=st.checkbox('Require minimum common unfamiliar-type coverage',value=False,key='req_unseen_active')
    unseen=st.slider('Minimum unfamiliar-type macro coverage',0.,1.,.2,step=.05,key='req_unseen')
    st.caption('Common unfamiliar types are defined against the frozen LR positive-fit reference and compared across all approaches.')
    rules=[dict(metric='wait_p95_minutes',operator='max',value=max_wait),dict(metric='unfinished_leads',operator='max',value=max_pending),dict(metric='utilization',operator='max',value=max_util)]
    if require_coverage:rules.append(dict(metric='confirmed_coverage',operator='min',value=coverage))
    if require_macro:rules.append(dict(metric='macro_scenario_coverage',operator='min',value=macro))
    if require_unseen:rules.append(dict(metric='common_unfamiliar_macro_coverage',operator='min',value=unseen))
    if limit_unresolved:rules.append(dict(metric='unresolved_admitted_fraction',operator='max',value=max_unresolved))
    if require_deadline:rules.append(dict(metric=f'coverage_within_{deadline}m',operator='min',value=sla))
    evaluated=evaluate_requirements(subset,rules)
    objectives=[('analyst_minutes','min'),('unresolved_admitted','min')]
    if require_coverage:objectives.append(('confirmed_coverage','max'))
    if require_deadline:objectives.append((f'coverage_within_{deadline}m','max'))
    evaluated=pareto_candidates(evaluated,objectives)
    counts=evaluated.requirement_status.value_counts();cols=st.columns(3)
    for column,status,title in zip(cols,['feasible','infeasible','insufficient_evidence'],['Meets requirements','Fails requirements','Insufficient evidence']):column.metric(title,int(counts.get(status,0)))
    st.subheader('Requirement-by-requirement decisions')
    display(evaluated,['method','policy','requirement_status','pareto_status','met_requirements','violated_requirements','unavailable_requirements','log_reduction_rate','confirmed_coverage',f'coverage_within_{deadline}m','macro_scenario_coverage','common_unfamiliar_macro_coverage','wait_p95_minutes','unfinished_leads','evicted_fraction','unresolved_admitted_fraction','utilization','analyst_hours','baseline_method'])
    download(evaluated,'enterprise_decisions.csv','decision_csv')
    st.caption('Illustrative requirements and modeled costs. A passing row is specific to this cohort, capacity and policy; no universal ranking is assigned.')


def research(tables):
    st.header('Research evidence and reproducibility')
    cols=st.columns(4);cols[0].metric('Primary simulations',len(tables['operations']));cols[1].metric('Sensitivity simulations',len(tables['sensitivity']))
    archived=tables['reproduction']
    cols[2].metric('Archived audited metric matches',f"{archived['audited_metrics_matching']:,}/{archived['audited_metric_cells']:,}")
    cols[3].metric('Archived regression + integration',sum(archived[k] for k in ('revised_unit_regression_passed','actual_data_integration_passed','followup_actual_data_passed')))
    st.caption('Verification counts describe the archived WBS4 execution. They do not certify the current local checkout; rerun the reproduction and interaction checks for a new environment.')
    st.subheader('Seven evaluation dimensions')
    st.markdown('1. Cross-environment generalization\n2. Familiar and unfamiliar types\n3. Threshold stability\n4. Coverage and latency\n5. Analyst workload\n6. Relevant evidence prioritization\n7. Comparison with simple baselines')
    for title,filename in [('Course and literature mapping','WBS5_Course_Mapping.md'),('Social impact and case evidence','WBS5_Social_Impact.md')]:
        with st.expander(title):st.markdown((ROOT/'docs'/filename).read_text(encoding='utf-8'))
    followup=ROOT/'research'/'wbs7'/'evidence'
    if (followup/'urgency_comparison.csv').is_file() and (followup/'priority_saturation.png').is_file():
        with st.expander('Review priority saturation across environments'):
            st.image(str(followup/'priority_saturation.png'))
            st.caption('Exploratory display-priority comparison with identical admitted leads and investigation outcomes. Relative urgency is not calibrated threat severity.')
            display(pd.read_csv(followup/'urgency_comparison.csv'),['cohort','method','admission','basis','admitted','high','high_fraction','relative_reference_fraction'])
    for title,files in [
        ('Frozen linear SHAP explanations',['linear_shap_groups.csv','linear_shap_cases.csv','exploratory_familiarity_shap.csv']),
        ('Additional model comparisons',['course_diagnostics.csv','novelty_held_summary.csv','novelty_diagnostics.csv']),
    ]:
        with st.expander(title):
            st.caption('Exploratory diagnostics from the fixed research protocol. These comparisons do not replace the frozen deployment models. Linear SHAP contributions use the log-odds scale; PCA and LOF use normal-only development fitting.')
            for filename in files:
                if HOSTED_DEMO and filename=='linear_shap_cases.csv':
                    continue
                path=followup/filename
                if path.is_file():
                    st.write(filename.replace('_',' ').removesuffix('.csv'))
                    frame=pd.read_csv(path);display(frame);download(frame,filename,'research_'+path.stem)
                else:st.info(f'Evidence unavailable: {filename}. See research/wbs7/README.md to regenerate it.')
    operational=followup/'feedback/operational_feedback.csv'
    if operational.exists():
        with st.expander('Queue ordering, duty hours and variable investigation effort'):
            st.caption('Matched replays with fixed admitted leads for each comparison. Identification probability is an illustrative sensitivity assumption, not observed analyst performance.')
            frame=pd.read_csv(operational)
            scope=st.selectbox('Feedback replay cohort',frame.cohort.unique().tolist(),key='feedback_cohort',required=True)
            display(frame.loc[frame.cohort.eq(scope)],['method','admission','profile','ordering','reviewed_occurrences','confirmed_coverage','coverage_within_60m','analyst_minutes','available_analyst_minutes','pending_leads','active_leads','expected_identified_coverage_p75'])
    with st.expander('Reproduction and data checks'):st.json(tables['reproduction'])
    with st.expander('Operational sensitivity evidence'):display(tables['sensitivity'])


def main():
    # Keep replay settings and review policy while other views remove widgets.
    policy_keys={'soc_priority_basis','soc_medium','soc_high','soc_critical','soc_levels','soc_statuses'}
    for key in list(st.session_state):
        if key.startswith('sim_') or key=='bundle_path' or key in policy_keys:
            st.session_state[key]=st.session_state[key]
    st.title("MISS U’s | Cloud security decision workbench")
    st.caption('Operational model selection under limited analyst capacity · WBS 5')
    deadline_file=ROOT/'research/wbs5/evidence/deadline_coverage.csv'
    try:tables=evidence_tables(str(ROOT),deadline_file.stat().st_mtime if deadline_file.exists() else None)
    except (OSError,ValueError,KeyError,BadZipFile) as exc:st.error(f'Verified evidence could not be loaded: {exc}');return
    matrix=decision_matrix(tables['operations'],tables['scenario'],reference_familiar_types(tables['fit_membership']),tables.get('deadline'))
    st.sidebar.header('Research context')
    view=st.sidebar.radio('View',['Overview / compare','Queue simulator','SOC review','Evidence inspector','Enterprise decision','Research evidence'],key='navigation')
    cohort=st.sidebar.selectbox('Evaluation cohort',list(COHORTS),format_func=COHORTS.get,key='cohort',required=True)
    st.sidebar.caption(label_basis(cohort));st.sidebar.divider();st.sidebar.write('Frozen models · versioned evidence · hosted demo' if HOSTED_DEMO else 'Frozen models · versioned evidence · local only')
    if view=='Overview / compare':overview(tables,matrix,cohort)
    elif view=='Queue simulator':simulator(tables,cohort)
    elif view=='SOC review':soc_workbench()
    elif view=='Evidence inspector':inspector()
    elif view=='Enterprise decision':enterprise(matrix,cohort)
    else:research(tables)


if __name__=='__main__':main()
