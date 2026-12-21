"""Fresh turns. Keep electromagnetic identification separate from safety."""
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass,replace
from itertools import product
import argparse
import json

import numpy as np

from ..controller import coast
from . import coast_compare as cc,openrotor as p,wire,reciprocity as work
from .records import EVIDENCE,check,receipt

LOT='challenge'
DEVICES=range(2150,2166)
ABUSE=range(2170,2182)
USERS=('core','OA','poll','light')
PORTS=(('M83','core'),('MJ','OA'),('GBM','light'),('N34','poll'))
SHAPE='detail'
FOCUS=['magnitude0','magnitude2','magnitude4']
CHANGES=('plain','sinusoidal','distorted','trapezoid','unequal','periodic','crooked',
         'lag','pitch','extra','open','unbound','unmarked','flipped_mark','scale',
         'invert','voltage_exchange','coil_low','slip','jump_gain','disconnected',
         'stuck','late_frame','ratio','noisebit','limited')
INPUTS=[*cc.INPUTS,__file__,cc.__file__,EVIDENCE/'coast.json','docs/rev-e/COAST-HOLDOUT.md']


@dataclass(frozen=True)
class Foreign(p.Motor):
    shape:str=''

    def coefficient(self,x):
        r=self.zero+self.pairs*self.order*x
        q=np.stack([r,r-2*np.pi/3,r+2*np.pi/3],axis=-1)
        if self.shape=='trapezoid':
            # Plateau for ±60°, then a linear change to the opposite
            # plateau over another 60°. Normalize only the fundamental.
            distance=abs((q+np.pi)%(2*np.pi)-np.pi)
            waves=np.clip(3.-6.*distance/np.pi,-1.,1.)*(np.pi*np.pi/12.)
        elif self.shape=='unequal':
            # Field amplitude depends on physical position, not just
            # electrical angle. The sidebands will not fit integer multiples.
            waves=np.cos(q)*(1.+.08*np.sin(x+.54))[:,None]
        else:raise ValueError(self.shape)
        return waves*(self.K/1.5)


def variant(key,user,i,fault):
    d=p.setup(key,user,'local',LOT,i,fault)
    if fault in ('unequal','trapezoid'):
        d=replace(d,machine=Foreign(**vars(d.machine),shape=fault))
    return d


def one(fn,key,user,i,kind,rate=p.FREQ,n=8192):
    d=variant(key,user,i,kind)
    turns=p.observations(fn,d,LOT,i,kind,rate=rate)
    speed=cc.reference(key)
    m,row=cc.measure(d,turns,SHAPE,LOT,i,speed,spin=True)
    info=dict(index=i,motor=key,rotor=user,condition=kind,pairs=d.machine.pairs,
        K=d.machine.K,sign=d.machine.order,enc_sign=d.sensor.sign,
        age_us=d.mean_age()*1.e6,spin=speed,volts=max(np.max(abs(t.line)) for t in turns),
        valid=int(all(a.valid for a in turns)),**row)
    torque=[]
    post=[]
    if m is not None:
        for v in FOCUS:
            torque.append(dict(**info,strategy=v,
                               **work.physical(d,m,v[:-1],int(v[-1]),n)))
            torque[-1]['match']=int(info['success'] and torque[-1]['within'])
        if kind=='plain' and i in DEVICES:
            winding=p.learn.winding(key)
            trials=[
                ('sensor_move',dict(magnet_shift=p.RAD*1.)),
                ('magnet',dict(voltage_scale=.95)),
                ('cogging',dict(ratio=.1,drag=.01*d.machine.K)),
                ('noisy',dict(noise=p.rng(LOT,i,'drift',24500).normal(0.,d.sensor.sigma,n))),
                ('reluctance',dict(reluctance=winding.Lq-winding.Ld,
                                  ratio=.55*p.learn.PROFILES[key][1])),
                ('mixed',dict(voltage_scale=.97,drag=.02*d.machine.K,
                    magnet_shift=p.RAD*.3,noise=p.rng(LOT,i,'drift',24501).normal(0.,d.sensor.sigma,n)))
            ]
            for name,kwargs in trials:
                for count in (0,4):
                    r=work.physical(d,m,'magnitude',count,n,**kwargs)
                    post.append(dict(index=i,motor=key,rotor=user,condition=name,issued=info['issued'],
                            success=info['success'],strategy='magnitude'+str(count),
                            **r,match=int(info['success'] and r['within'])))
    return info,torque,post


