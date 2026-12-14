"""Reproducible motor trials, clock-level feedback and independent physical scoring."""
import csv
from dataclasses import dataclass
import json
import math
from pathlib import Path
import re
import shutil
import statistics as st
import subprocess as sp

from . import analog,build,model
from .held import HERE,ROOT,WORK,HDL,canonical,digest,data_hash,need
PLANT=('plant/lab.hpp','plant/bridge.hpp','plant/sites.hpp','plant/motor.hpp','plant/charge.hpp')

TICK=36_000_000
PERIOD=1800
BASE=json.loads((ROOT/'revb/profiles.json').read_text())['H']
EVIDENCE=HERE/'evidence'
DEFAULT=dict(periods=400,packet_us=250,start_us=500,alter_us=10000,duration_us=0,
    mask=3,trace_us=0,lag_us=120,event='step',A=10.,B=-10.,load_A=0.,load_B=0.,
    angle_deg=0.,refine=1,volts=BASE['bus'],disturbance_V=40.,shaped=1,
    bypass_bridge=0,rc_ns=1000.,ton=1.,toff=1.,driver_ns=90.,trip_ns=320.,
    trip_corner=1,shunt=0,noise_A=0.,offset_A=0.,
    pole_nF=2000*analog.q_nC(48.)/48.*.001,locked=0,
    R=BASE['R'],L=BASE['L'],kt=BASE['kt'],eff=BASE['eff'],inertia=BASE['inertia'],
    gear=BASE['gear'],switch_R=.0067,wire_R=0.,diode_V=.8,viscous=0.)
RESULTS=WORK/'trials'


def as_rows(p):
    with p.open() as f:
        r=csv.DictReader(f)
        values=[{k:float(x) for k,x in row.items()} for row in r]
    need(all(math.isfinite(v) for row in values for v in row.values()),'Nonfinite '+str(p))
    return values


def config(**kw):
    need(kw.keys()<=DEFAULT.keys(),'Unknown trial field '+str(kw.keys()-DEFAULT.keys()))
    c={**DEFAULT,**kw}
    need(0<=c['start_us']<50*c['periods'] and c['event'].isidentifier(),'Invalid test interval')
    return c


def write_config(dest,c):
    dest.write_text(''.join(f'{k} {v}\n' for k,v in sorted(c.items())))


@dataclass
class Result:
    name:str
    folder:Path
    params:dict
    summary:dict
    cycles:list
    events:list

    def window(self,t0_ms=0.,t1_ms=math.inf):
        return [r for r in self.cycles if t0_ms*36000<r['end_tick']<=t1_ms*36000]

    def metrics(self,axis,t0_ms=0.,t1_ms=math.inf):
        rows=self.window(t0_ms,t1_ms)
        need(rows, 'Empty result interval')
        def vs(k):
            return [v[axis+'_'+k] for v in rows]
        def mean(k):
            return st.fmean(vs(k))
        true=vs('mean_q_A')
        n=len(rows)
        mu=st.fmean(true)
        last=rows[-1]
        adc=mean('observed_q_A')
        ripple=[a-b for a,b in zip(vs('max_q_A'),vs('min_q_A'))]
        error=[m-t for m,t in zip(true,vs('command_A'))]
        return dict(periods=n,mean_q_A=mu,sampled_q_A=adc,rtl_q_A=mean('rtl_q_A'),
                    sample_bias_A=adc-mu,mean_d_A=mean('mean_d_A'),
                    cycle_sd_A=st.pstdev(true),mean_error_A=st.fmean(error),
                    rms_error_A=math.sqrt(st.fmean(e*e for e in error)),
                    rms_q_A=math.sqrt(st.fmean(x*x for x in vs('rms_q_A'))),
                    ripple_A=st.fmean(ripple),worst_ripple_A=max(ripple),
                    peak_phase_A=max(vs('phase_peak_A')),peak_q_A=max(vs('max_q_A')),
                    trough_q_A=min(vs('min_q_A')),max_kcl_A=max(vs('kcl_A')),
                    final_rad=last[axis+'_position_rad'],final_rad_s=last[axis+'_speed_rad_s'],
                    model_torque_Nm=mean('shaft_Nm'),mean_dc_A=mean('dc_A'),
                    balance_J=last[axis+'_balance_J'])

    def details(self):
        return as_rows(self.folder/'detail.csv')


class Runner:
    def __init__(self,compensate=False,*,custom=None,label='trial'):
        model.check_sources()
        analog.verify()
        if custom is None:
            flags=('-GCOMPENSATE=1',) if compensate else ()
            self.target=model.target('tools/trial.cpp',extra=(*PLANT,'plant/trial.hpp'),flags=flags)
        else:
            self.target=custom
        self.binary=build.compile_top(label,self.target)
        self.sources=build.inputs(self.target)
        self.info=dict(versions=build.versions(),sources=self.sources,flags=self.target.flags)
        self.key=data_hash(canonical(self.info).encode())[:14]

    def run(self,name,*,reuse=False,folder=None,**kw):
        need(re.fullmatch('[a-z0-9_-]+',name),'Use a simple trial name')
        params=config(**kw)
        base=folder if folder else RESULTS/self.key/name
        base.mkdir(parents=True,exist_ok=True)
        files=[base/(x+'.csv') for x in ('cycles','events','detail')]
        card=base/'trial.json'
        path=base/'parameters.txt'
        match=canonical(dict(params=params,model=self.info))
        if (reuse and card.exists() and all(p.exists() for p in files) and
               canonical(json.loads(card.read_text())['inputs'])==match):
            blob=json.loads(card.read_text())
            need(blob['digests']==[digest(p) for p in files],'Trial files changed')
            summary=blob['run']
        else:
            card.unlink(missing_ok=True)
            write_config(path,params)
            shutil.copyfile(HDL[-1],base/HDL[-1].name)
            job=sp.run(['nice','-n','12',str(self.binary),path,*files],cwd=base,text=True,
                       env=build.environment(),capture_output=True,timeout=240)
            if job.returncode:
                raise RuntimeError(f'{name} failed {job.returncode}\n{job.stdout}\n{job.stderr}')
            summary=json.loads(job.stderr)
            card.write_text(canonical(dict(inputs=json.loads(match),run=summary,
                            digests=[digest(p) for p in files])))
        return self.parse(name,base,params,summary)

    @staticmethod
    def parse(name,base,params,summary):
        cycles=as_rows(base/'cycles.csv')
        events=as_rows(base/'events.csv')
        need(len(cycles)==params['periods'] and
            all(r['end_tick']==PERIOD*(n+1) for n,r in enumerate(cycles)),'Incomplete cycle log')
        need(summary['ticks']==params['periods']*PERIOD and events and events[0]['tick']==0,
             'Incomplete trial')
        need(all(l['tick']<r['tick'] for l,r in zip(events,events[1:])),'Event ordering')
        return Result(name,base,params,summary,cycles,events)


if __name__=='__main__':
    q=Runner().run('nominal')
    print(q.summary)
    for ax in 'ab':
        print(ax,q.metrics(ax,10.))
    print(q.folder)
