"""What would outfitting a finger or a separate wrist probe cost?"""
from dataclasses import dataclass,replace
import argparse
import csv
import math
from functools import lru_cache
from pathlib import Path

from . import HERE,EVIDENCE,GF
from ..held import digest,canonical,need
from ..baseline import tab,save
from .reference import rounded

BOARD=HERE.parent/"evidence"
REFERENCE=HERE.parent/"reference"
FINGER="hinge press"
LIFT=FINGER+" side mixed"
PROBE="probe paired optical"
SETS={"normal":FINGER,"lift":LIFT,"precision":FINGER+" side six",
      "fast":FINGER+" fast","dual":LIFT+" fast",
      "probe":PROBE,"spread":"probe paired strip","catalogue":"probe commercial optical",
      "small":"probe single optical","reflect":"probe paired fine",
      "field":"probe paired magnetic","compensate":PROBE+" motion"}
FILES=dict(lines=HERE/"shop.csv",robot=BOARD/"installed-choice-designs.csv",
           assembled=BOARD/"economics-boards.csv",service=REFERENCE/"install-budgets.csv",
           signal=REFERENCE/"interface-prices.csv",metal=EVIDENCE/"winding_selected.csv",
           hand=EVIDENCE/"balance.csv",driver=EVIDENCE/"coil_driver.csv",
           grip=EVIDENCE/"take_summary.csv",scale=EVIDENCE/"ruler.csv",
           bench=EVIDENCE/"span.csv")


@dataclass(frozen=True)
class Rates:
    lot:int=8
    hour:float=45.
    custom:float=1.
    listed:float=1.
    yen_per_USD:float=150.
    minutes:float=1.
    yield_fraction:float=1.


@lru_cache(maxsize=None)
def data(key):
    with FILES[key].open() as stream:
        values=list(csv.DictReader(stream))
    need(values and all(None not in r for r in values),"invalid budget")
    return values


def one(file,**values):
    row,=[r for r in data(file) if all(r[k]==str(v) for k,v in values.items())]
    return row


def verify():
    lines=data("lines")
    need(len({x["code"] for x in lines})==len(lines),"duplicate item")
    need({q for g in SETS.values() for q in g.split()}=={x["kit"] for x in lines},"unused kit")
    for x in lines:
        need(all(math.isfinite(float(x[k])) and float(x[k])>=0
             for k in ("pack_amount","lot","use","grams","minutes")) and
             float(x["use"])>0 and float(x["lot"])>0 and
             x["source"] in ("reference","listed","budget","proxy","work","yen") and x["scope"],
             "missing or negative contribution")
    for code,part in (("logic","STM32G474VET6"),("witness","MSPM0G3507SPTR")):
        need(float(one("lines",code=code)["pack_amount"])==float(one("signal",part=part)["USD_1"]),
            "processor price mismatch")
    for code,design in (("dual_wire","D63_1500"),("long_wire","D66_1500")):
        item=one("lines",code=code)
        match=one("metal",design=design)
        need(float(item["use"])==float(match["copper_m"]) and
             float(item["grams"])==float(match["wire_g"]),"coil mismatch")


def price(x,r):
    # Cost for raw material exposed to yield loss. Charge entire packs
    # for cash outlay. Recover unused inventory only in the consumed view.
    need(isinstance(r.lot,int) and r.lot>0 and
         all(math.isfinite(t) and t>=0 for t in vars(r).values()) and
         0.<r.yield_fraction<=1. and r.yen_per_USD>0.,"pricing domain")
    count=math.ceil(r.lot/r.yield_fraction)
    source=x["source"]
    factor=r.custom if source in ("budget","proxy") else r.listed
    value=float(x["pack_amount"])*factor/(r.yen_per_USD if source=="yen" else 1.)
    packs=float(x["use"])*count/float(x["lot"])
    consumed=packs*value
    cash=math.ceil(packs)*value
    work=float(x["minutes"])*count*r.minutes
    return dict(code=x["code"],kit=x["kit"],source=source,qty=math.ceil(packs),
          cash_USD=cash,consumed_USD=consumed,unused_USD=cash-consumed,
          labor_USD=work*r.hour/60.,minutes=work,
          installed_g=float(x["grams"])*r.lot,lot_USD=cash+work*r.hour/60.)


def bill(name,r=Rates()):
    modules=SETS[name].split()
    need(len(modules)==len(set(modules)),"kit repeated")
    hand="hinge" in modules
    group=[price(x,r) for x in data("lines") if x["kit"] in modules]
    def total(key,bucket=None):
        return math.fsum(x[key] for x in group if not bucket or x["source"] in bucket)/r.lot
    card=one("assembled",name="region",axes=24,robots=1,board="P-m4")
    sensors=one("service",item="position")
    # These are paid in the 24-drive architecture subtotal. Allocate
    # for comparisons between fingers, then leave them out of the delta.
    common=float(card["per_good_USD"])+float(sensors["USD"]) if hand else 0.
    fixed_g=float(card["installed_g"])+float(sensors["grams"]) if hand else 0.
    removed,remove_g=[sum(float(one("service",item=i)[k]) for i in ("load P","base P"))
              if hand else 0. for k in ("USD","grams")]
    parts=total("cash_USD")
    unit=total("lot_USD")
    mass=total("installed_g")
    return dict(name=name,lot=r.lot,starts=math.ceil(r.lot/r.yield_fraction),
         kit_USD=parts,priced_USD=total("cash_USD",("listed","reference","yen")),
         assumed_USD=total("cash_USD",("budget","proxy")),
         consumed_USD=total("consumed_USD"),shelf_USD=total("unused_USD"),
         minutes=total("minutes"),work_USD=total("labor_USD"),local_USD=unit,
         inherited_USD=common,allocated_USD=unit+common,local_g=mass,allocated_g=mass+fixed_g,
         replaced_USD=removed,increase_USD=unit-removed,increase_g=mass-remove_g)