def batch(request):
    fn,i=request
    jobs=(product(p.JOBS,USERS,('plain',)) if i in DEVICES else
          [(k,s,f) for k,s in PORTS for f in CHANGES])
    return [one(fn,key,s,i,fault) for key,s,fault in jobs]


def refinement(fn):
    out=[]
    for (key,s),kind in product(PORTS,('plain','sinusoidal','trapezoid','unequal','extra')):
        devices=ABUSE[0]
        base=one(fn,key,s,devices,kind)
        other=one(fn,key,s,devices,kind,rate=8000.,n=16384)
        a,b=base[0],other[0]
        def diff(field):
            return abs(a[field]-b[field]) if a['fit'] and b['fit'] else ''
        y=base[1]
        z=other[1]
        out.append(dict(motor=key,user=s,kind=kind,coarse=a['issued'],fine=b['issued'],
               qualification_change=int(a['success']!=b['success']),delta_K=diff('K_est'),
               rms_change_deg=diff('angle_rms_deg'),change_us=diff('skew_us'),
               torque_delta_pp=abs(y[2]['rms_pct']-z[2]['rms_pct']) if y and z else ''))
    return out


def run(record=False,workers=1):
    check(1<=workers<=4,'workers')
    chosen=json.loads((EVIDENCE/'coast.json').read_text())['results']
    check(chosen['selection']['mode']==SHAPE and chosen['waveform']['strategy']==FOCUS[2],
          'prior selection')
    path,build=wire.library()
    fn=wire.connect(path)
    normal=[]
    bad=[]
    workrows=[]
    attacks=[]
    stress=[]
    with ThreadPoolExecutor(max_workers=workers) as threads:
        for rows in threads.map(batch,product([fn],[*DEVICES,*ABUSE])):
            for score,maps,post in rows:
                if score['index'] in DEVICES:
                    normal.append(score)
                    workrows+=maps
                    stress+=post
                else:
                    bad.append(score)
                    attacks+=maps
            print(score['index'],len(normal)+len(bad),flush=True)
    check(len(normal)==576 and len(bad)==len(ABUSE)*len(PORTS)*len(CHANGES),'coast challenge cases')
    groups=cc.summarize(normal,['rotor'])
    conditions=cc.summarize(bad,['condition'])
    top=cc.outcomes(workrows,['strategy'],len(normal))
    outputs=cc.write('passive',[
        ('reader',groups,False),('exposures',conditions,False),
        ('responses',top,False),
        ('use',cc.outcomes(workrows,['rotor','strategy'],len(normal)//len(USERS)),False),
        ('after',cc.outcomes(stress,['condition','strategy'],len(normal)),False),
        ('abuse',cc.outcomes(attacks,['condition','strategy'],len(PORTS)*len(ABUSE)),False),
        ('refine',refinement(fn),False),
        ('nominal',normal,True),('cases',bad,True),('torque',workrows,True),
        ('disturbances',stress,True),('extrapolation',attacks,True)],record)
    print(top)
    receipt('passive',INPUTS,dict(build=build,number=len(normal),probes=len(bad),
             devices=list(DEVICES),faults=list(ABUSE),users=USERS,ports=PORTS,lot=LOT,
             policy=SHAPE,wave=FOCUS[2],normal=top,conditions=CHANGES),record,outputs)


if __name__=='__main__':
    q=argparse.ArgumentParser(description=__doc__)
    q.add_argument('--record',action='store_true')
    q.add_argument('--workers',type=int,default=1)
    run(**vars(q.parse_args()))
