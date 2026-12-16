"""Measure clock-by-clock pulses before trusting a mean voltage model."""
import argparse
import io
import numpy as np

from ..baseline import save,tab
from .. import build
from ..held import HDL,need
from . import HERE,EVIDENCE
from .reference import rounded


def capture():
    target=build.Target("frame_pwm",(HERE.parent/"rtl/frame_pwm.sv",HDL[7]),
                        HERE/"checks/pwm.cpp",("-Wno-WIDTH","-GMULT=3"))
    exe=build.compile_top("force_gate",target)
    table=np.loadtxt(io.StringIO(build.run(exe)),dtype=int)
    need(table.shape==(901*3*3,9),"gate coverage")
    return table


def demand(i):
    return np.column_stack([i,900-i,(i*13+179)%901])


def decode(obs):
    # Predict three integer compares from a single request. Keep the
    # partial period remainder implicit by differencing two totals.
    i,j,k=obs[:,:3].T
    need(np.array_equal(np.indices((901,3,3)).reshape(3,-1),obs[:,:3].T),"order")
    target=demand(i)[np.arange(len(i)),k]
    value=np.clip(target,72,828)
    q=((j+1)*value)//3-(j*value)//3
    return q,value,target


def validate(obs):
    q,value,target=decode(obs)
    hi,lo=obs[:,3:5].T
    f,l,r,h=obs[:,5:].T
    need(np.all((hi+lo)==596),"dead time")
    need(np.all((f==q+2)&(l==q+4)&(r==603-q)&(h==605-q)),"gate transition")
    need(np.all((hi==2*q-3)&(lo==599-2*q)),"phase-area comparison")
    # Exclude blanking. One tick per carrier is common to all phases.
    requested=hi+2
    frames=lambda x:x.reshape(-1,3,3).sum(axis=1)
    ideal=2*frames(value)//3
    observed=frames(requested)
    need(np.all(np.diff(observed,axis=1)==np.diff(ideal,axis=1)),"line volt-seconds")
    return rounded(dict(top="frame_pwm",frequencies=1,words=901,cycles=len(q)//3,phases=len(q),
        changes=4*len(q),inhibit_offsets=600,corrected=int(np.sum(target!=value)),
        minimum_high=min(hi),minimum_low=min(lo),blank_min=min(l-f),blank_max=max(h-r),
        longest_rise=max(h),common_ticks=max(abs(observed-ideal).ravel()),
        line_error=int(np.max(abs(np.diff(observed-ideal,axis=1)))),
        first_low_ticks=min(f-q),second_low_ticks=min(r-(600-q))),8)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    args=p.parse_args()
    result=validate(capture())
    print(result)
    save(EVIDENCE/"clock_pwm.csv",tab([result]),args.record)
