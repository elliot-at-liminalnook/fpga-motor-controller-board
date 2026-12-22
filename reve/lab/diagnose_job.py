"""Add observation of the original two M4 rejection words. Do not change the guards."""
import json
import sys
from unittest.mock import patch
from dataclasses import replace
import numpy as np
from . import compliance_job as job

core=job.core
p=job.p
original=core.results
one=job.simulate
make=p.approach.make


def review(c,t,i,mode,change,data,observed,s,metric,n):
    row,lines=original(c,t,i,mode,change,data,observed,s,metric,n)
    y,_,_,measure,_,shafts,decision=data
    row['retreat_mm']=c.spec.retreat_mm
    row['tol']=c.spec.tolerance
    for axis,branch,ratio in [('H','mainH',12),('arm','mainE',8)]:
        def v(x):return y[axis+'_'+x]
        position=shafts[branch+'_q']
        gap=position-v('q')
        stop=p.arm_trial.first(v('stop')>0)
        enabled=metric['cut']
        effective=stop if enabled<0 or stop<enabled else -1
        start=row['at']
        end=min(start+120,enabled if enabled>=0 else t.frames)
        window=slice(max(0,start-2),max(start+1,end))
        peak=lambda x:round(float(np.max(np.abs(x[window]))),9)
        at=effective if effective>=0 else start
        row.update({axis+'_'+k:x for k,x in dict(
            first=effective,flags=int(v('stop')[at]) if effective>=0 else 0,
            sensor_peak=int(measure[axis+'_max_residual']),
            sensor_first=int(measure[axis+'_first_residual']),
            raw_request=round(v('request_uA')[at]*1.e-6,8),
            raw_current=round(v('mean')[at],8),
            peak_command_A=peak(v('request_uA')*1.e-6),
            max_gap_deg=peak(gap)*180./np.pi,
            estimated_counts=round(float(gap[max(0,at-2)]*ratio*7*65536/(2*np.pi)),2),
            peak_load=peak(shafts[branch+'_force'])).items()})
        for trace in lines:
            j=int(trace['j'])
            trace[axis+'_state']=int(v('stop')[j])
            trace[axis+'_gap_deg']=round(float(gap[j]*180./np.pi),8)
            trace['retreat_mm']=c.spec.retreat_mm
    return row,lines


def simulate(wd,tool,x):
    speed,depth,wall,k,mm,idx,drag,name,variant=x
    distance=float(variant.split('_')[0])
    adverse=variant.split('_')[1]
    def configured(*args,**kwargs):
        return replace(make(*args,**kwargs),retreat_mm=distance)
    with patch.object(p.approach,'make',configured):
        z=one(wd,tool,[speed,depth,wall,k,mm,idx,drag,name,adverse])
    z['trial']['variation']=variant
    for v in z['trace']:v['variation']=variant
    return z


def run(requests):
    with patch.object(job,'simulate',simulate),patch.object(core,'results',review):
        job.run(requests)


if __name__=='__main__':run(json.loads(sys.argv[1]))
