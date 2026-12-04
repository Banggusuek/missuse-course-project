"""Chronological analyst-capacity evaluation of defensive investigation leads.

The scheduler receives only available lead scores and evidence keys. Ground-truth
labels enter the separate result summarizer, never admission or scheduling.
"""
from collections import defaultdict, deque
from bisect import bisect_left, bisect_right, insort
from dataclasses import dataclass
from itertools import groupby
import hashlib
import heapq
import math

import numpy as np
import pandas as pd


@dataclass(frozen=True)
class Lead:
    key: str
    method: str
    available: float
    score: float
    priority: float
    members: tuple[str, ...]


@dataclass(frozen=True)
class Capacity:
    analysts: int
    open_seconds: float
    review_seconds: float
    review_limit: int | None = 20
    backlog_hours: float = 2.0

    def __post_init__(self):
        if self.analysts < 1 or self.open_seconds < 0 or self.review_seconds <= 0:
            raise ValueError('Invalid analyst capacity or costs')
        if self.review_limit is not None and self.review_limit < 1:
            raise ValueError('Review limit must be positive')
        if self.backlog_hours <= 0:
            raise ValueError('Backlog cap must be positive')


@dataclass(frozen=True)
class WorkSchedule:
    """Repeating, synchronized analyst availability, anchored at replay start."""
    period: float = 86400.
    intervals: tuple[tuple[float,float], ...] = ((0.,86400.),)

    def __post_init__(self):
        if not math.isfinite(self.period) or self.period<=0 or not self.intervals:
            raise ValueError('Invalid duty period')
        previous=0.
        for left,right in self.intervals:
            if not math.isfinite(left) or not math.isfinite(right) or not previous<=left<right<=self.period:
                raise ValueError('Invalid or overlapping duty intervals')
            previous=right

    def cumulative(self, relative):
        cycles=math.floor(relative/self.period);phase=relative-cycles*self.period
        return cycles*sum(b-a for a,b in self.intervals)+sum(max(0.,min(phase,b)-a) for a,b in self.intervals)

    def available(self, when, anchor):
        phase=(when-anchor)%self.period
        return any(a<=phase<b for a,b in self.intervals)

    def next_start(self, when, anchor):
        relative=when-anchor;phase=relative%self.period;cycle=relative-phase
        for left,right in self.intervals:
            if left<=phase<right:return when
            if phase<left:return anchor+cycle+left
        return anchor+cycle+self.period+self.intervals[0][0]

    def working_seconds(self, start, end, anchor):
        if self.intervals==((0.,self.period),):return max(0.,end-start)
        return max(0.,self.cumulative(end-anchor)-self.cumulative(start-anchor))

    def finish(self, when, seconds, anchor):
        """Advance an interruptible phase through off-duty intervals."""
        if seconds<=0:return when
        if self.intervals==((0.,self.period),):return when+seconds
        current=self.next_start(when,anchor)
        while seconds>0:
            phase=(current-anchor)%self.period
            boundary=next(b for a,b in self.intervals if a<=phase<b)
            span=boundary-phase
            if seconds<=span:return current+seconds
            seconds-=span
            current=self.next_start(current+span,anchor)
        return current


@dataclass(frozen=True)
class CostVariation:
    """Illustrative, stable key-based cost multipliers without ground truth."""
    opening:float=0.
    review:float=0.

    def __post_init__(self):
        if not 0<=self.opening<1 or not 0<=self.review<1:raise ValueError('Cost variation must be in [0,1)')

    def cost(self, phase, key, capacity):
        base=capacity.open_seconds if phase=='open' else capacity.review_seconds
        variation=self.opening if phase=='open' else self.review
        if not variation:return base
        sample=int.from_bytes(hashlib.sha256(f'{phase}|{key}'.encode()).digest()[:8],'big')/2**64
        return base*(1+variation*(2*sample-1))


