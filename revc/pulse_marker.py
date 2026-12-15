"""Detect old updates from the three commanded pulse widths in the switching plant."""
from contextlib import contextmanager
import argparse
from dataclasses import dataclass
import itertools
import math
import json
from . import loop_gain as lg,readhead as rh,guarded as g,exchange,sentry
from .held import HERE,EVIDENCE,WORK,digest,data_hash,need,canonical
from .variants import unique
from .baseline import rounded,save,tab


PATTERN=(0,1,2,0,1,3,0,2,1,3,2,0,3,1,2,3)
FIELDS=(*rh.FIELDS,*'interval sequence_id valid low0 low1 low2 bad discrepancy watch_busy watch_extra'.split())


def emitted(body,early=False):
    body=unique(body,'    if(hi-lo>.84f) scale=.84f/(hi-lo);','''    // Reserve nine ticks of common duty adjustment at either rail.
    const float span=.84f-18.f/(float)s->half;
    if(hi-lo>span) scale=span/(hi-lo);''')
    body=unique(body,'    float center=.5f*(hi+lo);','''    // A small common shift changes all three widths together.
    unsigned tag=(0xe72d8d24u>>(2u*(in->sequence&15u)))&3u;
    float code=(6.f*(float)tag-9.f)/(float)s->half;
    float center=.5f*(hi+lo);''')
    if early:
        # Retain the faulty order for saturated-command regression only.
        return unique(body,'float center=.5f*(hi+lo);','float center=.5f*(hi+lo)-code;')
    # Applying the offset before limiting attenuates the marker exactly
    # when the commanded voltage is clipped. Shift after scaling instead.
    for axis in 'xyz':
        term='('+axis+'-center)*scale'
        body=unique(body,term+';',term+'+code;')
    return body


def fixture(base):
    files=dict(base)
    host=unique(files['live.cpp'],'    unsigned elapsed=0;', '    unsigned elapsed=0;\n    int observe[10]{};')
    files['live.cpp']=host
    body=unique(files['area.cpp'],'#include "live.cpp"','#include "live.cpp"\n#include "../m0/edge_clock.hpp"')
    body=unique(body,'    rig.motor.p.check();','''    rig.motor.p.check();
    PulseExperiment line;
    line.setup(rig);''')
    body=unique(body,'        auto events=rig.schedule();','''        if(rig.active)line.insert(c,unsigned(j));
        auto events=rig.schedule();
        line.capture(rig,unsigned(j),events);''')
    files['area.cpp']=body
    front=unique(files['read_fixture.cpp'],'        packet.sequence=in.sequence;',
        '        if(c.ctrl.observe[6])in.ready=0;\n        packet.sequence=in.sequence;')
    front=unique(front,'<<answer.data.warning<<"\\n";',
        '<<answer.data.warning;\n        for(auto v:c.ctrl.observe)std::cout<<" "<<v;\n        std::cout<<"\\n";')
    files['read_fixture.cpp']=front
    files['step.c']=emitted(files['step.c'])
    return files


@contextmanager
def build():
    with lg.experiment() as (wd,tool,info):
        (wd/'m0').mkdir(exist_ok=True)
        for k in ('processor.hpp','watch.c','edge_clock.hpp','verify_pulse.c'):
            f='m0/'+k
            (wd/f).write_bytes((HERE/f).read_bytes())
            info['sources'][f]=digest(wd/f)
        files=fixture({k:(wd/'m4'/k).read_text() for k in ('live.cpp','step.c','area.cpp','read_fixture.cpp')})
        paths={}
        for k,v in files.items():
            path=wd/'m4'/k
            path.write_text(v)
            paths[k]=digest(path)
        info['marker_changes']=paths
        info['marked_controller']=exchange.single(wd,tool,'step','m4/step.c','current_step',g.m4run.THUMB)
        (wd/'function.text').write_bytes((wd/'step.text').read_bytes())
        info['capture_monitor']=exchange.single(wd,tool,'width','m0/verify_pulse.c','verify_pulse',sentry.M0)
        info['before_marker']=info.pop('code_hash')
        info['code_hash']=digest(wd/'function.text')
        info['marked_decoder']=g.compile_check(wd,tool)
        need(info['decoder']['text']==info['marked_decoder']['text'],'Changed motion program')
        tool(*g.m4run.CXX,'m4/read_fixture.cpp','-l:libunicorn.so.2','-o','simulation')
        yield wd,tool,info


