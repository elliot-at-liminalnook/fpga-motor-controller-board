"""Determine which input correction actually prevents a reversed current."""
import argparse
import numpy as np

from ..held import need
from ..baseline import tab,save
from . import clocked,EVIDENCE
from .clock_calibrate import devices,SEED,quantized
from .clock_phase import locked
from .reference import rounded


def compare():
    # Same physical units as the earlier calibration. Match the fixed
    # timing for every test so learning a delay cannot explain the result.
    with clocked.rtl():
        for i,t,angle,w in devices():
            for common in (w["common_A"],0.):
                for amps in (.0013,-.0013,.5,1.4):
                    for center,turn in ((0,0),(1,0),(0,1),(1,1)):
                        law=dict(clarke_center=center,nearest=turn)
                        x=locked(amps,angle,t,quantized("RTL",.8),law,w|dict(common_A=common))
                        got=x["motor_error_mA"]+1000.*amps
                        yield rounded(dict(seed=SEED,unit=i,shared_mA=1000.*common,center=center,
                            nearest=turn,delivered_mA=got,reversal=int(got*amps<0.),**x),9)


def summary(data):
    for change in (True,False):
        for amp in (.0013,-.0013,.5,1.4):
            for center,turn in ((0,0),(1,0),(0,1),(1,1)):
                part=[x for x in data if bool(x["shared_mA"])==change and
                      (x["target_A"],x["center"],x["nearest"])==(amp,center,turn)]
                need(len(part)==len(set(x["unit"] for x in part))==24,"missing drive")
                def v(k):return np.array([x[k] for x in part])
                error=abs(v("motor_error_mA"))
                yield rounded(dict(shared=int(change),target_mA=1000.*amp,center=center,nearest=turn,n=len(part),
                    wrong=int(sum(v("reversal"))),median_mA=np.median(error),
                    high95_mA=np.percentile(error,95),worst_mA=max(error),
                    rms_d_mA=np.sqrt(np.mean(v("d_mA")**2)),worst_d_mA=max(abs(v("d_mA")))),8)


def main(record):
    data=list(compare())
    rows=list(summary(data))
    save(EVIDENCE/"clock_center.csv",tab(rows),record)
    save(EVIDENCE/"clock_center_cases.csv",tab(data),record)
    print(tab(rows))


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    main(p.parse_args().record)
