"""Keep measured feedback, drive timing and fitted harmonics on the same task."""
from concurrent.futures import ThreadPoolExecutor
from itertools import product
from dataclasses import replace
import argparse

import numpy as np

from . import couple as c,wire,coast_compare as cc,openrotor as p
from .records import check,receipt,EVIDENCE

INPUTS=[*c.INPUTS,__file__,cc.__file__,'docs/rev-e/FIELD-TEST.md',EVIDENCE/'replay.json']
LOT='selection'
IDS=range(2650,2662)
JOBS=('M83','D50','MJ','GBM','BW','N34')
CASES=('positive','negative','rest','reverse','collision','vibrate')
CHOICES={
    'ordinary':c.Policy(),
    'field':c.Policy(field=1),
    'target':c.Policy(field=3),
    'change':c.Policy(field=7),
    'filtered':c.Policy(field=8),
    'voltage':c.Policy(field=9),
    'filtered_change':c.Policy(field=15),
    'fast_change':c.Policy(field=15,smooth=.20),
    'slow_change':c.Policy(field=15,smooth=.0125),
    'exact':c.Policy(ideal=True),
    'exact_change':c.Policy(ideal=True,field=7),
}
METRICS='''bias_pct torque_rms torque_peak ripple_pct ms_rms ms_peak mean_Nm target_Nm peak_Nm
  transient_Nm q_mean q_rms u_rms q_change_rms copper_W source_W net_J shaft_J ripple_A peak_A
  mag_correction_pct reverse_ticks kcl_peak error_phase rms_angle speed noise_voltage rms_observer'''.split()


def sliding(a,width=20):
    total=np.empty(len(a)+1)
    total[0]=0.
    np.cumsum(a,out=total[1:])
    return (total[width:]-total[:-width])/width


def trace(x,w,settling=400):
    b=x.b
    z=slice(settling,None)
    K=x.d.m.K
    target=w['command'][z]*K
    scale=float(K*abs(b.amp))
    check(scale>0 and len(target)>=20,'nonzero test')
    shaft=w['torque'][z]
    err=(shaft-target)*(100./scale)
    actual=w['q'][z]
    bar=sliding(err)
    q=actual-w['command'][z]
    # Use the reference for scoring even when a comparison used bypass.
    heading=p.delta(w['reported_position'][z],x.bypass[z,0])/p.RAD
    speed=w['reported_speed'][z]-x.bypass[z,1]/(x.d.m.pairs*c.s.T)
    # Compare the estimated current with a time-shifted reference assembled
    # from the true PWM-interval means. An interpolation, not a V6 measurement.
    measured=w['read_q'][z]
    aligned=np.interp(np.arange(settling,b.n)-(.5+b.age),np.arange(b.n),w['q'])
    return dict(bias_pct=float(np.mean(err))*np.sign(b.amp),torque_rms=p.rms(err),
        torque_peak=max(abs(err)),ripple_pct=float(np.std(err)),ms_rms=p.rms(bar),ms_peak=max(abs(bar)),
        mean_Nm=float(np.mean(shaft)),target_Nm=float(np.mean(target)),peak_Nm=max(abs(shaft)),
        transient_Nm=max(w['instant'][z]),q_mean=float(np.mean(actual)),q_rms=p.rms(q),
        u_rms=p.rms(w['u'][z]),q_change_rms=p.rms(np.diff(actual)),copper_W=w['dissipated_W'][z].mean(),
        source_W=w['net_W'][z].mean(),net_J=w['net_W'].sum()*c.s.T,shaft_J=w['shaft_W'].sum()*c.s.T,
        ripple_A=np.std(actual),peak_A=max(w['peak'][z]),mag_correction_pct=max(abs(actual))*100./abs(b.amp),
        reverse_ticks=int(np.sum(shaft*target<0.)),kcl_peak=max(abs(w['kcl'][z])),
        error_phase=max(abs(heading)),rms_angle=p.rms(heading),speed=p.rms(speed),
        noise_voltage=p.rms(speed)*x.d.plant.machine.K/1.5,rms_observer=p.rms(measured-aligned))


