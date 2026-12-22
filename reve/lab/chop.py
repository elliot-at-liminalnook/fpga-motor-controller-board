"""End a pulse when a modeled detector switches. Reproduce the old case first."""
import argparse
from contextlib import ExitStack,contextmanager
import csv
from dataclasses import dataclass,replace,asdict
from functools import lru_cache
from itertools import product
import json
from multiprocessing import get_context
from unittest.mock import patch
import ctypes as ct
import numpy as np
from . import brush_trials as t
from .brush_trials import P,base,r,K,D,bench,check,write,EVIDENCE,receipt,ORIGINAL,TIGHT,group
from .records import OUT,ROOT,digest,manifest

CHIP=ROOT/'reve/lab/chop.hpp'
INPUTS=[*t.INPUTS,__file__,CHIP,t.__file__,EVIDENCE/'brush_trials.json',EVIDENCE/'brush_trials-checks.csv',
        'docs/rev-e/CHOP-TEST.md',K.SIM/'pulse.hpp']
SELECTION=EVIDENCE/'chop_selection.json'
F64=np.ctypeslib.ndpointer(dtype=np.float64,ndim=1,flags='C_CONTIGUOUS')
STATS=['pulses','enabled','limited','time_removed_s','error_A','emf_V']
OLD_COPY=K.copy_sampled


def copy(here):
    OLD_COPY(here)
    s=(D.T.HERE/'sample.cpp').read_text()
    (here/'sample.cpp').write_text('#include "'+str(CHIP)+'"\n'+s)
    # Preserve the beginning of the pulse exactly. Only remove time at the end.
    edit=bench.edit
    source=(K.SIM/'pulse.hpp').read_text()
    source=edit(source,'int part,int refine)','int part,int refine,double release)')
    source=edit(source,'.5*(1.+duty)*refine-part','release*refine-part')
    (here/'pulse.hpp').write_text(source)
    s=(here/'sample.cpp').read_text()
    # Keep the fixture's standalone ADC test compiling with the original width.
    s=edit(s,'p[2],0,1);','p[2],0,1,.5*(1.+p[2]));')
    (here/'sample.cpp').write_text(s)
    s=(here/'plant.hpp').read_text()
    s=edit(s,'sam::Sensor sensor;','sam::Sensor sensor; edge::Stage cut;')
    s=edit(s,'const Pulse pulse(step,volts/R,dc ? abs(section) : 0.,k%refine,refine);',
       '''if(k%refine==0)cut.start(section,h*refine,R,w.l,bus,amps.a,gain*speed);
            const Pulse pulse(step,volts/R,abs(section),k%refine,refine,cut.end);''')
    s=edit(s,'const Vector moving=no_emf-axis*(emf/R);',
           'cut.check(emf);\n            const Vector moving=no_emf-axis*(emf/R);')
    (here/'plant.hpp').write_text(s)


@contextmanager
def linked(compile=False):
    with ExitStack() as stack:
        stack.enter_context(base.linked());base.load()
        stack.enter_context(patch.object(bench,'WORK',OUT/'fingers'/'chop'))
        stack.enter_context(patch.object(bench,'INPUTS',INPUTS))
        stack.enter_context(patch.object(K,'copy_sampled',copy))
        bench.library.cache_clear()
        if compile:bench.compile_here()
        f=bench.library()
        f.edge_reset.argtypes=[ct.c_double]*4;f.edge_reset.restype=None
        f.edge_status.argtypes=[F64];f.edge_status.restype=None
        f.edge_probe.argtypes=[F64];f.edge_probe.restype=ct.c_double
        try:yield f
        finally:bench.library.cache_clear()


@dataclass(frozen=True)
class Clamp:
    method:str
    label:str
    value:float
    blank_us:float
    delay_us:float
    overlap:int=0
    multiplier:float=1.

    @property
    def threshold(self):
        return self.value*self.multiplier

    def apply(self,f):
        check(self.blank_us>=0 and self.delay_us>=0 and 0<=self.threshold<1.,'detector')
        f.edge_reset(self.threshold,self.blank_us*1.e-6,self.delay_us*1.e-6,self.overlap)


OFF=Clamp('none','open',0.,0.,0.)
TEST=[OFF,*[Clamp('internal','r'+str(R),.510/(.000205*R),1.8,2.) for R in (3740,4120,4530,4990)],
      *[Clamp('external','x'+str(i),i*.001,0.,1.2) for i in (540,600,660)]]


def replay(z,page,i):
    with (EVIDENCE/'brush_trials-checks.csv').open() as f:
        row,=[a for a in csv.DictReader(f) if int(a['page'])==page and int(a['pair'])==i and a['case']=='stock']
    for key,a in z.items():
        if row[key]=='':check(a is None or a=='',key)
        else:check(float(row[key])==float(a),('reproduction',page,i,key,a,row[key]))


