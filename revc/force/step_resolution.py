"""Repeat the sensitive 0.1 gf verdicts with finer internal time steps."""
import argparse
import csv
import json
from pathlib import Path

from . import loaded_step as e,EVIDENCE
from .reference import rounded
from ..held import need,digest,data_hash,canonical
from ..baseline import save,tab

f=e.f
s=e.s
# Worst matched change, the single changed grip verdict and
# the changed instrument verdict in the initial fourfold screen.
EXAMPLES=((7751921,49,"search",.1),(6479483,54,"locked",.1),(6479483,34,"locked",-.1))
GRID=(1,4,8,16)


def source():
    return dict(engine=e.source(),inventory=digest(EVIDENCE/"loaded_step.csv"),
        motion=digest(EVIDENCE/"loaded_step.json"),analysis=digest(Path(__file__)),
        examples=[list(k) for k in EXAMPLES],refine=list(GRID))


def controls():
    with (EVIDENCE/"loaded_step.csv").open() as stream:rows=list(csv.DictReader(stream))
    log=json.loads((EVIDENCE/"loaded_step.json").read_text())
    items=log.pop("items")
    need(log==e.source(),"changed baseline")
    return {(int(q["seed"]),int(q["index"]),q["law"],float(q["command_gf"]),int(q["refine"])):(q,h)
            for q,h in zip(rows,items,strict=True)}


def cases():
    matched=controls()
    fields=("true_error_gf","indicated_error_gf","paired_error_gf","absolute_gf","ripple_gf",
            "step","visible","causal","complete")
    for seed,i,law,target in EXAMPLES:
        part=f.article(i,seed)
        for resolution in GRID:
            d,valid,_=f.settings(part,"same",resolution)
            setting=s.stage.generate(part,d,s.options()[law])
            k,_=f.base.frames(d)
            entries=[]
            for amount in (0.,target):
                step=e.change(d,amount)
                y,r,u=s.stage.run(f.BODIES["centre"],step,setting)
                all_signals=(*y,r,u)
                log=dict(before=f.histories(all_signals,k),series=[data_hash(x.tobytes()) for x in all_signals])
                if not amount:
                    reference=y,e.data(y,d)[0]
                else:need(log["before"]==entries[0]["before"],"approach differs")
                row=e.score(y,r,u,step,setting,reference,valid)
                if not amount:quiet=row
                row.update(e.judges(row,quiet,amount))
                if resolution in (1,4):
                    old,previous=matched[seed,i,law,amount,resolution]
                    need(log==previous,"nonidentical rerun")
                    if amount:need(all(abs(float(old[w])-row[w])<1.e-8 for w in fields),"different score")
                entries.append(log)
            key=dict(seed=seed,index=i,law=law,command_gf=target,refine=resolution)
            result=rounded(key|{w:row[w] for w in fields},10)
            print(i,law,resolution,target,result["true_error_gf"],result["complete"],flush=True)
            yield result,entries


def main(record=False):
    rows,items=zip(*cases())
    save(EVIDENCE/"step_resolution.csv",tab(rows),record)
    save(EVIDENCE/"step_resolution.json",canonical(source()|dict(items=items)),record)


if __name__=="__main__":
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument("--record",action="store_true")
    main(a.parse_args().record)