def causal_percentiles(leads,history_size=500,warmup=100):
    """Score each equal-time batch against strictly earlier admitted leads."""
    if not 1<=warmup<=history_size:raise ValueError('Invalid reference length')
    history=deque();ordered=[];result={}
    for _,group in groupby(sorted(leads,key=lambda lead:(lead.available,lead.key)),key=lambda lead:lead.available):
        batch=list(group)
        for lead in batch:
            n=len(ordered);percentile=(bisect_left(ordered,lead.priority)+bisect_right(ordered,lead.priority))/(2*n) if n>=warmup else None
            result[lead.key]=(percentile,n)
        for lead in batch:
            history.append(lead.priority);insort(ordered,lead.priority)
            if len(history)>history_size:ordered.pop(bisect_left(ordered,history.popleft()))
    return result


def percentile_priority(scores, calibration):
    """Normalize different score scales using a frozen development CDF."""
    values=np.asarray(scores,dtype=float)
    reference=np.sort(np.asarray(calibration,dtype=float))
    if not len(reference) or not np.isfinite(reference).all() or not np.isfinite(values).all():
        raise ValueError('Finite calibration and score vectors required')
    return np.searchsorted(reference,values,side='right')/len(reference)


def causal_admission(leads, thresholds, policy, rolling_count=500, warmup=100, target=.05):
    """Evaluate each equal-time batch before adding any of its scores to history."""
    if policy not in ('frozen','rolling','capacity'):
        raise ValueError('Unknown admission policy')
    if not 0<target<1 or not 1<=warmup<=rolling_count:
        raise ValueError('Invalid rolling calibration parameters')
    history=defaultdict(lambda:deque(maxlen=rolling_count))
    rows=[]
    ordered=sorted(leads,key=lambda lead:(lead.available,lead.key))
    for _,batch in groupby(ordered,key=lambda lead:lead.available):
        batch=list(batch)
        cutoffs={}
        for lead in batch:
            if lead.method not in cutoffs:
                previous=history[lead.method]
                cutoff=thresholds[lead.method]
                if policy=='rolling' and len(previous)>=warmup:
                    budget=math.floor(target*len(previous))
                    cutoff=float(np.partition(np.asarray(previous),len(previous)-budget-1)[len(previous)-budget-1])
                cutoffs[lead.method]=cutoff
            admitted=policy=='capacity' or lead.score>cutoffs[lead.method]
            rows.append((lead,admitted,cutoffs[lead.method]))
        for lead in batch:
            history[lead.method].append(lead.score)
    return rows


