"""Reintegrate the exposed contact from carrier motion alone near impact."""
import argparse
from functools import lru_cache
from math import sin,cos,sqrt
from pathlib import Path
import numpy as np
from scipy.integrate import solve_ivp
from scipy.interpolate import CubicHermiteSpline
from . import facearea as r,gel_trials as t,layer,EVIDENCE,GF
from ..baseline import save,tab
from .reference import rounded
from ..held import digest,canonical,need

a,k=r.a,r.k
SAMPLE=(0,1,3,8,12,14,19,21,23,29,39,45)


@lru_cache
def refined():
    # Use a different independent variable and interpolate the ratio to
    # the half-space load, rebuilding the contact with twice as many rings.
    x=np.linspace(0.,3.,193)
    return x,np.array([layer.parabola(j,.49,n=512)[0] for j in x])


def force_table(sheet):
    need(sheet.mode==1,"refine bonded layer")
    u,p=refined()
    h=sheet.thickness
    radius=sheet.radius
    scale=4./3.*sheet.young/(1.-.49**2)
    def normal(d):
        if d<=0.:return 0.
        width=sqrt(radius*d)
        if width>u[-1]*h:raise ValueError("profile range")
        return scale*width*d*np.interp(width/h,u,p)
    return normal


def independent(y,m,sheet,speed_factor,duration=26):
    # Replay from two ms before first contact. Keep only carrier motion
    # after initialization. Compare with the omitted channels afterward.
    pad=m.pad
    p=m.t.head
    j=int(y["touch"][-1])
    first=j-40
    last=j+duration*20
    need(first>0 and last<len(y["j"]) and pad.start==pad.finish,"fixed contact replay")
    dt=a.s.FRAME
    selection=slice(first,last)
    seconds=np.arange(last-first)*dt
    head=CubicHermiteSpline(seconds,y["head"][selection],y["head_w"][selection])
    offset=pad.start
    r=pad.radius
    pressure=force_table(sheet)
    initial=[y[z][first] for z in ("face","face_w","pitch","turn")]+[0.,0.]
    def system(t,u):
        z,w,q,omega,b,total=u
        xc=float(head(t))
        vc=float(head(t,1))
        cs=cos(q)
        sn=sin(q)
        normal=pressure(z-p.level-offset*sn-b)
        rate=w-offset*cs*omega
        # Compute object speed first by balancing object damping and the
        # rate-dependent covering. The production model solves for load.
        v=(normal-p.wall*b)/p.drag
        if rate>v:
            v=(normal*(1.+speed_factor*rate)-p.wall*b)/(p.drag+speed_factor*normal)
        load=normal*(1.+speed_factor*max(rate-v,0.))
        if xc-z+abs(r*sn)>p.support:raise ValueError("backing engaged")
        spring=p.skin*(xc-z)+p.loss*(vc-w)
        couple=(p.skin*sn+p.loss*cs*omega)*r*r
        turn=((offset*load-couple)*cs-pad.guide*q-pad.viscous*omega)/pad.inertia
        return w,(spring-load)/p.disk,omega,turn,v,load
    state=solve_ivp(system,(0.,seconds[-1]),initial,method="DOP853",max_step=dt,
              atol=[1.e-12,1.e-10,1.e-10,1.e-8,1.e-14,1.e-15],rtol=2.e-7,dense_output=True)
    need(state.success,"trajectory integration")
    y1=state.sol(seconds)
    test=slice(first+1,last)
    load=np.diff(y1[-1])/(dt*GF)
    native=y["force"][test]/GF
    elapsed=seconds[1:]-40*dt
    direct=abs(y1[0]-y["face"][selection])
    return rounded(dict(frames=len(load),new_peak_gf=max(load),prior_peak_gf=max(native),
           peak_diff_gf=max(load)-max(native),error_gf=max(abs(load-native)),
           rms_gf=np.sqrt(np.mean((load-native)**2)),
           position_nm=1.e9*max(direct),object_nm=1.e9*max(abs(y1[4]-y["recess"][selection])),
           angular_urad=1.e6*max(abs(y1[2]-y["pitch"][selection])),
           early_ms=1000.*elapsed[np.argmax(load)],solver_steps=len(state.t)-1))


def case(i,mode,steps):
    if mode=="fast":
        match=next(x for x in t.trials(i) if x[0]=="fast" and x[3]==.05)
        _,m,p,g,_,rate,_=match
    else:
        near=r.b.b
        gap=None if mode=="small" else r.b.p_gap(i,r.b.SEED)
        m,_,_=near.model(i,8,.025,material="D63_1500",gap=gap,reach=.00155 if gap else .0005)
        g=.025
        rate=2.
        p=k.material(i,r.b.SEED)
    x,y,signals=k.run(m,p,rate,g,steps=steps,wait=1.5 if mode=="reach" else .75)
    return dict(device=i,test=mode,steps=steps,accepted=x["ready"],
                **independent(y,m,p,rate)),signals


def sources():
    return dict(source=digest(Path(__file__)),sphere=digest(Path(layer.__file__)),
                cases=digest(Path(t.__file__)),generation=digest(Path(r.b.__file__)),
                driver=r.b.b.sources())


def main(record):
    logs=[]
    rows=[]
    for i in SAMPLE:
        for name in ("fast","small","reach"):
            for steps in (48,192) if i in (0,8,19,39) else (48,):
                x,h=case(i,name,steps)
                logs.append(h)
                rows.append(x)
        print(i,len(rows),max(z["error_gf"] for z in rows),flush=True)
    save(EVIDENCE/"replay_film.csv",tab(rows),record)
    save(EVIDENCE/"replay_film.json",canonical(dict(plant=sources(),signals=logs)),record)


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--record",action="store_true")
    main(cli.parse_args().record)
