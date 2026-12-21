"""Evaluate hypothetical synchronization records and cost of active detection."""
import argparse
from dataclasses import replace
from itertools import product
import numpy as np
from scipy.linalg import expm

from . import orient as o,orient_search as os,couple as c,coast_compare as cc,wire,openrotor as p
from .records import check,receipt,EVIDENCE

INPUTS=[*os.INPUTS,__file__,os.__file__]
LOT='selection'
IDS=range(2900,2908)
MOTIONS=('positive','negative','reverse','vibrate')
SOURCES=('local','divider')
LENGTHS=(6,12,24)
FAULTS=('normal','missing','reverse','swap','scale','held','exchange','polarity',
        'closed','residual','frozen','together','drift')


def compare(x,estimate):
    b=x.b
    if estimate.quality<0:
        return dict(attempt=0,accurate=0,initial_deg='',phase_deg='',speed_V='',order='',voltage='',rate_error='')
    scale=x.d.m.K/(1.5*x.d.m.pairs*c.s.T)
    r=x.bypass
    t=np.arange(3)
    angle=estimate.angle+t*(estimate.turn+.5*estimate.acceleration*t)
    speed=estimate.turn+estimate.acceleration*t
    direction=int(estimate.turn*r[0,1]>0.)
    phase=abs(p.delta(angle,r[:3,0]))/p.RAD
    voltage=abs(speed-r[:3,1])*scale
    valid=bool(phase[0]<=3. and voltage[0]<=.08 and direction)
    return dict(attempt=1,accurate=int(valid),initial_deg=phase[0],phase_deg=max(phase),
              speed_V=voltage[0],order=direction,voltage=max(voltage),
              rate_error=abs(speed[0]-r[0,1])/(x.d.m.pairs*c.s.T))


def assess(tracker,x,channel,n,accelerate,issue='normal'):
    b=x.b
    proposal=o.project(tracker,x,channel,n,issue,accelerate)
    score=compare(x,proposal)
    return proposal,dict(index=x.index,motor=b.motor,reader=b.reader,case=b.case,
             receiver=channel,n=n,accelerate=int(accelerate),issue=issue,
             allowed=int(proposal.valid),warning=proposal.warning,proposed=proposal.turn,
             theta=proposal.angle,delta=proposal.acceleration,maximum=proposal.peak,
             phase=proposal.phase,speed=proposal.speed_error,residual=proposal.voltage_error,
             scatter=proposal.uncertainty,**score)


def classify(rows,fields):
    outputs=[]
    for key,group in cc.group(rows,fields):
        active=[r for r in group if r['allowed']]
        accurate=sum(r['accurate'] for r in active)
        outputs.append(dict(**key,tests=len(group),proposed=len(active),accurate=accurate,
            inaccurate=len(active)-accurate,refused_good=sum(r['accurate'] for r in group)-accurate,
            refused_bad=sum(r['attempt'] and not r['accurate'] and not r['allowed'] for r in group),
            no_fit=sum(not r['attempt'] for r in group),
            opposite=sum(not r['order'] for r in active),
            speed95=cc.quantile(active,'speed_V'),phase95=cc.quantile(active,'initial_deg'),
            speed_max=cc.quantile(active,'speed_V',1.),phase_max=cc.quantile(active,'initial_deg',1.)))
    return outputs


def example(key,duration,k=1.):
    """Sinusoidal rotor at fixed speed into a balanced short. SI units.
    Return instantaneous q,u from 0 A and back voltage B in V. No diode model.
    """
    w=c.learn.winding(key)
    R=w.R+.005
    q,u=k*w.Lq,k*w.Ld
    omega=c.s.SPEED[key]
    rate=omega*w.pairs
    B=w.K*omega/1.5
    M=np.array([[-R/q,rate*u/q,-B/q],[-rate*q/u,-R/u,0.],[0.,0.,0.]])
    d=expm(M*duration)
    return d[0,2],d[1,2],B


def exposures():
    rows=[]
    for k,t,scale in product(c.DUTY,(1.,2.,5.,10.,20.,50.,100.),(1.,.52)):
        q,u,B=example(k,t*1.e-6,scale)
        w=c.learn.winding(k)
        amp=np.hypot(q,u)
        tau=q*w.K+1.5*w.pairs*(w.Lq-w.Ld)*scale*q*u
        mag=.75*(w.Lq*q*q+w.Ld*u*u)*scale
        rows.append(dict(motor=k,L=scale,us=t,speed=c.s.SPEED[k],B_V=B,phase_envelope_A=amp,
                         ceiling=c.DUTY[k][1],q=q,u=u,torque_Nm=tau,stored_mJ=mag*1000.))
    return rows


def run(record=False):
    path,binary=c.s.compile_track()
    tracker=c.s.attach(path)
    lib,flags=wire.library()
    fn=wire.connect(lib)
    rows=[]
    for i,k in product(IDS,c.DUTY):
        user=c.s.USERS[(i+list(c.DUTY).index(k))%4]
        setup=c.s.setup(fn,k,user,LOT,i)
        for motion in MOTIONS:
            b=c.Spec(motor=k,case=motion,reader=user,n=40)
            x=c.prepare(fn,LOT,i,b,setup)
            for ch,n,accelerate in product(SOURCES,LENGTHS,(True,False)):
                _,row=assess(tracker,x,ch,n,accelerate)
                rows.append(row)
    check(len(rows)==len(IDS)*len(MOTIONS)*len(c.DUTY)*len(SOURCES)*len(LENGTHS)*2,'count')
    table=classify(rows,['receiver','n','accelerate'])
    selected={k:min([r for r in table if r['receiver']==k and r['proposed']>0],
               key=lambda r:(r['inaccurate'],-r['accurate'],r['speed95'],r['phase95'],r['n'])) for k in SOURCES}
    files=cc.write('pickup_fit',[('trials',rows,True),('options',table,False),
             ('short',exposures(),False)],record)
    receipt('pickup_fit',INPUTS,dict(lot=LOT,ids=list(IDS),compiler=binary,wire=flags,
            selected=selected),record,files)
    print(selected)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    run(**vars(ap.parse_args()))
