"""Local frozen-lead bundle, arbitrary-cost replay and review evidence presentation."""
from dataclasses import asdict
from pathlib import Path
import json
import math

import numpy as np
import pandas as pd

from .operations import Capacity, CostVariation, Lead, evidence_summary, simulate
from .soc import deadline_coverage


def _frame(records):
    events=pd.DataFrame(records)
    required={'tie_key','id','timestamp','ingest_time','label','scenario','dataset'}
    if required-set(events) or not events.tie_key.is_unique or not events.label.isin([-1,0,1]).all():
        raise ValueError('Invalid evidence export')
    for name in ('timestamp','ingest_time'):
        events[name]=pd.to_datetime(events[name],utc=True,errors='raise')
    if events[['timestamp','ingest_time']].isna().any().any() or (events.ingest_time<events.timestamp).any():
        raise ValueError('Invalid evidence availability')
    return events


def decoded_bundle(payload):
    if payload.get('schema_version')!=1:
        raise ValueError('Unsupported frozen-lead export schema')
    events=_frame(payload['events'])
    if payload['cohort'].startswith('witfoo') and not events.label.eq(-1).all():
        raise ValueError('WitFoo evidence must remain unlabeled')
    start=float(payload['start']);horizon=float(payload['horizon'])
    if not math.isfinite(start) or not math.isfinite(horizon) or horizon<=start:
        raise ValueError('Invalid replay horizon')
    available=dict(zip(events.tie_key,[t.timestamp() for t in events.ingest_time]))
    leads={}
    for method,rows in payload['base_leads'].items():
        items=[];seen=set()
        for row in rows:
            lead=Lead(row['key'],row['method'],float(row['available']),float(row['score']),float(row['priority']),tuple(row['members']))
            if lead.method!=method or lead.key in seen or not all(math.isfinite(v) for v in (lead.available,lead.score,lead.priority)) or not 0<=lead.priority<=1:
                raise ValueError('Invalid lead scores, key or method')
            if len(set(lead.members))!=len(lead.members) or not lead.members or any(k not in available or available[k]>lead.available for k in lead.members):
                raise ValueError('Lead contains duplicate, unknown or unavailable evidence')
            seen.add(lead.key);items.append(lead)
        leads[method]=items
    for method,components in payload['hybrid_methods'].items():
        if len(set(components))!=len(components) or any(c not in leads for c in components):raise ValueError('Invalid hybrid components')
        leads[method]=[v for component in components for v in leads[component]]
        if len({lead.key for lead in leads[method]})!=len(leads[method]):raise ValueError('Duplicate hybrid lead keys')
    thresholds={key:float(v) for key,v in payload['thresholds'].items()}
    if set(thresholds)!=set(payload['base_leads']) or not all(math.isfinite(v) for v in thresholds.values()):raise ValueError('Invalid frozen thresholds')
    if 'lead_explanations' in payload:
        lr={lead.key:lead for name in ('E_LR_42','W5_full_LR_42') for lead in leads.get(name,[])}
        explanations=payload['lead_explanations']
        if set(explanations)!=set(lr):raise ValueError('Explanation keys must match the frozen LR leads')
        for key,item in explanations.items():
            if set(item)!= {'method','scale','base','value','contributions'} or item['method']!=lr[key].method or item['scale']!='log_odds':
                raise ValueError('Invalid explanation metadata')
            groups=item['contributions'];base=float(item['base']);value=float(item['value'])
            if set(groups)!= {'Categorical context','Numeric behavior'} or not all(math.isfinite(float(v)) for v in [base,value,*groups.values()]):
                raise ValueError('Invalid explanation contributions')
            if not math.isclose(base+sum(groups.values()),value,rel_tol=1e-10,abs_tol=1e-9):raise ValueError('Explanation additivity differs')
            exp=math.exp(-abs(value));score=1/(1+exp) if value>=0 else exp/(1+exp)
            if not math.isclose(score,lr[key].score,rel_tol=1e-9,abs_tol=1e-11):raise ValueError('Explanation score differs from the frozen lead')
    return events,leads,thresholds,start,horizon


