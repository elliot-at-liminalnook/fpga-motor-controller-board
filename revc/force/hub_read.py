"""Calibrate a normal force from four flexure voltages under unknown load shifts."""
import argparse
import numpy as np

from ..baseline import tab,save
from ..held import need
from . import EVIDENCE,OUT,GF
from .hub import Cell
from .hub_solid import solve
from .radial import SKEW,EVEN
from .reference import rounded


SELECT=Cell(length=1.,active=1.1,gf=2.1,at=1.15)
SEED=3251770
SIGMA=.37e-6
TARGET=10.5


def roots(sol):
    """Quadratic interpolation for independent foil registration error.

    The ends of each active grid remain in the same element on a uniform
    half-mm mesh for all shifts used here. They average the surface
    displacement in the same radial direction as the gauge.
    """
    c=sol.c
    for x in (c.at-.5*c.length,c.at+.5*c.length):
        u=x/sol.size[0]
        need(abs(u-round(u))*sol.size[0]>.10,"grid edge crosses a cell")
    grids=np.stack([sol.gauge(d)[:,0,:,:] for d in (-.1,0.,.1)])
    def at(d):
        s=np.array(d)[:,:,None]/.1
        need(s.shape==(4,2,1) and abs(s).max()<=1.,"registration")
        return grids[1]+.5*s*((1.+s)*grids[2]-(1.-s)*grids[0]-2.*s*grids[1])
    return at


def pattern(sol,x,y,sx,sy,force,load):
    """Map measured load points to basis vectors, with shear applied
    3 mm above the hub. Only the post has an exact linear decomposition.
    Direct application selects the actual patch solution."""
    k=sol.labels.index
    v=np.zeros((len(x),len(sol.labels)))
    v[:,k("center")]=1.
    if load=="post":
        v[:,k("center")]-=(x+y)/3.
        v[:,k("edge")]=x/3.
        v[:,k("north")]=y/3.
    else:
        raise ValueError("central post is required for this calibration")
    v[:,k("shear_x")]=sx
    v[:,k("shear_y")]=sy
    v[:,k("yaw")]=x*sy-y*sx
    return v*np.asarray(force)[:,None]


def train(sol):
    points=[]
    for load in (4.,10.5):
        for x,y in ((0.,0.),(-2.5,0.),(2.5,0.),(0.,2.5),(0.,-2.5)):
            points.append((x,y,0.,0.,load))
        for a in np.arange(8)*(.25*np.pi):
            points.append((0.,0.,.5*np.cos(a),.5*np.sin(a),load))
    x,y,s,t,f=np.array(points).T
    return pattern(sol,x,y,s,t,f,"post"),f


def read(v,g,volts,offset=None):
    # Each individual signal is one bridge midpoint relative to an
    # independent half excitation. Form the voltage *before* calibration.
    x=np.einsum("kj,rsj->krs",v,g)
    if offset is not None: x+=offset
    a,b=(1.+x).transpose(2,0,1)
    return volts*(a/(a+b)-.5)


def fit(V,f,rank=3):
    # Omit the weakest mode by default, since independent measurements
    # of more than two moments are implausible on this symmetric shape.
    u,s,v=np.linalg.svd(V,full_matrices=False)
    need(s[rank-1]>s[0]*1.e-5,"independent bridge responses")
    return (v[:rank].T/s[:rank])@(u[:,:rank].T@f)


def axial(V,f):
    common=V.mean(axis=1)
    return np.full(4,.25*(common@f)/(common@common))


def batch(sol,index,volts=3.,seed=SEED,count=96,moves=128):
    need(sol.c.length==1. and sol.c.active==1.1,"one millimetre grid")
    place=roots(sol)
    cal,F=train(sol)
    c=sol.c
    rng=np.random.default_rng(seed)
    n=np.array([sol.labels.index("center")])
    out=[]
    for unit in range(count):
        d=rng.uniform(-.075,.075,(4,2))
        gain=c.gf*(1.+rng.uniform(-.005,.005,(4,2)))
        g=place(d)*gain[:,:,None]
        response=read(cal,g,volts)
        reference=F+rng.normal(0.,GF*.02,len(F))
        training=response+rng.normal(0.,SIGMA/16.,response.shape)
        centre=np.zeros((1,len(sol.labels)))
        centre[:,n]=1.
        single=read(centre,g,volts)
        weights={"centred":axial(single,np.ones(1)),"calibrated":fit(training,reference),
                 "clean_fit":fit(response,F)}
        r=3.*np.sqrt(rng.random(moves))
        angle=rng.uniform(-np.pi,np.pi,moves)
        sx=rng.uniform(-np.pi,np.pi,moves)
        t=.60*np.sqrt(rng.random(moves))
        cs=t*np.cos(sx)
        sn=t*np.sin(sx)
        x,y=r*np.cos(angle),r*np.sin(angle)
        P=pattern(sol,x,y,cs,sn,np.full(moves,TARGET),"post")
        dry=read(P,g,volts)
        # Deliberate changes after calibration. Each entry has one
        # constant thermal mismatch, not new random noise at every sample.
        offset=rng.uniform(-1.,1.,(4,2))*gain*.25e-6
        thermal=read(P,g,volts,offset=offset)
        for (key,w) in weights.items():
            quiet=(dry@w-TARGET)/GF
            drift=(thermal@w-TARGET)/GF
            def single_test(name,v):
                e=abs(v)
                return {name+"_95_gf":np.percentile(e,95),name+"_max_gf":max(e)}
            a=single_test("residual",quiet)|single_test("hot",drift)
            standard=SIGMA*np.linalg.norm(w)/GF
            out.append(dict(state=index,unit=unit,volts=volts,method=key,seed=seed,
                    noise_gf=standard,span_uV=single.mean()*c.load*1.e6,
                    noise_uV=SIGMA*1.e6,weight_spread=np.ptp(w)/np.mean(w),
                    bias_gf=np.mean(quiet),drift_gf=np.mean(drift-quiet),**a))
    return out


def summary(rows):
    sample=rows[0]
    q=lambda name,p:np.percentile([abs(r[name]) for r in rows],p)
    return rounded(dict(state=sample["state"],method=sample["method"],volts=sample["volts"],
          units=len(rows),seed=sample["seed"],signal_uV=q("span_uV",50),
          median_noise_gf=q("noise_gf",50),p95_noise_gf=q("noise_gf",95),
          median_error_gf=q("residual_95_gf",50),max95_gf=q("residual_max_gf",95),
          max_gf=q("residual_max_gf",100),drift95_gf=q("drift_gf",95),
          hot95_gf=q("hot_max_gf",95),spread95=q("weight_spread",95)),7)


def main(record):
    rows=[]
    complete=[]
    for tag,s in (("balanced",EVEN),("skew",SKEW)):
        sol=solve(SELECT,2,2,True,s)
        for volts in (3.,5.):
            samples=batch(sol,tag,volts)
            for method in ("centred","calibrated","clean_fit"):
                g=[r for r in samples if r["method"]==method]
                row=summary(g)
                print(tag,volts,method,*(row[k] for k in
                      ("median_noise_gf","median_error_gf","max95_gf","drift95_gf","hot95_gf")),flush=True)
                rows.append(row)
            complete+=samples
    OUT.mkdir(parents=True,exist_ok=True)
    (OUT/"hub_read.csv").write_text(tab(complete))
    save(EVIDENCE/"hub_read.csv",tab(rows),record)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    main(p.parse_args().record)
