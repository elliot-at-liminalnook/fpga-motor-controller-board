"""Compare end-to-end time budgets for the switched, sensed Arm candidates."""
import argparse
from dataclasses import dataclass,replace
from statistics import fmean
import math
from . import frontend as f, phase, sensing, earlier, ranges, m4run, acquired, service
from .held import need,HERE,WORK,EVIDENCE,digest,canonical,data_hash
from .baseline import tab,save,rounded

EXTRA=tuple(dict.fromkeys((*f.EXTRA,*earlier.EXT,'m4/sampled.hpp')))


@dataclass(frozen=True)
class Trial:
    analog:f.Test
    event:str='ok'
    stamps:int=150
    counts:int=240
    acceleration:float=0.

    @property
    def stream(self):
        return earlier.Test(self.analog.run,True,self.event,self.stamps,self.counts,accel=self.acceleration)

    @property
    def name(self):return self.stream.name

    def line(self):
        x=self.stream
        need(self.event in earlier.DAMAGE+('ok','blocked')
             and 150<=self.stamps<=240 and 150<=self.counts<=240 and self.acceleration>=0.,
             'Unsupported stream')
        fields=self.analog.line().split()
        fields[0]=self.name
        return ' '.join(fields)+f' 1 {self.event} {self.stamps} {self.counts} {x.start} {self.acceleration}\n'

    def read(self,lines):
        trace=[]
        s=self.stream
        t=self.analog
        r=t.run
        row=s.read(lines,trace)
        ident,*summary=next(lines).split()
        need(ident==self.name,'Wrong sensor record')
        audit={k:float(v) if k.endswith('_A') else int(v) for k,v in zip(f.AUDIT,summary,strict=True)}
        need(audit['samples_total']==3*r.frames*r.n and audit['active_frames']==sum(x['active'] for x in trace),
             'Full window count')
        region=trace[-r.tail_n:]
        ideal=round(4200-r.shift-r.lag*.168)
        need(all(x['cut']==ideal for x in trace),'Sensing midpoint')
        limit={'P':.002,'arm':None,'H':.02}[r.motor]
        linear=(audit['sensor_peak_A']*t.gain+abs(t.offset)<t.primary_limit and
                audit['backup_peak_A']*t.other_gain+abs(t.other_offset)<
                (t.other_limit or f.HALL_LIMIT[r.motor]) and
                not (audit['beyond_primary'] or audit['beyond_other']))
        grade=('stop' if row['stop']>=0 else 'range' if not linear else
               'late' if row['spare_busy']<0 else 'unscored' if limit is None else
               'mean-in' if abs(row['error_A'])<=limit+.005*abs(r.request) else 'mean-out')
        # Current error is always measured on winding state, not the
        # register read by the processor.
        return rounded(dict(**row,**audit,carrier_kHz=20*r.carrier,groups=r.n,
              shift=r.shift,midpoint=ideal,last_conversion=s.last,demand=r.test,
              stamp_ticks=self.stamps,count_ticks=self.counts,seed=t.seed,grade=grade,
              observed_A=fmean(x['estimate'] for x in region),
              peak_settled_A=max(x['peak'] for x in region),
              wrong_direction=int(row['stop']<0 and r.request*row['mean_A']<0.),
              signal_nH=t.nH,correction=t.tune,offset_A=t.offset,backup_offset_A=t.other_offset,
              primary_ns=r.lag,other_ns=t.other_lag,shunt_ohm=t.R))

def execute(batch,tag='joined',main='joined.cpp',extra=EXTRA,recipe=('joined.py',)):
    need(len({x.name for x in batch})==len(batch),'Duplicate joined case')
    results=[]
    logs=[]
    with m4run.test_program(main,extra) as (wd,tool,info):
        info['reader']=acquired.compile_collector(wd,tool,'m4/assemble.c')
        costs={}
        for name in ('step','collect'):
            costs[name]=earlier.table(tool('objdump','-d',name+'.o'))
            (wd/(name+'.cost')).write_text(costs[name])
        for j in range(0,len(batch),48):
            group=batch[j:j+48]
            data=''.join(t.line() for t in group)
            (wd/'trials').write_text(data)
            text=tool('bash','-ec','exec ./simulation <trials')
            (WORK/f'{tag}-{j}.txt').write_text(text)
            it=iter(text.splitlines())
            for t in group:results.append(t.read(it))
            need(next(it,None) is None,'Extra trace')
            logs.append(dict(index=j,trials=len(group),stimulus=data_hash(data.encode()),
                             trajectory=data_hash(text.encode())))
            print(tag,len(results),sum(s['frames'] for s in results),'frames',flush=True)
            (WORK/f'{tag}.csv').write_text(tab(results))
    info.update(input_output=logs,timing={k:data_hash(v.encode()) for k,v in costs.items()},
         recipes={k:digest(HERE/k) for k in (*recipe,'earlier.py','frontend.py','sensing.py','quiet.py',
               'phase.py','m4run.py','m4drive.py','acquired.py','service.py','ranges.py','stage.py')},
         profiles=digest(ranges.stage.PROFILES))
    return results,info


def setup(m,c,delay,kind,speed,angle,tag,state='trimmed',seed=645851):
    name=f'{tag}_{c}_{delay}_{kind}_{speed}_{angle}_{state}'
    x=f.drive(m,name,c,kind,'spread' if delay=='spread' else 'middle',speed,angle)
    if delay!='spread':x=replace(x,shift=x.shift-4*delay)
    return sensing.configuration(x,'dual' if m=='P' else 'hall',state,seed=seed)


