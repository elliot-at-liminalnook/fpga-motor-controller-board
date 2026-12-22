"""Close the brushed drive through D's physical fingers. Compare peak current on matched grasps."""
import argparse
from dataclasses import dataclass,replace,asdict
from multiprocessing import get_context
import json
import numpy as np
from . import brush_stack as bench
from .brush_stack import D,K,F,base,check,r,b,P,write,receipt,EVIDENCE,LOGIC,ORIGINAL,Catch,rubber
from .records import digest,manifest
from .coast_compare import group

REPLAY=EVIDENCE/'brush_stack.json'
INPUTS=[*bench.INPUTS,bench.__file__,__file__,REPLAY,'docs/rev-e/GRIP-DRIVE.md']
STANDARD=D.options()['short'].sampler
SLOW=D.options()['lost'].sampler
LIMIT=(.75,7.5)
EVAL=range(2,4)
CUT=.55


@dataclass(frozen=True)
class Choice:
    tag:str
    motor:float=65.
    pwm:int=2
    part:int=0
    bridge:str='eb8833'
    sample:D.Acquisition=STANDARD
    bound:float=-1.
    target:float=.75
    extreme:str=''
    steps:int=1
    release:float=.96


DEF=Choice('thin')
TIGHT=Choice('stock',65.,4,3,'eb8213')


def electrical():
    yield DEF
    yield replace(DEF,tag='full',sample=D.Acquisition())
    yield replace(DEF,tag='shorter',pwm=4)
    yield replace(DEF,tag='usual',motor=250.,pwm=4)
    yield replace(DEF,tag='thick',motor=650.,pwm=4)
    yield replace(DEF,tag='low_cap',bound=.7)
    yield replace(DEF,tag='slow_cap',bound=1.6)
    yield replace(DEF,tag='limited',target=.42)
    yield replace(DEF,tag='large',part=2)
    yield replace(DEF,tag='low_R',part=3)
    yield replace(DEF,tag='quick',pwm=4,part=3)
    yield replace(DEF,tag='single',bridge='eb8213',pwm=4)
    yield TIGHT
    yield replace(TIGHT,tag='quarter',sample=replace(STANDARD,phase=.25))
    yield replace(TIGHT,tag='previous',sample=replace(STANDARD,previous=1))
    yield replace(TIGHT,tag='heat',extreme='hot',sample=SLOW)
    yield replace(TIGHT,tag='spread',extreme='low_L')
    yield replace(TIGHT,tag='slow_loss',sample=SLOW)
    yield replace(TIGHT,tag='refine',steps=4)


def tune(program,choice):
    winding=choice.motor
    filt=b.FILTERS[choice.part]
    sparse=choice.extreme=='low_L'
    hot=choice.extreme=='hot'
    resistance=b.BRIDGES[choice.bridge][int(hot)]
    filter_R=filt.nominal
    delta=filt.uH
    if sparse or hot:
        delta,filter_R=filt.hot()
        if sparse:
            winding*=.8
            filter_R=filt.nominal
    steps=program.rig['steps']
    ceiling=choice.release
    if choice.bound>=0.:
        cap=b.bound(20000.*choice.pwm,filt.hot()[0],choice.bound)
        ceiling=cap.ticks(int(steps))/steps
    control=dict(max_I=choice.target,voltage_limit=ceiling)
    w=dict(bus=6.3 if sparse else 6.,feed=resistance+filter_R,
           l=(winding+delta)*1.e-6,refine=choice.steps)
    if hot:w['r']=program.world['r']*1.30
    return program.modify(world=w,law=control,rig={'carrier':choice.pwm})


def targeted(stage,page,n,low,high,upper):
    seed=base.seed(stage,page)
    o=P.bank(seed)
    req=9.80665*o['m'][:120]/(CUT*o['mu'][:120].sum(1))
    correct=(req>=low)&(req<=high)&(req<=upper*o['kin'][:120])
    for k in np.flatnonzero(correct)[:n]:yield stage,page,int(k)


def grid_jobs():
    for page in EVAL:
        yield from targeted('selection',page,5,4.55,6.40,6.7)


def response(dev,seed,i,choice,policy,ratio=CUT,surface='simple',refine=1,bump=0.):
    pair=[tune(p,choice) for p in dev]
    settings=replace(r.panel.rapid.CONFIG,drag=2. if surface=='simple' else 0.,
                    jolt=bump,max_request=policy.high)
    args=dict(settings=settings,delay=-1.,drop=ratio,refine=refine,rate=policy.rate)
    if surface!='simple':
        args.update(layer=rubber.LAYERS[surface],object_ratio=1.,weakening=(35.e-6,.030))
    with bench.route(policy,choice.sample):
        return F.grip(pair,i,seed,**args)


