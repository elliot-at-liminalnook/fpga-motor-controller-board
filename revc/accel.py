"""Run feasible and deliberately excessive joint acceleration at zero effort."""
import argparse
import math
import json
from dataclasses import dataclass,replace
from . import arearun as ar, acquired, reversal as rv
from .held import EVIDENCE,WORK,HERE,need,digest,canonical,data_hash
from .baseline import save,rounded,tab

HEAD='frame angle speed q phase reading span age status sensed field command stop trip active instructions service'.split()
LOAD=(*ar.SOURCES,'m4/accel_fixture.hpp','m4/area.cpp','m4/collector.hpp','m4/collect.c','m4/edges.h')


@dataclass(frozen=True)
class Encoder:
    name:str
    bits:int=12
    delay:int=0
    mode:int=1
    eccentric:float=0.
    harmonic:float=0.


@dataclass(frozen=True)
class Joint:
    encoder:Encoder
    speed:float
    label:str='ordinary'
    n:int=6
    fault:str='ok'
    angle:float=38.
    steps:int=1

    @property
    def run(self):
        return replace(ar.contract(self.n),frames=3200,origin=1200,request=0.,speed=self.speed,
              feed=self.encoder.mode,angle=self.angle,steps=self.steps,label=f'{self.label}_{self.encoder.name}')

    def code(self):
        t=self.encoder
        need(t.mode!=2 or (t.bits==12 and t.delay==0 and not (t.eccentric or t.harmonic)),
            'Timer uses the 4096 count pickup')
        need(12<=t.bits<=18 and t.delay in (0,1,2) and self.fault in ('invalid','freeze','direction','ok'),
            'Bad sensor setup')
        return self.run.line().rstrip()+f' {t.bits} {t.delay} {t.eccentric} {t.harmonic} {self.fault}\n'


TIMED=Encoder('timed',mode=2)
FINE=Encoder('position16',16)
COARSE=Encoder('position12')
RAW=Encoder('no_feed',mode=0)


def cases():
    options=[TIMED,RAW,COARSE,Encoder('position14',14),FINE,Encoder('position18',18)]
    # The first three accelerations correspond to 2, 15 and 30 N m
    # inertial loading. The last needs a smaller inertia or external work.
    for group,rate in [('slow',.4),('mid',3.),('heavy',6.),('stress',24.)]:
        for sensor in options:
            yield Joint(sensor,rate,label=group)
    for z in (TIMED,COARSE,FINE,Encoder('position18',18)):
        for group,speed,step,n,angle in [('mirrored',-6.,1,6,217.),('other',6.,1,7,38.),
            ('refined',6.,4,6,38.),('offset',6.,1,6,91.)]:
            yield Joint(z,speed,label=group,steps=step,n=n,angle=angle)
    for bits in (16,18):
        for delay,e,m,tag in ((1,0.,0.,'one'),(2,0.,0.,'two'),(0,.005,0.,'once'),
            (0,0.,.0005,'sixteen'),(1,.005,.0005,'combined')):
            yield Joint(Encoder('b'+str(bits),bits,delay,1,e,m),6.,label=tag)
    for problem in ('direction','invalid','freeze'):
        for enc in (TIMED,FINE):
            yield Joint(enc,6.,label=problem,fault=problem)


def angle_speed(t,v):
    def ramp(origin,duration):
        x=max(t-origin,0.)
        return (x*x/(2*duration) if x<duration else x-.5*duration),min(x/duration,1.)
    p,f=ramp(.005,.04)
    q,g=ramp(.060,.08)
    return (p-2.*q)*v,(f-2.*g)*v


