"""Match physical drive histories to digital interventions, then sample the handoff."""
from concurrent.futures import ThreadPoolExecutor
from itertools import product
from threading import local
import argparse
import csv
import ctypes as ct
import numpy as np
from . import monitor_wire as mon,disagree as d,coast_compare as cc
from .records import EVIDENCE,ROOT,OUT,check,receipt,digest
from .compile import build
from .sidecar import c,t

STEPS=(0,12,81,120,480,1200,2400,4800,12000)  # additional ticks after the vote
MARKS=np.array(sorted({(319+u-1)%400+1 for u in STEPS}))/400.
VOTES=EVIDENCE/'logic-streams.csv'
INPUTS=[*mon.INPUTS,VOTES,EVIDENCE/'logic_sensor.json',__file__,'reve/lab/latch.hpp']


def library():
    _,info=d.sc.library()
    folder=OUT/'interrupt'
    folder.mkdir(exist_ok=True)
    for name,sha in info['source'].items():
        source=OUT/'sidecar'/name
        check(sha==digest(source),'tap source')
        text=source.read_text()
        if name=='terminal.hpp':
            for a,b in [('namespace terminal {','#include "../../lab/latch.hpp"\nnamespace terminal {'),
                       ('int edge=0,idx=0;', 'int edge=0,idx=0,which_time=0;'),
                       ('winding.step(width,mid,volts,stats);',
                        'interrupt::tap.take(winding,stats,volts,now,width,ref,base,which_time,'
                        'leg[0].path || leg[1].path || leg[2].path);\n'
                        '                winding.step(width,mid,volts,stats);')]:
                check(text.count(a)==1,'tap location')
                text=text.replace(a,b)
        (folder/name).write_text(text)
    program,buildinfo=build('latch',[folder/'slots.cpp'],shared=True)
    return program,dict(**buildinfo,source={k:digest(folder/k) for k in info['source']})


class Watch(d.sc.Instrument):
    def __init__(self,binary,sensor):
        super().__init__(binary,sensor)
        self.bind=ct.CDLL(str(binary)).sample_cut
        self.bind.restype=None
        self.bind.argtypes=[ct.c_void_p,ct.c_int,ct.c_void_p]
        self.memory=local()

    def run(self,x,*args,**kwargs):
        v=np.full((x.b.n*3,len(MARKS),17),np.nan)
        self.bind(v.ctypes.data,len(MARKS),MARKS.ctypes.data)
        try:
            row=super().run(x,*args,**kwargs)
        finally:
            self.bind(None,0,None)
        n=row.length()
        v=v[:n]
        check(np.isfinite(v).all() and
              np.max(abs(v[:,:,9]/d.sc.SLOT-MARKS))<5.e-10,'cut samples')
        check(np.max(abs(v[:,-1,0]-row.pulses['end_q'].ravel()[:n]))<1.e-10,'copy q')
        check(np.max(abs(v[:,-1,8]/d.sc.SLOT-row.pulses['torque'].ravel()[:n]))<1.e-10,'copy torque')
        self.memory.data=v
        return row


