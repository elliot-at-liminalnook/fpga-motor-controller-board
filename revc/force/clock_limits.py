"""Repeat all four controller disagreements with shorter physical time steps."""
import argparse
from contextlib import nullcontext
import csv
from ..held import need
from ..baseline import save,tab
from . import EVIDENCE
from .clocked import rtl
from .clock_steps import specimen


def targets():
    with (EVIDENCE/"clock_delta.csv").open() as f:
        for r in csv.DictReader(f):
            if r["C_step"]!=r["test_step"] or r["C_hold"]!=r["test_hold"]:
                need(r["phase"]=="loaded" and r["candidate"].startswith("RTL_"),"new phase")
                yield int(r["i"]),float(r["load_N"]),r["candidate"].split("_")[1]


def test(i,load,mode,ctrl,density,seed=None):
    with rtl() if ctrl=="RTL" else nullcontext():
        changes={} if seed is None else dict(seed=seed)
        y,rows,e=specimen(i,load,mode,refine=density,extra=dict(edge_steps=density),**changes)
        d=rows[1]
        return dict(model=mode,controller=ctrl,subdivisions=density,**{k:d[k] for k in (
            "seed","i","load_N","material","refine","adjustment_gf","caused_decrease_gf",
            "remaining_gf","observed_increase_gf","observed_decrease_gf","apparent_error_gf",
            "causal_error_gf","absolute_gf","step","both","settled_ms","back_ms")},
            energy_uJ=e["energy_uJ"],bias_mA=e["q_bias_mA"])


def run(record):
    pairs=list(targets())
    need(len(pairs)==4,"disagreement set changed")
    data=[]
    for key in pairs:
        for ctrl in ("C","RTL"):
            for div in (1,2,3):
                r=test(*key,ctrl,div)
                data.append(r)
                print(key,ctrl,div,r["causal_error_gf"],r["step"],r["both"],flush=True)
    save(EVIDENCE/"clock_limits.csv",tab(data),record)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    run(p.parse_args().record)