def measure(y,z,control):
    # Prefix and force use only physical outputs. Readings deliberately use other names.
    post=P.EVENT
    check(y.shape==z.shape and np.array_equal(y[:post],z[:post]),'event anticipation')
    result=P.traction(y,z)
    outcome=int(bool(result['success'] and result['moved'] and result['detected']))
    guard=max(np.max(y.allowed),np.max(z.allowed))
    def exact(u):
        j=int(np.argmax(u.maxA))
        return float(u.maxA[j]),(j-post)*.05
    peak,where=exact(y)
    quiet,t0=exact(z)
    amp=max(peak,quiet)
    fails=int(amp>LIMIT[0])
    bias=np.s_[post-2000:post]
    preferred=int(y.alarm.argmax()) if y.alarm.any() else post
    window=np.s_[preferred:preferred+1600]
    high=max(y.peak.max(),z.peak.max())
    clear=np.min(y.height[post:])
    loaded=np.max(y.peak[window])
    trip=int(bool(y.trip.any() or z.trip.any()))
    first_over=np.flatnonzero(y.maxA>LIMIT[0])
    return dict(**result,correct=outcome,issued=int(not guard),gated=int(guard),over=fails,
              usable=int(outcome and not (guard or fails)),physical_A=amp,cut_A=peak,control_A=quiet,
              time_ms=where,quiet_ms=t0,after_A=max(y.maxA[post:]),before_A=max(y.maxA[:post]),
              lift_A=max(y.maxA[18000:post]),zero_A=max(y.maxA[:18000]),
              excess_ms=float((first_over[0]-post)*.05) if len(first_over) else '',
              target_A=control.target,current_wrong=int(amp>control.target),
              frame_A=max(abs(y.amps)),mean_N=np.mean(y.left[bias]+y.right[bias])*.5,
              min_mm=clear*1000.,alarm=int(y.alarm.any()),trip_mismatch=int(trip!=bool(result["trip"])),
              first_peak_N=loaded,caught_N=max(y.command[window]),
              over_force=int(high>LIMIT[1]),winding_J=y.heatJ[-1],source_J=y.sourceJ[-1],
              hot_start=y.heatJ[post-1],post_heat=y.heatJ[-1]-y.heatJ[post-1],
              reactive_A=max(y.maxA[window]),dt_ms=.05)


def traces(tag,y,sampling=10):
    for j in range(P.EVENT-200,len(y) if sampling>10 else P.EVENT+2800,sampling):
        yield dict(**tag,ms=(j-P.EVENT)*.05,height_mm=y.height[j]*1000.,
              speed_mm_s=y.speed[j]*1000.,reading=y.reading[j],request=y.command[j],
              left=y.left[j],right=y.right[j],normal_left=y.estimated[j],normal_right=y.estimatedR[j],
              peak_A=y.maxA[j],frame_current=y.amps[j],alarm=y.alarm[j],veto=y.allowed[j])


def summary(data,labels):
    for k,records in group(data,labels):
        def total(key):return sum(int(t[key]) for t in records)
        def worst(key):return max(t[key] for t in records)
        yield dict(**k,n=len(records),success=total('correct'),kept=total('usable'),
               rejected=total('gated'),trips=total('trip'),alarm=total('alarm'),false=total('false'),
               recovered=total('recovered'),changed=total('moved'),grip=total('over_force'),
               high=total('over'),above_target=total('current_wrong'),initial=worst('before_A'),
               after=worst('after_A'),peak=worst('physical_A'),worst_N=worst('peak_N'),
               warm_J=worst('winding_J'),low_mm=min(t['min_mm'] for t in records),
               control_good=total('control_valid'),average_N=np.mean([t['mean_N'] for t in records]))


def job(task):
    stage,page,i=task
    tag=dict(lot=stage,page=page,pair=i)
    seed,dev,_=r.devices(*task)
    roster=dict(**tag,seed=seed,ready=int(bool(dev)))
    scores=[];views=[]
    if dev:
        for cfg in electrical():
            y,z=[response(dev,seed,i,cfg,ORIGINAL,loss) for loss in (CUT,1.)]
            key=dict(**tag,case=cfg.tag)
            value=measure(y,z,cfg)
            check(not value['trip_mismatch'],'trip accounting')
            scores.append(dict(**key,**value))
            if (page,i)==next(grid_jobs())[1:] and cfg.tag in ('thin','shorter','low_cap','stock','spread'):
                views.extend(traces(key,y))
    print(task,len(scores),sum(q['usable'] for q in scores),flush=True)
    return roster,scores,views


def run_batch(jobs,worker,workers):
    check(1<=workers<=4,'workers')
    with base.linked():
        base.load()
        info=json.loads(REPLAY.read_text())
        check(manifest(info['inputs'])==info['inputs'] and
              digest(bench.directory()/'brush.so')==info['results']['binary'],'replay build')
        bench.library()
        with get_context('fork').Pool(workers) as pool:
            cases=list(pool.imap(worker,jobs))
    return [sum(q,[]) if type(q[0]) is list else list(q) for q in zip(*cases,strict=True)]


def run(record=False,workers=1):
    roster,data,view=run_batch(list(grid_jobs()),job,workers)
    results=list(summary(data,['case']))
    files=write('brush_trials',[('roster',roster,False),('checks',data,False),('summary',results,False),
           ('trace',view,True)],record)
    receipt('brush_trials',INPUTS,dict(devices=len(roster),ran=len(data),
             actions=[asdict(x) for x in electrical()]),record,files)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--record',action='store_true')
    cli.add_argument('--workers',type=int,default=1)
    run(**vars(cli.parse_args()))
