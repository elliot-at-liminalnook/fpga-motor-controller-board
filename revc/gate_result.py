"""Reconcile both solvers before choosing which handoffs to test on a finer current grid."""
import argparse
import csv
import json
from .held import HERE,EVIDENCE,need,canonical,data_hash,digest
from .baseline import tab,save,rounded
from . import gate_choices as gc,event_pair as ev


def number(s):
    try:return float(s)
    except ValueError:return s


def read(name):
    with (EVIDENCE/(name+'.csv')).open() as f:
        return [{k:number(v) for k,v in row.items()} for row in csv.DictReader(f)]


def key(row):
    return tuple(row[k] for k in ('corner','nominal_ohm','ticks','current'))


def accept(raw,detail,fine):
    expected={(c.label,r,n,i) for c,r,n,i in gc.operations()}
    need(len(raw)==len(expected) and {key(z) for z in raw}==expected,'Missing coarse result')
    look={row['index']:row for row in detail}
    need(set(look)==set(gc.comparisons(raw)) and len(look)==len(detail),'Missing cross-check')
    grouped={}
    for t in fine:
        j=t['case']
        need(j in look and key(raw[int(j)])==key(t),'Case mismatch')
        k=t['solver'],t['step_ps']
        b=grouped.setdefault(j,{})
        need(k not in b,'Duplicate solver result')
        b[k]=t
    accepted=[]
    record=[]
    for j,r in enumerate(raw):
        z=look.get(j)
        need(gc.quality(r)==r['solver_issue'],'Changed quality flag')
        if z is not None:
            need(key(z)==key(r),'Comparison mismatch')
            group=grouped[j]
            need({(s,p) for s in ('ngspice','xyce') for p in (25.,12.5)}==set(group),
                  'Incomplete solver pair')
            resolved=z['clean_refinement'] and not z['review'] and not any(gc.quality(v) for v in group.values())
            picked=group['ngspice',12.5]
        else:
            resolved=not gc.quality(r)
            picked=r
        if resolved:
            need(picked['voltage_slew']==(' '.join(ev.stress(picked)) or 'no flag')
                 and picked['over_1A']==int(picked['shared_peak_A']>1.),'Stale flag')
            accepted.append(picked)
        record.append(rounded(dict(index=j,review='open' if not resolved else ('two solvers' if z else 'initial'),
            corner=r['corner'],ohm=r['nominal_ohm'],ticks=int(r['ticks']),current=r['current'],
            initial_issue=r['solver_issue'],review_reason=z['review'] if z else '',
            step_ps=picked['step_ps'],warning=picked['voltage_slew'],over_1A=picked['over_1A'],
            drain_V=picked['drain_V'],pin_min_V=picked['pin_min_V'],
            pin_above_V=picked['pin_above_V'],overlap_A=picked['shared_peak_A'],
            pole_min_V=picked['min_phase_V'],hb_min_V=picked['min_phase_V']+picked['boost'],
            hb_max_V=picked['phase_max_V']+picked['boost'],
            above100_ns=picked['above100_ns'],over_pin_ns=picked['pin_excess_ns'],
            gate_V=picked['gmax_V'],bridge_uJ=picked['bridge_uJ'])))
    return accepted,record


def verify(record=False):
    parent=EVIDENCE/'gate-choices.json'
    doc=json.loads(parent.read_text())
    need(not doc['failed'] and not doc['failed_rechecks'],'Missing runs')
    for name,h in doc['hashes'].items():
        need(digest(EVIDENCE/(name+'.csv'))==h,'Unmatched solver data')
    accepted,review=accept(*map(read,('gate-choices','gate-recheck','gate-refined')))
    # Keep unreviewed cases visible. Never adjust a count to equal the
    # planned sample size when the evidence does not support that count.
    cases=list(gc.summary(accepted))
    meta=dict(source=digest(parent),reader=digest(HERE/'gate_result.py'),
          input_count=len(review),usable=len(accepted),open=[x['index'] for x in review if x['review']=='open'],
          decisions=data_hash(tab(cases).encode()),cases=data_hash(tab(review).encode()))
    print(meta['usable'],'usable, open',meta['open'])
    save(EVIDENCE/'gate-decisions.csv',tab(cases),record)
    save(EVIDENCE/'gate-review.csv',tab(review),record)
    save(EVIDENCE/'gate-result.json',canonical(meta),record)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    verify(ap.parse_args().record)
