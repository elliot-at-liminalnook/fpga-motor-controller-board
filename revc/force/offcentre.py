"""Revisit three slipped lifts. Vary squeeze only if the object can accept it."""
from pathlib import Path
import argparse
import numpy as np
from ..held import need,canonical,digest,data_hash
from ..baseline import tab,save
from . import level_study as s,EVIDENCE
from .reference import rounded

f=s.f
PAIR=("locked","search")
GRID=(1,4)
LEVELS=(4.5,4.75,5.)
MISS=(19,29,49)


def onset(d,block,unlock):
    start=d.plan.marks()[1]+1900
    def track(v):return abs(v[start:]-v[start-1])
    left=track(block.slip_a)
    right=track(block.slip_b)
    slip=np.maximum(left,right)
    lost=np.flatnonzero(slip>=.0001)
    first=int(lost[0]+start) if len(lost) else -1
    k=unlock-start
    return dict(start=int(start),onset=first,unlock_ms=.05*k,
        first_ms=.05*(first-start) if len(lost) else None,
        finger="left" if len(lost) and left[lost[0]]>right[lost[0]] else "right" if len(lost) else "",
        pre_um=max(slip[:k])*1.e6,post_um=max(slip[k:])*1.e6,
        from_loss_ms=.05*(unlock-first) if len(lost) else None)


def plans():
    for i in MISS:
        part=f.article(i,f.base.FRESH)
        for grid in GRID:
            for level in LEVELS:
                yield part,grid,level


def cases():
    prior=f.anchor()
    # Check the left-hand reference from the original comparison.
    import csv,json
    check=json.loads((EVIDENCE/"level.json").read_text())
    receipt=check.pop("items")
    need(check==s.sources(),"repeat matched lifts")
    with (EVIDENCE/"level.csv").open() as src:
        off={(int(q["index"]),q["law"]):sign for q,sign in zip(csv.DictReader(src),receipt,strict=True)
             if q["body"]=="left" and int(q["seed"])==f.base.FRESH and q["strategy"]=="same" and q["refine"]=="1"}
    laws=s.options()
    for part,grid,level in plans():
        scan,_,info,_=f.base.prepare(part,part.angles)
        d=f.p.shift(f.p.permission(scan,level),f.p.GLIDE)
        if grid>1:
            for axis in d.devices:axis.world.update(refine=grid)
            d.block.update(refine=grid)
        request,_=f.base.frames(d)
        need(all(abs(w[request-1,0]-level)<1.e-10 for w in d.commands),"new squeeze")
        body=f.BODIES["left"]
        angle=s.pilot.prior(prior[part.seed,part.i,"same"][0])
        history=None
        for name in PAIR:
            spec=s.stage.generate(part,d,laws[name],angle)
            row,old,signals=s.pilot.read_pair(part,"same",.5*np.subtract(*part.angles),
                                             info["visit_ok"],body,d,spec)
            if grid==1 and level==4.5:
                need(signals==off[part.i,name]["signals"],"unmatched slipped lift")
            if history is None:history=old
            need(old==history,"unequal lift start")
            # Repeat just the real step to date the first slip. Verify
            # the observed trajectory against the entire original history.
            y,r,u=s.stage.run(body,d,spec)
            need([data_hash(v.tobytes()) for v in (*y,r,u)]==signals[::2],"changed lift")
            events=onset(d,y.block,int(spec.spec["start"]))
            print(part.i,grid,level,name,row["held"],row["complete"],row["individual_gf"],
                  row["slip_um"],events["first_ms"],flush=True)
            fields=dict(level_N=level,refine=grid,law=name,**events)
            yield rounded(fields,10)|row,dict(signals=signals,before=old,noise=data_hash(spec.noise.tobytes()))


def source():
    return dict(script=digest(Path(__file__)),stage=s.sources(),basis=[digest(EVIDENCE/name)
             for name in ("level.json","level.csv")],grid=list(GRID),target=list(LEVELS),objects=list(MISS))


def main(record=False):
    results,logs=zip(*cases())
    save(EVIDENCE/"offcentre.csv",tab(results),record)
    save(EVIDENCE/"offcentre.json",canonical(source()|dict(items=logs)),record)


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--record",action="store_true")
    main(cli.parse_args().record)
