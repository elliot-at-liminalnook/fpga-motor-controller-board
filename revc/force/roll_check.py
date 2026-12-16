"""Continuous equations using recorded drive voltage, independent of the stepper."""
import argparse
from dataclasses import replace
from pathlib import Path
import math
import numpy as np
from scipy.integrate import solve_ivp

from ..held import digest,canonical,need,data_hash
from ..baseline import save,tab
from . import rolling as r
from . import EVIDENCE,GF
from .reference import rounded

s=r.s


def terms(t,q,p,j):
    a,v,z,w,i,angle,rate=q[:7]
    if t<=j.begin:
        radius,shift=j.start,0.
    elif t>=j.begin+j.width:
        radius,shift=j.finish,0.
    else:
        u=t-j.begin
        c=(j.finish-j.start)/j.width**2
        radius=j.start+c*u*u*(3.-2.*u/j.width)
        shift=6.*u*c*(1.-u/j.width)
    sn,cs=math.sin(angle),math.cos(angle)
    # Project the relative velocities into the direction normal to the support.
    penetration=z-p.level-radius*sn
    approach=w-radius*cs*rate-shift*sn
    if penetration<=0.:
        contact=0.
    else:
        rollout=min(penetration/p.onset,1.) if p.onset>0. else 1.
        contact=p.wall*penetration+p.drag*max(approach,0.)*rollout
    return a,v,z,w,i,angle,rate,cs,sn,radius,shift,contact


def run(volts,window,starting,p,j):
    # Stay inside the linear travel. Sum the two load paths first for
    # translation. Use the closed form angular stiffness for rotation.
    need(p.dry==0. and p.onset>0.,"continuous force check")
    def derivative(t,q):
        a,v,z,w,i,angle,rate,cs,sn,arm,shift,f=terms(t,q,p,j)
        centre=a/.00475
        constant=p.BL*(1.-p.curve*(.42*centre**2+.055*centre**3+.10*centre**4))
        net=p.skin*(a-z)+p.loss*(v-w)
        free=constant*i-p.viscous*v-p.centre*a-p.bias
        tau=f*arm*cs-j.guide*angle-j.viscous*rate
        tau-=j.radius**2*(p.skin*cs*sn+p.loss*cs*cs*rate)
        return [v,(free-net)/p.carrier,w,(net-f)/p.disk,
             (voltage-p.ohm*i-constant*v)/p.inductance,rate,tau/j.inertia,f,-f*shift*sn]
    x=np.r_[starting,0.,0.]
    displacement=[]
    forces=[]
    states=[]
    for n in window:
        voltage=volts[n]
        q=solve_ivp(derivative,(n*s.FRAME,(n+1)*s.FRAME),x,
                method="DOP853",max_step=s.FRAME/5.,rtol=1.e-9,
                atol=(1.e-13,1.e-10,1.e-14,1.e-11,1.e-10,1.e-11,1.e-8,1.e-17,1.e-15),
                dense_output=True)
        need(q.success,"continuous angular test")
        t=np.linspace(n*s.FRAME,(n+1)*s.FRAME,51)
        cols=q.sol(t)
        need(max(abs(cols[0]))<p.stroke and
             max(cols[0]-cols[2]+j.radius*abs(np.sin(cols[5])))<p.support,"backing reached")
        displacement.append(q.y[:,-1])
        forces.append(max(terms(ts,col,p,j)[-1] for ts,col in zip(t,cols.T,strict=True)))
        states.append(q.y[7,-1]-x[7])
        x=q.y[:,-1]
    return np.array(displacement).T,np.array(forces),np.array(states)


def trial():
    k=r.f.Optical()
    t=r.f.convert(r.f.a.settle(),k)
    t=replace(t,head=replace(t.head,level=.0004))
    goal=s.step_script(begin=.04,seek=.49,hold=.08,end=.07)
    pad=r.Pad(width=.003,guide=.00396)
    for read in ("edge","both"):
        for n in (48,192):
            input=s.frames(t.head,goal)
            signature=r.signature(t,k,pad,read)
            y=r.use(input,signature,n)
            impact=int(y["touch"][-1])
            for region,first,last in (("touch",impact-2,impact+20),("roll",10798,10890)):
                window=range(first,last)
                keys=("head","head_w","face","face_w","current","pitch","turn")
                now=np.array([y[key][first-1] for key in keys])
                ref,peak,impulse=run(y["voltage"],window,now,t.head,pad)
                a=slice(first,last)
                actual=y["direct"][a]
                need(sum(impulse)>0.,"missing pressure")
                rec=rounded(dict(reader=read,steps=n,case=region,first=first,last=last,
                  reference_gf=max(peak)/GF,peak_gf=max(y["peak"][a])/GF,
                  peak_delta_gf=max(abs(y["peak"][a]-peak))/GF,
                  avg_delta_gf=max(abs(actual-impulse))/(s.FRAME*GF),
                  relative_impulse=abs(sum(actual)/sum(impulse)-1.),
                  angle_udeg=max(abs(np.rad2deg(ref[5]-y["pitch"][a])))*1.e6,
                  current_uA=max(abs(ref[4]-y["current"][a]))*1.e6,
                  travel_nm=max(abs(ref[2]-y["face"][a]))*1.e9,
                  work_error_pJ=(ref[8,-1]-(y["shift_work"][last-1]-y["shift_work"][first-1]))*1.e12))
                log=dict(model=data_hash(signature.encode()),input=data_hash(input.tobytes()),
                   voltage=data_hash(y["voltage"][a].tobytes()),initial=list(now))
                yield rec,log


def main(record):
    rows,proof=zip(*trial(),strict=True)
    print(tab(rows))
    save(EVIDENCE/"roll_check.csv",tab(rows),record)
    meta=dict(build=r.rig()[1],source=digest(Path(__file__)),rig=digest(Path(r.__file__)),tests=proof)
    save(EVIDENCE/"roll_check.json",canonical(meta),record)


if __name__=="__main__":
    v=argparse.ArgumentParser(description=__doc__)
    v.add_argument("--record",action="store_true")
    main(v.parse_args().record)
