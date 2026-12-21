"""Select the best torque results in each latency and measurement class."""
from concurrent.futures import ThreadPoolExecutor
from itertools import product
from dataclasses import replace,asdict
import argparse

from . import terminal as t,wire,couple as c,coast_compare as cc,forecast_search as fs
from .records import EVIDENCE,receipt,check

BASE=EVIDENCE/'transitions.json'
INPUTS=[*t.INPUTS,__file__,BASE,'docs/rev-e/EDGE-TEST.md']
IDS=range(3200,3204)
LOT='selection'
JOBS=('M83','D50','BW','N34','MAD','GBM')
CASES=(*fs.f.CASES,'light')
STAGES=('G','S','I')
M=t.Method
CHOICES={'command':M(),'sign':M(1),'advance':M(4,shape=0),'charge':M(4,shape=1),
    'model':M(4),'sense':M(0,True),'observe':M(0,True,2.),'sense_model':M(4,True,2.),
    'block':M(2,True,2.),'slot':M(3,True,2.),'slot_raw':M(3,True),
    'slot_return':M(3,False,2.),'adaptive':M(5,True,2.),'blend':M(5,True,1.,.55)}
BUDGET={0:'software',1:'software',2:'block',3:'slot',4:'software',5:'slot'}


def share(m):
    return 'block' if (BUDGET[m.mode]=='software' and m.sense) else BUDGET[m.mode]


def stats(rows,fields):
    metrics=fs.summary(rows,fields)
    for summary,(_,group) in zip(metrics,cc.group(rows,fields),strict=True):
        live=[r for r in group if not r['fault']]
        for k in ('m','target','digital'):
            for name,bound in [('50',.5),('95',.95)]:
                summary[k+name]=cc.quantile(live,k+'_rms_ns',bound)
        summary.update(rare_crossings=sum(r['multiple'] for r in group),
                    saturations=sum(r['edge_saturations'] for r in group),
                    pulses=sum(r['pulses'] for r in group))
    return metrics


def bench(lib,x,h,d,n,m,observer,category):
    z=t.run(lib,x,h,m,d,observer)
    row=t.stats(x,z,n)
    return dict(stage=h.stage,budget=share(m),condition=category,dead_ns=h.gap*1.e9,
            cap_nF=h.cap*1.e9,curve=h.curve,drop=h.diode,prop_ns=h.delay*1.e9,
            ramp_ns=h.ramp*1.e9,skew_ns=h.skew*1.e9,timer_ns=d.step*t.BIN*1.e9,
            mismatch_ns=d.offset,detector_ns=d.noise,**row)


def block(arg):
    fn,lib,observer,i,k,label=arg
    reader=c.s.USERS[(i+JOBS.index(k))%4]
    fit=c.s.setup(fn,k,reader,LOT,i)
    h=t.power(label,LOT,i)
    d=t.capture(LOT,i)
    rows=[]
    for key in CASES:
        b=c.Spec(motor=k,reader=reader,case=key)
        if key=='light':b=replace(b,case='positive',command=.1*b.amp)
        x=c.prepare(fn,LOT,i,b,fit)
        for n,m in CHOICES.items():rows.append(bench(lib,x,h,d,n,m,observer,key))
    return rows


def pick(rows):
    usable=[r for r in rows if r['eligible']]
    check(usable,'no candidates')
    return min(usable,key=lambda r:(-r['eligible'],r['reversal'],-r['meets'],
                     r['torque95'],r['torque50'],r['mode']))


def run(record=False,workers=1):
    check(1<=workers<=4,'workers')
    path,compiler=t.library()
    inp,api=wire.library()
    fn=wire.connect(inp)
    lib=t.connect(path)
    guide=t.oc.guided()
    tasks=product([fn],[lib],[guide],IDS,JOBS,STAGES)
    rows=[]
    with ThreadPoolExecutor(max_workers=workers) as pool:
        for group in pool.map(block,tasks):
            rows+=group
            print(group[0]['index'],group[0]['motor'],group[0]['stage'],len(rows),flush=True)
    check(len(rows)==len(IDS)*len(STAGES)*len(JOBS)*len(CASES)*len(CHOICES),'selection coverage')
    modes=stats(rows,['budget','mode'])
    stages=stats(rows,['stage','budget','mode'])
    picked=[pick(group) for _,group in cc.group(modes,['budget'])]
    local=[pick(group) for _,group in cc.group(stages,['stage','budget'])]
    print('picked',[(r['budget'],r['mode'],r['meets']) for r in picked])
    files=cc.write('edge',[('trials',rows,True),('methods',modes,False),('stages',stages,False),
             ('motions',stats(rows,['condition','mode']),False),
             ('windings',stats(rows,['motor','mode']),False)],record)
    receipt('edge',INPUTS,dict(lot=LOT,ids=list(IDS),compiler=compiler,wire=api,
           choices={k:asdict(v) for k,v in CHOICES.items()},overall=picked,local=local),record,files)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--workers',type=int,default=1)
    ap.add_argument('--record',action='store_true')
    run(**vars(ap.parse_args()))