@dataclass(frozen=True)
class Schedule(lg.Trial):
    delay:int=0
    mask:int=7
    start:int=1200
    duration:int=0
    interval:float=3866.666667
    phase:float=.23
    fault:str='ok'

    @property
    def tag(self):
        return f'p{self.delay}_{self.mask}_{self.start}_{self.duration}_{self.interval:g}_{self.phase:g}_{self.fault}_'+super().tag

    def line(self):
        need(self.division==16 and self.mask in range(1,8) and 0<=self.delay<=16 and
             64<=self.start<3000 and 0<=self.duration<=2000 and 3733.<=self.interval<=4001.
             and 0<=self.phase<1. and self.fault in ('ok','missing','swap','skip','offset'),'Bad pulse study')
        params=self.delay,self.mask,self.start,self.duration,self.interval,self.phase,self.fault
        return super().line().rstrip()+' '+' '.join(map(str,params))+'\n'


def verdict(period,position,valid,low):
    if not (3733<=period<=4001 and 0<=position<16 and valid==7 and len(low)==3 and
            all(0<x<1335 for x in low)):return 1,0
    offset=6*PATTERN[position]-9
    expected=2*(1400-10)-4*offset
    diff=(max(low)+min(low))*8400-period*expected
    return (0 if abs(diff)<=4.5*8400 else 2),diff


def interval_clocks(period,offset,k):
    step=round(1.e6*period)
    base=round(1.e6*offset)
    return (base+k*step)//1000000-(base+(k-1)*step)//1000000


def evaluate(j,data):
    before=rh.evaluate(j.source,data)
    for k,y in enumerate(data):
        if y['active']:
            p,identity=int(y['interval']),int(y['sequence_id'])
            need(identity==(k+int(j.fault=='skip' and k>=j.start))%16 and
                 p==interval_clocks(j.interval,j.phase,k),'Epoch pilot')
            decision=verdict(p,identity,y['valid'],[int(y['low'+str(i)]) for i in range(3)])
            need(decision==(y['bad'],y['discrepancy']),'Wrong pulse verdict')
        else:need(not y['bad'] and not y['watch_busy'],'Watch on absent pulses')
    k=next((i for i,y in enumerate(data) if y['bad']),-1)
    if k>=0:need(k==before['stop'] and not any(z['active'] for z in data[k+1:]),'Decision not applied')
    altered=bool(j.delay or j.fault!='ok')
    end=j.start if altered else 3200
    clean=data[:end]
    label=('early' if k>=0 and k<j.start else 'caught' if k>=0 else 'escaped') if altered else (
        'ran' if k<0 and before['stop']<0 else 'inhibit')
    result=dict(tag=j.tag,case=j.source.name,command=j.source.demand,speed=j.source.speed,
        setting=j.factor,mask=j.mask,delay=j.delay,start=j.start,duration=j.duration,
        interval=j.interval,phase=j.phase,fault=j.fault,skew=j.skew,scatter=j.scatter,status=label,
        first=k,reaction_us=50*(k+1-j.start) if k>=j.start else '',stop=before['stop'],trip=before['trip'],
        actual_peak_A=before['phase_A'],mean_peak_A=before['peak_A'],
        max1ms_A=before['highest_average_A'],missed=before['missed_windows'],
        first5ms_A=before['peak_after_A'],final_A=before['final_A'],
        clean_gap=max(abs(y['discrepancy']) for y in clean)/8400.,
        watch_busy=max(x['watch_busy'] for x in data),watch_extra=max(x['watch_extra'] for x in data),
        drive_clocks=before['max_current'],drive_margin=before['margin_64'])
    return rounded(result)


