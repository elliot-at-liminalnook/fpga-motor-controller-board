"""Do not accelerate if measured shear is still increasing after a slip."""
import argparse
from ..baseline import tab,save
from . import OUT,EVIDENCE
from .qualification import INTEGRAL,RESERVE
from .catch import population,score
from .pickup import example

VERIFY=INTEGRAL|dict(slope_check=.38,confidence=2.75,test_wait=.040)
BLIND=868312


def missed():
    for j in (13,87):
        for label,mode in (("old",INTEGRAL),("time",INTEGRAL|dict(test_wait=.031)),
                           ("trend",INTEGRAL|dict(slope_check=.38)),("guard",VERIFY)):
            yield dict(method=label,case=j,**score(example(j,RESERVE),mode,at=1.,duration=1.45))


def analyses():
    for seed,count in ((RESERVE,128),(BLIND,128)):
        for label,mode,condition in (("old",INTEGRAL,"matched"),("guard",VERIFY,"matched"),
              ("guard",VERIFY,"slick"),("optical",VERIFY|dict(arm=1.),"slick")):
            if seed==RESERVE and label in ("old","optical"): continue
            yield seed,population(label,mode,condition,seed,count,at=1.,duration=1.45)
    for condition in ("slow","soft","different","twentyfive","fifty"):
        yield BLIND,population("guard",VERIFY,condition,BLIND,32,at=1.,duration=1.45)


def main(record=False):
    save(EVIDENCE/"departure_errors.csv",tab(list(missed())),record)
    summary=[]
    all_rows=[]
    for seed,(row,data) in analyses():
        for key in ("still","recovered"):
            row[key]=sum(x[key] for x in data)
        summary.append(dict(seed=seed,**row))
        all_rows.extend(dict(seed=seed,**x) for x in data)
    OUT.mkdir(exist_ok=True,parents=True)
    (OUT/"departure.csv").write_text(tab(all_rows))
    save(EVIDENCE/"departure.csv",tab(summary),record)


if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--record",action="store_true")
    main(**vars(ap.parse_args()))
