"""Move paired capture to the center of the sampling window in a running drive."""
from dataclasses import dataclass,replace
from statistics import fmean,pstdev
import argparse
import math
from . import m4run,m4drive,acquired,service,ranges
from .held import need,HERE,WORK,EVIDENCE,canonical,digest,data_hash
from .baseline import tab,save,rounded

EXT=(*m4drive.BASE,'m4/live.cpp','m4/stream.hpp','m4/trace_cost.hpp','m4/edges.h','m4/pairing.h',
     'm4/collector.hpp','m4/assemble.c')
COLUMNS=('frame q peak estimate stop active inhibit direct paired period age records different uncertain '
         'check state cut capture_n capture_usual capture_busy control_n control_usual control_busy '
         'stall kill target').split()
DAMAGE=('invalid','counter','separate','stamp','direction','outside')


def table(text):
    return ''.join(f'{pc} {op.length} {op.memory} {op.extra} {op.refills} {int(op.branch)} {int(op.floating)}\n'
                   for pc,op in service.assembly(text).items())


def run(cases):
    stimulus=''.join(c.line() for c in cases)
    with m4run.test_program('earlier.cpp',EXT) as (wd,tool,info):
        info['reader']=acquired.compile_collector(wd,tool,'m4/assemble.c')
        costs={}
        for name in ('step','collect'):
            costs[name]=table(tool('objdump','-d',name+'.o'))
            (wd/(name+'.cost')).write_text(costs[name])
        (wd/'motions').write_text(stimulus)
        text=tool('bash','-ec','exec ./simulation <motions')
    info.update(stimulus=data_hash(stimulus.encode()),raw=data_hash(text.encode()),
                timing={k:data_hash(v.encode()) for k,v in costs.items()},
                recipes={k:digest(HERE/k) for k in ('earlier.py','acquired.py','m4run.py','m4drive.py','service.py')},
                profiles=digest(ranges.stage.PROFILES))
    (WORK/'earlier-trace.txt').write_text(text)
    lines=iter(text.splitlines())
    results=[]
    for c in cases:results.append(c.read(lines))
    need(next(lines,None) is None,'Extra trace')
    return results,info,text


def margin(cut,service_ticks,current,stall=0,last=service.LAST):
    # The current calculation must await both completed transfers.
    capture=cut+service.COST_START+service_ticks
    converted=last+service.COST_START
    return 8400-service.RESERVED-max(capture,converted)-current-stall


@dataclass(frozen=True)
class Test:
    run:m4drive.Run
    earlier:bool=True
    event:str='ok'
    stamps:int=205
    counts:int=180
    start:int=0xffffc020
    accel:float=0.

    @property
    def name(self):
        return self.run.name+('_early' if self.earlier else '_ideal')+'_'+self.event

    def line(self):
        need(self.stamps in range(150,241) and self.counts in range(150,241)
             and self.event in DAMAGE+('ok','blocked')
             and self.run.feed==2 and self.run.n==7 and self.run.shift==1680,
             'Inconsistent stream')
        primary=replace(self.run,label=self.name[len(self.run.motor)+1:]).line().strip()
        return f'{primary} {int(self.earlier)} {self.event} {self.stamps} {self.counts} {self.start} {self.accel}\n'

    @property
    def last(self):
        # Convert the independently computed post-conversion clock budget
        # back to the instant at which the final sample left tracking.
        return m4drive.TICKS-self.run.slack-13*4

    def read(self,data,retain=None):
        t=self.run
        last=self.last
        rows=[]
        for k in range(t.frames):
            name,*values=next(data).split()
            r=dict(zip(COLUMNS,map(float,values),strict=True))
            need(name==self.name and r['frame']==k and all(map(math.isfinite,r.values())),
                 'Sequence changed')
            for cost in ('usual','busy'):
                s=r['capture_'+cost]
                u=r['control_'+cost]
                need(s>=r['capture_n']>0 and u>=r['control_n']>0,'Trace cost')
                r['spare_'+cost]=margin(r['cut'],s,u,r['stall'],last)
                r['late_'+cost]=margin(last,s,u,r['stall'],last)
            need(not r['kill'] or r['spare_busy']<0,'Deadline inconsistency')
            diff=abs(math.remainder(r['direct']-r['paired'],65536.))
            r['difference']=0 if r['state']>=4 else diff/112.
            if not (t.test=='freeze' and k>=t.origin):
                need(r['difference']<=1.,'Position disagrees beyond capture clock '+self.name+' '+str(k))
            rows.append(r)
        if retain is not None:retain.extend(rows)
        def first(check):return next((i for i,r in enumerate(rows) if check(r)),-1)
        stop=first(lambda r:r['stop'] or r['inhibit'])
        if stop>=0:need(not any(r['active'] for r in rows[stop+1:]),'Resumed after fault')
        def maxv(key):return int(max(r[key] for r in rows))
        def minv(key):return int(min(r[key] for r in rows))
        def bad(key):return sum(r[key]<0 for r in rows)
        sub=rows[-t.tail_n:]
        q=[r['q'] for r in sub]
        avg=fmean(q)
        return rounded(dict(case=self.name,motor=t.motor,mode='earlier' if self.earlier else 'ideal',
            label=t.label,damage=self.event,command_A=t.request,speed_rad_s=t.speed,
            frames=t.frames,ramp_rad_s2=self.accel if self.accel else abs(t.speed)/.003,stop=stop,last_stop=int(rows[-1]['stop']),inhibited=int(rows[-1]['inhibit']),
            state=int(rows[-1]['state']),first_invalid=first(lambda r:r['state']>=4),
            first_late=first(lambda r:r['kill']),mean_A=avg,error_A=avg-sub[-1]['target']/1e6,
            ripple_A=pstdev(q),peak_A=max(r['peak'] for r in rows),
            worst_error_A=max(abs(r['q']-r['target']/1e6) for r in rows),
            max_after_A=max(r['peak'] for r in rows[t.origin:]),
            different=sum(int(r['different']) for r in rows),bracket=sum(int(r['uncertain']) for r in rows),
            count_change=sum(r['difference']>0. for r in rows),max_records=maxv('records'),
            peak_capture=maxv('capture_usual'),peak_current=maxv('control_usual'),
            peak_capture_busy=maxv('capture_busy'),peak_current_busy=maxv('control_busy'),
            spare=minv('spare_usual'),spare_busy=minv('spare_busy'),late_spare=minv('late_usual'),
            late_spare_busy=minv('late_busy'),early_miss=bad('spare_usual'),early_busy=bad('spare_busy'),
            late_miss=bad('late_usual'),late_busy=bad('late_busy')))


