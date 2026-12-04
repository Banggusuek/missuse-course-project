"""Requirement-driven comparison of completed defensive evaluation runs."""
import math
import pandas as pd


def evaluate_requirements(frame, requirements):
    """Evaluate explicit minimum/maximum requirements, preserving missing evidence.

    Each requirement is {'metric': column, 'operator': 'min'|'max', 'value': x}.
    An unavailable metric never passes; a known violation remains visible even
    when other evidence is unavailable. No composite score is introduced.
    """
    rows=[]
    for record in frame.to_dict('records'):
        failures=[];unknown=[];met=[]
        for requirement in requirements:
            name=requirement['metric'];op=requirement['operator'];bound=requirement['value']
            value=record.get(name)
            if op not in ('min','max'):
                raise ValueError('Requirement operator must be min or max')
            if value is None or pd.isna(value) or not math.isfinite(float(value)):
                unknown.append(name)
            elif (op=='min' and value<bound) or (op=='max' and value>bound):
                failures.append(name)
            else:
                met.append(name)
        status='infeasible' if failures else 'insufficient_evidence' if unknown else 'feasible'
        rows.append({**record,'requirement_status':status,'violated_requirements':';'.join(failures),
                     'unavailable_requirements':';'.join(unknown),'met_requirements':';'.join(met)})
    return pd.DataFrame(rows)
