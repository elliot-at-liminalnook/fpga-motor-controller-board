"""Check magnetic force by pole integration, stored flux and external references."""
import csv,argparse
from pathlib import Path
from dataclasses import replace
import numpy as np
from scipy.integrate import solve_ivp
from ..held import digest,canonical,need
from ..baseline import tab,save
from . import EVIDENCE,GF
from . import magnet_pair as pair,winding_scan as scan,ironless as q
from .reference import rounded


def ordered():
    with (EVIDENCE/"windings.csv").open() as stream:catalog=list(csv.DictReader(stream))
    for d in (13.25,15.,17.):
        for mag in (q.SMALL,q.LARGE,pair.DISC):
            group=[x for x in catalog if x["magnet"]==mag.code and float(x["case_limit_mm"])==d]
            if group:
                a=min(group,key=lambda x:float(x["mW20"]))
                label=mag.code.split("-")[0]+"_"+str(round(d*100))
                yield label,scan.restore(a)


def verify(name,w):
    # The table is the proposed *plant* input to a separate time simulation.
    positions=np.linspace(-.005,.005,101)
    values=w.field(positions)
    fine=np.linspace(-.004,.004,1601)
    interp=max(abs(np.interp(fine,positions,values)-w.field(fine)))
    for x in (-.0026,-.00125,0.,.0008,.0015):
        k=float(w.field(x))
        fine=pair.radial(w,x,n=24,p=192)
        coarse=pair.radial(w,x,n=10,p=64)
        dx=1.e-7
        fd=(pair.flux(w,x+dx)-pair.flux(w,x-dx))/(2.*dx)
        yield rounded(dict(design=name,mm=1000.*x,force_N_A=k,disk_N_A=fine,flux_N_A=fd,
               disk10_N_A=coarse,disk10_ppm=1.e6*(coarse/k-1.),
               disk_ppm=1.e6*(fine/k-1.),flux_ppm=1.e6*(fd/k-1.),table_mN_A=interp*1.e3))


def references():
    r=[]
    for title,nr,nz,t,approx in (("Fig4",1,40,0.,.26),("Fig5",5,20,.005,.49)):
        v=abs(q.cylinder(nr,nz,t))
        r.append(rounded(dict(test=title,published=approx,predicted=v,unit="N",tolerance=.012,
                              residual=v-approx)))
    for m in (q.SMALL,q.LARGE):
        field=replace(m,remanence=1.48).axis(m.length*.5)*1.e4
        r.append(rounded(dict(test=m.code,published=6619,predicted=field,unit="G",
                              tolerance=1.,residual=field-6619)))
    return r


def interference(name,w):
    side=q.neighbor(w,w.pitch) if isinstance(w,pair.Double) else None
    for d in (.020,.030,.040,.060,.080,.100,.150):
        for like in ((1.,.96) if side else (1.,)):
            field,force,k=pair.separate(w,d,like)
            # Positive moment attracts the opposite winding. Magnitudes
            # are shown since the neighbour's orientation can reverse.
            yield rounded(dict(design=name,gap_mm=1000.*d,second_ratio=like,
                  tilt_mT=abs(field)*1.e3,static_N=force,static_gf=abs(force)/GF,
                  external_N_A=k,coil_gf=abs(k)*scan.HOME/(w.field(0.)*GF),
                  mirror_distance_mm=500.*d if like==1. else None,
                  internal_N=side))


def heat_capacity(w):
    # Bare copper only at 298 K. Exclude lead wire and all insulation.
    t=.298
    caloric=(17.72891+28.0987*t-31.25289*t*t+13.97243*t**3+.068611/t**2)/.063546
    return caloric*(w.length-w.leads)*np.pi*.25*w.wire.bare**2*8890.


def thermal(name,w):
    # One temperature and a trial path to room air. The end condition is
    # the end of the comparison range of the reversible magnet model.
    # Assign lead dissipation to the same thermal node conservatively.
    mass=heat_capacity(w)
    for pose in (-.0024,0.,.0014):
        hot=.318+120.*pose+(GF if pose>=0. else 0.)
        k20=float(w.field(pose))
        need(k20>0.,"positive force in useful range")
        def loss(T):
            current=hot/(k20*(1.+q.ALPHA*(T-20.)))
            return w.electrical(T)*current**2
        for ambient,K in ((25.,60.),(25.,150.),(35.,60.),(35.,150.),(35.,300.)):
            def heat(_,T):return (loss(T)-(T-ambient)/K)/mass
            def end(_,T):return T[0]-60.
            end.terminal=True
            y=solve_ivp(heat,(0.,300.),[ambient],rtol=1.e-8,atol=1.e-8,
                       max_step=2.,events=end,dense_output=True)
            need(y.success,"temperature integration")
            def at(t):return float(y.sol(t)[0]) if t<=y.t[-1] else None
            yield rounded(dict(design=name,position_mm=pose*1.e3,force_N=hot,C_J_K=mass,
                room_C=ambient,K_W=K,copper_mW60=1000.*loss(60.),max_K_W=(60.-ambient)/loss(60.),
                at10_C=at(10.),at60_C=at(60.),at300_C=at(300.),
                stop_s=float(y.t[-1]) if y.status==1 else None))


def evidence(record):
    folder={}
    def emit(name,group):
        path=EVIDENCE/(name+".csv")
        rows=list(group)
        need(rows,"no designs")
        print(name,len(rows),flush=True)
        save(path,tab(rows),record)
        folder[name]=digest(path)
    cases=list(ordered())
    refs=references()
    need(all(abs(r["residual"])<r["tolerance"] for r in refs),"paper or manufacturer field")
    emit("winding_reference",refs)
    emit("winding_selected",(dict(design=n,**(dict(middle=0,spacer_mm=0.)|scan.frame(w)),
                 inductance_mH=q.inductance(w)*1.e3) for n,w in cases))
    for name,method in (("winding_independent",verify),("winding_neighbors",interference),
                      ("winding_heat",thermal)):
        emit(name,(a for n,w in cases for a in method(n,w)))
    save(EVIDENCE/"winding_check.json",canonical(dict(source=digest(Path(__file__)),
              catalog=digest(EVIDENCE/"windings.csv"),solver=digest(Path(q.__file__)),
              magnets=digest(Path(pair.__file__)),scan=digest(Path(scan.__file__)),evidence=folder)),record)


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--record",action="store_true")
    evidence(cli.parse_args().record)
