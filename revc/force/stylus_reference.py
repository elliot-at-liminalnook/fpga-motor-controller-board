"""Separate ODE around impact and a continuous target for pressure feedback."""
from dataclasses import replace
import argparse

import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq

from ..baseline import save,tab
from ..held import need
from . import EVIDENCE,GF
from . import stylus as s
from .stylus_tune import poles
from .stylus_panel import sample,TRAIN
from .reference import rounded


def replay(p,y,lo,hi):
    # The actual applied zero-order-held voltage is the input. Use a
    # separate continuous solution up to each subsequent hold boundary.
    # The stationary fixture has no rubbing or moving wall for this check.
    need(p.dry==0. and 0<lo<hi<len(y["j"]),"oracle span")
    state=np.array([y[k][lo-1] for k in ("head","head_w","face","face_w","current")]+[0.])
    def external(point):
        depth=point[2]-p.level
        if depth<0.:return 0.
        ratio=1. if not p.onset else min(1.,depth/p.onset)
        return p.wall*depth+p.drag*max(0.,point[3])*ratio
    def edge(t,state):return state[2]-p.level
    def ode(t,state):
        a,b,g,h,i,impulse=state
        # The carrier is at rest at zero. No limits are encountered.
        x=min(1.,max(-1.,a/.00475))
        k=p.BL*(1.-p.curve*(.42*x*x+.055*x**3+.10*x**4))
        forward=(a-g)*p.skin+(b-h)*p.loss
        reaction=external(state)
        motor=k*i-p.centre*a-p.bias-p.viscous*b
        return (b,(motor-forward)/p.carrier,h,(forward-reaction)/p.disk,
                (volts-p.ohm*i-k*b)/p.inductance,reaction)
    peak=v_error=x_error=i_error=0.
    crossing=[]
    for frame in range(lo,hi):
        volts=y["voltage"][frame]
        a=solve_ivp(ode,(0.,s.FRAME),state,method="DOP853",rtol=2.e-9,
                  atol=(1.e-13,1.e-10,1.e-14,1.e-11,1.e-10,1.e-17),
                  events=edge,dense_output=True,max_step=s.FRAME/12.)
        need(a.success,"independent initial impact")
        for t in a.t_events[0]:
            q=a.sol(t)
            if q[3]>0.:
                crossing.append((frame-lo)*s.FRAME+t)
                if not p.onset:peak=max(peak,p.drag*q[3])
        trace=a.sol(np.linspace(0.,s.FRAME,251))
        need(max(abs(trace[0]))<p.stroke and max(trace[0]-trace[2])<p.support,
             "reference requires free travel")
        depth=trace[2]-p.level
        factor=np.clip(depth/p.onset,0.,1.) if p.onset else (depth>=0.)
        total=np.maximum(0.,depth)*p.wall+p.drag*np.maximum(trace[3],0.)*factor
        peak=max(peak,np.max(total))
        state=a.y[:,-1]
        v_error=max(v_error,abs(state[3]-y["face_w"][frame]))
        x_error=max(x_error,abs(state[2]-y["face"][frame]))
        i_error=max(i_error,abs(state[4]-y["current"][frame]))
    need(crossing,"missing oracle impact")
    actual=max(y["peak"][lo:hi])
    ref=state[-1]
    return dict(oracle_gf=peak/GF,simulated_gf=actual/GF,
                relative_percent=100.*(actual/peak-1.),onset_us=crossing[0]*1.e6,
                impulse_percent=100.*(sum(y["direct"][lo:hi])/ref-1.),
                peak_position_nm=x_error*1.e9,peak_speed_mm_s=v_error*1000.,
                peak_current_uA=i_error*1.e6)


def impact():
    for device in (0,3,25,30):
        for scale in (0.,.000001,.0001):
            p=replace(sample(device,TRAIN),onset=scale,dry=0.)
            c=poles(155.,prefilter=1.,launch=.030,arrival=.0022,count=3.,poke=.004)
            cmd=s.step_script(seek=.45)
            for n in (48,192):
                y=s.simulate(p,c,s.frames(p,cmd),n)
                k=int(y["touch"][-1])
                r=replay(p,y,k-2,k+12)
                yield rounded(dict(tool=device,depth_um=scale*1.e6,steps=n,hit=k,**r))


def step():
    # Test the expected closed-loop shape with no mounting errors in
    # continuous contact. The actual plant still has two masses, electrical
    # dynamics, sampled voltage, gauge settling and physical object stiffness.
    for rate in (90.,120.,155.,180.,210.,250.):
        def graph(x):return 1.-(1.+rate*x)*np.exp(-rate*x)
        root=lambda f:brentq(lambda t:graph(t)-f,0.,.2)
        nominal=1000.*(root(.9)-root(.1))
        p=s.Head(noise=0.,pitch=0.,i_pitch=0.,v_step=0.,curve=0.,outboard=0.)
        c=poles(rate,prefilter=1.,launch=.03,poke=.004)
        cmd=s.step_script(seek=.35,hold=.125)
        y=s.simulate(p,c,s.frames(p,cmd),96)
        start=np.where(cmd>GF)[0][0]
        stop=np.where(cmd>GF)[0][-1]+1
        f=y["force"][start:stop]/GF
        equilibrium=np.mean(y["force"][start-100:start])/GF
        target=graph((np.arange(len(f))+.5)*s.FRAME)
        ideal=equilibrium+.25*target
        at=lambda v:s.when(f>equilibrium+.25*v)
        a,b=at(.1),at(.9)
        need(a>=0 and b>a,"no rising edge")
        yield rounded(dict(rate=rate,nominal_ms=nominal,actual_ms=(b-a)*.05,
            peak_gf=max(f),gain=(np.mean(f[-100:])-equilibrium)/.25,
            discrepancy_gf=max(abs(f-ideal)),max_current_A=max(y["max_i"]),
            trip=int(y["trip"][-1])))


def main(record):
    cross=list(impact())
    save(EVIDENCE/"stylus_oracle.csv",tab(cross),record)
    for n in (48,192):
        print(n,*[max(abs(x[k]) for x in cross if x["steps"]==n)
              for k in ("relative_percent","impulse_percent","peak_position_nm","peak_speed_mm_s")])
    r=list(step())
    save(EVIDENCE/"stylus_response.csv",tab(r),record)
    print(tab(r))


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--record",action="store_true")
    main(cli.parse_args().record)
