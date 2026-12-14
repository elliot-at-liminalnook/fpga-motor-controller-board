"""Evaluate a separate analog trip on actual C peak waveforms and simulated writer faults."""
import argparse
from collections import defaultdict
from dataclasses import dataclass,asdict,replace
import math
import shutil
import subprocess as sp
from . import drive,build,model,trip
from .held import HERE,HDL,WORK,EVIDENCE,need,canonical,digest,data_hash
from .baseline import tab,save,rounded
from .sweep import Power,Job,ramp,ROTATION
from .trials import PLANT

@dataclass(frozen=True)
class Timing:
    name:str
    lag:int=500
    filter_ns:int=100
    magnitude_mV:int=25
    width_ns:int=100
    threshold:float=65.
    missing:bool=False
    residual_mV:float=0.

    def line(self):
        p=trip.HALL
        return ' '.join(map(str,(self.name,self.lag,self.filter_ns,self.magnitude_mV/p.mV_A,
            self.width_ns,p.reference,p.gain_error,p.zero+(p.comparator+self.residual_mV)/p.mV_A,
            p.overdrive/p.mV_A,round(1000*p.propagation),60,self.threshold,int(self.missing))))

TEMPLATE=Timing('candidate')
PATHS=(TEMPLATE,Timing('bare',filter_ns=0),Timing('tight',threshold=64.),
       Timing('loose',threshold=66.),Timing('slow',lag=1200),
       Timing('short',magnitude_mV=200,width_ns=50),
       Timing('long',magnitude_mV=200,width_ns=1000),
       Timing('quiet',magnitude_mV=0),
       Timing('reject',filter_ns=300,magnitude_mV=200,width_ns=50),
       Timing('missing',missing=True),
       Timing('balanced',filter_ns=200,magnitude_mV=200,width_ns=50,threshold=64.5),
       Timing('wider',filter_ns=200,magnitude_mV=200,width_ns=100,threshold=64.5),
       Timing('bound',filter_ns=200,magnitude_mV=25,width_ns=1000,threshold=64.5),
       Timing('offset',filter_ns=200,magnitude_mV=0,residual_mV=25.,threshold=64.5),
       Timing('offset_high',filter_ns=200,magnitude_mV=0,residual_mV=50.,threshold=64.5),
       Timing('middle',filter_ns=200,magnitude_mV=200,width_ns=50,threshold=65.))
RECHECK=(TEMPLATE,PATHS[5],PATHS[8],*PATHS[10:13])
MORE=(TEMPLATE,PATHS[10],*PATHS[13:])

@dataclass(frozen=True)
class Case:
    spec:Power
    job:Job
    stride:int=17
    span:int=ROTATION
    refine:int=1
    paths:tuple=PATHS
    amplitude:float=60.

    def line(self):
        head,seq=self.job.line(self.spec,ramp(self.amplitude)).split('\n',1)
        return '\n'.join((head,f'{len(self.paths)} {self.stride} {self.span} {self.refine}',
                          *(p.line() for p in self.paths),seq))

def studies():
    for freq in (2,3,5):
        spec=Power('m'+str(freq),freq)
        nominal=Job('reference')
        full=Job('charged',volts=50.4,uH=8.8)
        c=Case(spec,full)
        if freq>2:
            for before,after,label in [(4,4,'fast4'),(8,8,'fast8'),(4,8,'split8')]:
                yield Case(spec,replace(full,name=label,periods=94,steps=before),refine=after,
                           paths=(PATHS[13],PATHS[14]))
        if freq==3:
            yield replace(c,paths=(*MORE,PATHS[11]))
            yield Case(spec,replace(full,name='fast',periods=94),paths=MORE)
            continue
        yield c
        yield replace(c,job=replace(full,name='refine',steps=4),refine=4,
                      paths=RECHECK)
        yield replace(c,job=replace(full,name='grid',steps=8),refine=8,
                      paths=(TEMPLATE,PATHS[10]))
        yield Case(spec,replace(full,name='fast',periods=94),paths=PATHS if freq==2 else (*RECHECK,*PATHS[13:]))
        if freq==2:
            yield Case(spec,nominal)
            yield Case(spec,replace(full,name='reduced'),paths=MORE,amplitude=55.)
            yield Case(spec,Job('locked',angle=90.,periods=0),span=1)