def cases():
    for m in ('P','arm','H'):
        p=ranges.PROF[m]
        v=p['speed']
        t=m4drive.Run(m,'normal',p['continuous'],v,n=7,feed=2,shift=1680,
                      frames=660,tail_n=300,origin=180)
        for kind,demand,velocity,test in (
             ('normal',t.request,v,'ok'),('opposite',-t.request,-v,'ok'),
             ('small',ranges.TINY[m],v,'ok'),('still',ranges.TINY[m],0.,'ok'),
             ('slow',0.,.1,'ok'),('reverse',0.,v,'reversal'),
             ('flip',t.request,v,'flip'),('freeze',0.,v,'freeze')):
            c=replace(t,label=kind,request=demand,speed=velocity,test=test)
            for early in (False,True):yield Test(c,early)
        yield Test(replace(t,label='blocked'),True,'blocked')
        # The profile's imposed acceleration is a separate boundary
        # condition. It is not the acceleration achievable under this load.
        for early in (False,True):
            c=replace(t,label='profile',frames=3000,request=0.)
            yield Test(c,early,accel=float(p['accel']))
    for f in DAMAGE:yield Test(t,True,f)
    for v in (6.,12.,24.,36.,48.):
        for order in (False,True):
            c=replace(t,label=f'fast{int(v)}_{int(order)}',speed=v,angle=38.,request=0.)
            yield Test(c,True,'ok',150 if order else 240,240 if order else 150)
    for v in (24.,36.,48.):
        c=replace(t,label=f'loaded{int(v)}',speed=v,request=15.,angle=45.)
        for early in (False,True):yield Test(c,early)


def compare(rows):
    before={(r['motor'],r['label']):r for r in rows if r['mode']=='ideal'}
    for r in rows:
        key=r['motor'],r['label']
        if r['damage']!='ok' or r['mode']!='earlier' or key not in before:continue
        a=before[key]
        yield rounded(dict(case='_'.join(key),motor=r['motor'],ramp_rad_s2=r['ramp_rad_s2'],
                   target_A=r['command_A'],ideal_last_A=a['mean_A'],earlier_last_A=r['mean_A'],
                   change_mA=1000.*(r['mean_A']-a['mean_A']),ideal_max_A=a['peak_A'],
                   earlier_max_A=r['peak_A'],old_fault=a['stop'],early_fault=r['stop'],
                   busy_left=r['spare_busy'],late_left=r['late_spare_busy']))


def verify(record=False):
    group=list(cases())
    rows,info,_=run(group)
    summary=list(compare(rows))
    print(tab(summary),flush=True)
    need(len(rows)==79 and len(summary)==30,'Earlier timing trial count')
    for r,c in zip(rows,group,strict=True):
        if not c.earlier:continue
        expected=c.run.origin
        if c.event in DAMAGE:
            need(r['stop']==expected==r['first_invalid'] and r['last_stop']==32,'Capture was missed')
        elif c.event=='blocked':
            need(r['first_late']==expected==r['stop'] and r['inhibited'],'Deadline gate missed')
        elif c.run.test=='freeze':
            need(r['last_stop']==(0 if c.run.motor=='P' else 32),'Revisit common sensor freeze')
        else:
            need(r['stop']==-1 and r['spare_busy']>0,'Scheduling issue '+c.name)
            if c.run.label in ('normal','small','opposite','still','loaded24','profile'):
                tol={'P':.002,'arm':.01,'H':.020}[r['motor']]+.005*abs(r['command_A'])
                need(abs(r['error_A'])<tol,'Review mean error '+c.name)
    healthy=[r for r in rows if r['damage']=='ok' and r['mode']=='earlier' and r['stop']==-1]
    need(any(r['late_miss']>500 for r in healthy) and
         sum(r['different'] for r in healthy)>100 and sum(r['bracket'] for r in healthy)>100,
         'Late paths or head races absent')
    info.update(fast_clocks=8400,adc_latch=service.LAST,reserve=service.RESERVED,
         service_delay=service.COST_START,ticks_per_us=168,frames=sum(c.run.frames for c in group),
         totals={k:sum(r[k] for r in healthy) for k in ('frames','late_miss','early_miss','late_busy',
                                                        'early_busy','different','bracket','count_change')},
         report=data_hash(tab(rows).encode()),matched=data_hash(tab(summary).encode()))
    print(info['totals'],flush=True)
    save(EVIDENCE/'earlier.csv',tab(rows),record)
    save(EVIDENCE/'earlier-matched.csv',tab(summary),record)
    save(EVIDENCE/'earlier.json',canonical(info),record)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    verify(ap.parse_args().record)
