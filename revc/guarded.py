"""Compare processor-side angle validity checks during a moving joint trial."""
import argparse
import json
import math
from dataclasses import dataclass,replace
from . import accel as ac,earlier,acquired,arearun as ar,m4run,service
from .held import WORK,EVIDENCE,HERE,digest,canonical,data_hash,need
from .baseline import rounded,tab,save

FIELDS=('frame q high stop trip active input angle coarse seq stamp good veto movement change separate '
        'g_ins g_clock g_busy c_ins c_clock c_busy enabled velocity request').split()
WITH=(*ac.LOAD,'m4/angle_guard.c','m4/angle_guard.h','m4/trace_cost.hpp')
EVENTS=('ok','freeze','direction','step','drift','reference','reverse','impulse','startup',
        'both_frozen','common_start','sequence','clock','stale','other_invalid')


@dataclass(frozen=True)
class Trial:
    label:str
    fault:str='ok'
    speed:float=6.
    mode:int=3
    enforce:bool=True
    strength:int=0
    offset:float=38.
    skew_us:float=0.
    jitter_us:float=0.
    other_rad:float=0.
    harmonic:float=0.
    eccentric:float=0.
    bits:int=16
    pipeline:int=0
    aligned:bool=True
    n:int=6
    steps:int=1
    demand:float=0.

    @property
    def job(self):
        e=ac.Encoder('angle',self.bits,self.pipeline,1,self.eccentric,self.harmonic)
        error=self.fault if self.fault in ('freeze','direction') else 'ok'
        return ac.Joint(e,self.speed,self.label,n=self.n,fault=error,angle=self.offset,steps=self.steps)

    @property
    def run(self):return replace(self.job.run,request=self.demand)

    def code(self):
        need(self.fault in EVENTS and self.mode in (1,2,3),'Unknown angle test')
        need((self.fault in ('step','drift','impulse','startup','common_start'))==bool(self.strength),
             'Missing deviation')
        tail=[self.mode,int(self.enforce),self.fault,self.skew_us,self.other_rad,self.jitter_us,
              self.strength,int(self.aligned)]
        base=self.job.code()
        prefix=self.job.run.line().rstrip()
        need(base.startswith(prefix+' '),'Input packet')
        return self.run.line().rstrip()+base[len(prefix):].rstrip()+' '+' '.join(map(str,tail))+'\n'

    def origin(self):return 0 if self.fault in ('startup','common_start') else self.job.run.origin


def trials():
    # The original motion trials, including intentional bypasses.
    for k in ('ok','direction','freeze'):
        yield Trial('bypass_'+k,k,enforce=False)
    for tag,speed in [('slow',.4),('mid',3.),('heavy',6.),('negative',-6.),('stress',24.)]:
        for mode in (1,2,3):
            yield Trial(f'{tag}_m{mode}',speed=speed,mode=mode)
    for n in (6,7):
        yield Trial(f'other_{n}',n=n,offset=217.)
        yield Trial(f'dense_{n}',n=n,steps=4)
    for tag,rate in [('fast',6.),('slow',.4)]:
        for f in ('direction','freeze','reference','both_frozen','reverse'):
            for mode in (1,2,3):
                yield Trial(f'{tag}_{f}_{mode}',f,speed=rate,mode=mode)
    for f in ('clock','sequence','stale','other_invalid'):
        yield Trial(f,f)
    for f,error in (('impulse',50),('impulse',65),('step',64),('step',128),
                    ('step',256),('drift',1),('drift',-4),('startup',8192),('common_start',8192)):
        yield Trial(f'{f}_v{error}',f,strength=error)
    for tag,r in (('slow',.4),('normal',6.),('fast',24.)):
        for j in (1.,2.,5.):
            yield Trial(f'{tag}_j{int(j)}',speed=r,jitter_us=j)
        for skew in (1.,25.,50.):
            yield Trial(f'{tag}_s{int(skew)}',speed=r,skew_us=skew)
        for policy in (True,False):
            yield Trial(f'{tag}_delay_{int(policy)}',speed=r,pipeline=1,aligned=policy)
        yield Trial(f'{tag}_harmonic',speed=r,eccentric=.005,harmonic=.0005)
        yield Trial(f'{tag}_offset',speed=r,other_rad=.003)
        yield Trial(f'{tag}_small',speed=r,other_rad=.0015,skew_us=1.,jitter_us=.3,harmonic=.0003)
    for k in ('ok','freeze','direction'):
        yield Trial('fine_'+k,k,bits=18,n=7)
    for f in ('ok','startup','common_start'):
        for mode in (1,2,3):
            yield Trial(f'loaded_{f}_{mode}',f,mode=mode,speed=0.,demand=15.,
                  strength=32768 if f!='ok' else 0)
    for f in ('direction','freeze','reference','reverse','both_frozen'):
        yield Trial('working_'+f,f,demand=30.)


