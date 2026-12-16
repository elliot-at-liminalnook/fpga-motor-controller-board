"""Compare the first touch with an independent physical observation."""
from contextlib import contextmanager
import argparse
import ctypes as ct
import subprocess
from pathlib import Path
import tempfile

import numpy as np
from ..held import need,digest,canonical
from ..baseline import save,tab
from . import EVIDENCE
from .reference import rounded
from .policy import WATCH
from . import elbow_grid as grid,elbow as obs

SEED=883095
DEVICES=40
WAIT=10
CUTOFF=2
Q=4096
TEST=("region_fast","region_brake","central-mcu_normal","region_touch","slow_24",
    "slow_36","sweep_12","sweep_24","sweep_36","sweep_rigid","slow_rigid","fast_24",
    "extras_flex","extras_soft","extras_fine","short_30","slow_free_load","slow_loaded",
    "slow_free_heavy_70","slow_slow_sensor","sweep_slow_sensor","slow_blind","sweep_blind",
    "fast_blind","slow_old","sweep_missing","slow_end","slow_soft","extras_other",
    "air_shared_fake_2790_1","wall_both_blind_2790_1","wall_ok_2790_1","air_ok_2790_1")
COMPROMISE=("delay5","delay25","worse","bias","reserve")


def get_weights(model):
    need(len(model.weight)==6 and model.gap==0,"wrong equalizer")
    factor=Q/obs.LSB
    a=np.rint([w*factor*obs.IMU_LSB for w in model.weight]+[model.bias*factor])
    need(np.max(abs(a))<2**31,"bad gain")
    return a.astype(np.int32)


def messages(p):
    # The first 50 us boundary after a completed packet can use it.
    frames=np.ceil(p.time/obs.DT-1.e-12)
    need(np.all(np.diff(frames)>=2),"packets out of order")
    return np.column_stack((frames,np.arange(len(frames)),np.rint(p.moment/obs.LSB),
           np.rint(p.acceleration/obs.IMU_LSB),~p.clip)).astype(np.int32)


def report(name):
    # Only a *force* claim needs matching force. The separate progress
    # check remains active when motion stalls without a force reading.
    a=obs.run(name)
    j=np.flatnonzero(a["observed"][::10]>=2.)
    return 10*int(j[0]) if len(j) else -1


@contextmanager
def compiled():
    with tempfile.TemporaryDirectory() as wd:
        lib=str(Path(wd)/"effect.so")
        subprocess.run(["gcc","-std=c11","-O2","-Wall","-Wextra","-Werror","-fPIC","-shared",
                         str(WATCH/"effect.c"),"-o",lib],check=True)
        method=ct.CDLL(lib).effect_trace
        def array(t):return np.ctypeslib.ndpointer(t,flags="C_CONTIGUOUS")
        method.argtypes=[array(np.int32),ct.c_int,ct.c_int,array(np.int32),ct.c_int,
                         ct.c_int,array(np.int32),array(np.int64)]
        method.restype=None
        def apply(config,frames,samples,claim,wait=WAIT):
            need(0<frames<=8000 and samples.ndim==2 and samples.shape[1]==5 and
                 config.shape==(7,),"frame shape")
            out=np.empty(5,np.int32)
            residual=np.zeros(len(samples),np.int64)
            method(config,frames,len(samples),samples,claim,wait,out,residual)
            return tuple(map(int,out)),residual*(obs.LSB/(Q*obs.END))
        yield apply


def evaluate(apply,name,row,model,p,delay):
    words=messages(p)
    end=int(row["length"]) if int(row["stop"])<0 else int(row["stop"])
    when=report(name)
    s,m=apply(get_weights(model),end,words,when,delay)
    trip,cause,seen,external,count=s
    n=count-int(cause==6)
    v=model.predict(p)
    # The C history starts empty. Compare only complete sets.
    error=max(abs(m[5:n]-v[5:n]),default=0.)
    need(error<=.001,"lost signed precision")
    first=words[:,0]
    f=grid.smooth(v)
    valid=(first<end)&(first>=270)
    # Separate comparison using floating point and actual arrival times.
    tick=np.flatnonzero(valid&(abs(f)>1.))
    j=int(first[tick[0]]) if len(tick) else -1
    reason=0
    expected=-1
    if j>=0 and f[tick[0]]<0. and (when<0 or when+delay>=j):
        expected=j;reason=5
    elif j>=0 and (when<0 or when>j+delay):
        expected=j+delay;reason=3
    elif 0<=when<end and (j<0 or j>when+delay):
        expected=when+delay;reason=4
    if expected>=end:expected=-1;reason=0
    need((trip,cause)==(expected,reason),"unexplained force veto")
    return dict(claim=when,appears=j,stop=trip,cause=cause,event=external,
                observed=seen,updates=count,cut=trip+CUTOFF if trip>=0 else -1,error_N=error)


def collect(apply,i,cs):
    unit=obs.device(i,SEED)
    model=grid.calibrate(unit,i,SEED)["learned"]
    for name in TEST:
        r=cs[name]
        calc=grid.weigh(model,grid.LOAD.get(name,0.))
        p=obs.read(name,unit,i,SEED)
        for wait in (0,WAIT):
            yield dict(device=i,case=name,change="test",wait=wait,
                       **evaluate(apply,name,r,calc,p,wait))
        if name in ("region_touch","region_fast","air_shared_fake_2790_1","wall_both_blind_2790_1"):
            for fault in COMPROMISE:
                z=grid.changed(fault,unit)
                changed=obs.read(name,z,i,SEED)
                yield dict(device=i,case=name,change=fault,wait=WAIT,
                           **evaluate(apply,name,r,calc,changed,WAIT))


def main(record):
    cs=obs.cases()
    out=[]
    with compiled() as method:
        for i in range(DEVICES):
            out.extend(rounded(r,10) for r in collect(method,i,cs))
    save(EVIDENCE/"elbow_guard.csv",tab(out),record)
    save(EVIDENCE/"elbow_guard.json",canonical(dict(seed=SEED,devices=DEVICES,
         calibration=obs.CAL,training="empty reach",wait_frames=WAIT,latency=CUTOFF,
         sources={n:digest(WATCH/n) for n in ("effect.c","effect.h")},
         cases=TEST,uncertain=COMPROMISE,
         inputs={k:digest(EVIDENCE/k) for k in ("percussion.csv","percussion.json")})),record)
    print(len(out),max(u["error_N"] for u in out),"N maximum difference")


if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--record",action="store_true")
    main(ap.parse_args().record)
