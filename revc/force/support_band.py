"""Preserve the high-frequency counterexample and the soft pad cases."""
import argparse
from dataclasses import replace

from ..baseline import tab,save
from . import EVIDENCE
from .support_test import run,FILTER,NEW,ACTIVE


def sweeps():
    for stiffness,ids,tp in [(4600.,[4,3,0,9],[2400,1000,800,600,500,400]),
                             (2000.,[0,4],[2400,600]),(950.,[0,4],[2400,600]),
                             (470.,[0,4],[2400,600])]:
        def apply(s):
            for f in s.devices:f.skin.update(stiffness=stiffness)
        for i in ids:
            s=FILTER.scene(i,NEW,apply)
            for t in tp:
                test=replace(ACTIVE,period=t)
                r=run(s,FILTER,test,1500. if stiffness==4600. else 8000.,"step")
                print(i,t,stiffness,*(r[k] for k in
                    ["ready","allowed","unsupported","present_um","stiffness","lag_gf","lifted","view_allowed","later_uJ"]),
                    flush=True)
                yield r|dict(pad_N_m=stiffness,frames=t)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    args=p.parse_args()
    save(EVIDENCE/"support_band.csv",tab(list(sweeps())),args.record)
