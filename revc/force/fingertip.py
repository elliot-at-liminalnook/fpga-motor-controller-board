"""One precise reading for grip and six supporting channels on a common spring."""
import argparse
from dataclasses import replace
import numpy as np

from ..baseline import tab,save
from ..held import need
from . import EVIDENCE,OUT,GF
from .post import arbitrary,combine,Loads,solve_grid,SIGMA,unit,interpolate,Moving
from .ladder import MIX,HIGH,LOW,FAST,LONG,VOLTS,sample,learn,COARSE

FRESH=7016283
SCALE=(.986,.978,1.025,1.007)


def validation():
    a=arbitrary([.02,1.,4.,6.,8.,10.5],16,FRESH)
    b=arbitrary([GF,.12,1.4,4.,7.4,10.5],24,FRESH+13,.8)
    # An extra gram-force at each contact, sharing the original
    # tangential force and position. No simulated noise is repeated.
    plus=b.push.copy()
    plus[:,2]-=GF
    return a,b,Loads(b.where.copy(),plus)


def challenge():
    a,b,d=validation()
    q=Moving(n=2,layers=1,scale=SCALE)
    g,res=solve_grid(q,combine(a,b,d))
    need(res<1.e-8 and np.isfinite(g).all(),"post equilibrium")
    OUT.mkdir(parents=True,exist_ok=True)
    np.save(OUT/"post_test.npy",g,allow_pickle=False)
    return g


def wire_state(wire,field,exc,lead):
    # Copper round trip of one lead pair scaled to length. Cables
    # are equal in the static calibration. Transfer length is kept
    # separate from resistance remaining after a change in temperature.
    if lead:
        resistance=wire.resist+.44*lead
        gain=wire.gain*wire.resist/resistance
        wire=replace(wire,resist=resistance,gain=gain)
    return sample(wire,field,exc=exc)


def evaluate(grids,i,mode=MIX,fault="stable",form="six",exc=VOLTS,*,local=False):
    a,b,d=validation()
    # New registrations. Independently vary the eight active grids.
    r=np.random.default_rng([FRESH,i])
    wire=unit(i+1337)
    field=interpolate(grids,wire.shift)
    m,n=len(a.push),len(b.push)
    need(field.shape==(4,2,m+2*n),"reference coverage")
    combine=fault in ("combined","matched","matched_tare")
    L={"one_m":1.,"short":.02,"uniform":1.,"one_hot":1.}.get(fault,.02 if combine else 0.)
    off=np.zeros((4,2,1))
    V=wire_state(wire,field,exc,L)
    ref=wire_state(wire,off,exc,L)
    gain=np.r_[r.uniform(-.003,.003,6),r.uniform(-.001,.001)]
    on=V*(1.+gain)
    zero=ref*(1.+gain)
    z=mode.apply(zero,r.normal(size=(1,7)),100.)
    cal=mode.apply(on[:m],r.normal(size=(m,7)),40.)-z
    reference_sigma=.2 if fault=="jig" else .02
    truth=a.answer+GF*reference_sigma*r.normal(size=(m,3))
    F=learn(cal,truth,form)
    H=learn(cal,truth,"vectors")
    # All variation below occurs AFTER calibration. The force and shear
    # channels can use different polynomials on the same readings.
    term=r.uniform(-1.,1.,(4,2,1))
    shift=np.zeros_like(term)
    if fault in ("foil","foil_big"):shift=term*(.25e-6 if fault=="foil" else 1.e-6)
    if L:
        change=.1*term
        if fault=="uniform": change=np.full_like(term,.1)
        if fault=="one_hot": change=np.zeros_like(term);change[0,0]=.1
        shift=.44*L*.0039*change/(wire.resist*wire.gain)[:,:,None]
    if combine:
        r3=np.random.default_rng([FRESH,i,818])
        amp=.25e-6 if fault=="combined" else .05e-6
        shift+=r3.uniform(-amp,amp,shift.shape)
    new=wire_state(wire,field[:,:,m:]+shift,exc,L)*(1.+gain)
    r2=np.random.default_rng([FRESH,i,701])
    if fault in ("drift","converter","drift_fresh") or combine:
        # Equivalent residual drift per kelvin. Include a traceable
        # instrument-scale estimate and preserve separate warm variants.
        kelvin=1. if fault!="converter" else 4.
        u=r2.uniform(-1.,1.,7)
        bias=u*kelvin*np.r_[np.full(6,.215e-6),10.e-9]
        mul=1.+kelvin*r2.uniform(-1.,1.,7)*np.r_[np.full(6,25.e-6),.5e-6]
        new=new*mul+bias
        if fault=="drift_fresh":z=z*mul+bias
        if fault=="matched_tare":
            # A separately confirmed zero at the changed temperature.
            z=mode.apply(wire_state(wire,shift,exc,L)*(1.+gain)*mul+bias,
                         r2.normal(size=(1,7)),100.)
    if fault=="ratio":
        # One percent auxiliary excitation shift. The primary is
        # ratiometric and the tap references move with the supply.
        new[:,:6]*=1.01
    if fault=="reference" or combine:
        # Residual tracking error in the measured ratio, uniform across
        # auxiliary channels. The main input is independently ratiometric.
        new[:,:6]*=1.+r2.uniform(-50.e-6,50.e-6)
    # The irregular physical cases and both endpoints of each step are
    # fixed across acquisition choices. The reported differences include
    # the finite duration of each independent voltage measurement.
    if local:return new[:n]-z,H,b.answer
    noise=r.normal(size=new.shape)
    measured=mode.apply(new,noise,mode.ms)-z
    out=F(measured)
    force=out[:n,0]
    side=H(measured[:n])[:,1:]
    true=b.answer
    s=np.linalg.norm(side-true[:,1:],axis=1)
    return np.column_stack((true[:,0],(force-true[:,0])/GF,s/GF,
             (out[n:,0]-force)/GF,abs(V).max()*np.ones(n)*1000.,
             np.max(abs(V[:,:6]+(np.array([.25,.5,.75]*2)-.5)*exc))*np.ones(n),
             np.full(n,np.max(abs(V[:,6]))*1000.)))


