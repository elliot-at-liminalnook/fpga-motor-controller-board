"""Matched ordinary and challenge trials of a bounded vertical accommodation."""
from dataclasses import replace,asdict
from multiprocessing import get_context
from collections import Counter
from pathlib import Path
import argparse
import ctypes as ct
import json
import numpy as np
from . import rebound as r
from .rebound import h,base,panel,P,EVIDENCE,check,write,receipt,BASELINE,OFF
from .records import OUT,manifest
from .handpanel import read,target

INPUTS=[*r.INPUTS,r.__file__,__file__]
DEVICE=OUT/'bin/hang.so'
DOCS='docs/rev-e/BOUNCE-TEST.md'
NATIVE=None
ARM=replace(BASELINE,label='wrist',head=.18)
PRE=range(4)


def methods(stage):
    yield OFF
    yield BASELINE
    yield ARM
    if stage=='confirmation':return
    for n in [2,4,8]:
        yield replace(BASELINE,label='parts_'+str(n),parts=n)
    for name,diff in [
         ('late',dict(latency=2)),('lied',dict(latency=4)),
         ('wrong_sign',dict(sign=-1.)),('medium',dict(response=3.)),('slow',dict(response=8.)),
         ('delay',dict(latency=2,filter_ms=.9,response=2.)),('twelve',dict(resolution=12.)),
         ('coarse',dict(resolution=50.)),('drift',dict(drift=.030)),
         ('quiet',dict(limit=3.)),('early',dict(wait=10)),('later',dict(wait=50)),
         ('all',dict(head=.43,gain=2.,compensate=.94,skew=2)),
         ('synchronous',dict(head=.18,gain=7.5,compensate=.94)),
         ('residual',dict(head=.18,gain=5.,compensate=1.06,skew=2)),
         ('withdraw',dict(defect=2)),('invalid',dict(defect=7)),
         ('telemetry',dict(defect=1)),('malformed',dict(error=13.))]:
        yield replace(BASELINE,label=name,**diff)


def jobs(stage):
    if stage=='challenge':
        for pg in PRE:
            s=base.seed(stage,pg)
            o=P.bank(s)
            need=9.80665*o['m'][:h.BATCH]/(.55*o['mu'][:h.BATCH].sum(1))
            good=np.flatnonzero((need>=4.55)&(need<=6.10)&(need<=o['kin'][:h.BATCH]*6.55))
            for i in good[:12]:yield (stage,pg,int(i),None)
    else:
        for rare in [False,True]:
            inputs=read('robust',rare)
            panel.check_rows(inputs,'robust',panel.membership('robust',rare))
            for one in inputs:
                ms=one['jobs']['7'].get('alarm_ms')
                if ms is not None and ms>=0.:yield stage,one['page'],one['pair'],one


def details(y,z):
    result=P.traction(y,z)
    return dict(result,goal=int(bool(result['success'] and result['moved'] and result['detected'])),
                lowest=1000.*min(y.height[P.EVENT:]),tail=max(abs(y.speed[-6900:]))*1000.)


def pull(p,q):
    labels=['height','speed','slideL','slideR','shear']
    a=r.verify(p,q)
    check(set(a)==set(labels),'solver coverage')
    return dict(um=max(a['height'],a['slideL'],a['slideR'])*1.e6,
                  mms=a['speed']*1000.,mN=a['shear']*1000.)


def first_loss(y):
    """Physical chronology on original motion only. No inputs to the detector."""
    first=int(np.argmax(y.alarm)) if y.alarm.any() else len(y)
    limit=min(len(y)-1,first+440)
    start=P.EVENT
    def seen(events):
        ids=np.flatnonzero(events[start:])
        return .05*ids[0] if len(ids) else -1.
    a=y.height
    drop=np.maximum(abs(y.slideL-y.slideL[start-1]),abs(y.slideR-y.slideR[start-1]))
    slide=np.maximum(*[np.cumsum(abs(np.diff(d,prepend=0.))) for d in (y.slideL,y.slideR)])
    return dict(clearance_ms=seen(a<.018),excess_ms=seen(slide>.002),
          motion_ms=seen(drop>.000020),alarm_ms=.05*(first-start) if first<len(y) else -1.,
          reach_ms=seen(np.minimum(y.left,y.right)>=6.30),
          initial_mm=1000.*a[start-1],at_start_mm=1000.*a[limit],
          minimum_before_mm=1000.*np.min(a[start:max(limit+1,start+1)]),
          speed_at_start=1000.*y.speed[limit])


def wave(tag,t,data,y):
    for k in range(P.EVENT-400,len(y),10):
        yield dict(**tag,ms=(k-P.EVENT)*.05,
            base_N=float(y.command[k]),L_N=float(y.left[k]),R_N=float(y.right[k]),
            triggered=int(y.alarm[k]),**{name:float(data[name][k]) for name in
                 ('position','velocity','height','speed','raw','shear','command','work',
                                      'slip_l','slip_r','reference','denied','status','reading')})