HEALTH='needed_A actual_A dominant pulse edges old'.split()
FAULT='period phase axis vector start_A peak_A at_tick event_ns permission last other_A pre_A culprit old'.split()

def execute(spec,batch):
    trial=model.target('tools/watch.cpp',extra=PLANT+('plant/hall.hpp',),rtl=drive.design(spec))
    exe=build.compile_top('watch_'+spec.name,trial)
    shutil.copyfile(HDL[-1],exe.parent/HDL[-1].name)
    lines=''.join(c.line() for c in batch)
    raw=sp.check_output(['nice','-n','12',str(exe)],input=lines,text=True,cwd=exe.parent,
                        env=build.environment(),timeout=480)
    root=WORK/'watch'
    root.mkdir(exist_ok=True)
    (root/(spec.name+'.txt')).write_text(raw)
    info=dict(inputs=build.inputs(trial),flags=trial.flags,spec=asdict(spec),
              cases=[asdict(c) for c in batch],observed=data_hash(raw.encode()),
              stimulus=data_hash(lines.encode()))
    return raw,info


def parse(batch,raw):
    health={}
    failures=defaultdict(dict)
    for line in raw.splitlines():
        tag,job,trial,*rest=line.split()
        key=(job,trial)
        r=dict(zip(HEALTH if tag=='H' else FAULT,map(float,rest),strict=True))
        need(all(math.isfinite(v) for v in r.values()),'Nonfinite event')
        if tag=='H':
            need(key not in health,'Repeated waveform')
            health[key]=r
        else:
            index=tuple(r[k] for k in FAULT[:4])
            need(tag=='F' and index not in failures[key],'Event mismatch')
            failures[key][index]=r
    wanted={(c.job.name,p.name) for c in batch for p in c.paths}
    need(set(health)==set(failures)==wanted,'Case mismatch')
    for c in batch:
        for p in c.paths:
            key=(c.job.name,p.name)
            expected={(n,j,a,v) for n in range(0,c.span,c.stride) for j in (0,434,906,1417)
                      for a in (0,1) for v in range(1,7)}
            need(set(failures[key])==expected,'Incomplete phase or voltage vector')
    return health,failures


