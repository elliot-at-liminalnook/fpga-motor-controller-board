"""Compare every actuator bit across mapped arithmetic changes in closed loop."""
from dataclasses import dataclass
import argparse
import shutil
import subprocess as sp
import tempfile
from pathlib import Path
from . import compute as c,ranges,advance,model,build,drive
from .baseline import save,tab,rounded
from .held import EVIDENCE,HDL,WORK,HERE,need,canonical,data_hash,digest
from .variants import scratch

SPEC=drive.Power('composite',3)
KEYS=('ticks seen live down_a down_b last_on alarm window witness_flags pulse_flags '
      'peak_a_A peak_b_A peak_post_A mean_end_a_A mean_end_b_A').split()
DIGITAL=KEYS[:10]
EVENTS='ok freeze reverse half common delay invert leads pins repeat frozen_adc lost stop power expire'.split()
ROW=40


def logic(fast,spec=SPEC):
    files=list(c.combined(spec))
    if fast:
        need(spec.mult in (3,5),'Only three- and five-cycle cases qualified')
        for j,p in enumerate(files):
            if p.name=='acquisition.sv':files[j]=scratch(p,c.quick_limit(p.read_text()))
            if p.name=='frame_pwm.sv':files[j]=scratch(p,c.quick_scale(p.read_text(),spec.mult))
        files.append(c.DIGITS[spec.mult])
    return tuple(files)


@dataclass(frozen=True)
class Run:
    motor:str
    event:str='ok'
    request:float=0.
    speed:float=1.
    angle:float=19.
    frames:int=224
    offset:int=817
    event_frame:int=139
    refine:int=1

    @property
    def label(self):
        return f'{self.motor}_{self.event}_{self.request:g}_{self.speed:g}_x{self.refine}'

    @property
    def origin(self):return self.event_frame*1800+self.offset

    def line(self,spec=SPEC):
        need(self.event in EVENTS and self.frames>self.event_frame>=60,'Bad combined case')
        r=ranges.Rig(self.motor,delay=120 if self.event=='delay' else 0,steps=self.refine)
        d=r.params()
        coef=advance.coefficient(d['Kt'],d['volts'])
        initial=f'{self.label} {r.line(spec)} {self.angle} {self.frames} {coef} {self.origin} {self.event}\n'
        speed=self.speed*r.p['speed']
        def cmd(j):
            u=self.request*min(1.,max(0.,(j-8)/55.))
            w=speed*min(1.,max(0.,(j-27)/60.))
            return f'{u:.12g} {-u:.12g} {w:.12g}\n'
        return initial+''.join(cmd(j) for j in range(self.frames))

    def summary(self,row):
        name,*values=row.split()
        need(name==self.label and len(values)==len(KEYS),'Missing integration samples')
        v={k:int(s) if k in DIGITAL else float(s) for k,s in zip(KEYS,values,strict=True)}
        need(v['ticks']==1800*self.frames and v['seen']==3,'Both motors must start')
        def time(k):
            return '' if v[k]<0 else (v[k]-self.origin)/36.
        return rounded(dict(case=name,motor=self.motor,event=self.event,target_A=self.request,
                      start_tick=self.origin,speed_rad_s=self.speed*ranges.PROF[self.motor]['speed'],
                      off_a_us=time('down_a'),off_b_us=time('down_b'),
                      last_us=time('last_on') if v['live']&1==0 else '',
                      witness_us=time('alarm'),watchdog_us=time('window'),**v))


def cases():
    for m in ('P','arm','H'):
        for i in (ranges.TINY[m],ranges.PROF[m]['continuous'],ranges.PROF[m]['peak']):
            yield Run(m,request=i)
    yield Run('H',request=30.,speed=0.)
    for k in EVENTS[1:]:
        yield Run('H',k,request=0. if k in ('freeze','reverse') else 15.,
                  frames=294 if k=='expire' else 224)
    for k,request in [('ok',60.),('leads',15.),('pins',15.),('half',15.)]:
        yield Run('H',k,request=request,refine=4)
    yield Run('P','half',1.)
    yield Run('arm','half',5.)