def compile_check(wd,tool):
    tool(*acquired.THUMB,'m4/angle_guard.c','-o','guard.o')
    symbols=tool('nm','-S','guard.o').split()
    need(symbols[0]=='00000000' and symbols[2:]==['T','check_position'],'Unexpected angle symbol')
    need('R_ARM_' not in tool('objdump','-r','-j','.text','guard.o'),'Guard needs relocation')
    tool('objcopy','-j','.text','-O','binary','guard.o','guard.text')
    path=wd/'guard.text'
    need(int(symbols[1],16)==path.stat().st_size,'Unexpected position literals')
    costs={}
    for name in ('guard','step'):
        body=tool('objdump','-d',name+'.o')
        target=wd/(name+'.cost')
        target.write_text(earlier.table(body))
        costs[name]=dict(assembly=data_hash(body.encode()),cost=digest(target))
    return dict(text=digest(path),bytes=path.stat().st_size,timing=costs)

def signed(value):
    x=value%65536
    if x>=32768:x-=65536
    return x


def independent(records,policy):
    """Check the observed fields directly against adjacent samples."""
    flag=0
    for k,r in enumerate(records):
        delta=gap=change=0
        if not flag:
            if (r['good']!=(3 if policy&2 else 1) or not 0<=r['angle']<=65535
                    or (policy&2 and not 0<=r['coarse']<4096)):flag=1
            elif k and ((r['seq']-records[k-1]['seq'])%2**32!=1 or
                    (r['stamp']-records[k-1]['stamp'])%2**32!=8400):flag=2
            else:
                if policy&1 and k:
                    delta=signed(r['angle']-records[k-1]['angle'])
                    if abs(delta)>1536:flag+=4
                    if k>=2:
                        change=delta-signed(records[k-1]['angle']-records[k-2]['angle'])
                        if abs(change)>64:flag+=8
                if policy&2:
                    gap=signed(r['angle']-(r['coarse']*7%4096)*16)
                    if abs(gap)>256:flag+=16
        yield flag,delta,change,gap


def deadline(r,t,delay_us):
    # Allow a check to run before the final sample is available.
    # The emulator executes functions sequentially. The scheduling
    # calculation assumes that acquisition proceeds concurrently.
    last=8400-r.shift-4200//r.n
    middle=4200-r.shift-round(r.lag*.168)
    cost=service.COST_START
    ready=last+cost
    checked=middle+math.ceil(delay_us*168.)+cost+t['g_busy']
    return 8400-max(ready,checked)-t['c_busy']-service.RESERVED


def analyze(test,records,original):
    r=test.run
    origin=test.origin()
    name=r.name
    def target(k):return 1.e6*test.demand*max(0.,min(1.,(k-8.)/55.))
    need(len(records)==r.frames and all(k==row['frame'] and abs(row['request']-target(k))<=.50001
                                      for k,row in enumerate(records)),'Wrong guard schedule')
    control=test.label.startswith('bypass_')
    if control:
        prior=original['H_'+('heavy' if test.fault=='ok' else test.fault)+'_position16']
        need(len(prior)==r.frames,'Lost reference')
    for idx,(z,wanted) in enumerate(zip(records,independent(records,test.mode),strict=True)):
        need(tuple(z[k] for k in ('veto','movement','change','separate'))==wanted,'Wrong check '+name)
        if control:
            expected=prior[idx]
            check=[z[k] for k in ('q','high','angle','stop','trip','active')]
            need(check==expected,'Bypass changed original evidence '+name)
        if z['veto'] and test.enforce:
            need(not z['enabled'] and z['stop'],'Veto ignored')
        need(all(math.isfinite(x) for x in z.values()),'Bad guard data')
    def first(key):return next((int(z['frame']) for z in records if z[key]),-1)
    veto,stop,trip=map(first,('veto','stop','trip'))
    if stop>=0:
        need(all(z['stop'] for z in records[stop:]) and
             not any(z['active'] for z in records[stop+1:]),'Lost latch')
    motion=test.fault=='ok'
    if control:state='bypass'
    elif min([k for k in (stop,trip) if k>=0] or [r.frames])<origin:state='earlier stop'
    elif motion:state='nuisance' if stop>=0 or trip>=0 else 'tracked'
    elif veto<0:state='other stop' if trip>=0 or stop>=0 else 'escaped'
    else:state='caught' if stop==veto else 'other stop'
    start=origin if not motion else r.origin
    event=records[start:]
    # Keep partial frames up to and including the decision, then track
    # motion after gate inhibition independently.
    end=r.frames if stop<0 else min(stop+1,r.frames)
    live=records[start:end]
    region=records[start:start+100]
    active=[v for v in records if v['active']] or [records[0]]
    peak=lambda values,field: max((abs(v[field]) for v in values),default='')
    final=math.fsum(z['q'] for z in records[-200:])/200.
    y=dict(trial=test.label,fault=test.fault,checks=test.mode,enforced=int(test.enforce),outcome=state,
        command_A=test.demand,final_mean_A=final,wrong_direction=int(test.demand*final< -1. and stop<0),
        post_min_q=min(z['q'] for z in event),post_max_q=max(z['q'] for z in event),
        speed=test.speed,offset_deg=test.offset,step_count=test.strength,primary_bits=test.bits,
        delay=test.pipeline,aligned=int(test.aligned),samples=test.n,skew_us=test.skew_us,
        jitter_us=test.jitter_us,reference_rad=test.other_rad,eccentric_rad=test.eccentric,
        harmonic_rad=test.harmonic,origin=start,first_veto=veto,logic_stop=stop,trip=trip,
        code=int(records[-1]['veto']),before_disable_us=(stop+1-start)*50 if stop>=start else '',
        first5ms_q=peak(region,'q'),first5ms_phase=peak(region,'high'),
        while_active_q=peak(live,'q'),while_active_phase=peak(live,'high'),
        remain_q=peak(event,'q'),remain_phase=peak(event,'high'),
        last_active=int(max(x['frame'] for x in active)),
        max_delta=peak(records,'movement'),max_change=peak(records,'change'),
        max_mismatch=peak(records,'separate'),guard_max=peak(active,'g_ins'),
        guard_busy=peak(active,'g_busy'),control_busy=peak(active,'c_busy'))
    for delay in (0,16,24,32):
        y['spare_'+str(delay)+'us']=min(deadline(r,z,delay) for z in active)
    return rounded(y)


