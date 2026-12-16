"""Challenge one or two photocurrents and the strain channel on the same guide."""
import argparse
from dataclasses import replace
from pathlib import Path
import numpy as np

from ..held import digest,data_hash,canonical,need
from ..baseline import save,tab
from . import EVIDENCE,OUT,GF
from . import shadow as f,shadow_table as h
from .reference import rounded

p,s,a,o=f.panel,f.s,f.a,f.o
SEED=2512982
READERS=("bridge","single","single_tare","paired","paired_tare")


def equipment(i,reader,group="warm",seed=SEED,beam=None,**change):
    need(reader in READERS,"pressure readout")
    q=p.sample(i,seed)
    lens=h.unit(i,group,seed+1)
    request=dict(example=q,visc=1.4,depth=.75,clear_rate=.035)
    t=f.convert(a.settle(**(request|change)),lens,reader.startswith("paired"),
              reader.endswith("_tare"),beam)
    return replace(t,head=replace(t.head,level=q.level))


def observe(t,reader,y):
    ref=y["target"]/GF
    i=s.when(ref>0.)
    hi=s.when(ref==max(ref))
    lo=hi+s.when(ref[hi:]<ref[hi])
    end=s.when(ref<0.)
    r=s.score(t.head,y)
    first=r["touch"]
    active=(r["complete"] and r["initial_gf"]<=ref[i]+.5
             and r["peak_gf"]<=max(ref)+.5 and i<=first<=r["arrived"]<hi)
    last=np.r_[hi-600:hi,lo-600:lo,end-600:end]
    actual=y["force"]/GF
    indicate=y["estimate"]/GF
    err=indicate-actual
    up,down=np.diff([np.mean(indicate[k-600:k]) for k in (hi,lo,end)])
    early=r["arrived"]>=0 and (first<0 or r["arrived"]<first)
    n=400
    above=np.r_[0,np.cumsum(abs(actual[i:hi]-ref[i])>.25)]
    valid=np.flatnonzero(above[n:]==above[:-n])
    contact=round(.05*valid[0],2) if len(valid) else None
    return rounded(dict(**r,early=int(early),all_tests=int(active),
        false_pass=int(not active and max(abs(ref[last]-indicate[last]))<=.25 and
                       max(abs(up-.25),abs(down+.25))<=.0625 and r["trip"]<0),
        settled_ms=contact,arrival_mm_s=y["face_w"][first-1]*1.e3 if first>0 else None,
        internal_error_gf=max(abs(up-.25),abs(down+.25)),
        report_gap_gf=max(abs(err[last])),observed_drift_gf=np.mean(err[last]),
        discrepancy_gf=max(abs(err[i:end])),clipped=int(max(y["warning"])),
        gap_um=t.head.level*1.e6,onset_um=t.head.onset*1.e6,
        k=t.head.skin,drag=t.head.drag,wall=t.head.wall,retainer_g=t.head.outboard*1.e3,
        status=reader,stroke_um=max(y["head"]-y["face"])*1.e6))


def run(t,reader,inputs,steps=48):
    test=o.single if reader=="bridge" else f.use
    y=test(t,inputs,steps)
    r=observe(t,reader,y)
    signature=o.command(t) if reader=="bridge" else t.parameters()
    hashes=dict(model=data_hash(signature.encode()),stimulus=data_hash(inputs.tobytes()),
               response=data_hash(np.array(list(y.values())).tobytes()))
    return r,y,hashes


def batch():
    for i in range(96):
        for reader in READERS:
            t=equipment(i,reader)
            yield "smooth" if t.head.onset else "abrupt",reader,i,t,48


def main(record):
    output=OUT/"shadow_trials"
    output.mkdir(exist_ok=True,parents=True)
    logs=[]
    rows=[]
    for q,(label,reader,i,t,steps) in enumerate(batch()):
        action=s.step_script(begin=.04,seek=.49,hold=.08,end=.07)
        stimulus=s.frames(t.head,action)
        row,y,hashes=run(t,reader,stimulus,steps)
        rows.append(dict(case=q,device=i,group=reader+"_"+label,**row))
        if i<6:np.savez_compressed(output/f"{q}.npz",**y)
        logs.append(dict(case=q,substeps=steps,**hashes))
        if q%50==0:print("finished",q,flush=True)
    save(EVIDENCE/"shadow_trials.csv",tab(rows),record)
    save(EVIDENCE/"shadow_summary.csv",tab(p.summarize(rows)),record)
    meta=dict(bridge=o.fixed()[1],sight=f.rig()[1],runs=logs,seed=SEED,
          chosen=digest(Path(__file__)),sample=digest(Path(h.__file__)),
          generator=digest(Path(p.__file__)),**f.sources(None))
    save(EVIDENCE/"shadow_trials.json",canonical(meta),record)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--record",action="store_true")
    main(parser.parse_args().record)
