"""Budget one independently driven tilt carriage and two lifting fingers."""
import argparse
from dataclasses import replace
import math
from pathlib import Path
from . import EVIDENCE,shop
from .reference import rounded
from ..baseline import save,tab
from ..held import need,canonical,digest

KITS={
    "fixed":[],
    "marked":["carriage","vernier","readers"],
    "marked_coarse":["carriage","counts","readers"],
    "scan":["carriage","vernier","lateral","readers"],
    "track":["carriage","vernier","lateral","optics"],
    "track_coarse":["carriage","counts","lateral","optics"],
    "wound":["wound_drive","vernier","readers"],
    "copper":["wound_drive","counts","lateral","optics"]
}


def parts():
    lines=[]
    def add(section,code,cost,mass,minutes,note,qty=1,method="budget"):
        lines.append(dict(kit=section,code=code,pack_amount=cost,lot=1,use=qty,
                     grams=mass*qty,minutes=minutes,source=method,scope=note))
    def borrow(section,code,qty=1):
        r=shop.one("lines",code=code)
        need(float(r["use"])==float(r["lot"])==1,"quantity in cost comparison")
        add(section,code,float(r["pack_amount"]),float(r["grams"]),
            float(r["minutes"]),r["scope"],qty,r["source"])
    for code in ("LVCM","drive_probe","guard","logic","witness","harness"):
        borrow("carriage",code)
    add("carriage","links",47,45,26,"Differential guide spring and two moving supports")
    add("carriage","park",19,17,12,"Centring latch and stops")
    add("carriage","test",0,0,24,"Check leverage guide loss and independent shutdown",method="work")
    # Replace just the catalogue motor. Preserve the full guide,
    # driver, latch and monitor. Pay for winding and field checks.
    for line in list(lines):
        if line["kit"]=="carriage" and line["code"]!="LVCM":
            lines.append(dict(line,kit="wound_drive"))
    for line in shop.data("lines"):
        if line["kit"]=="paired":lines.append(dict(line,kit="wound_drive"))
    add("wound_drive","inspect",0,0,20,"Check resistance polarity and field versus stroke",method="work")
    for code in ("EM2","short_strip","home"):
        borrow("counts",code)
        borrow("lateral",code)
        borrow("readers",code,2)
    for code in ("AEDR","pitch"):borrow("vernier",code)
    add("readers","mount",21,9,24,"Align two scales and define the workpiece datum")
    add("optics","module",25,6,10,"PMW3360 module and lens as price proxy",2,"proxy")
    add("optics","tracking",29,13,32,"Two windows and standoffs. Calibrate motion, delay and texture")
    add("lateral","fixture",32,27,24,"Translation target on low-drag guided scan fixture")
    return lines


def estimate(case,rates=shop.Rates()):
    # Eight powered fingers and four shared stages in the base lot.
    need(rates.lot>=2 and rates.lot%2==0 and case in KITS,"complete pairs only")
    pair=replace(rates,lot=rates.lot//2)
    fixed=shop.bill("lift",rates)
    base=2*fixed["allocated_USD"]
    entries=[shop.price(p,pair) for p in parts() if p["kit"] in KITS[case]]
    def total(field):
        return math.fsum(row[field] for row in entries)/pair.lot
    amount=total("lot_USD")
    return rounded(dict(case=case,pairs=pair.lot,rate_USD_h=rates.hour,
        budget_scale=rates.custom,pair_USD=base,stage_USD=amount,
        materials_USD=total("cash_USD"),work_USD=total("labor_USD"),
        stage_min=total("minutes"),allocated_USD=base+amount,
        pair_g=2*fixed["allocated_g"],stage_g=total("installed_g"),
        total_g=2*fixed["allocated_g"]+total("installed_g")),10)


def main(record=False):
    shop.verify()
    rates=(shop.Rates(),shop.Rates(lot=2),shop.Rates(hour=0.),shop.Rates(hour=90.),
           shop.Rates(custom=.6),shop.Rates(custom=1.5))
    identity={str(k):digest(v) for k,v in shop.FILES.items()}
    identity.update(script=digest(Path(__file__)),pricing=digest(Path(shop.__file__)))
    save(EVIDENCE/"level_bill.csv",tab(parts()),record)
    table=[estimate(case,r) for r in rates for case in KITS]
    save(EVIDENCE/"level_cost.csv",tab(table),record)
    save(EVIDENCE/"level_cost.json",canonical(dict(inputs=identity,kits=KITS)),record)
    for r in table[:len(KITS)]:
        print(r["case"],r["stage_USD"],r["allocated_USD"],r["stage_g"])


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    main(p.parse_args().record)