def job(task):
    stage,page,i,prior=task
    case=dict(page=page,pair=i,lot=stage,extra=int(page in h.RARE))
    seed,dev,stations=r.devices(stage,page,i)
    case.update(seed=seed,mass=P.bank(seed)['m'][i],ready=int(bool(dev)))
    if prior is not None:
        check(dev and stations==[a['station'] for a in prior['axes']],'station')
    if not dev:return [case],[],[],[]
    z=r.force(dev,i,seed,1.)
    y=r.force(dev,i,seed,.55)
    original=details(y,z)
    if prior is not None:
        expected=prior['jobs']['7']
        for field,value in h.serialize(original).items():
            if field in ('goal','lowest','tail'):continue
            check(expected['original' if field=='success' else field]==value,
                   ('grip reproduction',page,i,field))
    groups=[];traces=[];audit=[]
    gain=13000+page*h.BATCH+i
    signals=r.inputs(y,stage,gain,.010)
    control=r.inputs(z,stage,gain,.010)
    keep=page==0 and i in (1,12,26,36,67) and stage=='challenge'
    def play(y,z,signal,ctrl,mode,loss,titled):
        first=r.run(NATIVE,signal,seed,i,mode,drop=loss)
        other=r.run(NATIVE,ctrl,seed,i,mode,drop=1.)
        score=r.score(y,z,first,other)
        if mode.label=='passive':
            match=details(y,z)
            a=pull(y,first)
            b=pull(z,other)
            replay={k:max(a[k],b[k]) for k in a}
            change=int(match['goal']!=score['physical'])
            alert=int(change or replay['um']>1. or replay['mms']>.01 or replay['mN']>1.)
            audit.append(dict(**case,slip=loss,**replay,changed=change,flag=alert,
                         original=match['goal'],post=score['physical'],detected=match['detected'],
                         moving=match['moved'],peak=match['peak_N'],raw_tail=match['tail'],
                         lowest=match['lowest'],travel=match['slide_mm'],**first_loss(y)))
        else:
            start=int(np.argmax(y.alarm)) if y.alarm.any() else len(y)
            check(all(np.all(first[k][:start]==0.) for k in ('command','position','velocity')),
                   'support anticipated request')
        groups.append(dict(**case,slip=loss,mode=titled,**score))
        if keep and titled in ('passive','pads','wrist','lied','wrong_sign','delay','parts_8'):
            traces.extend(wave(dict(page=page,pair=i,mode=titled),P.EVENT,first,y))
    for mode in methods(stage):
        play(y,z,signals,control,mode,.55,mode.label)
    if stage=='challenge':
        for loss in (.48,.65):
            v=r.force(dev,i,seed,loss)
            raw=r.inputs(v,stage,gain,.010)
            for mode in (OFF,BASELINE):play(v,z,raw,control,mode,loss,mode.label)
    return [case],groups,audit,traces


def analyze(rows):
    for segment in (0,1):
        for mode,slip in dict.fromkeys((q['mode'],q['slip']) for q in rows):
            a=[t for t in rows if t['extra']==segment and t['mode']==mode and t['slip']==slip]
            if not a:continue
            def percent(k,q):return float(np.quantile([t[k] for t in a],q))
            def n(k):return sum(int(t[k]) for t in a)
            yield dict(extra=segment,mode=mode,slip=slip,n=len(a),moved=n('moved'),
                 alarms=n('detected'),false=n('false'),original=n('success'),physical=n('physical'),
                 granted=n('survives'),denied=n('refused'),over=n('over'),recovered=n('recovered'),
                 low=sum(t['height']<18. for t in a),grip=sum(t['peak_N']>7.5 for t in a),
                 sliding=sum(t['slide_mm']>2. for t in a),millimeters_s=percent('speed_end',.5),
                 typical=percent('peak_um',.5),max_um=percent('peak_um',1.),speed=percent('peak_mms',1.),
                 a=percent('accel',1.),signal=percent('peak_signal_N',1.),energy=percent('unbalanced',1.),
                 active=sum(t['work_uJ']>1.e-4 for t in a),work=percent('work_uJ',.5))


def run(stage,workers=1,record=False):
    global NATIVE
    check(stage in ('challenge','confirmation') and 1<=workers<=4,'panel')
    NATIVE,meta=r.load()
    inputs=INPUTS.copy()
    if stage=='confirmation':
        inputs.extend([target('robust',False),target('robust',True),EVIDENCE/'grip_robust.json',
                      EVIDENCE/'grip_reference.json',target('reference',True)])
    keys=list(jobs(stage))
    parts=[]
    print(stage,len(keys),'targets',flush=True)
    with base.linked():
        base.load()
        with get_context('fork').Pool(workers) as pool:
            for n,data in enumerate(pool.imap(job,keys)):
                if not n or (n+1)%10==0:print(stage,n+1,'pairs',flush=True)
                parts.append(data)
    roster,rows,audits,traces=[sum(p,[]) for p in zip(*parts,strict=True)]
    summary=list(analyze(rows))
    outputs=[('roster',roster,False),('tests',rows,True),('audit',audits,False),
             ('groups',summary,False)]
    if traces:outputs.append(('waves',traces,True))
    stem='bounce_'+stage
    files=write(stem,outputs,record)
    receipt(stem,inputs,dict(profiles=[asdict(x) for x in methods(stage)],
       binary=meta,attempted=len(roster),ran=len(rows),different=sum(x['flag'] for x in audits)),
       record,files)
    print(stage,len(rows),Counter(x['mode'] for x in rows),flush=True)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('stage',choices=('challenge','confirmation'))
    cli.add_argument('--workers',type=int,default=1)
    cli.add_argument('--record',action='store_true')
    run(**vars(cli.parse_args()))
