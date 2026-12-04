"""Defensive evaluation, policy-based review priority and simulated response."""
from dataclasses import dataclass
from datetime import datetime, timezone
import math

import numpy as np
import pandas as pd
from .operations import causal_percentiles


DEADLINES=(15,30,60,120,240)


def efficiency(frame):
    """Add descriptive denominators without treating unreviewed leads as false negatives."""
    rows=frame.copy()
    population=rows.evidence_population.replace(0,np.nan)
    admitted=rows.admitted_leads.replace(0,np.nan)
    rows['log_reduction_rate']=1-rows.reviewed_occurrences/population
    rows['unresolved_admitted']=rows.capacity_evicted+rows.pending_leads+rows.active_leads
    rows['unresolved_admitted_fraction']=rows.unresolved_admitted/admitted
    rows['evicted_fraction']=rows.capacity_evicted/admitted
    rows['analyst_hours']=rows.analyst_minutes/60
    if 'review_seconds' in rows:
        rows['modeled_full_scan_hours']=population*rows.review_seconds/3600
        rows['modeled_time_reduction']=1-rows.analyst_hours/rows.modeled_full_scan_hours.replace(0,np.nan)
    rows['missed_confirmed_evidence']=(rows.confirmed_total-rows.confirmed_reviewed).clip(lower=0)
    rows['confirmed_per_analyst_hour']=rows.confirmed_reviewed/rows.analyst_hours.replace(0,np.nan)
    return rows


def deadline_coverage(events,reviewed):
    """All confirmed positives are the denominator, including unreached evidence."""
    positive=events.loc[events.label.eq(1),['tie_key','timestamp']]
    if positive.empty:return {f'coverage_within_{d}m':float('nan') for d in DEADLINES}
    seconds=[reviewed[k][0]-t.timestamp() for k,t in zip(positive.tie_key,positive.timestamp) if k in reviewed]
    return {f'coverage_within_{d}m':sum(s<=d*60 for s in seconds)/len(positive) for d in DEADLINES}


def pareto_candidates(frame,objectives):
    """Mark nondominated feasible rows only when every selected objective is known."""
    flagged=frame.copy();flagged['pareto_status']='Ineligible / incomplete evidence'
    eligible=flagged.requirement_status.eq('feasible')
    values=flagged.reindex(columns=[name for name,_ in objectives]).apply(pd.to_numeric,errors='coerce')
    eligible&=np.isfinite(values).all(axis=1)
    matrix=values.loc[eligible].to_numpy(dtype=float)*np.array([1 if direction=='min' else -1 for _,direction in objectives])
    statuses=[]
    for i,row in enumerate(matrix):
        dominated=((matrix<=row).all(axis=1)&(matrix<row).any(axis=1)).any()
        statuses.append('Dominated' if dominated else 'Pareto candidate')
    flagged.loc[eligible,'pareto_status']=statuses
    return flagged


@dataclass(frozen=True)
class ReviewPolicy:
    high:float=.95
    medium:float=.80
    critical_services:tuple[str,...]=()
    basis:str='frozen'
    history_size:int=500
    warmup:int=100

    def __post_init__(self):
        if not 0<=self.medium<self.high<=1:raise ValueError('Require 0 ≤ medium < high ≤ 1')
        if self.basis not in ('frozen','causal') or not 1<=self.warmup<=self.history_size:
            raise ValueError('Invalid priority basis or history size')


def classify_priority(priority,services,policy):
    """Ordinal policy priority; relative score and explicit asset policy, no labels."""
    if priority is None or not math.isfinite(float(priority)):return 'Unknown','Missing calibrated priority'
    tier=2 if priority>=policy.high else 1 if priority>=policy.medium else 0
    reason='Configured frozen-percentile band'
    if set(services)&set(policy.critical_services):
        tier=min(2,tier+1);reason+='; designated critical service'
    return ('Low','Medium','High')[tier],reason


def review_queue(payload,method,trace,policy):
    """Show admitted leads, observed context, policy priority and actual replay state."""
    from .app_simulation import decoded_bundle
    events,leads,_,_,_=decoded_bundle(payload)
    context=events.set_index('tie_key').to_dict('index')
    mapped={lead.key:lead for lead in leads[method]}
    status={}
    for row in trace.itertuples():
        if row.action=='admitted':status[row.lead_key]='Pending'
        elif row.action=='lead_started':status[row.lead_key]='In review'
        elif row.action=='lead_completed':status[row.lead_key]='Completed'
        elif row.action=='capacity_evicted':status[row.lead_key]='Capacity excluded'
        elif row.action=='redundant':status[row.lead_key]='Redundant'
    relative=causal_percentiles([mapped[key] for key in status],policy.history_size,policy.warmup) if policy.basis=='causal' else {}
    rows=[]
    for key,state in status.items():
        lead=mapped[key];members=[context[v] for v in lead.members]
        def values(name):return sorted({str(m[name]) for m in members if name in m and pd.notna(m[name]) and str(m[name]) not in ('','Missing','None')})
        services=values('service');sources=values('source_ref')
        frozen_tier,frozen_reason=classify_priority(lead.priority,services,policy)
        percentile,n=relative.get(key,(None,0))
        tier,reason=frozen_tier,frozen_reason
        if policy.basis=='causal':
            if percentile is None:
                reason=f'Frozen band during warmup ({n} prior leads); '+frozen_reason
            else:
                tier,reason=classify_priority(percentile,services,policy)
                reason=reason.replace('Configured frozen-percentile band',f'Causal relative band ({n} prior leads, ties use midrank)')
        attention=state in ('Pending','In review')
        rows.append(dict(lead_key=key,method=lead.method,level=tier,alert=tier=='High',actionable_alert=tier=='High' and attention,requires_attention=attention,reason=reason,priority=lead.priority,
                         frozen_tier=frozen_tier,causal_percentile=percentile,prior_leads=n,
                         available_at=pd.to_datetime(lead.available,unit='s',utc=True),status=state,member_count=len(members),
                         services=', '.join(services),operations=', '.join(values('api')),regions=', '.join(values('region')),
                         source_ref=sources[0] if len(sources)==1 else None,source_count=len(sources),principal_refs=', '.join(values('principal_ref'))))
    return pd.DataFrame(rows,columns=['lead_key','method','level','alert','actionable_alert','requires_attention','reason','priority','frozen_tier','causal_percentile','prior_leads','available_at','status','member_count','services','operations','regions','source_ref','source_count','principal_refs'])


def response_transition(history,lead_key,source_ref,action,reason):
    """Append an explicitly approved mock action. No external control integration."""
    if not source_ref or not str(reason).strip():raise ValueError('A single source reference and justification are required')
    states=[r for r in history if r['source_ref']==source_ref]
    previous=states[-1]['state'] if states else 'None'
    if action!='request' and states and states[-1]['lead_key']!=lead_key:raise ValueError('Use the lead that owns this response request')
    allowed={('None','request'):'Pending approval',('Restored','request'):'Pending approval',
             ('Pending approval','approve'):'Simulated blocked',('Pending approval','reject'):'Restored',('Simulated blocked','restore'):'Restored'}
    next_state=allowed.get((previous,action))
    if next_state is None:raise ValueError('That response transition is unavailable')
    return [*history,dict(lead_key=lead_key,source_ref=source_ref,action=action,state=next_state,reason=reason.strip(),
                          at=datetime.now(timezone.utc).isoformat(),mode='simulation only')]
