"""Measure steady drive bias over complete electrical revolutions in both directions."""
from dataclasses import dataclass,asdict
import argparse
import math
import json
from statistics import fmean as mean,pstdev
import shutil
import subprocess as sp
from .trials import PLANT,model,build,analog,HDL,HERE,EVIDENCE,need,canonical,digest,data_hash
from .variants import APERTURE,generate,SHORT,FULL,SHORT_LATE,LATE,ALIGNED
from .baseline import tab,rounded,save

PERIOD_FIELDS='axis period tick live q d q2 watts peak lo hi seen obs_d sampled sample_d word cmd pos exact'.split()
END_FIELDS='start omega miss over grant feedback'.split()


@dataclass(frozen=True)
class Run:
    name:str
    A:float=0.
    B:float=0.
    periods:int=187
    laps:int=4
    angle:float=0.
    volts:float=33.6
    refine:int=1
    uH:float=16.
    R:float=.039
    noise:float=0.
    gain:float=1.
    offset:float=0.
    warm_us:int=40000

    def line(self):
        values=(self.name,self.warm_us,self.periods,self.laps,self.A,self.B,self.angle,self.volts,
                self.refine,self.uH,self.R,self.noise,self.gain,self.offset)
        return ' '.join(map(str,values))+'\n'


def jobs(drive):
    yield Run('zero')
    yield Run('small',.05,-.05)
    yield Run('strong',30.,-30.,laps=3)
    if drive not in (SHORT,ALIGNED):
        return
    yield Run('brake',-25.,25.,laps=3)
    yield Run('quarter',periods=748,laps=2)
    yield Run('half',periods=374,laps=2)
    yield Run('warm',angle=19.,R=.059,laps=3)
    yield Run('high',volts=50.4,laps=3)
    yield Run('different',.05,-.05,angle=28.,laps=2)
    yield Run('refine',refine=2,laps=4)
    yield Run('fine',refine=4,laps=4)
    if drive==ALIGNED:
        yield Run('low',30.,-30.,volts=25.,laps=3)
        yield Run('saturation',volts=50.4,uH=8.8,laps=3)
        yield Run('bad_zero',angle=10.,noise=.02,gain=1.005,offset=.1,laps=3)
        yield Run('bad_strong',30.,-30.,angle=10.,noise=.02,gain=1.005,offset=.1,laps=3)


def logic(record=False):
    target=build.Target('period_current',(build.ACQ,APERTURE),HERE/'test/period.cpp',('-Wno-WIDTH',))
    exe=build.compile_top('period',target)
    result=json.loads(build.run(exe))
    meta=dict(inputs=build.inputs(target),tools=build.versions(),result=result,flags=target.flags)
    save(EVIDENCE/'period.json',canonical(meta),record)
    print('Weighted samples',result,flush=True)


def execute(spec,cases):
    trial=model.target('tools/rotation.cpp',extra=PLANT,rtl=generate(spec))
    exe=build.compile_top('rot_'+spec.name,trial)
    shutil.copyfile(HDL[-1],exe.parent/HDL[-1].name)
    lines=''.join(c.line() for c in cases)
    raw=sp.check_output(['nice','-n','12',str(exe)],input=lines,cwd=exe.parent,
                         env=build.environment(),timeout=420,text=True)
    periods={c.name:[[],[]] for c in cases}
    ends={}
    for line in raw.splitlines():
        op,name,*rest=line.split()
        need(op in ('P','E') and name in periods and name not in ends,'Malformed dynamometer output')
        row=dict(zip(PERIOD_FIELDS if op=='P' else END_FIELDS,map(float,rest),strict=True))
        need(all(map(math.isfinite,row.values())),'Nonfinite calculation')
        if op=='P':
            need(row['axis'] in (0,1),'Channel number')
            p=periods[name][int(row['axis'])]
            need(row['period']==len(p),'Period order')
            p.append(row)
        else:
            ends[name]=row
    need(list(ends)==[c.name for c in cases],'Trial completeness')
    info=dict(inputs=build.inputs(trial),tools=build.versions(),flags=trial.flags,spec=asdict(spec),
              jobs=list(map(asdict,cases)),summary=ends,sha256=data_hash(raw.encode()))
    return periods,ends,info