def simulate(leads, thresholds, policy, capacity, start, horizon, rolling_count=500, warmup=100, target=.05,
             admissions=None, priority_mode='score', trace=None, schedule=None, cost_variation=None):
    """Nonpreemptive analyst jobs, event-level completion, and finite-horizon accounting.

    Pending priority is frozen CDF percentile, then arrival and stable lead key.
    Capacity admission bounds pending estimated work and evicts lowest priority.
    Frozen and rolling policies keep an unbounded backlog. Hybrid overlap is
    suppressed at review time using the shared occurrence key; a second analyst
    cannot review an in-flight member again. A cap is applied to actual reviewed
    members per lead, and incomplete work remains visible at the horizon.
    """
    if priority_mode not in ('score','fifo','causal','guarded'):
        raise ValueError('Unknown queue priority mode')
    if horizon<=start or not math.isfinite(start) or not math.isfinite(horizon):
        raise ValueError('Invalid evaluation horizon')
    admissions=causal_admission(leads,thresholds,policy,rolling_count,warmup,target) if admissions is None else admissions
    candidates=[a for a in admissions if start<=a[0].available<=horizon]
    schedule=schedule or WorkSchedule();cost_variation=cost_variation or CostVariation()
    relative=causal_percentiles([a[0] for a in candidates if a[1]],rolling_count,warmup) if priority_mode in ('causal','guarded') else {}
    pending={}; high=[]; low=[]; pending_work=0.; peak_pending=0
    reviewed={}; reserved=set(); running=[]; sequence=0
    counters=defaultdict(int); waits=[]; busy=0.; active={}
    cap_seconds=capacity.analysts*capacity.backlog_hours*3600

    def record(now,action,lead=None,member=None,worker=None,cutoff=None):
        if trace is not None:
            trace.append(dict(time=float(now),action=action,lead_key=lead.key if lead else None,
                              method=lead.method if lead else None,member_key=member,worker=worker,
                              score=lead.score if lead else None,cutoff=cutoff,pending=len(pending),
                              active=len(active),completed_reviews=len(reviewed),
                              pending_estimated_minutes=max(0.,pending_work)/60))

    def estimate(lead):
        count=len(lead.members)
        if capacity.review_limit is not None:
            count=min(count,capacity.review_limit)
        # Conservative future-work bound for capacity eviction when review costs vary.
        return cost_variation.cost('open',lead.key,capacity)+capacity.review_seconds*(1+cost_variation.review)*count

    def remove(key):
        nonlocal pending_work
        lead=pending.pop(key); pending_work-=estimate(lead)
        return lead

    def push(lead):
        nonlocal pending_work,peak_pending
        if lead.key in pending:
            raise ValueError('Duplicate lead key')
        pending[lead.key]=lead; pending_work+=estimate(lead)
        priority=lead.priority if priority_mode!='fifo' else 0.
        if priority_mode in ('causal','guarded'):
            value=relative[lead.key][0]
            if value is not None:priority=max(lead.priority,value) if priority_mode=='guarded' else value
        heapq.heappush(high,(-priority,lead.available,lead.key))
        heapq.heappush(low,(priority,-lead.available,tuple(-ord(c) for c in lead.key),lead.key))
        peak_pending=max(peak_pending,len(pending))

    def dispatch(worker,phase,when,job,member=None):
        nonlocal sequence,busy
        duration=cost_variation.cost(phase,job['lead'].key if phase=='open' else member,capacity)
        completion=schedule.finish(when,duration,start)
        busy+=min(duration,schedule.working_seconds(when,min(completion,horizon),start))
        sequence+=1
        heapq.heappush(running,(completion,sequence,worker,phase,job,member))

    def next_member(worker,job,now):
        # A lead completes when its review cap is reached or all members are exhausted.
        if capacity.review_limit is None or job['count']<capacity.review_limit:
            while job['position']<len(job['lead'].members):
                member=job['lead'].members[job['position']];job['position']+=1
                if member in reviewed or member in reserved:
                    counters['overlap_skips']+=1
                    continue
                reserved.add(member)
                dispatch(worker,'review',now,job,member)
                return
        counters['completed_leads']+=1
        if job['position']<len(job['lead'].members):
            counters['review_capped_leads']+=1
        active.pop(worker)
        record(now,'lead_completed',job['lead'],worker=worker)

    def start_workers(now):
        if not schedule.available(now,start):return
        for worker in range(capacity.analysts):
            if worker in active:
                continue
            while high:
                _,_,key=heapq.heappop(high)
                if key not in pending:
                    continue
                lead=remove(key)
                if not any(m not in reviewed and m not in reserved for m in lead.members):
                    counters['redundant_leads']+=1
                    record(now,'redundant',lead)
                    continue
                counters['started_leads']+=1; waits.append(now-lead.available)
                job={'lead':lead,'start':now,'count':0,'position':0}
                active[worker]=job
                record(now,'lead_started',lead,worker=worker)
                dispatch(worker,'open',now,job)
                break

    index=0;previous=start
    while index<len(candidates) or running or pending:
        next_arrival=candidates[index][0].available if index<len(candidates) else math.inf
        next_completion=running[0][0] if running else math.inf
        next_duty=schedule.next_start(previous,start) if pending and len(active)<capacity.analysts and not schedule.available(previous,start) else math.inf
        now=min(next_arrival,next_completion,next_duty)
        if now==math.inf or now>horizon:
            break
        while running and running[0][0]==now:
            _,_,worker,phase,job,member=heapq.heappop(running)
            if phase=='review':
                reserved.remove(member);job['count']+=1
                reviewed[member]=(now,job['lead'].available,job['start'])
                record(now,'review_completed',job['lead'],member,worker)
            else:
                record(now,'open_completed',job['lead'],worker=worker)
            next_member(worker,job,now)
        while index<len(candidates) and candidates[index][0].available==now:
            lead,admitted,cutoff=candidates[index];index+=1;counters['candidate_leads']+=1
            if admitted:
                counters['admitted_leads']+=1;push(lead)
                record(now,'admitted',lead,cutoff=cutoff)
            else:
                counters['threshold_rejected']+=1
                record(now,'threshold_rejected',lead,cutoff=cutoff)
        if policy=='capacity':
            while pending_work>cap_seconds and low:
                _,_,_,key=heapq.heappop(low)
                if key in pending:
                    lead=remove(key);counters['capacity_evicted']+=1
                    record(now,'capacity_evicted',lead)
        start_workers(now)
        previous=now
    total_capacity=schedule.working_seconds(start,horizon,start)*capacity.analysts
    summary={name:counters[name] for name in ('candidate_leads','admitted_leads','threshold_rejected','capacity_evicted',
             'started_leads','completed_leads','redundant_leads','review_capped_leads','overlap_skips')}
    summary.update(pending_leads=len(pending),active_leads=len(active),peak_pending=peak_pending,
                   pending_estimated_minutes=max(0.,pending_work)/60,
                   analyst_minutes=busy/60,available_analyst_minutes=total_capacity/60,
                   utilization=busy/total_capacity if total_capacity else np.nan,reviewed_occurrences=len(reviewed),
                   wait_p50_minutes=float(np.median(waits))/60 if waits else np.nan,
                   wait_p95_minutes=float(np.quantile(waits,.95))/60 if waits else np.nan)
    assert summary['candidate_leads']==summary['admitted_leads']+summary['threshold_rejected']
    assert summary['admitted_leads']==summary['capacity_evicted']+summary['redundant_leads']+summary['started_leads']+summary['pending_leads']
    assert summary['started_leads']==summary['completed_leads']+summary['active_leads']
    assert busy<=total_capacity+1e-6
    record(horizon,'horizon')
    return summary,reviewed