def variants(stage):
    if stage=='selection':
        for cfg in TEST:yield cfg,TIGHT,'same'
        return
    picked=json.loads(SELECTION.read_text())['results']['nominations']
    for cfg in TEST[1:]:
        if cfg.label not in picked:continue
        yield cfg,TIGHT,'same'
        if stage=='confirmation':continue
        if cfg.method=='internal':
            lo=(470./510.)/(1.06*1.01)
            hi=(550./510.)/(.94*.99)
            yield replace(cfg,overlap=1),TIGHT,'concurrent'
            yield replace(cfg,delay_us=2.5,blank_us=2.5),TIGHT,'late'
        else:
            hi=(cfg.value+.015)/(.97*cfg.value);lo=(cfg.value-.015)/(1.03*cfg.value)
            yield replace(cfg,delay_us=.6),TIGHT,'early'
            yield replace(cfg,delay_us=3.),TIGHT,'late'
        for name,factor in [('low',lo),('high',hi)]:
            alter=replace(cfg,multiplier=factor)
            yield alter,TIGHT,name
            yield alter,replace(TIGHT,extreme='low_L'),name+'_thin'
            yield alter,replace(TIGHT,extreme='hot',sample=t.SLOW),name+'_hot'
        yield cfg,replace(TIGHT,steps=4),'fine'


def cases(stage):
    if stage=='confirmation':
        for page in (6,7,8,9):
            yield from t.targeted('challenge',page,5,4.55,6.40,6.70)
    else:yield from t.grid_jobs()


def evaluate(pair,i,seed,cfg,drive):
    f=bench.library()
    cfg.apply(f)
    y,z=[t.response(pair,seed,i,drive,ORIGINAL,d) for d in (.55,1.)]
    metrics=np.zeros(6)
    f.edge_status(metrics)
    check(metrics[0]==len(y)*16,'pulse count')
    return t.measure(y,z,drive),dict(zip(STATS,metrics,strict=True)),y,z


def job(arg):
    stage,(lot,page,i)=arg
    seed,dev,_=r.devices(lot,page,i)
    where=dict(stage=stage,lot=lot,page=page,pair=i)
    prep=dict(**where,ready=int(bool(dev)),seed=seed)
    rows=[];waves=[]
    if not dev:return prep,rows,waves
    for cfg,c,stress in variants(stage):
        tag=dict(**where,mode=cfg.method,device=cfg.label,stress=stress)
        m,x,y,z=evaluate(dev,i,seed,cfg,c)
        if cfg==OFF:replay(m,page,i)
        check(not m['trip_mismatch'],'accounting')
        rows.append(dict(**tag,threshold=cfg.threshold,**x,**m))
        if stage=='selection' and (page,i)==next(t.grid_jobs())[1:]:
            waves.extend(t.traces(tag,y))
    print(stage,page,i,len(rows),sum(v['over'] for v in rows),sum(v['usable'] for v in rows),flush=True)
    return prep,rows,waves


def rank(row):
    return (-row['control_good'],row['high'],-row['kept'],-row['held'],row['peak'])


def analyze(rows):
    for tag,a in group(rows,('mode','device','stress')):
        entry,=t.summary(a,('mode','device','stress'))
        held=sum(v['min_mm']>=18. for v in a)
        yield dict(**entry,held=held,eligible=int(not entry['high'] and entry['n']==entry['control_good']),
            cuts=sum(v['limited'] for v in a),enabled=sum(v['enabled'] for v in a),
            emf=max(v['emf_V'] for v in a),uncertainty=max(v['error_A'] for v in a))


def run(stage,workers=1,record=False):
    check(1<=workers<=4,'workers')
    inputs=INPUTS.copy()
    if stage!='selection':inputs.append(SELECTION)
    with linked(compile=stage=='selection'):
        directory=bench.directory()
        executable=digest(directory/'brush.so')
        if stage!='selection':check(executable==json.loads(SELECTION.read_text())['results']['binary'],'build')
        jobs=list(cases(stage))
        with get_context('fork').Pool(workers) as pool:
            result=list(pool.imap(job,[(stage,c) for c in jobs]))
    roster,rows,waves=[sum(z,[]) if type(z[0]) is list else list(z) for z in zip(*result,strict=True)]
    labels=list(analyze(rows))
    nominations=[]
    if stage=='selection':
        for method in ('internal','external'):
            nominations.append(min((a for a in labels if a['mode']==method),key=rank)['device'])
    features=[('roster',roster,False),('grips',rows,True),('summary',labels,False)]
    if waves:features.append(('waves',waves,True))
    key='chop_'+stage
    files=write(key,features,record)
    receipt(key,inputs,dict(settings=[(asdict(cfg),asdict(case),name) for cfg,case,name in variants(stage)],
             binary=executable,nominations=nominations,pairs=len(roster)),record,files)
    print(stage,nominations,flush=True)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('stage',choices=('selection','challenge','confirmation'))
    cli.add_argument('--record',action='store_true')
    cli.add_argument('--workers',type=int,default=1)
    run(**vars(cli.parse_args()))
