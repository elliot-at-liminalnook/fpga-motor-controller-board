"""Compare a bending bridge with six taps on the same eight strain grids."""
from dataclasses import dataclass
from itertools import product
import argparse
import numpy as np

from ..baseline import tab,save
from ..held import need
from . import EVIDENCE,OUT,GF
from .hub_read import SIGMA
from .hub_warp import Moving,EVEN
from .radial import SKEW
from .reference import rounded,rms

SEED=1378187


@dataclass(frozen=True)
class Loads:
    where: np.ndarray   # position on rigid cap, mm
    push: np.ndarray    # force from object, N

    @property
    def answer(self):
        return self.push[:,[2,0,1]]*[-1.,1.,1.]


def examples():
    position=[[0.,0.],[1.,0.],[2.,0.],[3.,0.],[-3.,0.],[2.,2.],[0.,0.],
              [3.,0.],[-3.,0.],[0.,3.],[0.,0.],[3.,0.]]
    force=[[0.,0.]]*6+[[.6,0.]]*4+[[.3,-.45],[0.,.6]]
    w=np.column_stack((position,np.full(len(force),3.)))
    f=np.column_stack((force,-np.ones(len(force))))
    return Loads(np.tile(w,(2,1)),np.vstack((4.*f,10.5*f)))


def arbitrary(forces,count,seed,height=.0):
    # Draw different points and lateral directions even at the same force.
    rng=np.random.default_rng(seed)
    f=np.repeat(forces,count)
    n=len(f)
    def directions(a):
        return a[:,None]*np.column_stack((np.cos(phi),np.sin(phi)))
    phi=rng.uniform(-np.pi,np.pi,n)
    pts=directions(3.*np.sqrt(rng.uniform(size=n)))
    phi=rng.uniform(-np.pi,np.pi,n)
    relative=directions(.6*np.sqrt(rng.uniform(size=n)))
    # Include axial checks and shear-free tests within every load group.
    pts[::count]=0.
    relative[::5]=0.
    relative[::count]=0.
    p=np.column_stack((pts,3.+rng.uniform(-height,height,n)))
    F=np.column_stack((relative,-np.ones(n)))*f[:,None]
    return Loads(p,F)


def combine(*samples):
    return Loads(np.vstack([s.where for s in samples]),np.vstack([s.push for s in samples]))


def materials(seed=SEED):
    train=arbitrary([.02,1.,4.,6.,8.,10.5],16,seed)
    test=arbitrary([GF,.12,2.5,4.,7.3,10.5],20,seed+47,.6)
    return train,test