def compare(batch,raw):
    health,failures=parse(batch,raw)
    summary=[]; worse=[]; convergence=[]
    for c in batch:
        name=c.job.name
        for p in c.paths:
            k=(name,p.name)
            base=health[k]
            events=list(failures[k].values())
            worst=max(events,key=lambda f:f['peak_A'])
            prefix=dict(variant=c.spec.name,job=name,path=p.name)
            max_A=worst['peak_A']
            missed=[f for f in events if f['permission']<0]
            detected=[f for f in events if f['event_ns']>=0]
            need((p.missing and not detected and len(events)==len(missed)) or
                 (not p.missing and len(events)==len(detected) and not missed),'Unexpected fault response')
            need(all(f['last']>=f['permission'] and f['old']>=-1 for f in events),'Switch timing')
            post=max(((r['last']/36)*1000-r['event_ns'] for r in detected),default=None)
            stop=max((f['permission']/36 for f in detected),default=None)
            need(not detected or (0<post<=125. and stop<=180.),'Check veto delay')
            head=dict(prefix,demand_A=c.amplitude,V=c.job.volts,L_uH=c.job.uH,kHz=c.spec.mult*20,
                      sensor_ns=p.lag,filter_ns=p.filter_ns,spike_mV=p.magnitude_mV,residual_mV=p.residual_mV,
                      width_ns=p.width_ns,threshold_A=p.threshold,
                      healthy_peak_A=base['actual_A'],needed_A=base['needed_A'],
                      edge_count=int(base['edges']),pulse_max_mV=p.magnitude_mV*base['pulse'],
                      early_conflict='' if p.missing else base['needed_A']>=p.threshold,old_event=base['old']!=0.,
                      events=len(events),missed=len(missed),above_72=sum(f['peak_A']>72 for f in events),
                      worst_A=max_A,last_tick_after_trip_ns=post if post else '',
                      slowest_permission_us=stop if stop else '')
            summary.append(rounded(head))
            worse.append(rounded(dict(prefix,**worst)))
            earlier={'refine':'charged','grid':'refine','fast4':'fast','fast8':'fast4','split8':'fast4'}
            if name in earlier:
                other=(earlier[name],p.name)
                if name=='split8':
                    need(health[k]==health[other] and all(r['start_A']==failures[other][i]['start_A']
                         for i,r in failures[k].items()),'Starting history changed on refinement')
                discrepancy=[abs(r['peak_A']-failures[other][i]['peak_A']) for i,r in failures[k].items()]
                convergence.append(rounded(dict(prefix,
                    healthy_A=abs(health[other]['actual_A']-base['actual_A']),
                    required_A=abs(health[other]['needed_A']-base['needed_A']),
                    max_individual_A=max(discrepancy),mean_individual_A=sum(discrepancy)/len(discrepancy),
                    worst_case_A=abs(max_A-max(r['peak_A'] for r in failures[other].values())))))
    return summary,worse,convergence


def matched(summary,duty):
    # The late rows retain a full healthy waveform. A faster veto
    # under test observes the very same bridge and plant states.
    checks=[]
    for variant,scenario,dcase in [('m2','reference','low_voltage'),('m2','reduced','late_55'),
            *((m,'charged','late_60') for m in ('m2','m3','m5'))]:
        shadow=[r for r in summary if r['variant']==variant and r['job']==scenario]
        base=[r for r in duty if r['variant']==variant and r['case']==dcase]
        need(shadow and len(base)==2 and {r['axis'] for r in base}=={'A','B'} and
             all(r['result']=='continued' for r in base),'No baseline for '+scenario)
        peak=max(float(r['max_phase_A']) for r in base)
        for r in shadow:
            need(abs(r['healthy_peak_A']-peak)<2.e-6 and
                 all(r['demand_A']==abs(float(b['target_A'])) and r['V']==float(b['V'])
                     and r['L_uH']==float(b['uH']) and r['kHz']==float(b['kHz']) for b in base),
                 'Unmatched load or winding peak '+variant+' '+scenario)
        checks.append(dict(variant=variant,wave=scenario,duty=dcase,peak_A=peak))
    return checks


def verify(record=False):
    model.check_sources()
    cases=list(studies())
    summary=[];worse=[];convergence=[]
    info=dict(tools=build.versions(),inputs={p.name:digest(p) for p in
            (HERE/'watch.py',HERE/'trip.py',HERE/'drive.py',HERE/'sweep.py',EVIDENCE/'trip.json',EVIDENCE/'duty.csv')})
    for spec in dict.fromkeys(c.spec for c in cases):
        batch=[c for c in cases if spec==c.spec]
        raw,info[spec.name]=execute(spec,batch)
        rows,selected,comparison=compare(batch,raw)
        print(spec.name,len(rows),'waves',sum(r['events'] for r in rows),'faults',flush=True)
        summary.extend(rows);worse.extend(selected);convergence.extend(comparison)
    info['matched']=matched(summary,trip.read(EVIDENCE/'duty.csv'))
    for name,rows in [('watch',summary),('watch-worst',worse),('watch-step',convergence)]:
        save(EVIDENCE/(name+'.csv'),tab(rows),record)
    save(EVIDENCE/'watch.json',canonical(info),record)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--record',action='store_true')
    verify(parser.parse_args().record)
