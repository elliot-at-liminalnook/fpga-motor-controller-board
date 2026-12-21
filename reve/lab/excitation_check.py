"""Measure voltage and request response through switching and executed C control."""
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from itertools import product
import argparse

import numpy as np

from . import excitation as e,regulation_check as rc,terminal as t
from . import regulation as g,couple as c,coast_compare as cc,wire
from .records import check,receipt

INPUTS=[*e.INPUTS,rc.DECISION,rc.__file__,__file__]
LOT='challenge'
IDS=range(3380,3386)


def configure(fn,i,k,mode,stage='G'):
    reader=c.s.USERS[(i+list(c.DUTY).index(k))%4]
    b=c.Spec(motor=k,case='rest',reader=reader)
    h=t.power(stage,LOT,i)
    method=t.Method(4,shape=1)
    if mode=='clear':
        b=replace(b,relative=0,white=0.)
        h=replace(h,gap=0.,delay=0.,ramp=0.,skew=0.)
        method=t.Method()
    if mode=='corner':b=replace(b,Lgain=.72,Rgain=1.35,gain=(.01,)*3)
    if mode=='low':b=replace(b,Lgain=.52,Rgain=.78)
    if mode=='light':b=replace(b,command=b.amp*.1)
    x=c.prepare(fn,LOT,i,b)
    if mode=='clear':
        x=replace(x,orders=(0j,)*4)
        x.stream['data'][:]=x.stream['data'][0]
    return x,h,t.capture(LOT,i),method


def pressure(probe,code,x,key):
    a,s=e.summary(probe,code)
    target=g.lc.rp.Cell(x.b.motor,x.b.Lgain,x.b.Rgain,1.+x.b.gain[0],x.b.age-.5)
    form=rc.code_to_set(key).profile
    analytic=g.fb.freq(target,form,e.HZ)
    base=analytic[(code+2)%3]
    signals=[]
    exact,margin=g.lc.crossing(e.HZ,base,1. if code else 10.**(-3./20.))
    q=dict(base_cross=' '.join(f'{v:.3f}' for v in exact),base_min=min(margin) if code and len(margin) else '')
    empty=dict.fromkeys(('band','angle','resolved','close_noise','close_even','delta90','delta_peak','passes'),'')
    if s is None:return dict(**a,**q,**empty),signals
    gain,edge,noise,even=s
    first=10.**(-3./20.) if not code else 1.
    indices=np.flatnonzero(np.diff(abs(gain)>=first))
    near=sorted({ii+off for ii in indices for off in (0,1)})
    # Report errors on the directly measured return fraction. Near infinite
    # loop gain the more familiar L=T/(1-T) can amplify tiny errors.
    raw=gain if not code else -probe[2][0]/probe[2][-1]
    expect=base if not code else base/(1.+base)
    diff=abs(raw-expect)
    cross_ok=bool(near) and np.isfinite(gain).all()
    band=angle=''
    if near:
        if not code:band=float(a['cross'].split()[0])
        else:angle=a['lowest_margin']
    quiet=bool(cross_ok and max(noise[near])<=.15 and max(even[near])<=.15)
    clean=not a['active_clip'] and a['exposure']<=c.DUTY[x.b.motor][1] and not a['flips']
    resolved=int(quiet and clean)
    passes=int(resolved and (angle>=45. if code else band>=1000. and abs(gain[0])>.90))
    info=dict(**a,**q,band=band,angle=angle,resolved=resolved,
            close_noise=max(noise[near]) if near else '',close_even=max(even[near]) if near else '',
            delta90=np.quantile(diff,.9),delta_peak=np.max(diff),passes=passes)
    for j,w in enumerate(e.HZ):
        signals.append(dict(source=code,fraction=a['fraction'],Hz=w,re=gain[j].real,im=gain[j].imag,
              linear_re=base[j].real,linear_im=base[j].imag,return_error=diff[j],
              stim=abs(probe[2][-1,j]),spread=noise[j],even=even[j],
              edge_re=edge[j].real if not code else '',edge_im=edge[j].imag if not code else ''))
    return info,signals


def pulse_info(z,mode,x):
    if z['why']:return dict(**z,clean=0,passes=0,smoothed=0)
    ok=int(not z['active_clip'] and z['peak']<=c.DUTY[x.b.motor][1] and z['early']<0
           and mode!='light')
    good=all(z[j+'_'+s]>=0. for j in ('end','mean') for s in ('settle_ms','down_ms'))
    below=all(z[j+'_'+s]<=.15 for j in ('end','mean') for s in ('overshoot','down_high'))
    smoothed=int(ok and z['mean_mean_ms']>=0. and z['mean_max_ms']<=.15)
    return dict(**z,clean=ok,passes=int(ok and good and below),smoothed=smoothed)