def points(trial,entry,readings):
    key=int(entry['drop'])
    if key<0:return []
    x=trial.row.nominal
    b=x.b
    m=x.d.plant.machine
    w=c.learn.winding(b.motor)
    h=t.power(trial.log['stage'],x.lot,x.index)
    check(key>=trial.at and int(entry['armed'])==50 and b.amp>0. and not m.pitch,
          'nonstandard history')
    intervals=trial.row.pulses
    out=[]
    for step in STEPS:
        plus,point=divmod(318+step,400)
        j=key+plus
        slot=list(MARKS).index((point+1)/400.)
        q,u,e,f,g,y,velocity,peak,impulse,duration,torque,field,R,vu,vv,vw,edge=readings[j,slot]
        p=(j+MARKS[slot])*d.sc.SLOT+b.warm*c.s.T
        theta,speed=c.s.trajectory(b.case,b.angle,b.phase,b.initial)(p)
        a=m.axis(theta)
        abc=m.coefficient(theta)*b.power
        diff=max(abs(e-np.cos(a)),abs(f-np.sin(a)),
                 abs(g-(2*abc[0]-abc[1]-abc[2])/3),abs(y-(abc[1]-abc[2])/np.sqrt(3.)))
        long=intervals['peak'].ravel()[trial.at:j]
        signed=intervals['torque'].ravel()[trial.at:j]
        peak_A=max(peak,np.max(long,initial=0.))
        lowest=min(impulse/duration,np.min(signed,initial=np.inf))
        # Integrate only until the withdrawal. Charge any further action separately.
        total=np.sum(signed)*d.sc.SLOT+impulse
        check(abs(R-w.R*b.Rgain-b.contact_R)<1.e-10,'winding R')
        row=dict(number=int(entry['number']),motor=b.motor,episode=trial.episode,
              event=trial.event,stage=h.stage,at=trial.at,drop=key,
              previous=int(entry['first_bad']),above_disk=int(entry['exceeds_disk']),
              delay_us=step/24.,elapsed_us=(400*(key-trial.at)+319+step)/24.,
              limit_A=c.DUTY[b.motor][1],bus=b.voltage,diode=h.diode,cap=h.cap,
              R=R,Lq=w.Lq*b.Lgain,Lu=w.Ld*b.Lgain,pole=m.order*m.pairs,
              K=m.K*b.power,J=w.J,omega=velocity,angle=np.arctan2(f,e),q=q,u=u,
              torque=torque,field_J=field,peak=peak_A,
              mean_min=lowest,impulse=total,high=int(peak_A>c.DUTY[b.motor][1]),
              reversed=int(lowest<0.),instant=int(torque<0.),angle_model=diff,
              speed_error=abs(velocity-speed),U=vu,V=vv,W=vw,switching=int(edge))
        for order,amp,phase in m.wave:
            row['h'+str(order)]=amp
            row['p'+str(order)]=phase
        out.append(row)
    return out


def run(workers=1,record=False):
    check(1<=workers<=4,'serial job')
    binary,info=library()
    reader,api=d.sc.wire.library()
    watch=Watch(binary,d.sc.wire.connect(reader))
    with VOTES.open() as f:votes=list(csv.DictReader(f))
    index={(int(r['index']),r['motor'],r['episode']):r for r in votes}
    def one(pair):
        i,k=pair
        answer=[]
        for x in d.generate(watch,'confirmation',i,k,True):
            ref=index[i,k,x.episode]
            mask,_=mon.assemble(x.signals,x.row.inputs[:,:,:3])
            pos=d.first(mask!=0)
            check(pos==int(ref['digital']) and
                  (int(mask[pos]) if pos>=0 else 0)==int(ref['cause']) and
                  x.log['peak_A']==float(ref['peak_A']) and
                  x.log['lowest_Nm']==float(ref['lowest_Nm']) and
                  x.log['inputs']==int(ref['inputs']),'disturbed original history')
            answer.extend(points(x,ref,watch.memory.data))
        return answer
    rows=[]
    with ThreadPoolExecutor(max_workers=workers) as pool:
        for batch in pool.map(one,product(mon.IDS,c.DUTY)):rows.extend(batch)
    check(len(rows)==sum(int(r['drop'])>=0 for r in votes)*len(STEPS),'missing cuts')
    groups=[]
    for key,group in cc.group(rows,['delay_us']):
        gs=dict(delay=key['delay_us'],cases=len(group),**{k:sum(t[k] for t in group)
                  for k in ['high','reversed','instant']},
                  before_A=max(t['peak'] for t in group),field_J=max(t['field_J'] for t in group),
                  impulse_mNs=max(abs(t['impulse']) for t in group)*1.e3)
        groups.append(gs)
        print(gs)
    report=dict(controller=info,reader=api,streams=len(votes),cuts=len(rows),
          max_coordinate=max(v['angle_model'] for v in rows),
          max_speed=max(v['speed_error'] for v in rows))
    files=cc.write('intervene',[('states',rows,True),('groups',groups,False)],record)
    receipt('intervene',INPUTS,report,record,files)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--record',action='store_true')
    p.add_argument('--workers',type=int,default=1)
    run(**vars(p.parse_args()))
