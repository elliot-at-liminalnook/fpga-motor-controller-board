"""Independently score the dual position voter and passive transfer attempts."""
import argparse
from multiprocessing import get_context
from itertools import product
import csv,gzip
from dataclasses import replace
import numpy as np

from . import transfer as h
from .transfer import a,l,t,check,DT,EVIDENCE,cc,receipt,Stop,json

CONFIRM=EVIDENCE/'land_confirmation-runs.csv.gz'
CHALLENGE=EVIDENCE/'land_challenge-runs.csv.gz'
INPUTS=[*h.INPUTS,h.CHOICE,h.__file__,__file__,CONFIRM,CHALLENGE]
WORK=REF=K=None
MATCH=('base','stuck','loss','missing','lying','large','hard','inverted','extra','zero','resolution')
# Fault cases away from the first impact. A sensor may be stuck at a
# reading that was adequate just before an unexpected new disturbance.
EXTRA=('late','rest','push','disconnect','fast_loss')
FRESH=range(9630,9636)


def jobs():
    for m,g in t.PAIRS:
        for i,s in product(range(9550,9560),(.6,1.2)):
            yield 'reference',m,g,'confirmation',i,s,'base'
        for c in MATCH:
            yield 'fixture',m,g,'challenge',9580,1.2,c
        for i,s,c in product(FRESH,(.6,1.2,1.68),('base','stuck')):
            yield 'fresh',m,g,'confirmation',i,s,c
        for i,c in product((9650,9651),EXTRA):
            yield 'condition',m,g,'challenge',i,1.2,c


def evaluate_vote(ep,title,records,onset=-1,invert=1):
    j,code,taps=a.observe(WORK[2],ep,records,invert)
    present=onset>=0 and onset<ep.n
    detected=present and j>=onset
    false=j>=0 and (not present or j<onset)
    return dict(adversary=title,threat=onset,activated=int(present),trigger=j,mode=code,
        early=int(false),caught=int(detected),miss=int(present and j<0),
        latency_ms=(j-onset)*DT*1.e3 if detected else '',
        max_um=max(abs(taps[:,2]),default=0),recent_um=max(abs(taps[:,3]),default=0)),taps


def compare(ep,row):
    source=REF[row['lot'],row['device'],row['motor'],row['gear'],row['speed'],row['case']]
    record=l.report({},*ep.pack,(ep.event,ep.reason,ep.energy,ep.wave))
    for k,v in record.items():
        stored=source[k]
        check((str(v)==stored if type(v)==str else float(stored)==v),('tap mismatch',k,v,stored))
    return int(source['good'])


def layout(enc,group,m,g,lot,i,speed,c):
    pack=a.bench(enc,lot,i,m,g,speed,c if c not in EXTRA else 'base',group!='fixture')
    x,z,r,y=pack
    if c=='late':y=replace(y,frozen=1400)
    if c in ('rest','push'):
        y=replace(y,frozen=5000)
        if c=='push':r=replace(r,poke=25.,begins=270.,ends=315.)
    if c=='disconnect':y=replace(y,power=5000)
    if c=='fast_loss':y=replace(y,power=300)
    return x,z,r,y


def policies(group,c):
    yield 'free',1,h.NO_ASSIST
    yield 'selected',1,h.plan(K,40)
    yield 'ten',1,h.plan(K,200)
    yield 'initial',1,Stop()
    if group=='fixture' or group=='fresh' and c=='stuck':
        yield 'slow',1,h.plan(K,600)
        yield 'damp',1,replace(h.plan(K,40),stiffness=0.)
        yield 'spring',1,replace(h.plan(K,40),damping=0.)
        yield 'weak',1,Stop(stiffness=3200.,damping=240.)
        yield 'late_gate',200,h.plan(K,40)
        yield 'longer',1,Stop(stiffness=8000.,damping=300.,wait=200)
        yield 'gap',1,replace(h.plan(K,40),gap=.035)
        yield 'small_link',1,replace(h.plan(K,40),cap=.000047)
    if group=='fixture' and c=='stuck':
        yield 'fine',1,replace(h.plan(K,40),slices=800,substeps=8)