def evidence_summary(events,reviewed):
    """Post-hoc evaluation. Partial-label cohorts receive confirmed coverage only."""
    keys=set(reviewed)
    observed=events.loc[events.tie_key.isin(keys)]
    positive=events.loc[events.label.eq(1)]
    detected=positive.loc[positive.tie_key.isin(keys)]
    result=dict(evidence_population=len(events),unique_event_population=int(events.id.nunique()),
                reviewed_unique_events=int(observed.id.nunique()),confirmed_total=len(positive),
                confirmed_reviewed=len(detected),confirmed_unique_total=int(positive.id.nunique()),
                confirmed_unique_reviewed=int(detected.id.nunique()),
                confirmed_coverage=len(detected)/len(positive) if len(positive) else np.nan)
    if len(detected):
        times=np.asarray([reviewed[key] for key in detected.tie_key])
        origin=np.asarray([value.timestamp() for value in detected.timestamp])
        result.update(first_detection_latency_minutes=float(np.min(times[:,0]-origin))/60,
                      detection_latency_p50_minutes=float(np.median(times[:,0]-origin))/60,
                      detection_latency_p95_minutes=float(np.quantile(times[:,0]-origin,.95))/60,
                      lead_availability_p50_minutes=float(np.median(times[:,1]-origin))/60,
                      queue_wait_positive_p50_minutes=float(np.median(times[:,2]-times[:,1]))/60,
                      review_positive_p50_minutes=float(np.median(times[:,0]-times[:,2]))/60)
    else:
        result.update({name:np.nan for name in ('first_detection_latency_minutes','detection_latency_p50_minutes',
                      'detection_latency_p95_minutes','lead_availability_p50_minutes',
                      'queue_wait_positive_p50_minutes','review_positive_p50_minutes')})
    # WitFoo has no confirmed labels: avoid implied zero recall or zero false positives.
    if events.dataset.eq('witfoo').all():
        for name in ('confirmed_total','confirmed_reviewed','confirmed_unique_total','confirmed_unique_reviewed','confirmed_coverage'):
            result[name]=np.nan
    scenarios=[]
    if events.dataset.eq('ariel').all():
        for name,group in positive.groupby('scenario'):
            hits=group.tie_key.isin(keys)
            scenarios.append(dict(scenario=name,positive_events=len(group),reviewed_positive=int(hits.sum()),
                                  coverage=float(hits.mean()),scenario_detected=bool(hits.any())))
        coverage=[row['coverage'] for row in scenarios]
        result.update(scenario_count=len(scenarios),scenarios_detected=sum(row['scenario_detected'] for row in scenarios),
                      macro_scenario_coverage=float(np.mean(coverage)) if coverage else np.nan,
                      min_scenario_coverage=float(np.min(coverage)) if coverage else np.nan)
    return result,scenarios