def whole(name,layout="region",rate=Rates(),probe=None,number=0):
    need(name in ("normal","lift","precision","fast","dual") and rate.lot==8 and
        number in (0,1,2,4,8) and (not number)==(not probe),"robot composition")
    original=one("robot",units=1,layout=layout)
    item=bill(name,rate)
    increment=item["increase_USD"]*8
    weight=item["increase_g"]*8
    if probe:
        extra=bill(probe,replace(rate,lot=number))
        need(extra["inherited_USD"]==0.,"cannot add a finger as an instrument")
        increment+=extra["increase_USD"]*number
        weight+=extra["increase_g"]*number
    new=float(original["priced_USD"])+increment
    return dict(name=name,layout=layout,added=probe or "none",number=number,
                original_USD=float(original["priced_USD"]),extra_USD=increment,
                extra_g=weight,subtotal_USD=new,proxy_with_brakes_USD=new+130.*32,
                subtotal_kg=float(original["partial_kg"])+weight*.001)


def scenarios():
    base=Rates()
    yield "base",base
    yield "one",replace(base,lot=1)
    yield "pair",replace(base,lot=2)
    yield "free_time",replace(base,hour=0.)
    yield "professional",replace(base,hour=90.)
    yield "double_build",replace(base,minutes=2.)
    yield "retry",replace(base,yield_fraction=.8)
    yield "cheap",replace(base,custom=.5)
    yield "dear",replace(base,custom=2.)
    yield "yen120",replace(base,yen_per_USD=120.)
    yield "yen180",replace(base,yen_per_USD=180.)
    yield "optimistic",replace(base,minutes=.6,custom=.5,listed=.90)
    yield "difficult",replace(base,minutes=1.6,custom=2.,listed=1.25,yield_fraction=.8)


def installations():
    for label in ("normal","lift","precision","fast","dual"):
        for design in ("region","pair","buy","buy-small"):
            for sensor,n in ((None,0),("probe",1),("spread",2),("spread",8)):
                yield rounded(whole(label,layout=design,probe=sensor,number=n))

def performance():
    def compare(question,setting,fixture,x,n,error=None,metric=""):
        cost=bill(fixture)["allocated_USD"]
        # Each question defines a fixed synthetic panel. Compute only
        # within-panel counts. No defects per hour or reliability claims.
        return rounded(dict(question=question,setting=setting,fixture=fixture,allocated_USD=cost,
                     passed=int(x),n=int(n),metric=metric,value=error,
                     points_per_100=100.*int(x)/int(n)/(cost/100.)))
    for load in (GF,4.,10.5):
        key=f"dynamic_{load}_N"
        for origin,label,recipe in (("hand","main","normal"),("hand","unadapted","fast"),
                      ("hand","tracking","fast"),("driver","trimmed","fast")):
            q=one(origin,law=label,loaded=load,n=24)
            yield compare(key,label,recipe,q["matched"],q["n"],float(q["rms50_gf"]),"median_RMS_gf")
    for mu in (.5,.55):
        for label,recipe in (("mixed warm","lift"),("precision warm","precision")):
            for method in ("staged","long","measured"):
                q=one("grip",sensor=label,method=method,mu=mu)
                yield compare("lift_mu"+str(mu),method,recipe,q["carried"],q["n"],
                              float(q["estimate95_pct"]),"stiffness_P95_pct")
    for label,recipe in (("fine","reflect"),("equal","probe"),("late","probe"),("serial","field")):
        rows=[x for x in data("scale") if x["scale"]==label and x["steps"]=="24" and x["count_jump"]=="0"]
        need(len(rows)==48,"ruler panel")
        yield compare("dry_25_mgf",label,recipe,sum(int(z["accepted"]) for z in rows),
                      len(rows),max(float(z["peak_gf"]) for z in rows),"max_peak_gf")


def tooling():
    # Optional test-equipment examples separate from the installed expense.
    for use,weight,fixture,hours in (("normal",1435.,130.,3.),("lift",1435.,320.,8.),
                                      ("probe",995.,180.,4.),("combined",2430.,500.,12.)):
        for n in (1,8,80):
            yield rounded(dict(name=use,units=n,weights_USD=weight,fixture_USD=fixture,
                 preparation_h=hours,shared_USD=weight+fixture+45.*hours,
                 allocated_USD=(weight+fixture+45.*hours)/n))


def main(record):
    verify()
    batches=[dict(scenario=k,**rounded(bill(label,r))) for k,r in scenarios() for label in SETS]
    details=[dict(lot=n,**rounded(price(item,Rates(lot=n)))) for n in (1,2,8) for item in data("lines")]
    sets=dict(shop=batches,shop_details=details,shop_whole=list(installations()),
               shop_tasks=list(performance()),shop_tools=list(tooling()))
    for name,samples in sets.items():
        save(EVIDENCE/(name+".csv"),tab(samples),record)
    receipt=dict(model=digest(Path(__file__)),inputs={k:digest(f) for k,f in FILES.items()},
          recipes=SETS,assumptions={k:vars(v) for k,v in scenarios()})
    save(EVIDENCE/"shop.json",canonical(receipt),record)
    print({k:len(s) for k,s in sets.items()})


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--record",action="store_true")
    main(cli.parse_args().record)
