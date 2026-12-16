"""Move the inferred ONE-AXIS uncertainty into the existing two-finger experiment."""
from dataclasses import dataclass,replace
import argparse
import numpy as np

from ..baseline import tab,save
from . import EVIDENCE
from .hoist import SEED,setup,rows,sets
from .sharing import CAP,OTHER
from .reference import rounded


@dataclass(frozen=True)
class Meter:
    name:str
    sigma:float
    rho:float
    bias:float=0.

    def install(self,s):
        # Two independent fixed offsets and the previous common scale uncertainty.
        r=np.random.default_rng([s.meta["seed"],s.meta["i"],164777])
        a,b=r.normal(size=2)*self.bias
        s.sensors.update(whole_std=self.sigma,whole_corr=self.rho,whole_a=a,whole_b=b)
        return a,b


PRIOR=Meter("original",.003,0.)
HIGH=Meter("extra precision",.01866,.02456)
TAPS=Meter("mixed",.08762,.03097)
WARM=replace(TAPS,name="mixed warm",bias=.02015)
PRECISE=replace(HIGH,name="precision warm",bias=.018)
WITNESS=replace(TAPS,name="mixed bias",bias=.0304)


def sample(i,noise=TAPS,seed=SEED,cap=False):
    s=setup(i,"staged",seed)
    if cap:s.rule.update(CAP)
    a,b=noise.install(s)
    # Verify causality with all three paired replays.
    values=rows(s)
    for r in values:
        r.update(touch_ok=not r["premature"],method=noise.name,
                 bias_a_N=a,bias_b_N=b,sigma_N=noise.sigma,rho=noise.rho)
    return values


def main(record,cap):
    name='tap_limit' if cap else 'tap_lift'
    out=[]
    checks=[]
    for instrument in (TAPS,WARM):
        data=[]
        for i in range(30):
            obs=sample(i,instrument,OTHER if cap else SEED,cap)
            data+=obs
            if i%5==4:print(instrument.name,i+1,flush=True)
        group=list(sets(data))
        for entry in group:
            entry.update(sigma_N=instrument.sigma,rho=instrument.rho,bias_N=instrument.bias)
        out+=group
        print(group[1],flush=True)
        for a in data:
            checks.append(rounded({k:a[k] for k in ("i","seed","method","mass","place","step","bilateral",
                "worst_side_gf","worst_step_gf","premature","denied","feasible","both","other_lift",
                "lift","clear","grounded","advance_mm_s","launch_slide_mm","clearance_mm","bias_a_N",
                "bias_b_N","sigma_N","rho")},9))
    save(EVIDENCE/(name+".csv"),tab(out),record)
    save(EVIDENCE/(name+"_cases.csv"),tab(checks),record)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    p.add_argument("--cap",action="store_true")
    main(**vars(p.parse_args()))
