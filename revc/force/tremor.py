"""Challenge an observer with extra loss, stale data and apparent motion."""
from dataclasses import replace
import argparse
from ..baseline import save,tab
from . import EVIDENCE
from .distal import test,Tone,NEW,UNSEEN,BEAM,SCOPE,ADD,LIGHT,SHORT,USE,REDUCED,stats


def family():
    # Fixed numerical and sensor changes first.
    for a in (BEAM,SCOPE,ADD,LIGHT,SHORT,USE,REDUCED):
        for ref in (1,4):
            yield replace(a,loss=.14,refine=ref)
    for name,kw in (
        ("gain_low",dict(gain=.9)),("gain_high",dict(gain=1.1)),
        ("zero",dict(extra_mg=20.)),("phase",dict(clock=550.)),
        ("slow",dict(rate=4000.)),("loss",dict(cutoff=True)),
        ("flipped",dict(gain=-1.)),("spurious",dict(disturbance=.15)),
        ("filter",dict(trim=250.)),("filter_sign",dict(trim=250.,gain=-1.)),
        ("bounded",dict(limit=.02)),("wrong_bound",dict(gain=-1.,limit=.02)),
        ("heavy",dict(add_g=2.)),("shift",dict(disturbance=1.5))
    ):
        yield replace(USE,name=name,loss=.14,**kw)


def main(record,broad=False):
    rows=[]
    if not broad:
        for a in family():
            r=test(6,Tone(80),a)
            rows.append(r)
            print(a.name,a.refine,r["contact"],*(round(r[k],5) for k in ("actual_gf","recovered_gf",
                "delay_rms_gf","real_rms_gf","peak_g","max_N")),flush=True)
    else:
        for a in (BEAM,USE,SHORT,LIGHT,REDUCED):
            for hz in (50,80,125):
                t=Tone(hz)
                samples=[test(i,t,replace(a,loss=.14,refine=4),UNSEEN) for i in range(18)]
                r=stats(samples)|dict(loss80=.14,refine=4)
                rows.append(r)
                print(a.name,hz,r["valid"],*(round(r[k],4) for k in ("max_gf","delay95_gf",
                       "tracking_gf","tracking95_gf")),flush=True)
    save(EVIDENCE/("tremor_more.csv" if broad else "tremor.csv"),tab(rows),record)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    p.add_argument("--more",action="store_true")
    a=p.parse_args()
    main(a.record,a.more)
