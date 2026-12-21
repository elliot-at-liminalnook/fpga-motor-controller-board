"""Evaluate a locked observer on new devices, including severe model error."""
from concurrent.futures import ThreadPoolExecutor
from itertools import product
from dataclasses import replace
import argparse
import json

import numpy as np

from . import forecast_search as fs,forecast as t,return_path as rp,inverse as inv
from . import field_search as f,couple as c,coast_compare as cc,wire,emf
from .cohort import rng
from .records import check,receipt,EVIDENCE

CHOSEN=EVIDENCE/'forecast.json'
INPUTS=[*fs.INPUTS,fs.__file__,__file__,CHOSEN]
LOT='challenge'
IDS=range(2850,2862)
EXTRA=('failure','edge','low','high','minor','unseen','weak','hot','fixed','light','outside','far')


def options():
    r=json.loads(CHOSEN.read_text())['results']
    picked=r['winner']['mode']
    return {n:t.Forecast(**r['detectors'][n]) for n in (*fs.REFS,picked)}


def change(name,x,i):
    s=rng(LOT,i,'drift',284)
    if name=='failure':return replace(x,Lgain=.52)
    if name=='edge':return replace(x,Lgain=.5,Rgain=.78,gain=(.01,)*3)
    if name=='low':return replace(x,Lgain=s.uniform(.5,.64),Rgain=s.uniform(.8,1.35))
    if name=='high':return replace(x,Lgain=s.uniform(1.3,1.4),Rgain=s.uniform(.8,1.35))
    if name=='minor':return replace(x,Lgain=s.uniform(.93,1.07),Rgain=s.uniform(.94,1.08))
    if name=='unseen':return replace(x,Lgain=s.uniform(.52,1.38),Rgain=s.uniform(.78,1.35),
                gain=tuple(s.uniform(-.01,.01,size=3)),dead_ns=90.,diode=1.2,skew_ns=10.)
    if name=='weak':return replace(x,Lgain=.60,Rgain=1.3,power=.94)
    if name=='hot':return replace(x,Rgain=1.32)
    if name=='fixed':return replace(x,case='rest',Lgain=.52)
    if name=='light':return replace(x,command=.1*x.amp)
    if name=='outside':return replace(x,Lgain=.418,Rgain=.95)
    if name=='far':return replace(x,Lgain=1.8)
    raise KeyError(name)


def block(arg):
    fn,lib,opts,i,k=arg
    cases=[('plain',c.Spec(motor=k,case=h)) for h in f.CASES]
    for j,name in enumerate(EXTRA):
        mode=f.CASES[(i+j+list(c.DUTY).index(k))%len(f.CASES)]
        cases.append((name,change(name,c.Spec(motor=k,case=mode),i)))
    rows=fs.screen(fn,lib,opts,LOT,i,k,cases)
    lut=dict(cases)
    for r in rows:
        x=lut[r['variation']]
        r.update(actual_L=x.Lgain,actual_R=x.Rgain,magnet=x.power,gap_ns=x.dead_ns,
               gain_a=x.gain[0],gain_b=x.gain[1],gain_c=x.gain[2])
    return rows


def pole(x,obs):
    if obs.taps:
        poles=np.linalg.eigvals(inv.matrix(x,obs.taps))
        p=poles[np.argmax(abs(poles))]
        return float(abs(p)),float(abs(np.angle(p))/(2*np.pi*rp.T))
    enabled=int(obs.use>0)
    return rp.probes(x,obs.alpha,obs.beta,obs.ahead,mode=enabled)


def diagnosis(fn,lib,opts):
    """Match fixed-shaft spectral peaks with frozen scalar predictions."""
    rows=[]
    fixed=replace(opts['variable'],options=1,alpha=.81,beta=.47)
    for k in c.DUTY:
        b=c.Spec(motor=k,case='rest',Lgain=.52)
        x=c.prepare(fn,LOT,2877,b)
        cell=rp.Cell(k,L=b.Lgain)
        for name,obs in {**opts,'fast':fixed}.items():
            z,v,a=emf.simulate(lib,x,obs,fs.POLICY if name!='slow' else fs.mc.m.POLICIES[name])
            p,fp=pole(cell,obs)
            data=dict(motor=k,method=name,pole=p,frequency=fp,at=z['at'],peak=z['peak'])
            if not z['fault']:
                q=v['q'][400:]
                u=q-np.mean(q)
                freq=np.fft.rfftfreq(len(q),rp.T)
                signal=abs(np.fft.rfft(u))/len(q)
                data.update(observed_hz=freq[np.argmax(signal)],sigma_A=np.std(q),
                            span_A=np.ptp(q),peak_fourier_A=max(signal))
            else:data.update(dict.fromkeys(['observed_hz','sigma_A','span_A','peak_fourier_A'],''))
            rows.append(data)
    return rows


def run(record=False,workers=1):
    check(1<=workers<=4,'workers')
    opts=options()
    path,compile_info=t.library()
    src,enc=wire.library()
    fn=wire.connect(src)
    lib=t.connect(path)
    data=diagnosis(fn,lib,opts)
    tasks=product([fn],[lib],[opts],IDS,c.DUTY)
    rows=[]
    with ThreadPoolExecutor(max_workers=workers) as pool:
        for group in pool.map(block,tasks):
            rows+=group
            print(group[0]['index'],group[0]['motor'],len(rows),flush=True)
    check(len(rows)==len(IDS)*len(c.DUTY)*len(opts)*(len(f.CASES)+len(EXTRA)),'challenge coverage')
    basic=[r for r in rows if r['variation']=='plain']
    outputs=cc.write('forecast_check',[('trials',rows,True),('poles',data,False),
          ('motion',fs.summary(basic,['motion','mode']),False),
          ('motors',fs.summary(basic,['motor','mode']),False),
          ('stress',fs.summary(rows,['variation','mode']),False)],record)
    receipt('forecast_check',INPUTS,dict(lot=LOT,ids=list(IDS),diagnostic=2877,
          compiler=compile_info,wire=enc,options=list(opts)),record,outputs)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    ap.add_argument('--workers',type=int,default=1)
    run(**vars(ap.parse_args()))
