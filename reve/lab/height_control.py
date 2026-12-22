"""Larger time horizon for the locked wheel, sensitivity to mount errors and clock drift."""
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass,replace
from unittest.mock import patch
import argparse
import json
import numpy as np

from . import rock as k
from .rock import b,cohort,h,RAD,cc,EVIDENCE,check,receipt

INPUTS=[*k.INPUTS,k.__file__,__file__,'docs/rev-e/HEIGHT-SELECTION.md',
          EVIDENCE/'balance_select.json']
DURATION=12.
STEPS=int(DURATION/b.DT)
PRIMARY=('ordinary','tall','bias','limit')
CASES=(*PRIMARY,'negative','slip','lag','stale','moved','weak_grip','floor','collision')
SELECT=range(8320,8336)
CHALLENGE=range(8350,8382)
POLES=(.20,.35,.6,1.,1.5,2.,3.)
PROGRAMS=('gyro','slow_gravity','original','upper','ruler','estimate','cross_check')


def policies():
    finalists={r.estimator:r for r in h.choose.finalists()}
    return {'gyro':finalists['gyro'],'slow_gravity':finalists['vertical'],
             'height':finalists['offset']}


@dataclass(frozen=True)
class Choice:
    kind:str
    lever:float
    pole:float

    @property
    def code(self):
        return self.kind if self.kind!='fixed' else f'fixed_{self.lever:g}_{self.pole:g}'

    def pack(self,gains):
        law=gains.get(self.kind,gains['height'])
        x=replace(law,pole=self.pole).pack()
        x[7]=self.lever
        return x


def grid():
    return [Choice('fixed',lever,pole) for lever in (.06,.34) for pole in POLES]


def basic(program,values,ruler,fit,reason,chosen):
    if program=='chosen':return chosen,''
    height=.06
    if program in ('estimate','cross_check'):
        if reason:return None,reason
        height=fit.lever
        if program=='cross_check' and abs(ruler-height)>.025:
            return None,'Confirm wheel rolling and the recorded height before reuse.'
    if program=='upper':height=.34
    if program=='ruler':height=ruler
    return Choice(program,height,values.get(program,values['height']).pole),''


def scenario(lot,i,key):
    check(key in CASES,'scenario')
    scene=key if key in k.SCENES else 'tall'
    m,guess,fit,reason=k.model(lot,i,scene)
    if key=='limit':
        m=replace(m,lever=.34)
        # Recompute the fit on this actual placement. Manual is nominal
        # height plus a separate placement reading error.
        guess=round(.34+cohort.rng(lot,i,'assembly',38005).uniform(-.01,.01),2)
        fit=k.z.height(k.observation(lot,i,m,'tall'))
        reason=fit.warning()
    if key in ('bias','negative'):m=replace(m,offset=(.50 if key=='bias' else -.50)*RAD,drift=0.)
    if key=='floor':m=replace(m,body=replace(m.body,r=.092))
    if key=='collision':m=replace(m,push=40.)
    return m,guess,fit,reason


def execute(fn,m,settings,noise):
    p=m.pack()
    n=len(noise)
    check(n==STEPS==b.COUNT and noise.shape==(STEPS,2),'duration')
    out=np.full((n,len(b.COLUMNS)),np.nan)
    rc=fn(p,len(p),settings,len(settings),n,noise,out,out.shape[1])
    check(0<rc<=n and np.isfinite(out[:rc]).all(),'invalid trace')
    return dict(zip(b.COLUMNS,out[:rc].T,strict=True))


def all_noise(lot,i):
    vector=cohort.rng(lot,i,'noise',35001).normal(size=(STEPS,2))
    noise=vector*np.sqrt(416.)*np.array([.0038*RAD,.00012*b.G])
    check(np.array_equal(noise[:3600],b.noise(lot,i)[:3600]),'timing')
    return noise