def simulate(batch,fast,trace,spec):
    files=logic(fast,spec)
    label='combined_fast' if fast else 'combined_reference'
    trial=model.target('tools/integrated.cpp',extra=(*ranges.EXTRA,'plant/witness.hpp'),rtl=files)
    data=''.join(x.line(spec) for x in batch)
    exe=build.compile_top(label,trial)
    shutil.copyfile(HDL[-1],exe.parent/HDL[-1].name)
    raw=sp.check_output(['nice','-n','12',str(exe),str(trace)],input=data,text=True,
                        timeout=450,cwd=exe.parent,env=build.environment())
    rows=[a.summary(r) for a,r in zip(batch,raw.splitlines(),strict=True)]
    need(trace.stat().st_size==ROW*sum(d['ticks'] for d in rows),'Missing clock evidence')
    meta=dict(inputs=build.inputs(trial),tools=build.versions(),flags=trial.flags,
              profiles=digest(ranges.stage.PROFILES),stimulus=data_hash(data.encode()),
              responses=data_hash(raw.encode()),trace=digest(trace))
    print(label,len(rows),sum(d['ticks'] for d in rows),'ticks',meta['trace'],flush=True)
    return rows,meta


def compare(a,b):
    # A byte comparison also identifies the first mismatch, for diagnosis.
    with a.open('rb') as first,b.open('rb') as second:
        count=0
        while True:
            x,y=first.read(4000000),second.read(4000000)
            need(len(x)==len(y),'Trace length')
            if not x:return count//ROW
            if x!=y:
                k=next(i for i,(m,n) in enumerate(zip(x,y)) if m!=n)
                raise AssertionError(f'Changed actuator state at tick {(count+k)//ROW}, byte {k%ROW}')
            count+=len(x)


def validate(rows):
    expected=list(cases())
    need([r['case'] for r in rows]==[r.label for r in expected] and
         len(set(x.label for x in expected))==len(rows),'Incomplete campaign')
    for r,job in zip(rows,expected,strict=True):
        event=r['event']
        if event=='ok':
            need(r['live']==3 and r['down_a']==r['down_b']==-1,'Healthy interruption')
        if event=='ok' and job.speed==0.:
            need(abs(r['mean_end_a_A']-job.request)<.02 and
                 abs(r['mean_end_b_A']+job.request)<.02,'Static current operating point')
        if event=='common':
            need(r['live']==3 and r['mean_end_a_A']>1.8*r['target_A'],'Shared gain recheck')
        if event in ('stop','power','leads','pins','delay'):
            need(r['live']==0 and r['off_a_us']>=0 and r['off_b_us']>=0,'Shared shutdown')
        if event in ('half','repeat','lost','invert','freeze','reverse','expire'):
            need(r['live']==2 and r['off_a_us']>=0 and r['down_b']==-1,'Fault containment')
        if event=='expire':
            need(abs(r['down_a']-job.origin-(180000-job.offset))<=1,'Last fresh command plus 5 ms')
        if r['down_a']>=0:
            need(r['last_on']<=r['down_a']+3,'Reactivated unexpectedly')
        if event in ('freeze','reverse'):need(r['window']>=r['start_tick'],'Missing pulse stop')


def exercise(rate,record):
    spec=drive.Power('composite',rate)
    batch=list(cases())
    WORK.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=WORK,prefix='ticks-') as tmp:
        a,b=Path(tmp)/'original',Path(tmp)/'faster'
        rows,original=simulate(batch,False,a,spec)
        fast,optimized=simulate(batch,True,b,spec)
        matches=compare(a,b)
        need(rows==fast and original['responses']==optimized['responses'] and
             matches==sum(r['ticks'] for r in rows),'Different controller response')
    validate(rows)
    result=tab(rows)
    key='integrated' if rate==3 else 'integrated100'
    save(EVIDENCE/(key+'.csv'),result,record)
    save(EVIDENCE/(key+'.json'),canonical(dict(reference=original,optimized=optimized,
        ticks=matches,bytes_per_tick=ROW,report=data_hash(result.encode()))),record)


def verify(record=False):
    model.check_sources()
    for rate in (3,5):exercise(rate,record)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    verify(ap.parse_args().record)