def solve_grid(problem,loads,linear=False,block=12):
    """Re-use the factorization, split loads into memory-limited batches."""
    fields=[]
    worst=0.
    for j in range(0,len(loads.push),block):
        a=slice(j,j+block)
        y,q=problem.run(loads.where[a],loads.push[a],linear)
        if not linear: worst=max(worst,problem.history[-1])
        fields.append(np.stack([problem.grids(y,linear,d) for d in (-.08,-.04,0.,.04,.08)]))
        if len(loads.push)>96 and not (j//block)%4:
            print(f"Equilibrated {min(j+block,len(loads.push))} of {len(loads.push)} loads",flush=True)
    return np.concatenate(fields,axis=3),worst


def interpolate(grids,d):
    """Measured strain at a slightly shifted grid by local interpolation."""
    s=d[:,:,None]/.04
    need(len(grids)==5 and np.max(abs(s))<=2.,"grid interpolation range")
    values=np.zeros_like(grids[0])
    for k,row in enumerate(grids,-2):
        coeff=1.
        for j in range(-2,3):
            if j!=k: coeff=coeff*(s-j)/(k-j)
        values+=coeff*row
    return values


@dataclass(frozen=True)
class Wires:
    shift: np.ndarray     # location of the grid centre on each blade
    gain: np.ndarray
    resist: np.ndarray
    excitation: float=5.

    def output(self,e,mode="six",delta=0.):
        # Input shape [four arms, two surfaces, loads]. Ratio to the
        # unloaded resistance includes strain and a post-calibration offset.
        R=self.resist[:,:,None]*(1.+self.gain[:,:,None]*(e+delta))
        if mode=="four":
            # Equal nominal dissipation. Read each midpoint individually.
            return .5*self.excitation*(R[:,0]/np.sum(R,axis=1)-.5).T
        need(mode=="six","tap arrangement")
        # Two series strings each use top and bottom of one arm and its
        # opposite. Read the three junctions against 1/4, 1/2, 3/4 supply.
        stacks=np.concatenate([R[:2],R[2:]],axis=1)
        part=np.cumsum(stacks,axis=1)
        v=part[:,:3]/part[:,3:4]-np.array([.25,.5,.75])[None,:,None]
        return self.excitation*v.reshape(6,-1).T

    def indicated(self,strain,mode="six",delta=0.):
        return self.output(strain,mode,delta)-self.output(np.zeros((4,2,1)),mode)


def unit(seed):
    r=np.random.default_rng([SEED,seed])
    return Wires(r.uniform(-.075,.075,(4,2)),2.1*r.uniform(.995,1.005,(4,2)),
                    120.*r.uniform(.997,1.003,(4,2)))


def channels(raw):
    if raw.shape[1]==4: return raw,np.zeros((len(raw),2))
    taps=raw.reshape(-1,2,3)
    # Undo centre-tap motion before interpreting each bending indication.
    lower=taps[:,:,0]-.5*taps[:,:,1]
    upper=taps[:,:,2]-.5*taps[:,:,1]
    return np.column_stack((lower,upper)),taps[:,:,1]


def inputs(raw,model):
    b,a=channels(raw)
    b=b*1.e3       # millivolts
    a=a*1.e4       # tenths of millivolts
    z=np.mean(b,axis=1)
    t=b[:,:2]-b[:,2:]
    v=np.sum(t*t,axis=1)
    linear=np.column_stack((b,a)) if raw.shape[1]==6 else b
    if model=="linear": return linear
    # Scalar effects of total bending, moment, and interaction between
    # moment and axial extension. Avoid learning one parameter per case.
    pressure=np.column_stack((linear,z*z,z*z*z,v,z*v))
    if raw.shape[1]==4: return pressure
    shear=np.sum(a*a,axis=1)
    cross=np.sum(a*t,axis=1)
    return np.column_stack((pressure,shear,cross,z*shear,z*cross))


def train(raw,answer,model):
    X=inputs(raw,model)
    # Discard near-null combinations of opposite bending channels.
    # Known loads carry no information about those extra variables.
    u,s,v=np.linalg.svd(X,full_matrices=False)
    keep=s>s[0]*.0009
    w=(v[keep].T/s[keep])@(u[:,keep].T@answer)
    return lambda observation:inputs(observation,model)@w


def axial_test(q,loads,tag):
    # A reference comparison before adding electronics. Force estimate
    # uses the centred reading at each grip load as an oracle calibration.
    rows=[]
    for normal in (True,False):
        field,state=q.run(loads.where,loads.push,normal)
        v=q.bridges(field,linear=normal).mean(axis=1)
        for i,load in enumerate(loads.answer):
            f=load[0]
            j=0 if i<len(v)//2 else len(v)//2
            rows.append(rounded(dict(mesh=tag,linear=int(normal),point=i,force_N=f,
                x_mm=loads.where[i,0],y_mm=loads.where[i,1],sx_N=load[1],sy_N=load[2],
                down_um=-1000.*state[2,i],rotation_mrad=1000.*np.linalg.norm(state[3:,i]),
                level_uV=v[i]*1.e6,error_gf=(v[i]/v[j]-1.)*f/GF,
                iterations=0 if normal else len(q.history)),7))
    return rows


def geometry(record):
    rows=[]
    for n,l in ((1,1),(1,2),(2,1),(2,2)):
        a=axial_test(Moving(n=n,layers=l),examples(),f"{n}x{l}")
        print(n,l,*(round(a[-12+i]["error_gf"],5) for i in (3,6,7,8,9,11)),flush=True)
        rows+=a
    save(EVIDENCE/"post.csv",tab(rows),record)


def experiment(i,e,fit,test):
    rng=np.random.default_rng([774,i])
    wire=unit(i)
    covered=len(fit.push)
    true=test.answer
    y=interpolate(e,wire.shift)
    # Training and test have independent pressure reference and voltage
    # noise. Reference uncertainty omitted from the evaluation truth.
    reference=fit.answer+rng.normal(0.,.02*GF,fit.push.shape)
    delta=rng.uniform(-.25e-6,.25e-6,(4,2,1))
    for mode in ("four","six"):
        signal=wire.indicated(y,mode)
        rail=abs(wire.output(y,mode)).max()
        dry=signal[covered:]
        hot=wire.indicated(y[:,:,covered:],mode,delta)
        measured=signal[:covered]+rng.normal(0.,SIGMA/16.,signal[:covered].shape)
        noise=rng.normal(0.,SIGMA,dry.shape)
        for form in ("linear","physics"):
            estimator=train(measured,reference,form)
            static=estimator(dry)
            cold=estimator(dry+noise/np.sqrt(72.))
            warm=estimator(hot+noise/np.sqrt(72.))
            instant=estimator(dry+noise)
            yield dict(unit=i,mode=mode,model=form,peak_mV=rail*1000.,truth=true,
                    quiet=(static-true)/GF,cold=(cold-true)/GF,warm=(warm-true)/GF,
                    raw=(instant-true)/GF)


def score(rows):
    g=rows[0]
    truth=np.vstack([r["truth"] for r in rows])
    def a(k): return np.vstack([r[k] for r in rows])
    def q(x,p=95):return np.percentile(abs(x),p)
    return rounded(dict(mode=g["mode"],model=g["model"],trials=len(truth),devices=len(rows),
           worst_mV=max(r["peak_mV"] for r in rows),
           dry95_gf=q(a("quiet")[:,0]),drymax_gf=q(a("quiet")[:,0],100),
           heavy_dry95_gf=q(a("quiet")[truth[:,0]>=10.,0]),
           dry_shear95_gf=q(np.linalg.norm(a("quiet")[:,1:],axis=1)),
           instant95_gf=q(a("raw")[:,0]),rms_noise_gf=rms((a("raw")-a("quiet"))[:,0]),
           hold95_gf=q(a("cold")[:,0]),heavy95_gf=q(a("cold")[truth[:,0]>=10.,0]),
           warm95_gf=q(a("warm")[:,0]),cold_shear95_gf=q(np.linalg.norm(a("cold")[:,1:],axis=1)),
           hot_shear95_gf=q(np.linalg.norm(a("warm")[:,1:],axis=1))),7)


def main(record):
    rows=[]
    for style,scale in (("even",EVEN),("skew",SKEW)):
        q=Moving(n=1,layers=2,scale=scale)
        a,b=materials()
        raw,worst=solve_grid(q,combine(a,b,examples()))
        e=raw[:,:,:,:len(a.push)+len(b.push)]
        print(style,"max equilibrium residual",worst,flush=True)
        results=[r for i in range(48) for r in experiment(i,e,a,b)]
        for mode,form in product(("four","six"),("linear","physics")):
            data=score([r for r in results if r["mode"]==mode and r["model"]==form])
            print(style,mode,form,*(data[k] for k in ("dry95_gf","heavy95_gf","hold95_gf",
                  "warm95_gf","cold_shear95_gf","hot_shear95_gf")),flush=True)
            rows.append(dict(cell=style,seed=SEED,**data))
        OUT.mkdir(parents=True,exist_ok=True)
        np.save(OUT/("post_"+style+".npy"),raw,allow_pickle=False)
    save(EVIDENCE/"post_read.csv",tab(rows),record)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    p.add_argument("--geometry",action="store_true")
    args=p.parse_args()
    (geometry if args.geometry else main)(args.record)
