"""Disposable E instrumentation of the C arm in its original tool environment."""
import json
from pathlib import Path
import shutil
import sys
from unittest.mock import patch
import numpy as np

from revc.force import percussion as a, elbow_guard as g, policy_fault as pf
from revc.force.elbow_cut import Trial
from revc.held import need, digest, data_hash
from .arm_origin import check, cupboard, EMPTY

p=a.p
obs=g.obs
SEED=g.SEED
DIAGNOSTIC="frame plan_h plan_e reference_h reference_e hand output cause pending issue_h issue_e veto".split()
MODES=['full','hold','zero','half','taper']


def install(wd):
    a.instrument(wd)
    for h in [Path("reve/controller/reflex.h"),Path("reve/lab/reflex.hpp"),p.WATCH/"effect.h"]:
        shutil.copyfile(h,wd/'m4'/h.name)
    p.arm_bench.patch(wd,"arm_trial.cpp",
      ('#include "local.hpp"','#include "local.hpp"\n#include "reflex.hpp"'),
      ("        for(int j=0;j<frames;j++) {", """
        int finish;
        require(bool(std::cin>>finish) && finish>=frames && finish<=16000,"end time");
        evidence::Instruments sensors;
        evidence::Authority author;
        author.initialize(std::cin);
        sensors.configure(std::cin);
        for(int j=0;j<finish;j++) {
            if(j>=frames)require(arm.cut>=0 && j>arm.cut && !h.c.active && !e.c.active,
                                "passive observation");"""),
      ("            h.observer.output=arm.q.h;e.observer.output=arm.q.e;", """
            int top=review.expected.shoulder,fore=review.expected.elbow;
            Word packet{};
            bool arrived=sensors.poll(j,packet);
            author.issue(*this,j,arrived?&packet:nullptr);
            h.observer.output=arm.q.h;e.observer.output=arm.q.e;"""),
      ("            review.conclude(*this,label,j);","""
            sensors.measure(arm,j);
            review.conclude(*this,label,j);
            author.restore(review,top,fore);"""))