def run(jobs,tag):
    rows=[]
    head=g.ar.grids(g.ar.hm.read_checked(),{'warm'})
    script=''
    path=WORK/(tag+'-trace.txt')
    with build() as (wd,tool,meta),path.open('w') as f:
        for pos in range(0,len(jobs),4):
            group=jobs[pos:pos+4]
            raw,inputs=rh.block(wd,tool,head,group)
            f.write(raw)
            script+=inputs
            it=iter(raw.splitlines())
            for s in group:
                frames=[]
                for i in range(3200):
                    name,*values=next(it).split()
                    y=dict(zip(FIELDS,map(float,values),strict=True))
                    need(name==s.trial.run.name and y['frame']==i and
                        all(math.isfinite(q) for q in y.values()),'Invalid capture')
                    frames.append(y)
                z=evaluate(s,frames)
                print(len(rows)+1,s.source.name,z['status'],z['first'],z['clean_gap'],z['max1ms_A'],
                      z['missed'],z['watch_busy'],flush=True)
                rows.append(z)
            need(next(it,None) is None,'Unhandled timer result')
            (WORK/(tag+'.csv')).write_text(tab(rows))
    meta.update(stimulus=data_hash(script.encode()),curve=data_hash(head.encode()),trace=digest(path))
    return rows,meta


def trials():
    for n in (6,7):
        for v in (0.,.4,6.,12.,24.):
            for q in (0.,.05,-.05,30.,-30.,60.):
                name=f'speed{v:g}_request{q:g}_s{n}'
                yield Schedule(rh.Test(name,channels=n,speed=v,demand=q),16,factor=.52)
    for p in (3733.01,3866.666667,4000.99):
        for phase in (.02,.51,.98):
            for s,d in ((0.,0.),(-3.,3.),(3.,3.)):
                yield Schedule(rh.Test('noisy',speed=6.,demand=.05),16,s,d,factor=.52,
                               interval=p,phase=phase)
    for delay in range(1,17):
        for start in (1200,1207):
            yield Schedule(rh.Test(f'stale{delay}',speed=6.,demand=.05),16,factor=.52,
                           start=start,delay=delay)
    for mask in range(1,7):
        for duration in (0,1):
            for speed in (0.,6.):
                yield Schedule(rh.Test(f'partial{speed:g}',speed=speed,demand=.05),
                               16,factor=.52,mask=mask,delay=1,duration=duration)
    for fault in ('missing','skip','swap','offset'):
        yield Schedule(rh.Test(f'fault_{fault}',demand=.05),16,factor=.52,fault=fault,mask=1)
    for delay in (0,1,2,16):
        yield Schedule(rh.Test('half',speed=0.,demand=.05),16,factor=.52,
                         plant=lg.Variation(inductance=.5),delay=delay)


def verify(record=False):
    tests=list(trials())
    need(len({s.tag for s in tests})==len(tests)==151,'Coverage')
    data,meta=run(tests,'pulse-marker')
    ref=json.loads((EVIDENCE/'loop-gain.json').read_text())
    need(meta['before_marker']==ref['code_hash'],'Different pulse controller')
    for r in data:
        if r['delay'] and r['delay']<16 and r['mask']==7:
            need(r['status']=='caught' and 0<r['reaction_us']<=(50 if r['delay']<=2 else 150),
                 'Missed delayed word')
        if not r['delay'] and r['fault']=='ok':need(r['status']=='ran','Nuisance')
        if r['delay']==16 or r['fault']=='swap':need(r['status']=='escaped','Lost blind spot')
    meta.update(sources={k:digest(HERE/k) for k in ('pulse_marker.py','subpulse.py','loop_gain.py',
        'readhead.py','evidence/loop-gain.json')},table=data_hash(tab(data).encode()))
    save(EVIDENCE/'pulse-marker.csv',tab(data),record)
    save(EVIDENCE/'pulse-marker.json',canonical(meta),record)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    verify(ap.parse_args().record)
