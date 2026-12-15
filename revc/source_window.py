"""Estimate when the hub can still reserve two urgent movements.

Use whole-source current allowances and manufacturer constant-current data.
A requested allowance is not the motor power and the horizon is not robot runtime.
"""
import argparse
from bisect import bisect_left
import csv
from dataclasses import dataclass
import json
import math

from .held import HERE,EVIDENCE,need,digest,canonical,data_hash
from .baseline import tab,rounded,save
from .cell_curves import SOURCES


def read(name):
    with (EVIDENCE/name).open() as f:
        return list(csv.DictReader(f))


def interp(points,x):
    """Linear interpolation with no extension past the last observed data."""
    if not points or x<points[0][0] or x>points[-1][0]:
        return None
    j=bisect_left(points,x,key=lambda row:row[0])
    if x==points[j][0]:
        return points[j][1]
    a,b=points[j-1]
    c,d=points[j]
    need(a<x<c,'Unbracketed coordinate')
    return b+(d-b)*(x-a)/(c-a)


def load_curves():
    info=json.loads((EVIDENCE/'cell-curves.json').read_text())
    need(info['digest']==digest(EVIDENCE/'cell-curves.csv') and
         info['script']==digest(HERE/'cell_curves.py'),'Stale source data')
    table={k:{} for k in SOURCES}
    for row in read('cell-curves.csv'):
        k=row['cell']
        q,i,v=[float(row[j]) for j in ('discharged_Ah','amps','estimated_V')]
        table[k].setdefault(i,[]).append((q,v))
    for k,curves in table.items():
        spec=SOURCES[k]
        need(tuple(curves)==spec.amps,'Missing rated plot')
        for line,last in zip(curves.values(),spec.last_Ah,strict=True):
            need(line[0][0]==.1 and line[-1][0]==last and all(
                t<=q+.250001 and q<t and 4.2>=v>=u>=2.5
                for (q,v),(t,u) in zip(line,line[1:])), 'Invalid graph '+k)
    return table


def combine(curves,amps):
    """Intersect the charge domains before interpolating in current."""
    levels=sorted(curves)
    if amps<levels[0] or amps>levels[-1]:
        return []
    j=bisect_left(levels,amps)
    if amps==levels[j]:
        return list(curves[amps])
    lo,hi=levels[j-1],levels[j]
    a,b=curves[lo],curves[hi]
    n=min(len(a),len(b))
    need(all(x[0]==y[0] for x,y in zip(a[:n],b[:n])),'Unmatched capacity points')
    return [(q,interp([(lo,u),(hi,v)],amps)) for (q,u),(_,v) in zip(a[:n],b[:n])]


@dataclass(frozen=True)
class Job:
    architecture:str
    axes:int
    series:int
    reduction:int
    event:str
    service_A:float
    reserve_A:float
    floor_V:float
    base_V:float
    actual_A:float
    brake_headroom_V:float
    harness_g:float

    def __post_init__(self):
        need(self.series in (8,9,10) and self.reduction in (8,12) and self.axes in (24,48) and
             self.architecture in ('buy','region') and self.event in ('two','run') and
             self.base_V<=self.floor_V<self.series*4.2 and
             0.<self.reserve_A<=.95*self.service_A+.0001, 'Source case')