def block(arg):
    fn,lib,settings,i,k=arg
    sine=[];steps=[];responses=[];traces=[]
    modes=['base','corner']
    if i==IDS.start:modes+=['clear','low']
    if i==IDS.stop-1:modes+=['light']
    htag=rc.es.STAGES[(i+list(c.DUTY).index(k))%3]
    for variant in modes:
        x,h,d,m=configure(fn,i,k,variant,htag)
        for key,setting in settings.items():
            if variant=='corner' and key not in ('before1',rc.chosen()):continue
            tag=dict(index=i,motor=k,stage=h.stage,reader=x.b.reader,variant=variant,method=key)
            size=min(1.,x.b.amp*.35)
            for shape in (False,True):
                z,y=e.step(lib,x,h,setting,d,m,size,shape)
                steps.append(dict(**tag,**pulse_info(z,variant,x)))
                if i==IDS.start and variant=='base' and not z['why']:
                    for u in (*range(384,480),*range(684,780)):
                        traces.append(dict(**tag,shaped=int(shape),stamp=u,**dict(zip(e.COLUMNS,y[:,u]))))
            for source in (0,1,2):
                for fraction in (1.,.5):
                    if fraction!=1. and (i not in (IDS.start,IDS.start+1) or variant!='base'):continue
                    probe=e.multisine(lib,x,h,setting,d,m,source,fraction)
                    stats,lines=pressure(probe,source,x,key)
                    sine.append(dict(**tag,**stats))
                    responses.extend(dict(**tag,**row) for row in lines)
    return steps,sine,responses,traces


def summary(rows,keys):
    out=[]
    for tag,items in cc.group(rows,keys):
        valid=[r for r in items if r['resolved']==1]
        out.append(dict(**tag,attempts=len(items),passes=sum(int(r['passes'] or 0) for r in items),
               resolved=len(valid),refused=sum(bool(r['why']) for r in items),
               limit=sum(r['active_clip']>0 for r in items),
               reverse=sum(r['flips']>0 for r in items),
               minimum=min((r['angle'] if r['source'] else r['band'] for r in valid),default=''),
               median=cc.quantile(valid,'angle' if tag['source'] else 'band',.5),
               response_error95=cc.quantile(valid,'delta90')))
    return out


def step_summary(rows):
    out=[]
    for tag,items in cc.group(rows,['variant','method','shaped']):
        valid=[r for r in items if r['clean']]
        out.append(dict(**tag,attempts=len(items),complete=len(valid),
               passes=sum(r['passes'] for r in items),smoothed=sum(r['smoothed'] for r in items),
               mean_settled=sum(r['mean_settle_ms']>=0. for r in valid),
               both_settled=sum(r['mean_settle_ms']>=0. and r['end_settle_ms']>=0. for r in valid),
               correction95=cc.quantile(valid,'mean_max_last'),
               overshoot=max((r['mean_overshoot'] for r in valid),default='')))
    return out


def run(record=False,workers=1):
    check(1<=workers<=4,'workers')
    path,compiler=g.library()
    inp,api=wire.library()
    fn=wire.connect(inp)
    lib=g.connect(path)
    settings={k:rc.code_to_set(k) for k in ('before1','pi1','main1',rc.chosen())}
    tasks=product([fn],[lib],[settings],IDS,c.DUTY)
    rows=[[],[],[],[]]
    with ThreadPoolExecutor(max_workers=workers) as pool:
        for i,z in enumerate(pool.map(block,tasks)):
            for data,take in zip(rows,z,strict=True):data+=take
            if i%4==0:print(z[0][0]['index'],z[0][0]['motor'],list(map(len,rows)),flush=True)
    step,sine,response,traces=rows
    lines=len(c.DUTY)*len(settings)
    check(len(step)==2*((len(IDS)+3)*lines+len(IDS)*len(c.DUTY)*2),'step rows')
    check(len(sine)==3*(len(step)//2+lines*2),'frequency rows')
    name='excite'
    files=cc.write(name,[('steps',step,False),('meter',sine,False),('spectra',response,True),
             ('trace',traces,True),('gains',summary([x for x in sine if x['fraction']==1.],
                        ['variant','method','source']),False),('changes',step_summary(step),False)],record)
    receipt(name,INPUTS,dict(ids=list(IDS),lot=LOT,compiler=compiler,wire=api,
              cases=list(settings),selected=rc.chosen(),Hz=list(e.HZ),trials=len(step)+2*len(sine)),
              record,files)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--workers',type=int,default=1)
    ap.add_argument('--record',action='store_true')
    run(**vars(ap.parse_args()))