def schedule(d,label,length,i):
    """Impulse responses and noise only. No precomputed sensor or torque samples."""
    n=int(length/2.5)
    yield from (n,obs.G,obs.DT,obs.LSB,obs.IMU_LSB,a.BASE,a.END,obs.ADC_NM,
         d.point,d.skew,d.ag,d.ab,d.tg,d.tb,d.wobble,d.hz,d.wave,int(d.primary_only))
    for k,delay,theta in [('bridge',d.shift,1./(2*np.pi*d.cutoff)),('accel',d.accel_delay,d.ta)]:
        for parity in range(2):
            u=(d.phase+parity)*2.5
            yield from obs.weights(round(u-int(u),12),k,delay,theta)
    rng=np.random.default_rng([SEED,i,*label.encode('ascii')])
    tb=obs.SIGMA_T*d.noise*obs.noise(rng.standard_normal(n),[1.,.48,.019])
    ab=obs.SIGMA_A*d.noise*obs.noise(rng.standard_normal(n),[1.,.21])
    for j in range(n):
        at=((j+d.phase)*obs.PERIOD+d.transit)/obs.DT
        yield from (int(np.ceil(at-1.e-12)),int((d.phase+(j&1))*2.5)+(j//2)*5,tb[j],ab[j])


def prepare(c,mode,i,change,extension):
    unit=obs.device(i,SEED)
    model=g.grid.calibrate(unit,i,SEED)['learned']
    mass=g.grid.LOAD.get(c.label,0.)
    fit=g.grid.weigh(model,0. if change=='unknown' else mass)
    actual=g.grid.changed(change,unit)
    config=[mode,*g.get_weights(fit),*schedule(actual,c.label,c.frames,i)]
    trial=Trial(**(vars(c)|dict(wait=1)),body=' '.join(map(str,config)),finish=c.frames+extension)
    need(trial.label==c.label,'unexpected change in noise')
    return trial,actual


def audit(wd,c,t,data,d,i,mode):
    y,*_,m=data
    observed=a.record_case(t,data,np.loadtxt(wd/'impulse.log'))
    z=dict(zip(a.HEAD,observed[:,:c.frames],strict=True))
    with patch.object(obs,'run',lambda name:z):
        expected=g.messages(obs.read(c.label,d,i,SEED))
    received=np.loadtxt(wd/'packets.log',dtype=np.int32)
    comparison=expected[expected[:,0]<t.frames]
    if not np.array_equal(received,comparison):
        v=np.argwhere(received!=comparison)[0]
        raise ValueError((c.label,i,v,received[v[0]],comparison[v[0]]))
    r=np.loadtxt(wd/'decision.log',dtype=np.int64)
    need(r.shape==(t.frames,len(DIAGNOSTIC)),'missing decisions')
    s=dict(zip(DIAGNOSTIC,r.T,strict=True))
    need(np.array_equal(s['frame'],np.arange(t.frames)),'skipped decisions')
    for motor,tag in [('H','h'),('arm','e')]:
        need(np.array_equal(s['issue_'+tag],y[motor+'_request_uA']),'losing motor command')
    # Confirm the executed direction of the original, unmodified input paths.
    result=pf.measure(t,data)
    trip=int(result['bad'])
    end=trip if trip>=0 else t.frames
    for key in ('h','e'):
        need(np.max(abs(m['actual_'+key][:end]-m['code_'+key][:end]),initial=0)<=1,
             'unexplained code difference')
    if c.label==EMPTY and mode==0 and t.frames==c.frames:
        check(observed)
    return s,observed,result,len(received)


def results(c,t,i,mode,change,data,observed,s,metric,n):
    y,_,_,_,_,mech,watch=data
    trial=dict(case=c.label,mode=MODES[mode],sensor=i,change=change)
    stop=metric['bad']
    low=int(s['hand'][-1])
    high=int(s['output'][-1])
    real=dict(zip(a.HEAD,observed,strict=True))
    def first(v):
        k=np.flatnonzero(v)
        return int(k[0]) if len(k) else -1
    onset=first(y['force']>1.)
    ref=min([q for q in (low,high,stop) if q>=0],default=c.when)
    until=slice(ref,ref+10)
    nearby=slice(ref,ref+60)
    request_h=y['H_request_uA']*.000001
    request_e=y['arm_request_uA']*.000001
    center=np.array([request_h[ref-1],request_e[ref-1]])[:,None]
    change_A=np.abs(np.stack((request_h,request_e))[:,until]-center).sum(axis=0)
    x,z=p.arm_trial.fingertip(y['H_q'],y['arm_q'],c.spec.body())
    x=x*1000.;z=z*1000.
    dist=np.hypot(x-x[ref-1],z-z[ref-1])
    def rising(field,interval):
        return np.maximum(0.,np.diff(field,prepend=0.)[interval]).sum()
    def maxA(v):
        return float(np.max(np.abs(v)))
    h_s=y['H_shaft']
    e_s=y['arm_shaft']
    finish=metric['cut']
    tail=slice(finish,None) if finish>=0 else slice(0,0)
    audit=[('max_A',max(maxA(y['H_peak']),maxA(y['arm_peak']))),
           ('event_H_A',maxA(y['H_peak'][nearby])),('event_E_A',maxA(y['arm_peak'][nearby])),
           ('deviation_A',maxA(change_A)),('deviation_A_ms',change_A.sum()*.05),
           ('max_cmd_H_A',maxA(request_h[until])),('max_cmd_E_A',maxA(request_e[until])),
           ('effort_A_ms',.05*(np.abs(request_h[until])+np.abs(request_e[until])).sum()),
           ('mean_impulse_N_ms',np.sum(real['direct'])*.05),('energy_error_J',metric['spring_error_J']),
           ('brake_J',metric['brake_J']),('x_event_mm',x[ref-1]),('z_event_mm',z[ref-1]),
           ('near_mm',maxA(dist[nearby])),('end_mm',z[-1]),('drift_mm',metric['end_change_mm']),
           ('peak_N',metric['peak_N']),('live_N',maxA(y['force'][:finish] if finish>=0 else y['force'])),
           ('tail_peak_N',np.max(y['force'][tail],initial=0.)),('post_drop_mm',metric['drop_mm'] if finish>=0 else ''),
           ('post_mm',metric['travel_mm'] if finish>=0 else ''),('post_ms',len(x[tail])*.05),
           ('positive_window_mJ',1000.*(rising(h_s,until)+rising(e_s,until))),
           ('positive_3ms_mJ',1000.*(rising(h_s,nearby)+rising(e_s,nearby))),
           ('bus_J',y['H_energy'][-1]+y['arm_energy'][-1]),
           ('loss_J',y['H_losses'][-1]+y['arm_losses'][-1]),
           ('max_pre_A',maxA(y['H_peak'][:ref])),
           ('command_step_A',maxA(np.diff(request_h[ref-1:ref+12])))]
    extra=dict(frames=t.frames,first_N=onset,reported=low,witness=high,at=ref,
               pending=int(max(s['pending'])),trip=stop,reason=metric['cause'],
               cut=finish,discrepancy=int(s['cause'][-1]),samples=n,
               H_saturated=int(sum(y['H_clipped'][:c.frames])),E_saturated=int(sum(y['arm_clipped'][:c.frames])),
               H_disabled=metric['H_stop'],E_disabled=metric['arm_stop'])
    row=trial|extra|{k:round(float(v),10) if v!='' else '' for k,v in audit}
    # Preserve the exact event neighborhood and decimate the rest for display.
    keep={ref,onset,finish,stop,t.frames-1,np.argmax(y['force']),np.argmax(dist),np.argmin(z),np.argmax(z)}
    records=[]
    for j in range(t.frames):
        if (j-ref>100 or j-ref< -25) and j%40 and j not in keep:continue
        line=dict(j=j,ms=(j-ref)*.05,x_mm=x[j],z_mm=z[j],normal_N=real['direct'][j],
              hand_N=real['observed'][j],proposed_A=s['plan_h'][j]*1.e-6,H_A=request_h[j],E_A=request_e[j],
              H_seen_A=y['H_seen'][j],H_true_A=y['H_mean'][j],peak_A=y['H_peak'][j],E_true_A=y['arm_mean'][j],
              peak_N=y['force'][j],effort_Nm=real['main'][j]+real['reserve'][j],
              pending=s['pending'][j],ack=s['output'][j],claim=s['hand'][j],on=watch['live'][j])
        records.append(trial|{k:round(float(v),8) for k,v in line.items()})
    return row,records


def run(requests):
    out=cupboard()
    a.STORE.mkdir(parents=True,exist_ok=True)
    file=Path("reve/out/region_normal.npy")
    check(np.load(file,allow_pickle=False))
    shutil.copyfile(file,a.STORE/file.name)
    pool={c.label:c for c,_,_ in a.cases()}
    cases=[]
    with p.fixture(install) as (wd,tool,info):
        meta=dict(build=info,active=digest(wd/'m4/arm_trial.cpp'),arm=digest(wd/'plant/flex_arm.hpp'))
        for label,mode,i,change,extra in requests:
            c=pool[label]
            t,d=prepare(c,mode,i,change,extra)
            (data,),entry=p.packet(wd,tool,[t])
            s,z,metric,n=audit(wd,c,t,data,d,i,mode)
            row,trace=results(c,t,i,mode,change,data,z,s,metric,n)
            array=data_hash(z[:,:c.frames].tobytes())
            unaltered=array==obs.read_meta()['cases'][label]['array']
            if mode==0 and metric['bad']<0:
                need(unaltered,'changed original application')
            entry.update(array=array,original=unaltered,packets=digest(wd/'packets.log'),
                    command=digest(wd/'decision.log'))
            cases.append(dict(receipt=entry,trial=row,trace=trace))
            print(label,mode,i,change,metric['bad'],metric['cause'],metric['peak_N'],
                  s['hand'][-1],s['output'][-1],max(s['pending']),n,flush=True)
    (out/'arm.json').write_text(json.dumps(dict(meta=meta,cases=cases),allow_nan=False))


if __name__=='__main__':run(json.loads(sys.argv[1]))
