"""Replay the original slow-speed failure and the revised capture interface."""
from dataclasses import dataclass
from statistics import fmean
import argparse
import math
from .arm_tools import THUMB
from . import m4run,m4drive,delivery,ranges
from .held import EVIDENCE,WORK,HERE,need,digest,canonical,data_hash
from .baseline import save,rounded,tab

EXTRA=(*m4drive.BASE,'m4/live.cpp','m4/edges.h','m4/collector.hpp','m4/collect.c','plant/dynamometer.hpp','plant/trim.hpp',*delivery.FILES)
FIELDS='frame q_A high_A fault active period age transitions state instructions service'.split()


def compile_collector(wd,tool,source='m4/collect.c'):
    need(source in ('m4/collect.c','m4/assemble.c'),'Unexpected capture program')
    tool(*THUMB,source,'-o','collect.o')
    syms=tool('nm','-S','collect.o').split()
    need(syms[0]=='00000000' and syms[2:]==['T','receive'],'Unexpected capture references '+str(syms))
    rel=tool('objdump','-r','-j','.text','collect.o')
    need('R_ARM_' not in rel,'Capture needs relocation')
    tool('objcopy','-j','.text','-O','binary','collect.o','collect.text')
    code=wd/'collect.text'
    need(int(syms[1],16)==code.stat().st_size,'Unexpected capture literals')
    return dict(code_hash=digest(code),function_bytes=code.stat().st_size,
                assembly=data_hash(tool('objdump','-d','collect.o').encode()))


def program(stimulus):
    with m4run.test_program('dyno.cpp',EXTRA) as (wd,tool,info):
        info['capture']=compile_collector(wd,tool)
        (wd/'exercise.txt').write_text(stimulus)
        output=tool('bash','-ec','exec ./simulation <exercise.txt')
    info.update(stimulus=data_hash(stimulus.encode()),raw=data_hash(output.encode()),
                scripts={f:digest(HERE/f) for f in ('m4run.py','m4drive.py','acquired.py')},
                profiles=digest(ranges.stage.PROFILES))
    return output,info


@dataclass(frozen=True)
class Stream:
    motor:str='H'
    speed:float=.1
    new:bool=True
    damage:str='ok'
    current:float=0.
    frames:int=660

    @property
    def name(self):
        return f'{self.motor}_{self.speed:g}_{int(self.new)}_{self.damage}_{self.current:g}'

    def line(self):
        event=self.damage if self.damage in ('freeze','reversal') else 'ok'
        trial=m4drive.Run(self.motor,self.name,self.current,self.speed,event,n=7,shift=1680,feed=2,
                          frames=self.frames,origin=180)
        return f'{self.name} {int(self.new)} 0 {self.damage} '+trial.line().split(' ',1)[1]

    def read(self,data):
        rows=[]
        for k in range(self.frames):
            name,*values=next(data).split()
            row=dict(zip(FIELDS,map(float,values),strict=True))
            need(name==self.name and row['frame']==k and all(map(math.isfinite,row.values())),
                 'Missing measurement '+self.name)
            rows.append(row)
        stop=next((i for i,r in enumerate(rows) if r['fault']),-1)
        changed=next((i for i,r in enumerate(rows) if r['state']>=4),-1)
        if stop>=0:
            need(all(not r['active'] for r in rows[stop+1:]),'Processor restart')
        acceptable=[r for r in rows if r['state']==3]
        service=max(int(r['service']) for r in rows)
        total=max(int(r['service']+r['instructions']) for r in rows)
        need(service>0 and total>service,'Unexecuted acquisition')
        return rounded(dict(case=self.name,motor=self.motor,rate_rad_s=self.speed,revised=int(self.new),
           fault=self.damage,target_A=self.current,stop=stop,flags=int(rows[-1]['fault']),
           invalid=changed,reason=int(rows[-1]['state']),slow=sum(r['state']==2 for r in rows),
           peak_A=max(r['high_A'] for r in rows),tail_q_A=fmean(r['q_A'] for r in rows[-120:]),
           maximum_records=int(max(r['transitions'] for r in rows)),
           latest_period=int(acceptable[-1]['period']) if acceptable else '',
           correction_frames=len(acceptable),max_instructions=int(max(r['instructions'] for r in rows)),
           max_service=service,max_sequential=total,cycles_per_instruction=(2228-300)/total))


def trials():
    for m in ('P','arm','H'):
        for v in (0.,.05,.1,.15,.16,-.1,.25,ranges.PROF[m]['speed']):
            for revised in (False,True):yield Stream(m,v,revised)
        for f in ('freeze','reversal','wrap'):
            yield Stream(m,ranges.PROF[m]['speed'],True,f)
        yield Stream(m,.10,True,'wrap',.5*ranges.PROF[m]['continuous'])
        yield Stream(m,.10,False,'wrap',.5*ranges.PROF[m]['continuous'])
    for fault in ('time','direction','fifo','omitted','missing'):
        yield Stream('H',12.,True,fault)


def verify(record=False):
    cases=list(trials())
    raw,info=program(''.join(c.line() for c in cases))
    data=iter(raw.splitlines())
    rows=[c.read(data) for c in cases]
    need(next(data,None) is None and len(rows)==68,'Speed coverage')
    (WORK/'acquired.csv').write_text(tab(rows))
    for r in rows:
        if r['rate_rad_s']==.1 or r['fault'] not in ('ok','wrap'):print(*r.values(),flush=True)
    for r in rows:
        moving=r['rate_rad_s']
        if r['fault'] in ('ok','wrap'):
            near=0.<abs(moving)<math.tau*4/(4096*ranges.PROF[r['motor']]['gear']*.005)
            if near:
                need(r['slow']>0,'No slow history')
                need(r['flags']==(0 if r['revised'] else 32),'Review slow motion '+r['case'])
            else:need(not r['flags'],'Review constant motion '+r['case'])
        if r['fault'] in ('time','direction','fifo','omitted','missing'):
            need(r['stop']==180 and r['flags']==32 and r['invalid']==180,
                 'Missed capture failure '+r['case'])
    need(any(r['fault']=='freeze' and r['motor']=='H' and r['flags']==32 for r in rows),
         'Missing fast loss')
    need(any(r['fault']=='freeze' and r['motor']=='P' and not r['flags'] for r in rows),
         'Slow escape changed')
    report=tab(rows)
    info.update(report=data_hash(report.encode()),frames=sum(c.frames for c in cases))
    save(EVIDENCE/'acquired.csv',report,record)
    save(EVIDENCE/'acquired.json',canonical(info),record)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    verify(ap.parse_args().record)