def cases():
    d=json.loads((EVIDENCE/'rail-choice.json').read_text())
    need(d['tables']['supply']==digest(EVIDENCE/'rail-choice-supply.csv'), 'Changed rail table')
    for r in read('rail-choice-supply.csv'):
        axes=int(r['axes'])
        if r['window'] not in ('8','9','10') or float(r['offer_A'])!=150*(axes//24):
            continue
        def f(k):return float(r[k])
        for event in ('run','two'):
            low=f('low_V')
            if event=='run':
                amps,floor,actual=f('booked_run_A'),low,f('run_A')
            else:
                # If a higher floor was necessary, the recorded 0.01 V search
                # establishes sufficient capacity at that floor. Use the full
                # usable current as an upper bound on the rounded reservations.
                amps=min(f('booked_help_A'),f('available_A'))
                floor,actual=f('first_full_V'),f('full_help_A')
            if floor==low:
                need(actual<=amps,'Lost rounding allowance at minimum voltage')
            yield Job(r['implementation'],axes,int(r['window']),int(r['reduction']),event,
                      f('offer_A'),amps,floor,low,actual,f('release_room_V'),f('wire_g'))


@dataclass(frozen=True)
class Exposure:
    cell:str
    parallel:int
    extra_mohm:float=3.
    allowance_V:float=0.

    def __post_init__(self):
        need(self.cell in SOURCES and type(self.parallel)==int and self.parallel>=1 and
             math.isfinite(self.extra_mohm) and self.extra_mohm>=0 and abs(self.allowance_V)<.5,'Source parameters')


def first_crossing(points, floor):
    if not points:
        return None,'no current bracket'
    q0,u0=points[0]
    if u0<floor:
        return None,'below floor at first point'
    for (q,u),(t,v) in zip(points,points[1:]):
        if v<floor:
            need(u>=floor and u>v,'Bad crossing')
            return q+(t-q)*(u-floor)/(u-v),'voltage crossing'
    return points[-1][0],'trace ends above floor'


def integral(points,end):
    """Trapezoid on each piecewise-linear segment, in Wh per parallel string."""
    total=0.
    for (q,u),(t,v) in zip(points,points[1:]):
        if q>=end:
            break
        to=min(t,end)
        total+=(u+interp([(q,u),(t,v)],to))*.5*(to-q)
    return total


def predict(job,e,curves):
    p=e.parallel
    n=job.series
    spec=SOURCES[e.cell]
    cell_i=job.reserve_A/p
    dropped=job.reserve_A*e.extra_mohm*.001
    line=combine(curves[e.cell],cell_i)
    points=[(q,n*(u-e.allowance_V)-dropped) for q,u in line]
    q,stop=first_crossing(points,job.floor_V)
    need(not line or cell_i<=spec.discharge_A_at_cutoff,'Excess graph current')
    out=dict(source=e.cell,axes=job.axes,architecture=job.architecture,series=n,parallel=p,
        cells=n*p,cell_max_g=n*p*spec.max_g,gear=job.reduction,event=job.event,
        service_A=job.service_A,full_allowance_A=job.reserve_A,cell_A=cell_i,
        first_V=job.floor_V,initial_study_floor_V=job.base_V,extra_mohm=e.extra_mohm,
        external_loss_W=dropped*job.reserve_A,cell_allowance_V=e.allowance_V,
        brake_room_at_initial_floor_V=job.brake_headroom_V,wire_g=job.harness_g,
        end_reason=stop,last_graph_Ah=line[-1][0] if line else '',
        crossing_or_bound_Ah=q if q is not None else '',
        fraction_typical=q/spec.capacity_Ah if q is not None else '',
        segment_Wh='',segment_minutes='',halfway_margin_V='',three_quarter_margin_V='')
    for f,k in ((.50,'halfway_margin_V'),(.75,'three_quarter_margin_V')):
        voltage=interp(points,spec.capacity_Ah*f)
        if voltage is not None:
            out[k]=voltage-job.floor_V
    if q is not None:
        dt=(q-points[0][0])/cell_i
        wh=integral(points,q)*p
        need(job.floor_V*job.reserve_A*dt-1.e-6<=wh<=n*4.2*job.reserve_A*dt+1.e-6,
             'Source work bound')
        out.update(segment_Wh=wh,segment_minutes=dt*60.)
        if stop=='voltage crossing':
            need(abs(interp(points,q)-job.floor_V)<1.e-8,'Discharge interpolation')
    return rounded(out)


def pulse(base,two,e,curves):
    """Compare the mid-charge DC step projection with the slower discharge curves.

    Apply typical resistance only to the change from the base operating point.
    Never add cell resistance to an already loaded high-current trace.
    """
    need(base.event=='run' and two.event=='two' and
         (base.axes,base.series,base.architecture,base.reduction)==
         (two.axes,two.series,two.architecture,two.reduction) and
         0.<base.reserve_A<=two.reserve_A,'Unmatched operating points')
    spec=SOURCES[e.cell]
    n,p=two.series,e.parallel
    q=spec.capacity_Ah/2.
    r=e.extra_mohm*.001
    u0,u1=(interp(combine(curves[e.cell],j.reserve_A/p),q) for j in (base,two))
    if u0 is None or u1 is None:
        return None
    dc=spec.dc_mohm_half*.001
    after=n*(u1-e.allowance_V)-r*two.reserve_A
    start=n*(u0-e.allowance_V)-r*base.reserve_A
    step=((two.reserve_A-base.reserve_A)*(n*dc/p+r))
    end=start-step
    return rounded(dict(cell=e.cell,axes=base.axes,architecture=base.architecture,gear=two.reduction,
        series=n,parallel=p,drawn_Ah=q,from_A=base.reserve_A,to_A=two.reserve_A,
        required_V=two.floor_V,prior_V=start,dc_step_loss_V=step,after_step_V=end,
        after_curve_V=after,difference_V=end-after,dc_step_margin_V=end-two.floor_V,
        curve_margin_V=after-two.floor_V))


def omission(curves):
    """Estimate interpolation sensitivity by predicting removed data.

    Skipped current curves have the same fixed capacity grid. Do not infer the
    unplotted ends of neighboring curves, even for this consistency test.
    """
    reports=[]
    for k, lines in curves.items():
        def add(mode,i,q,v,pred):
            reports.append(rounded(dict(source=k,omit=mode,amps=i,discharged_Ah=q,
                            estimated_V=v,prediction_V=pred,error_V=pred-v)))
        for i,line in lines.items():
            for (a,u),(q,v),(b,w) in zip(line,line[1:],line[2:]):
                add('capacity',i,q,v,interp([(a,u),(b,w)],q))
            others={j:l for j,l in lines.items() if j!=i}
            for q,pred in combine(others,i):
                add('current',i,q,interp(line,q),pred)
    return reports


def experiments():
    curves=load_curves()
    jobs=list(cases())
    need(len(jobs)==48,'Missing source case')
    totals=[]; pulses=[]
    for base,urgent in zip(jobs[::2],jobs[1::2],strict=True):
        for name in SOURCES:
            for m in range(3,9):
                p=m*(base.axes//24)
                e=Exposure(name,p)
                totals.extend(predict(c,e,curves) for c in (base,urgent))
                row=pulse(base,urgent,e,curves)
                if row:
                    pulses.append(row)
    variants=[]
    for job in jobs:
        if job.event!='two' or job.architecture!='region' or job.axes!=24:
            continue
        for name in SOURCES:
            for m in (4,5,6):
                for r,loss in ((0.,0.),(3.,-.05),(3.,-.02),(3.,0.),(3.,.02),(3.,.05),(6.,0.),(6.,.10)):
                    variants.append(predict(job,Exposure(name,m,r,loss),curves))
    return {'work':totals,'step':pulses,'spread':variants,'omission':omission(curves)}


def verify(record=False):
    doc=dict(inputs={k:digest(HERE/k) for k in ('source_window.py','cell_curves.py',
             'evidence/cell-curves.csv','evidence/cell-curves.json',
             'evidence/rail-choice.json','evidence/rail-choice-supply.csv')},tables={})
    for name,rows in experiments().items():
        body=tab(rows)
        save(EVIDENCE/('source-'+name+'.csv'),body,record)
        doc['tables'][name]=data_hash(body.encode())
        print(name,len(rows))
    save(EVIDENCE/'source-window.json',canonical(doc),record)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--record',action='store_true')
    verify(p.parse_args().record)