def load_bundle(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def sample_bundle():
    """Small neutral synthetic demonstration; these numbers are never research results."""
    origin=pd.Timestamp('2026-01-01T00:00:00Z');base=origin.timestamp()
    scores=[.9,.25,.8,.6,.35,.98,.65,.15,.88,.4,.75,.52]
    events=[];event_leads=[];windows=[]
    for i,score in enumerate(scores):
        moment=origin+pd.Timedelta(seconds=10*i)
        arrived=moment+pd.Timedelta(seconds=15 if i==4 else 0)
        key=f'e{i:02d}';label=int(i in (2,5,8,10))
        events.append(dict(tie_key=key,id=key,timestamp=moment.isoformat(),ingest_time=arrived.isoformat(),label=label,
                           scenario='Scenario A' if label and i<7 else 'Scenario B' if label else 'benign',dataset='ariel',
                           service='iam.amazonaws.com' if i%3==0 else 's3.amazonaws.com',api='Synthetic operation',region='Demo region',
                           source_ref=f'192.0.2.{1+i//4}',principal_ref=f'Demo principal {i//4+1}'))
        event_leads.append(asdict(Lead('event:'+key,'E_demo',arrived.timestamp(),score,score,(key,))))
    for i in range(0,len(events),4):
        members=tuple(x['tie_key'] for x in sorted(events[i:i+4],key=lambda e:-scores[int(e['tie_key'][1:])]))
        close=base+10*(i+4)+20;score=max(scores[i:i+4])
        windows.append(asdict(Lead('window:'+str(i),'W_demo',close,score,score,members)))
    return dict(schema_version=1,cohort='synthetic_demo',label_basis='Synthetic demonstration',start=base,horizon=base+300,
                lateness_minutes=0,evidence_order='event_score',events=events,
                base_leads={'E_demo':event_leads,'W_demo':windows},hybrid_methods={'H_demo':['E_demo','W_demo']},
                thresholds={'E_demo':.55,'W_demo':.7},provenance={'kind':'synthetic'})


def replay(payload,method,policy,capacity,priority_mode='score',rolling_count=500,warmup=100,target=.05,schedule=None,cost_variation=None):
    events,leads,thresholds,start,horizon=decoded_bundle(payload)
    if method not in leads:raise ValueError('Method is not present in this export')
    trace=[]
    cost_variation=cost_variation or CostVariation()
    summary,reviewed=simulate(leads[method],thresholds,policy,capacity,start,horizon,rolling_count,warmup,target,
                              priority_mode=priority_mode,trace=trace,schedule=schedule,cost_variation=cost_variation)
    evidence,scenarios=evidence_summary(events,reviewed)
    summary.update(evidence)
    summary.update(deadline_coverage(events,reviewed))
    trace=pd.DataFrame(trace)
    trace['time_utc']=pd.to_datetime(trace.time,unit='s',utc=True)
    completed=trace.loc[trace.action.eq('review_completed'),['lead_key','member_key','worker']]
    if len(completed):
        details=events.merge(completed,left_on='tie_key',right_on='member_key',validate='one_to_one')
        details['review_completed_at']=[pd.to_datetime(reviewed[k][0],unit='s',utc=True) for k in details.tie_key]
        details['lead_available_at']=[pd.to_datetime(reviewed[k][1],unit='s',utc=True) for k in details.tie_key]
        details['lead_started_at']=[pd.to_datetime(reviewed[k][2],unit='s',utc=True) for k in details.tie_key]
        details['queue_wait_minutes']=(details.lead_started_at-details.lead_available_at).dt.total_seconds()/60
        details['latency_minutes']=(details.review_completed_at-details.timestamp).dt.total_seconds()/60
        details['review_seconds']=[cost_variation.cost('review',key,capacity) for key in details.tie_key]
        details['evidence_status']=np.where(details.label.eq(1),'Confirmed positive',np.where(details.label.eq(0)&details.dataset.eq('ariel'),'Labeled benign','Unknown / unverified'))
        details=details.sort_values(['review_completed_at','tie_key']).reset_index(drop=True)
    else:
        details=pd.DataFrame(columns=['tie_key','lead_key','review_completed_at','evidence_status','queue_wait_minutes','latency_minutes','review_seconds'])
    assert len(details)==summary['reviewed_occurrences']==len(reviewed)
    return summary,trace,details,pd.DataFrame(scenarios)
