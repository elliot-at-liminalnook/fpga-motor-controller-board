"""Identify the effort of the upright guide with no object present."""
import argparse
from dataclasses import replace
import numpy as np
from pathlib import Path

from ..held import digest,need,data_hash,canonical
from ..baseline import save,tab
from . import EVIDENCE,GF
from . import shadow_trials as q
from .reference import rounded

s,o=q.s,q.o


def measurements(position,asked,changed,at,command_gain):
    # Use the final 20 ms at each target. A nominal force constant
    # converts the regulator's own command to its internal effort units.
    need(changed>=400 and at>=changed+400 and len(asked)>=at and
         len(position)>=at and command_gain>0.,"calibration intervals")
    x,r=[np.array([np.mean(y[n-400:n]) for n in (changed,at)]) for y in (position,asked)]
    r*=command_gain
    need(-.0016<x[1]<-.00090 and abs(x[0])<.00030 and np.all(np.isfinite(r)),
             "parked position check")
    slope=float((r[0]-r[1])/(x[0]-x[1]))
    intercept=float(r[0]-slope*x[0])
    need(.16<intercept<.54 and 65.<slope<190.,"guide outside fit region")
    return intercept,slope


def quiet(y,changed,end):
    # Keep the earlier single-conversion gate visible. For the alternative
    # check for a continuing load using both the online filter and two
    # separate window means in a known empty fixture.
    hold=np.r_[changed-400:changed,end-400:end]
    raw=y["indicated"][hold]/GF
    filt=y["estimate"][hold]/GF
    mean=np.mean(raw.reshape((2,400)),axis=1)
    codes=y["count"][hold].reshape(2,400)
    need(y["trip"][-1]<0 and not max(y["warning"]) and min(codes[:,-1]-codes[:,0])>=100 and
          max(abs(filt))<.25 and max(abs(mean))<.1,"invalid free calibration")
    return rounded(dict(raw_peak_gf=max(abs(raw)),raw_accepted=int(max(abs(raw))<.25),
        filtered_peak_gf=max(abs(filt)),offset_gf=max(abs(mean))))


def fit(t,centre_only=False):
    # Start in a separate empty mount with the same attitude as the
    # final trial. Keep coarse channel checks live. No contact search.
    pre=replace(t,head=replace(t.head,level=.012),
                regulator=replace(t.regulator,clear=-.00125))
    changed=1250
    end=3225
    goal=np.repeat([0.,-1.],[changed,end-changed])
    stimulus=s.frames(pre.head,goal)
    y=o.single(pre,stimulus)
    certificate=quiet(y,changed,end)
    r,k=measurements(y["position"],y["request"],changed,end,t.regulator.force_constant)
    if centre_only:
        r+=(k-t.regulator.suspension)*np.mean(y["position"][changed-400:changed])
        k=t.regulator.suspension
    # Simulation truth is available to the evaluator alone.
    need(y["touch"][-1]<0 and not max(y["limit"]),"invalid unloaded stand")
    audit=s.inspect(pre.head,y)
    info=dict(model=data_hash(o.command(pre).encode()),inputs=data_hash(stimulus.tobytes()),
         result=data_hash(np.array(list(y.values())).tobytes()),audit=audit,gate=certificate)
    return replace(t,trim=r,regulator=replace(t.regulator,suspension=k)),info


def compare(i,group,tag="warm",seed=q.SEED):
    model=q.equipment(i,group,tag,seed)
    result,meta=fit(model)
    for label in ("set","free"):
        t=model if label=="set" else result
        yield group+"_"+label,i,t,meta if label=="free" else None


def collection():
    for i in range(96):
        for reader in ("bridge","single_tare","paired_tare"):
            # The uncorrected case must agree with the earlier comparison.
            yield from compare(i,reader)


def main(record):
    rows=[]
    logs=[]
    for n,(tag,i,t,cal) in enumerate(collection()):
        goal=s.step_script(begin=.04,seek=.49,hold=.08,end=.07)
        a=s.frames(t.head,goal)
        reader=tag.rsplit("_",1)[0]
        row,y,hashes=q.run(t,reader,a)
        onset="smooth" if t.head.onset else "abrupt"
        gate=cal["gate"] if cal else {}
        rows.append(dict(case=n,device=i,group=tag+"_"+onset,adjust_N=t.trim,
                           original_gate=gate.get("raw_accepted"),quiet_gf=gate.get("filtered_peak_gf"),
                           raw_gf=gate.get("raw_peak_gf"),mean_gf=gate.get("offset_gf"),
                           effective=t.regulator.suspension,**row))
        logs.append(dict(case=n,calibration=cal,**hashes))
        if n%50==0:print("finished",n,flush=True)
    save(EVIDENCE/"balance_guide.csv",tab(rows),record)
    save(EVIDENCE/"balance_summary.csv",tab(q.p.summarize(rows)),record)
    meta=dict(bridge=o.fixed()[1],sight=q.f.rig()[1],runs=logs,seed=q.SEED,
          protocol=digest(Path(__file__)),trials=digest(Path(q.__file__)),**q.f.sources(None))
    save(EVIDENCE/"balance_guide.json",canonical(meta),record)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    main(p.parse_args().record)
