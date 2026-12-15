"""Compare the selected contact geometry against equal-material alternatives."""
import argparse
from dataclasses import replace

from ..baseline import tab,save
from . import EVIDENCE,OUT
from .profiles import STAGES,family,setup,UNSEEN

CHOICE=STAGES["shield"]


def conditions():
    # Retain equal suspension mass and damping. A second set challenges
    # the assumed mass without changing the software gains or sensor.
    alternatives={"plain":STAGES["plain"],"same_uniform":replace(CHOICE,order=2),
                  "graded":CHOICE}
    for f in (4.,10.5):
        for label,s in alternatives.items():
            yield label,f,setup(f,s)
        for mass in (.00012,.00024,.00048):
            q=setup(f,CHOICE)
            q["stage"]=q["stage"]|dict(face_mass=mass)
            yield "mass"+str(round(mass*1.e6)),f,q


def main(record=False):
    OUT.mkdir(parents=True,exist_ok=True)
    data=list(family(conditions(),UNSEEN,36))
    (OUT/"face_trial.csv").write_text(tab([r for a,_ in data for r in a]))
    save(EVIDENCE/"face_trial.csv",tab([r for _,r in data]),record)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    main(**vars(p.parse_args()))
