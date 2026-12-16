"""Try an optical confirmation using only the movement already requested."""
import argparse
import numpy as np
from ..baseline import save,tab
from ..held import need
from . import EVIDENCE
from .support_test import run,DRIFT,STEADY,DIRECT,ACTIVE,LIGHT,FS,group
from .reference import rounded

NEXT=6978456


def motion(t):
    # Nominal acceleration of the free descending hand. The actual
    # endpoint can be higher or lower. Only use the first smooth leg.
    u=t/.32
    return np.where((u>0.)&(u<1.),-60.*.01930/.32**2*u*(1.-u)*(1.-2.*u),0.)


def judge(t,y,deadline,weight):
    # Seconds from the start of descent. The function accepts just
    # timestamped optical readings, nominal motion timing and a weight.
    earlier=(t>=-.43)&(t<=.24)
    final=t>=deadline-.10
    if (np.count_nonzero(earlier)<78 or np.count_nonzero(final)<11 or
        t[-1]<deadline-.012 or max(np.diff(t[earlier]))>.014 or
        max(np.diff(t[final]))>.014):
        return False,None,None,None,None
    t0=t[earlier]
    x=np.column_stack((np.ones(len(t0)),t0,motion(t0)))
    h=np.array([1.,t[final].mean(),0.])
    target=y[earlier]
    p=np.linalg.lstsq(x,target,rcond=None)[0]
    err=np.linalg.norm(target-x@p)/np.sqrt(len(t0)-3)
    # Protect against spuriously small errors from a stuck reading.
    sigma=max(6.5e-6,err)*np.sqrt(1./np.count_nonzero(final)+
                                  h@np.linalg.solve(x.T@x,h))
    shift=h@p-y[final].mean()
    # A plausible deformation must exceed the noise, and at least
    # half of the expected displacement of the nominal pair of pads.
    limit=max(2.5*sigma,weight/20000.)
    admit=(shift>=limit and np.ptp(target)>8.e-6 and np.ptp(y[final])>0.)
    return bool(admit),shift,p[1],limit,sigma


def decision(ticks,values,start,low,w):
    return judge((ticks-start)/FS,values,(low-start)/FS,w)


def challenge(q):
    tests=[(DIRECT,-60.,"",.00002),(DIRECT,60.,"",-.00002),
           (DIRECT,1500.,"step",-.00002),(ACTIVE if q==DRIFT else LIGHT,60.,"",.00002),
           (ACTIVE if q==DRIFT else LIGHT,1500.,"step",-.00002)]
    groups=[[] for t in tests]
    for i in range(10):
        d=q.scene(i,NEXT)
        for j,arguments in enumerate(tests):
            m=decision if arguments[0]==DIRECT else None
            r=run(d,q,*arguments,extra_gate=m)
            if m is None:r.update(fit_ok=None,fit_um=None,fit_um_s=None,minimum_um=None,estimate_std_um=None)
            groups[j].append(r)
            print(i,q.name,j,*(r[k] for k in ("ready","view_allowed","allowed","contact",
                "completed","unsupported","stiffness","fit_um")),flush=True)
    return groups


def main(record):
    g=challenge(DRIFT)+challenge(STEADY)
    save(EVIDENCE/"support_drift.csv",tab([group(d) for d in g]),record)
    save(EVIDENCE/"support_drift_cases.csv",tab([x for d in g for x in d]),record)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    main(p.parse_args().record)