def metric(m,q,tag):
    stats=b.score(m,q,tag)
    theta=q['theta']
    pitch=np.r_[m.start,theta[:-1]]
    until=np.flatnonzero((np.abs(theta)>2.*RAD)&(q['time']>=1.65))
    def peak(a):return float(np.max(abs(a)))
    return dict(**stats,two_deg_s=round((int(until[0])+1)*b.DT,6) if len(until) else '',
          late_pitch_deg=peak(theta[-2000:])/RAD if stats['done'] else '',
          short_est_deg=peak((pitch-q['pitch'])[:3600])/RAD,
          steady_est_deg=peak((pitch-q['pitch'])[-2000:])/RAD if stats['done'] else '')


def series(fn,lot,i,keys,values,selected=None):
    result=[];traces=[]
    noise=all_noise(lot,i)
    for key in keys:
        m,ruler,fit,reason=scenario(lot,i,key)
        if selected:
            actions=[(v,*basic(v,values,ruler,fit,reason,selected)) for v in (*PROGRAMS,'chosen')]
        else:
            actions=[(v.code,v,'') for v in grid()]
        for label,option,denied in actions:
            tag=dict(index=i,case=key,law=label,actual_m=m.lever,height_m=option.lever if option else '',
                     ruler_m=ruler,pole=option.pole if option else '',refused=int(bool(denied)),why=denied)
            if denied:
                result.append(dict(**tag,passed=0,outcome='refused'))
                continue
            settings=option.pack(values)
            q=execute(fn,m,settings,noise)
            result.append(metric(m,q,tag))
            if selected and i==8350 and key in ('ordinary','tall','bias','slip') and label in (
                     'gyro','chosen','original','estimate'):
                traces.extend(b.trace(q,tag,20))
    print(lot,i,len(result),flush=True)
    return result,traces


def rank(x):
    return -x['passes'],x['max_m'],x['mean_J'],x['max_error'],x['law']


def summary(items,aggregate=False):
    for key,rows in cc.group(items,['law'] if aggregate else ['case','law']):
        cases=[r for r in rows if not r['refused']]
        def extreme(k):return max((x[k] for x in cases),default='')
        yield dict(**key,n=len(rows),passes=sum(r['passed'] for r in rows),
                withheld=sum(r['refused'] for r in rows),
                trips=sum(r['cut']!=-1 for r in cases),
                max_m=extreme('peak_m'),max_deg=extreme('peak_deg'),max_error=extreme('pitch_error_deg'),
                mean_J=float(np.mean([r['winding_J'] for r in cases])) if cases else '',
                peak_A=extreme('current_A'))


def run(stage,workers=1,record=False):
    check(1<=workers<=4,'workers')
    select=stage=='selection'
    check(select or stage=='challenge','stage')
    name='mount_'+stage
    sources=list(INPUTS)
    winner=None
    if not select:
        prior=EVIDENCE/'mount_selection.json'
        sources.extend([prior,EVIDENCE/'height.json'])
        winner=json.loads(prior.read_text())['results']['winner']
        winner=next(x for x in grid() if x.code==winner)
    lib,meta=b.library()
    fn=b.connect(lib)
    choices=policies()
    for v in choices.values():v.pack()
    def task(i):return series(fn,stage,i,PRIMARY if select else CASES,choices,winner)
    with patch.object(b,'COUNT',STEPS),ThreadPoolExecutor(workers) as pool:
        output=list(pool.map(task,SELECT if select else CHALLENGE))
    data=sum((r for r,_ in output),[])
    stats=list(summary(data))
    tables=[('cases',[dict.fromkeys(data[0],'')|r for r in data],True),('summary',stats,False)]
    if select:
        scores=sorted(summary(data,True),key=rank)
        tables.append(('ranked',scores,False))
        winner=next(x for x in grid() if x.code==scores[0]['law'])
        print(scores[0],flush=True)
    else:
        traces=sum((r for _,r in output),[])
        tables.append(('example',traces,True))
    files=cc.write(name,tables,record)
    receipt(name,sources,dict(compiler=meta,duration_s=DURATION,winner=winner.code,
            cases=len(data),attempts=sum(1-r['refused'] for r in data)),record,files)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('stage',choices=('selection','challenge'))
    cli.add_argument('--record',action='store_true')
    cli.add_argument('--workers',type=int,default=1)
    run(**vars(cli.parse_args()))