def load_old():
    info=json.loads((EVIDENCE/'accel.json').read_text())
    file=WORK/'accel-trace.txt'
    need(digest(file)==info['traces'],'Regenerate acceleration traces')
    chosen={'H_'+p+'_position16':[] for p in ('heavy','freeze','direction')}
    with file.open() as reader:
        for line in reader:
            name,rest=line.split(' ',1)
            if name not in chosen:continue
            record=dict(zip(ac.HEAD,map(float,rest.split()),strict=True))
            chosen[name].append([record[k] for k in ('q','phase','reading','stop','trip','active')])
    return chosen

def run(jobs):
    need(len(jobs)==len({j.label for j in jobs}),'Duplicate label')
    history=load_old()
    header=ar.grids(ar.hm.read_checked(),{'warm'})
    path=WORK/'guarded-trace.txt'
    stimuli=''
    rows=[]
    with m4run.test_program('guarded.cpp',WITH) as (wd,tool,meta),path.open('w') as f:
        meta['unused_collector']=acquired.compile_collector(wd,tool)
        meta['guard']=compile_check(wd,tool)
        for head in range(0,len(jobs),5):
            block=jobs[head:head+5]
            code=''.join(t.code() for t in block)
            stimuli+=code
            (wd/'actions').write_text(header+code)
            raw=tool('bash','-ec','exec ./simulation <actions')
            f.write(raw)
            lines=iter(raw.splitlines())
            for t in block:
                r=t.run
                records=[]
                for _ in range(r.frames):
                    tag,*data=next(lines).split()
                    need(tag==r.name,'Mislabelled experiment')
                    records.append(dict(zip(FIELDS,map(float,data),strict=True)))
                row=analyze(t,records,history)
                print(*(row[k] for k in ('trial','outcome','code','before_disable_us','first5ms_q')),flush=True)
                rows.append(row)
            need(next(lines,None) is None,'Excess guard data')
            (WORK/'guarded.csv').write_text(tab(rows))
    meta.update(traces=digest(path),stimuli=data_hash(stimuli.encode()),curve=data_hash(header.encode()))
    return rows,meta


def verify(record=False):
    jobs=list(trials())
    rows,meta=run(jobs)
    previous=json.loads((EVIDENCE/'accel.json').read_text())
    need(meta['code_hash']==previous['code_hash'],'Different current calculation')
    need(len(rows)==115 and len(rows)==len(jobs),'Guard coverage')
    key={r['trial']:r for r in rows}
    need(key['bypass_freeze']['first5ms_q']>15. and key['bypass_direction']['first5ms_q']>50.,
          'Lost injected failure')
    for f in ('direction','freeze'):
        r=key['fast_'+f+'_3']
        need(r['logic_stop']==1200 and r['first5ms_q']<.2,'Missed gross angle error')
    need(all(key[n]['outcome']=='tracked' for n in ('heavy_m3','slow_m3','negative_m3','stress_m3')),
          'False inhibit on intended motion')
    need(key['common_start_v8192']['outcome']=='escaped' and
        key['loaded_common_start_3']['wrong_direction'] and key['loaded_startup_3']['final_mean_A']==0.,
        'Missing shared calibration challenge')
    meta.update(inputs={k:digest(HERE/k) for k in
       ('guarded.py','accel.py','earlier.py','service.py','acquired.py','arearun.py',
        'evidence/accel.json','evidence/angle_guard-test.json')},
       result=data_hash(tab(rows).encode()))
    save(EVIDENCE/'guarded.csv',tab(rows),record)
    save(EVIDENCE/'guarded.json',canonical(meta),record)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--record',action='store_true')
    verify(parser.parse_args().record)