def run_task(x,name,setting,result,wave,settling=400):
    b=x.b
    lim=b.limit if b.limit is not None else c.DUTY[b.motor][1]
    peak=result['peak']
    valid=bool(x.d.accepted and result['fault']==0 and peak<=lim)
    vals=dict.fromkeys(METRICS,'')
    good=filtered=0
    if result['fault']==0:
        vals=trace(x,wave,settling)
        check(set(vals)==set(METRICS),'metrics')
        good=int(valid and vals['torque_rms']<=2 and vals['torque_peak']<=5)
        filtered=int(valid and vals['ms_rms']<=2 and vals['ms_peak']<=5)
    return dict(index=x.index,motor=b.motor,reader=b.reader,motion=b.case,shape=b.field,stress=b.stress,
            mode=name,flags=setting.field,alpha=setting.smooth,perfect=int(setting.ideal),
            request=b.amp,speed_request=b.angle,rail=b.voltage,turn_order=x.d.m.phase_sign,
            ceiling=lim,calibration=int(x.d.accepted),exceeded=int(peak>lim),
            valid=int(valid),good=good,slow=filtered,**result,**vals)


def evaluate(fn,x,name,cfg,cmd=None):
    result,wave=c.simulate(fn,x,cfg,cmd)
    return run_task(x,name,cfg,result,wave)


def compare(rows,keys):
    stats=[]
    for tags,g in cc.group(rows,keys):
        live=[a for a in g if a['fault']==0]
        q=lambda k,t=.95:cc.quantile(live,k,t)
        n=lambda k:sum(r[k] for r in g)
        stats.append(dict(**tags,attempts=len(g),completed=len(live),calibrated=n('calibration'),
            above=n('exceeded'),eligible=n('valid'),meets=n('good'),millisecond=n('slow'),
            clipped=sum(t['limit_count']>0 for t in live),
            reversal=sum(t['reverse_ticks']>0 for t in live),torque50=q('torque_rms',.5),
            torque95=q('torque_rms'),worst=q('torque_peak',1.),slow95=q('ms_rms'),
            abs_bias95=q('bias_pct'),u95=q('u_rms'),max_amp=q('peak',1.),
            emf95=q('noise_voltage'),angle95=q('rms_angle'),residual_J=max(r['conservation'] for r in g)))
    return stats


def choose(rows,choices=CHOICES):
    subset=[r for r in rows if not choices[r['mode']].ideal and r['eligible']>0]
    check(len(subset)>0,'no data to compare')
    return min(subset,key=lambda r:(r['attempts']-r['eligible'],-r['meets'],r['torque95'],
                 r['torque50'],choices[r['mode']].field.bit_count(),r['mode']))


def block(arg):
    fn,lib,i,k=arg
    user=c.s.USERS[(i-IDS[0]+JOBS.index(k))%4]
    d=c.s.setup(fn,k,user,LOT,i)
    data=[]
    for motion in CASES:
        b=c.Spec(motor=k,reader=user,case=motion)
        x=c.prepare(fn,LOT,i,b,d)
        for name,cfg in CHOICES.items():data.append(evaluate(lib,x,name,cfg))
    return data


def run(record=False,workers=1):
    check(1<=workers<=4,'workers')
    path,meta=c.library()
    trig,source=wire.library()
    lib=c.connect(path)
    fn=wire.connect(trig)
    rows=[]
    with ThreadPoolExecutor(max_workers=workers) as pool:
        for group in pool.map(block,product([fn],[lib],IDS,JOBS)):
            rows+=group
            print(group[0]['index'],group[0]['motor'],len(rows),flush=True)
    check(len(rows)==len(IDS)*len(JOBS)*len(CASES)*len(CHOICES),'match')
    summary=compare(rows,['mode'])
    best=choose(summary)
    groups=compare(rows,['motor','mode'])
    use=[choose(chunk) for _,chunk in cc.group(groups,['motor'])]
    what=compare(rows,['motion','mode'])
    outputs=cc.write('torque',[('selection',summary,False),('motors',groups,False),
              ('motions',what,False),('cases',rows,True)],record)
    print('comparison',best)
    receipt('torque',INPUTS,dict(lot=LOT,ids=list(IDS),compiled=meta,wire=source,
          chosen=best,local=use,methods={k:vars(v) for k,v in CHOICES.items()}),record,outputs)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    ap.add_argument('--workers',type=int,default=1)
    run(**vars(ap.parse_args()))