def score(data,mode,fault,form):
    x=np.vstack(data)
    target,diff,side,step,mv,absolute,main=x.T
    q=lambda v,p=95:float("%.8g"%np.percentile(abs(v),p))
    strong=target>=10.
    light=target<=.12
    return dict(method=form,readout=mode.name,condition=fault,seed=FRESH,ms=mode.ms,units=len(data),
        points=len(x),force95_gf=q(diff),force99_gf=q(diff,99),max_gf=q(diff,100),
        light95_gf=q(diff[light]),strong95_gf=q(diff[strong]),
        step95_gf=q(step-1.),step_pass=int(sum(abs(step-1.)<=.25)),
        absolute_pass=int(sum(abs(diff)<=.25)),side95_gf=q(side),heavy_side95_gf=q(side[strong]),
        peak_mV=q(mv,100),tap_V=q(absolute,100),main_mV=q(main,100))


def trial(raw,mode=MIX,fault="stable",form="six",count=48):
    return score([evaluate(raw,i,mode,fault,form) for i in range(count)],mode,fault,form)


def main(record):
    # Always solve fresh. The optional numerical file is for exploration
    # only. It cannot substitute for the current equations in this command.
    raw=challenge()
    rows=[]
    correlated=replace(MIX,name="overlap",overlap=True)
    for mode in (MIX,FAST,LONG,HIGH,LOW,replace(LOW,name="simple_raw",ms=0.),correlated):
        forms=("one","moment","linear","six","vectors") if mode==MIX else ("six",)
        for form in forms:
            s=trial(raw,mode,form=form)
            rows.append(s)
            print(mode.name,form,*(s[k] for k in ("force95_gf","strong95_gf","step95_gf",
                    "step_pass","side95_gf")),flush=True)
    for fault in ("foil","foil_big","one_m","short","uniform","one_hot","jig",
                  "drift","drift_fresh","converter","ratio"):
        s=trial(raw,fault=fault)
        rows.append(s)
        print(fault,*(s[k] for k in ("force95_gf","strong95_gf","step95_gf",
                "step_pass","side95_gf")),flush=True)
    for fault in ("ratio","reference","combined","matched","matched_tare"):
        s=trial(raw,mode=correlated,fault=fault)
        rows.append(s)
        print(fault,*(s[k] for k in ("force95_gf","strong95_gf","step95_gf",
                "step_pass","side95_gf")),flush=True)
    save(EVIDENCE/"fingertip.csv",tab(rows),record)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    main(p.parse_args().record)