def task(args):
    ordinal,job=args
    group,m,g,lot,i,speed,c=job
    label=dict(id=ordinal,panel=group,motor=m,gear=g,lot=lot,device=i,speed=speed,case=c)
    drive,off,voter,enc=WORK
    pack=layout(enc,*job)
    ep=a.simulate(drive,pack)
    x,z,r,y=pack
    ref=compare(ep,label) if group in ('reference','fixture') else -1
    onset=y.frozen
    if c in ('inverted','lying','zero'):onset=0
    raw=a.packets(ep)
    vote,taps=evaluate_vote(ep,'single',raw,onset)
    views=[vote]
    if y.frozen>=0 and y.frozen<ep.n:
        views.append(evaluate_vote(ep,'shared',a.packets(ep,hold=y.frozen),onset)[0])
    if c=='base':
        for title,bend in (('200um_at_200N',1.),('500um_at_200N',2.5),('1mm_at_200N',5.)):
            views.append(evaluate_vote(ep,title,a.packets(ep,bend=bend))[0])
        views.append(evaluate_vote(ep,'unsynced',a.packets(ep,lag=0))[0])
        views.append(evaluate_vote(ep,'reverse',raw,0,-1)[0])
    results=[dict(**label,**v,prior=ep.end,n=ep.n,reference=ref) for v in views]
    trip=vote['trigger']
    if trip<0 and ep.end in ('power','samples','drive') and 0<ep.n<l.N:
        trigger=ep.n
        mode=ep.end
    elif trip>=0:
        trigger=trip;mode='compare'
    else:return results,[],[],[]
    if trigger==0:return results,[],[],[]
    extended=[];traces=[];refused=[]
    for kind,lag,d in policies(group,c):
        cut=trigger+(lag if mode=='compare' else 0)
        tags=dict(**label,event=mode,trigger=trigger,path=kind)
        if cut>=l.N or cut>ep.n or cut==ep.n and ep.end in ('travel','current'):
            refused.append(dict(**tags,cut=cut,end=ep.end,frames=ep.n))
            continue
        v=a.withdraw(off,ep,cut,d)
        score=h.score(tags,ep,cut,d,v)
        extended.append(score)
        if group=='fixture' and c=='stuck' and kind in ('free','selected','ten','initial','slow'):
            for frame in range(0,cut,5):
                idx=frame//10
                w=ep.wave
                traces.append(dict(id=ordinal,path=kind,time=frame,command=1,
                    body=w['body'][frame],foot=w['foot'][frame],speed=w['body_rate'][frame],
                    stroke=w['compression'][frame],encoder=taps[idx,1]*1.e-6,
                    sensor=w['measured'][frame],ground=w['peak_load'][frame],
                    support=0.,volts=w['voltage'][frame],peak=w['peak'][frame]))
            w=v[1]
            for frame in range(score['frames']):
                if frame>=5 and frame%(5 if frame<1201 else 40) and frame+1<score['frames']:continue
                traces.append(dict(id=ordinal,path=kind,time=frame+cut,command=0,
                    body=w['y'][frame],foot=w['z'][frame],speed=w['up'][frame],
                    stroke=w['stroke'][frame],encoder='',sensor='',ground=w['force'][frame],
                    support=w['load'][frame],volts=w['high'][frame],peak=w['current'][frame]))
    return results,extended,traces,refused


def run(record=False,workers=1):
    global WORK,REF,K
    check(1<=workers<=4,'workers')
    K=json.loads(h.CHOICE.read_text())['results']['choice']['option']
    WORK,compiled=a.library()
    REF={}
    for path in (CONFIRM,CHALLENGE):
        with gzip.open(path,'rt') as f:
            for r in csv.DictReader(f):
                REF[r['lot'],int(r['device']),r['motor'],int(r['gear']),float(r['speed']),r['case']]=r
    tests=list(enumerate(jobs()))
    votes=[];scores=[];traces=[];excluded=[]
    with get_context('fork').Pool(workers) as pool:
        for k,(decisions,runs,waves,missed) in enumerate(pool.imap(task,tests)):
            votes.extend(decisions);scores.extend(runs);traces.extend(waves);excluded.extend(missed)
            if k%20==0:print(k,len(tests),len(votes),len(scores),flush=True)
    groups=[dict(**tag,**h.summary(group)) for tag,group in cc.group(scores,['panel','case','speed','path'])]
    files=[('votes',votes,True),('runs',scores,True),('traces',traces,True),('groups',groups,False)]
    if excluded:files.append(('excluded',excluded,False))
    verified=sum(r['adversary']=='single' and r['reference']>=0 for r in votes)
    receipt('arrest',INPUTS,dict(compiled=compiled,cases=len(tests),decisions=len(votes),runs=len(scores),
        excluded=len(excluded),verified=verified,choice=K),record,cc.write('arrest',files,record))


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--record',action='store_true')
    cli.add_argument('--workers',type=int,default=1)
    run(**vars(cli.parse_args()))
