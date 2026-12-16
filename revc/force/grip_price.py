"""Compare the installed cost for different jobs using the same paired lifts."""
import argparse
import csv
from pathlib import Path
from . import EVIDENCE
from ..baseline import save,tab
from ..held import canonical,digest,need

COSTS={"locked":"fixed","search":"marked","live":"track_coarse"}
INCREMENTS=(1.,.5,.25,.1,.05,.025)
ERRORS=(.1,.15,.2,.25,.3,.4,.5,.75,1.,2.,3.,4.,5.,None)
FILES=("level_cost","loaded_step","loaded_summary")


def source():
    return dict(inputs={n:digest(EVIDENCE/(n+".csv")) for n in FILES},
                calculation=digest(Path(__file__)),costs=COSTS,
                step=list(INCREMENTS),band=list(ERRORS))


def rows(key):
    with (EVIDENCE/(key+".csv")).open() as stream:return list(csv.DictReader(stream))


def score(neg,pos,straight,amount):
    # Recover all criteria from the raw error columns. Only the limit
    # on absolute pressure at each side is allowed to change.
    need([float(a["command_gf"]) for a in (neg,pos,straight)]==[-amount,amount,0.],"directions")
    qualifies=straight["legal"]=="1"
    peak=max(float(v["absolute_gf"]) for v in (neg,pos))
    for q in (neg,pos):
        step=(q["valid"]=="1" and max(float(q[k]) for k in ("paired_error_gf","true_error_gf"))<=amount*.25)
        need(int(q["step"])==step,"step validity")
        qualifies=qualifies and step and q["held"]==q["legal"]=="1"
    need((qualifies and peak<=.25)==(pos["complete"]==neg["complete"]=="1"),"original verdict")
    return peak if qualifies else None


def results():
    bills=rows("level_cost")
    grabs=rows("loaded_step")
    existing=rows("loaded_summary")
    baseline=None
    for method,package in COSTS.items():
        price,=(x for x in bills if x["case"]==package and
                   tuple(float(x[k]) for k in ("pairs","rate_USD_h","budget_scale"))==(4,45.,1.))
        cost=float(price["allocated_USD"])
        weight=float(price["total_g"])
        d={}
        for v in grabs:
            if v["law"]!=method or v["refine"]!="1":continue
            case=d.setdefault((v["seed"],v["index"]),{})
            size=float(v["command_gf"])
            need(size not in case,"duplicate signed trial")
            case[size]=v
        if baseline is None:baseline=set(d)
        need(len(baseline)==24 and set(d)==baseline and all(len(g)==13 for g in d.values()),
             "unequal populations")
        for size in INCREMENTS:
            summary,=(r for r in existing if float(r["step_gf"])==size and r["name"]==method)
            limits=[score(g[-size],g[size],g[0.],size) for g in d.values()]
            any_band=sorted(q for q in limits if q is not None)
            for width in ERRORS:
                count=sum(width is None or m<=width for m in any_band)
                if width==.25:need(count==int(summary["complete"]),"whole grip")
                yield dict(mechanism=method,cost_case=package,step_gf=size,
                        band_gf=width,articles=len(d),within=count,other_failures=len(d)-len(any_band),
                        pair_USD=cost,allocated_g=weight,cases_per_1000=round(1000.*count/cost,6),
                        fraction_all=round(count/len(d),8))


def main(record=False):
    before=source()
    data=list(results())
    need(before==source(),"changed input")
    save(EVIDENCE/"grip_price.csv",tab(data),record)
    save(EVIDENCE/"grip_price.json",canonical(before),record)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    main(p.parse_args().record)