def replay(items):
    need(len({j.run.name for j in items})==len(items),'Repeated acceleration trial')
    header=ar.grids(ar.hm.read_checked(),{'warm'})
    stimuli=''
    result={}
    path=WORK/'accel-trace.txt'
    with ar.m4run.test_program('accel.cpp',LOAD) as (wd,tool,meta),path.open('w') as target:
        meta['capture']=acquired.compile_collector(wd,tool)
        for head in range(0,len(items),5):
            group=items[head:head+5]
            code=''.join(j.code() for j in group)
            (wd/'cases').write_text(header+code)
            stimuli+=code
            data=tool('bash','-ec','exec ./simulation <cases')
            target.write(data)
            lines=iter(data.splitlines())
            for item in group:
                name=item.run.name
                records=[]
                for k in range(item.run.frames):
                    identity,*val=next(lines).split()
                    z=dict(zip(HEAD,map(float,val),strict=True))
                    need(name==identity and k==z['frame'] and all(map(math.isfinite,z.values())),'Trace changed')
                    records.append(z)
                result[name]=records
                print('done',name,int(records[-1]['stop']),flush=True)
            need(next(lines,None) is None,'Trace size')
    meta.update(traces=digest(path),waveforms=data_hash(header.encode()),inputs=data_hash(stimuli.encode()))
    return result,meta

def evaluate(j,data):
    t=j.encoder
    r=j.run
    need(len(data)==3200 and r.origin==1200 and r.request==0. and
         all(not row['command'] and row['frame']==k for k,row in enumerate(data)),'Reversal samples')
    angles=[angle_speed((k+1)*50.e-6,j.speed) for k in range(len(data))]
    err=max(abs(row['angle']-p[0]) for p,row in zip(angles,data))
    rate=max(abs(row['speed']-p[1]) for p,row in zip(angles,data))
    need(err<1.e-6 and rate<1.e-7,'Imposed trajectory differs from closed form')
    stop=next((int(v['frame']) for v in data if v['stop'] or v['trip']),-1)
    if stop>=0:need(all(not v['active'] for v in data[stop+1:]),'Restarted by itself')
    else:need(all(v['active'] for v in data),'Unreported inhibit')
    valid=stop<0 and j.fault=='ok'
    coverage='running' if valid else ('stopped' if stop>=0 else 'undetected')
    for name,a,b in [('rising',100,900),('steady',960,1200),('reversal',1200,2800),
            ('near_zero',1900,2100),('departure',2800,3200)]:
        part=data[a:b]
        v=rv.observation([x['q'] for x in part],.02)
        yield rounded(dict(label=j.label,encoder=t.name,bits=t.bits,delay=t.delay,setup_deg=j.angle,
            eccentric_rad=t.eccentric,harmonic_rad=t.harmonic,feed=t.mode,fault=j.fault,status=coverage,
            group=r.n,trial=r.name,steps=r.steps,stage=name,first=a,exclusive_end=b,speed_rad_s=j.speed,
            acceleration_rad_s2=abs(j.speed)/.04,inertial_Nm=abs(j.speed)/.04*ar.hm.stage.PROF['H']['inertia'],
            position_check_urad=err*1.e6,rate_check_urad_s=rate*1.e6,stopped=stop,
            stop_code=int(data[-1]['stop']),trip=int(data[-1]['trip']),
            maximum_phase_A=max(x['phase'] for x in part),peak_at=max(range(a,b),key=lambda i:abs(data[i]['q'])),
            timed_ok=sum(x['status']==3 for x in part),timed_wait=sum(x['status']==1 for x in part),
            timed_slow=sum(x['status']==2 for x in part),instructions=max(x['instructions'] for x in part),
            capture=max(x['service'] for x in part),**v))


def verify(record=False):
    items=list(cases())
    data,meta=replay(items)
    y=[z for j in items for z in evaluate(j,data[j.run.name])]
    need(len(y)==280 and len(items)==56,'Missed acceleration trial')
    need(all(v['stopped']==1200 for v in y if v['fault']=='invalid'),'Missing hard stop')
    need(all(v['capture']>0 for v in y if v['feed']==2),'Receiver did not run')
    prior=json.loads((EVIDENCE/'area-drive.json').read_text())
    need(prior['code_hash']==meta['code_hash'],'Different control logic')
    meta.update(scripts={k:digest(HERE/k) for k in ('accel.py','reversal.py','arearun.py','acquired.py')},
              inputs_manifest=digest(EVIDENCE/'area-drive.json'),result=data_hash(tab(y).encode()))
    save(EVIDENCE/'accel.csv',tab(y),record)
    save(EVIDENCE/'accel.json',canonical(meta),record)
    for v in y:
        if v['stage']=='reversal':
            print(v['trial'],v['status'],v['peak_A'],v['highest_average_A'],v['stopped'])


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    verify(ap.parse_args().record)