def metrics(drive,c,a,z,end):
    n=c.periods*c.laps
    direction=1-2*a
    need(len(z)==n and all(r['tick']==end['start']+1800*(j+1)-1 and r['live']==3
                     for j,r in enumerate(z)),'Incomplete active run')
    need(end['over']==0 and end['miss']<0 and end['grant']==1 and end['feedback']==3,'Trip')
    need(abs(end['omega']*c.periods*50.e-6*56-math.tau)<1.e-9,'Rotation')
    # The position at the next sample would complete the last period.
    sweep=z[-1]['exact']-z[0]['exact']+direction*math.tau/c.periods
    need(abs(sweep-direction*math.tau*c.laps)<3.e-6,'Electrical angle count')
    def col(k):
        return [r[k] for r in z]
    def average(k):
        return mean(col(k))
    q=col('q')
    def harmonic(k):
        phase=[k*r['exact'] for r in z]
        return 2*math.hypot(mean(u*math.cos(t) for u,t in zip(q,phase)),
                            mean(u*math.sin(t) for u,t in zip(q,phase)))
    laps=[mean(q[i:i+c.periods]) for i in range(0,n,c.periods)]
    winding=average('q')
    request=(c.A,c.B)[a]
    need(len(set(col('cmd')))==1 and abs(average('cmd')-request)<=80/65536.,'Command mismatch')
    return rounded(dict(variant=drive.name,case=c.name,axis='AB'[a],joint_rad_s=end['omega']*direction,
                turns=c.laps,cycles=n,request_A=request,encoded_A=average('cmd'),
                physical_A=winding,error_A=winding-request,d_A=average('d'),
                sampled_A=average('sampled'),sense_A=average('seen'),controller_A=average('word'),
                ripple_A=mean(r['hi']-r['lo'] for r in z),min_A=min(col('lo')),max_A=max(col('hi')),
                peak_phase_A=max(col('peak')),cycle_sd_A=pstdev(q),
                rms_q_A=math.sqrt(average('q2')),first_harmonic_A=harmonic(1),sixth_harmonic_A=harmonic(6),
                mean_bus_W=average('watts'),lap_low_A=min(laps),lap_high_A=max(laps)))


def check(rows):
    lookup={(r['variant'],r['case'],r['axis']):r for r in rows}
    for a,sgn in zip('AB',(1,-1)):
        def item(d,c='zero',k='physical_A'):
            return lookup[d.name,c,a][k]
        need(sgn*item(SHORT)<-.3 and sgn*item(SHORT,'small')<-.25 and
             sgn*item(SHORT_LATE)>1.,'Baseline bias lost')
        need(abs(item(SHORT,'zero','controller_A'))<.001,'Telemetry check')
        for d in (FULL,LATE,ALIGNED):
            need(abs(item(d))<.002 and .047<sgn*item(d,'small')<.053,'Mean correction')
        need(abs(item(LATE,'strong','d_A'))>.4 and abs(item(ALIGNED,'strong','d_A'))<.1,'Alignment')
        for d in (SHORT,ALIGNED):
            need(abs(item(d,'refine')-item(d,'fine'))<.003,'Refinement')
        need(item(ALIGNED,'bad_zero','cycle_sd_A')>2*item(ALIGNED,'zero','cycle_sd_A'),
             'Missing offset sensitivity')


def run(record=False):
    model.check_sources()
    analog.verify()
    logic(record)
    rows=[]
    trace=[]
    details={}
    for spec in (SHORT,FULL,SHORT_LATE,LATE,ALIGNED):
        cases=list(jobs(spec))
        periods,end,details[spec.name]=execute(spec,cases)
        for c in cases:
            for a,z in enumerate(periods[c.name]):
                r=metrics(spec,c,a,z,end[c.name])
                rows.append(r)
                if c.name in ('zero','small','strong') and a==0 and spec in (SHORT,SHORT_LATE,ALIGNED):
                    for v in z[-c.periods:]:
                        trace.append(rounded(dict(variant=spec.name,case=c.name,cycle=int(v['period']),
                            angle_deg=math.degrees(v['exact'])%360.,q_A=v['q'],min_A=v['lo'],max_A=v['hi'],
                            d_A=v['d'],observed_A=v['seen'],controller_A=v['word'])))
        print(spec.name,len(cases),'paired trials',flush=True)
    check(rows)
    review=dict(runner=digest(HERE/'rotation.py'),builder=digest(HERE/'variants.py'),variants=details)
    save(EVIDENCE/'rotation.csv',tab(rows),record)
    save(EVIDENCE/'rotation-trace.csv',tab(trace),record)
    save(EVIDENCE/'rotation.json',canonical(review),record)
    print(len(rows),'axis results',sum(r['turns'] for r in rows),'electrical revolutions')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--record',action='store_true')
    run(parser.parse_args().record)
