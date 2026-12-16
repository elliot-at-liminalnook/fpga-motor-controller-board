"""Retest the left-shifted weight. Compare temporary extra squeeze and slower lifting."""
from dataclasses import replace
from pathlib import Path
import argparse
import json
import csv
import numpy as np
from . import offcentre as a,quiet_step as q,EVIDENCE,OUT,take_roll
from .transfer import smooth
from .reference import rounded
from ..held import need,digest,canonical,data_hash
from ..baseline import save,tab

f=a.f
s=a.s
FS=f.FS
OPTIONS=("same","extra","return","slow")
FINE=(1,4,8,16)


def shapes():
    for i in a.MISS:
        for refine in FINE:
            for strategy in OPTIONS:
                if refine==16 and strategy!="same":continue
                yield i,refine,strategy


def source():
    return dict(trial=digest(Path(__file__)),prior=a.source(),schedule=digest(Path(take_roll.__file__)),
        slide=q.source(),controls=[digest(EVIDENCE/("offcentre."+ext)) for ext in ("csv","json")],
        series=[list(x) for x in shapes()])


def references():
    with (EVIDENCE/"offcentre.csv").open() as src:old=list(csv.DictReader(src))
    manifest=json.loads((EVIDENCE/"offcentre.json").read_text())
    logs=manifest.pop("items")
    need(manifest==a.source(),"shifted reference changed")
    return {(int(v["index"]),int(v["refine"]),float(v["level_N"])):r["signals"]
          for v,r in zip(old,logs,strict=True) if v["law"]=="search"}


def transfer(x):
    # Drop the extra 0.25 N only after the programmed transfer.
    return .25*(1.-smooth((x-.44)/.15,5))


def trial(part,refine,name,anchors):
    raw,_,summary,_=f.base.prepare(part,part.angles)
    level=4.75 if name in ("extra","return") else 4.5
    prepared=f.p.permission(raw,level)
    base=f.p.shift(prepared,f.p.GLIDE)
    d=f.p.shift(prepared,take_roll.EASY) if name=="slow" else base
    j,length=f.base.frames(d)
    start=int(d.plan.marks()[1])+1900
    if name=="return":
        times=(np.arange(len(d.path))-start+1)/FS
        commands=tuple(u.copy() for u in d.commands)
        for u in commands:
            u[:,0]+=transfer(times)-.25
            need(np.all(u[j-900:j,0]==4.5) and np.all(u[j+length:j+2*length,0]==4.5),
                 "wrong hold level")
        d=replace(d,commands=commands)
    for side in d.devices:side.world.update(refine=refine)
    d.block.update(refine=refine)
    extra=j-f.base.frames(base)[0]
    setting=q.slide(part,base,"search",extra)
    if name=="slow":
        need(extra==9200,"unexpected lift time")
        setting.spec.update(start=setting.spec["start"]+6400)
    body=f.BODIES["left"]
    row,pre,logs=s.pilot.read_pair(part,"same",.5*np.subtract(*part.angles),
                                 summary["visit_ok"],body,d,setting)
    if name in ("same","extra") and refine in a.GRID:
        need(logs==anchors[part.i,refine,level],"earlier load changed")
    if name=="return":need(pre is not None,"missing approach")
    return rounded(dict(method=name,refine=refine,shift_mm=body.shift*1.e3,level_N=d.commands[0][j-1,0],
            early_N=level,delay_ms=extra*1000./FS,
            unlock_ms=(setting.spec["start"]-start)*1000./FS),10)|row,dict(
            approach=pre,series=logs,stimulus=[data_hash(z.tobytes()) for z in (d.path,*d.commands,setting.noise)])


def main(record=False,resume=False,only=None):
    prior=references()
    spec=source()
    path=OUT/"shift_check"/data_hash(canonical(spec).encode())[:20]
    path.mkdir(exist_ok=True,parents=True)
    table=[]
    records=[]
    pre=None
    for i,refine,name in shapes():
        if only is not None and i!=only:continue
        file=path/f"{i}_{refine}_{name}.json"
        if resume and file.is_file():
            content=json.loads(file.read_text())
            row,log=content["trial"]
            need(content["hash"]==data_hash(canonical([row,log]).encode()),"cache mismatch")
        else:
            row,log=trial(f.article(i,f.base.FRESH),refine,name,prior)
            file.write_text(json.dumps(dict(trial=[row,log],
                hash=data_hash(canonical([row,log]).encode())),allow_nan=False))
        need((i,refine,name)==(row["index"],row["refine"],row["method"]),"case mismatch")
        if name=="extra":pre=log["approach"]
        if name=="return":need(pre==log["approach"],"earlier power change")
        print(i,refine,name,row["held"],row["complete"],row["slip_um"],row["individual_gf"],flush=True)
        table.append(row)
        records.append(log)
    if only is None:
        need(len(table)==39 and source()==spec,"incomplete retest")
        save(EVIDENCE/"shift_check.csv",tab(table),record)
        save(EVIDENCE/"shift_check.json",canonical(spec|dict(items=records)),record)


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--record",action="store_true")
    cli.add_argument("--resume",action="store_true")
    cli.add_argument("--only",type=int,choices=a.MISS)
    main(**vars(cli.parse_args()))
