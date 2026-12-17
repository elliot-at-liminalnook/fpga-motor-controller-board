"""Grasp trials. The plant owns the object. Controllers receive only delayed signals."""
import ctypes as ct
from functools import lru_cache
import argparse
import numpy as np
from . import integrate as I,lab,jobs as J
from .team.manip.model import objects
from .integrate import B,SEED,N,check,finger

FIELDS=("arm height speed center slideL slideR floor shear reading balance command left "
        "right peak xL xR gapL gapR travel trip alarm opening estimated amps").split()
H=J.HZ
EVENT=44000


@lru_cache
def bank(seed):
    return objects(N,seed=seed)


def fixture(p,compliance):
    return p.modify(world=I.C.STATION_OBJECT|dict(pad=compliance))


def grip(ps,i,seed,delay=-1.,drop=1.,refine=1,rate=100.,shear=True):
    o=bank(seed)
    mass,mu,kin,k,gap=[o[x][i] for x in ("m","mu","kin","kobj","gap")]
    v=np.array([mass,*mu,kin,*.8*k,*gap,delay,refine,o["seed"][i],drop,rate,shear],float)
    a,b=[fixture(p,1./ki) for p,ki in zip(ps,k)]
    n=56000 if delay<0 else 84000
    out=np.empty((n,len(FIELDS)))
    why=ct.create_string_buffer(256)
    fn=B.native("sim").grip
    A=lab.A
    fn.argtypes=[ct.c_int,A,ct.c_int,A]*2+[A,ct.c_int,ct.c_int,A,ct.c_char_p,ct.c_uint]
    status=fn(*lab.args(a),*lab.args(b),v,n,len(FIELDS),out,why,len(why))
    check(status==0,why.value.decode())
    return lab.records(FIELDS,out)


def health(y):
    return dict(peak_N=float(max(y.peak)),trip=int(y.trip.max()>0),
                travel_mm=float(y.travel.max()*1000),balance_J=float(abs(y.balance).max()),
                slide_mm=1000.*max(float(abs(np.diff(x,prepend=0.)).sum()) for x in (y.slideL,y.slideR)))


def valid(d):
    return not d["trip"] and d["travel_mm"]<=8.


def height(y):
    # Find a continuous run, including both endpoints.
    starts=np.flatnonzero(y.height[18000:52001]<.018)
    return bool(np.max(np.diff(np.r_[-1,starts,34001]))>4001)


def carry(y):
    d=health(y[:52001])
    return dict(d,success=int(valid(d) and d["slide_mm"]<=1. and d["peak_N"]<=6. and height(y)),
                height_mm=float(y.height[52000]*1e3))


def traction(y,z):
    check(np.array_equal(y[:EVENT],z[:EVENT]),"event leaked")
    d=health(y)
    c=health(z)
    diff=np.maximum(abs(y.slideL-y.slideL[EVENT-1]),abs(y.slideR-y.slideR[EVENT-1]))
    alarm=J.first(y.alarm>0)
    onset=EVENT+J.first(diff[EVENT:]>.000020)
    moved=onset<len(y)
    cutoff=min(onset+5000,len(y))
    detected=EVENT<=alarm<min(cutoff,len(y))
    false=bool(z.alarm.max() or alarm<EVENT)
    recovered=not moved or (cutoff<len(y) and J.worst(y.speed[cutoff:])<.001)
    def held(v,a):
        return valid(a) and a["slide_mm"]<=2 and a["peak_N"]<=7.5 and min(v.height[EVENT:])>=.018
    ok=held(y,d) and held(z,c) and recovered and not false and (not moved or detected)
    return dict(d,success=int(ok),moved=int(moved),detected=int(detected),
                alarm_ms=(alarm-EVENT)/20 if alarm<len(y) else None,false=int(false),
                event_mm=float(diff[EVENT:].max()*1000),recovered=int(recovered),
                trip=max(d["trip"],c["trip"]),control_valid=int(held(z,c)))


