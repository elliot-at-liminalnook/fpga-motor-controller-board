"""Combine the longer control report with the existing timed capture and intent slots."""
import argparse
import csv
from dataclasses import replace
from itertools import product
from . import alignment as al,intent_budget as b,width_budget as w,transport as t
from .held import HERE,EVIDENCE,digest,data_hash,need,canonical
from .baseline import tab,save

LOW,HIGH=930,990
MARGINS=('bank_ready','bank_reuse','reduce','arrival','rise_ready','rise_hold',
         'decoder','fall_ready','fall_hold','pulse','current')


def allowed():
    lo,hi=10**6,0
    for f in b.RANGE:
        c=al.Sync(f/al.NOMINAL-1,0.,74,'wire')
        x,y=w.serial(c,bits=128)
        lo=min(lo,x)
        hi=max(hi,y)
    need(w.LAST<LOW<=lo<=hi<=HIGH<b.SELECTED[0],'Wire timing')
    return lo,hi


def calculate(work,stress,switch,first,delay,slowdown):
    trial=replace(work,report=work.report+slowdown)
    row=b.exercise(trial,stress,switch,not first,delay)
    row['arrival']=b.SELECTED[0]-HIGH
    row['tightest']=min(row[k] for k in MARGINS)
    row['valid']=int(row['tightest']>=0)
    row['fits']=int(row['valid'] and row['fits'])
    row['extra_decode']=slowdown
    return row


def summarize(perform):
    allrows=list(perform)
    drive=[]
    for name in ('P','arm','H6','H7'):
        cases=[r for r in allrows if r['motor']==name]
        margin=min(int(row['drive_margin']) for row in cases)
        drive.append(dict(motor=name,executions=len(cases),minimum_margin=margin,
                 maximum_control=max(int(row['drive_clocks']) for row in cases),
                 failed_at_64=sum(int(r['drive_margin'])<0 for r in cases),
                 failed_at_256=sum(int(r['drive_margin'])<192 for r in cases)))
    work=replace(b.Work(**b.evidence('intent-budget')['costs']),
                 report=max(int(r['decode_wait']) for r in allrows))
    return drive,work


def verify(record=False):
    tables=b.evidence('request-report')
    need(tables['tables'][0]==digest(EVIDENCE/'request-report.csv'),'Stale results')
    with (EVIDENCE/'request-report.csv').open() as stream:
        motor,work=summarize(csv.DictReader(stream))
    cases=[calculate(work,*values) for values in product(t.STRESS[:3:2],
                 (64,96,128,192),(True,False),(0.,4.,4.5,5.,5.5,6.),(0,32,64,128))]
    typical=calculate(work,t.STRESS[2],96,True,4.,0)
    need(typical['fits'] and not calculate(work,t.STRESS[2],96,True,6.,0)['fits'],
         'Sampling assumptions changed')
    need(all(r['valid']==(r['tightest']>=0) for r in cases),'Mismatched margins')
    info=dict(sources={p:digest(HERE/p) for p in ('request_budget.py','intent_budget.py',
        'width_budget.py','evidence/intent-budget.json','evidence/request-report.json','transport.py')},
        costs=vars(work),cases=len(cases),arrival=allowed(),window=[LOW,HIGH],typical=typical,
        drives=motor,table=data_hash(tab(cases).encode()))
    save(EVIDENCE/'request-budget.csv',tab(cases),record)
    save(EVIDENCE/'request-budget.json',canonical(info),record)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--record',action='store_true')
    verify(parser.parse_args().record)