def trials():
    for m,c,d in [('P',3,'spread'),('arm',3,'spread'),('H',3,'spread'),('H',3,8),('H',5,9)]:
        for speed,angle in ((0.,7.),(.625,131.),(-1.,255.),(1.5,16.),(-2.,89.),(2.5,205.)):
            for k in ('zero','neg','pos','work'):
                t=setup(m,c,d,k,speed,angle,'holdout')
                yield Trial(t)
        if m=='H' and d=='spread':continue
        for error in ('initial','drift60'):
            for k in ('neg','pos','work'):
                for sp in (0.,1.):
                    yield Trial(setup(m,c,d,k,sp,38.,'bias',error))
        for k in ('zero','peak','work'):
            t=setup(m,c,d,k,1.,38.,'ramp')
            yield Trial(replace(t,run=replace(t.run,frames=3000,tail_n=400)),
                        acceleration=ranges.PROF[m]['accel'])
        t=setup(m,c,d,'work',1.,38.,'fault')
        t=replace(t,run=replace(t.run,origin=230,frames=680,tail_n=300))
        for event in (*earlier.DAMAGE,'blocked'):yield Trial(t,event)
        for failure in ('invert','half','common'):
            y=replace(t.run,test=failure,label=t.run.label+'_'+failure)
            yield Trial(replace(t,run=y))
        if m=='H':
            for speed in (2.,3.,4.):
                for k in ('zero','work'):
                    for order in (0,1):
                        u=setup(m,c,d,k,speed,45.,f'fast{order}')
                        if k=='work':u=replace(u,run=replace(u.run,request=15.))
                        yield Trial(u,stamps=240 if order else 150,counts=150 if order else 240)

def grouped(rows):
    for m,n in [('P',7),('arm',7),('H',7),('H',6),('H',10)]:
        for case in ('holdout','bias','ramp','fast','fault'):
            block=[r for r in rows if (r['motor'],r['groups'])==(m,n) and r['label'].startswith(case)]
            if not block:continue
            drive=[r for r in block if r['stop']==-1]
            small=[abs(r['error_A']) for r in drive if abs(r['command_A'])<=.05]
            def largest(v):return max(v) if v else ''
            yield rounded(dict(motor=m,N=n,case=case,tests=len(block),frames=sum(r['frames'] for r in block),
                   final_sample=block[0]['last_conversion'],cut=block[0]['midpoint'],
                   captured=max(r['max_records'] for r in block),spare=min(r['spare_busy'] for r in block),
                   late=sum(r['early_busy'] for r in block),late_if_serial=sum(r['late_busy'] for r in block),
                   stops=len(block)-len(drive),outside=sum(r['grade']=='range' for r in block),
                   misses=sum(r['grade']=='mean-out' for r in block),
                   backwards=sum(r['wrong_direction'] for r in block),
                   max_small_mA=1000*max(small) if small else '',
                   max_work_mA=largest([1000.*abs(r['error_A']) for r in drive if abs(r['command_A'])>.05]),
                   peak_A=max(r['peak_A'] for r in block)))

def verify(record=False):
    group=list(trials())
    results,info=execute(group)
    summary=list(grouped(results))
    print(tab(summary),flush=True)
    need(len(group)==244 and sum(r['frames'] for r in results)==156770,'Coverage changed')
    by={(r['motor'],r['N'],r['case']):r for r in summary}
    healthy=[r for r in results if not r['label'].startswith('fault')]
    need(len(healthy)==204 and sum(r['frames'] for r in healthy)==129570 and
         min(r['spare_busy'] for r in healthy)>500 and
         sum(r['late_busy'] for r in healthy)>30000 and
         not any(r['stop']>=0 or r['grade']=='range' for r in healthy),'Review schedule')
    need(by['H',7,'holdout']['backwards']>=2 and by['H',10,'fast']['max_small_mA']>300.
         and by['H',10,'fast']['misses']==4,'Review trigger failures')
    for m,n in [('H',6),('H',10),('P',7),('arm',7)]:
        need(by[m,n,'holdout']['misses']==0 and by[m,n,'bias']['misses']==0
             and by[m,n,'ramp']['misses']==0 and by[m,n,'fault']['stops']==9,
             'Review fitted schedules')
    for r,t in zip(results,group,strict=True):
        if not r['label'].startswith('fault'):continue
        if r['demand']=='common':
            need(r['stop']==-1 and r['mean_A']>1.90*r['command_A'],'Common mistake')
        else:
            need(r['stop']==t.analog.run.origin,'Missed first affected frame')
            if r['damage']=='blocked':
                need(r['inhibited'] and r['first_late']==r['stop'],'Late cutoff')
            elif r['damage']!='ok':need(r['last_stop']==32,'Encoder check')
            else:need(r['last_stop']==4,'Current check')
    tables={'joined':results,'joined-groups':summary}
    info.update(reports={k:data_hash(tab(v).encode()) for k,v in tables.items()})
    for name,rows in tables.items():
        save(EVIDENCE/(name+'.csv'),tab(rows),record)
    save(EVIDENCE/'joined.json',canonical(info),record)


if __name__=='__main__':
    args=argparse.ArgumentParser(description=__doc__)
    args.add_argument('--record',action='store_true')
    verify(args.parse_args().record)