def place(y):
    d=health(y)
    land=53000+J.first(y.floor[53000:]>0)
    opening=J.first(y.opening>0)
    k=land+10000
    end=float(y.height[land:].max()) if land<len(y) else 1.
    clear=k<=len(y) and min(y.gapL[k-1000:k].min(),y.gapR[k-1000:k].min())>0 and y.peak[k-1000:k].max()==0.
    lost=land==53000 or bool(np.any((y.left[53000:land]<=0)|(y.right[53000:land]<=0)))
    supported=height(y) and land<len(y) and opening>=land and not lost and health(y[:land])["slide_mm"]<=1.
    return dict(d,success=int(valid(d) and supported and clear and end<1.e-6),
                clear=int(clear),early=int(opening<land or lost),landing=land/H,
                release_ms=(opening-land)/20 if opening<len(y) else None,
                relift_mm=end*1000)


def obstacle(p,i,seed,open_path):
    o=bank(seed)
    gap=1. if open_path else o["obst"][i]
    q=fixture(p,1./o["kobs"][i]).modify(old=dict(seek=.020),
      law=dict(seek=.020,near_speed=.020,max_speed=.020))
    u=finger.schedule(.25 if open_path else .4,target=.020,surface=gap)
    # Sense once per 0.25 ms. Replaying the prefix to apply the cut
    # lets the same servo code run without giving it future readings.
    y=B.run(q,u)
    over=y.estimated[::5]>.010
    over[:80]=False  # suppress acceleration transient for the first 20 ms on both paths
    detect=(J.first(over[1:] & over[:-1])+1)*5+1
    if detect<len(y):
        u[detect:,0]=0.
        u[detect:,list(finger.INPUT).index("withdraw")]=1.
        after=B.run(q,u)
        check(np.array_equal(y[:detect],after[:detect]),"obstacle prefix")
        y=after
    d=J.common(y)
    reach=J.first(y.finger>=.004)
    onset=J.first(y.peak>0.)
    clear=onset+3000<len(y) and y.finger[onset+3000:].max()<gap and y.peak[onset+3000:].max()==0.
    ok=(reach<len(y) and reach<=5000 and detect>=len(y)) if open_path else (
        onset<=detect<=onset+300 and detect<len(y) and clear and d["peak_N"]<1.)
    return dict(success=int(d["valid"] and ok),trip=d["trip"],peak_N=d["peak_N"],
                reach_ms=reach/20 if reach<len(y) else None,detect_ms=(detect-onset)/20,
                travel_mm=d["travel_mm"],clear=int(clear),alarm=int(detect<len(y)))

def evaluate(i,seed=SEED,refine=1,devices=None,rate=100.):
    o=bank(seed)
    rows=[]
    if devices is None:
        devices=[I.unit(d,seed)[0] for d in (2*i,2*i+1)]
    for name,ps in zip(("reference","guarded"),zip(*devices)):
        def trial(delay=-1.,drop=1.):
            return grip(ps,i,seed,delay,drop,refine,rate)
        z=trial(0.)
        late=trial(.16)
        control=trial()
        a,b=place(z),place(late)
        c=carry(z)
        base=dict(pair=i,design=name,mass_g=float(o["m"][i]*1e3))
        rows.append(dict(base,job=6,**c))
        for k,drop in [(7,.55),(71,min(1.,o["m"][i]*9.80665/(5.5*sum(o["mu"][i]))))]:
            mu=drop*sum(o["mu"][i])
            d=traction(trial(drop=drop),control)
            rows.append(dict(base,job=k,**d,feasible=int(7.5*mu>=o["m"][i]*9.80665),
                        kinetic=int(7.5*mu*o["kin"][i]>=o["m"][i]*9.80665)))
        for dev,p in enumerate(ps):
            d=obstacle(p,i,seed,False)
            free=obstacle(p,i,seed,True)
            rows.append(dict(base,job=8,device=2*i+dev,success=d["success"]*free["success"],
                      trip=max(d["trip"],free["trip"]),peak_N=d["peak_N"],detect_ms=d["detect_ms"],
                      clear=d["clear"],false=free["alarm"],open_ms=free["reach_ms"]))
        rows.append(dict(base,job=9,success=a["success"]*b["success"],trip=max(a["trip"],b["trip"]),
                         early=max(a["early"],b["early"]),ordinary=a,delayed=b))
    return rows


if __name__=="__main__":
    cmd=argparse.ArgumentParser(description=__doc__)
    cmd.add_argument("--record",action="store_true")
    cmd.add_argument("--workers",type=int,default=5)
    args=cmd.parse_args()
    I.build()
    I.save(I.ROOT/"pairs.jsonl",I.batch(evaluate,0,N,args.workers),args.record)
