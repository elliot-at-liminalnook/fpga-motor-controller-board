"""Replay each C arm comparison while observing the proposed independent command check."""
from collections import defaultdict
import argparse
import csv
import io

import numpy as np
from ..held import HERE as REV,EVIDENCE as ARCHIVE,need,digest,canonical
from ..baseline import save,tab
from . import OUT,EVIDENCE
from .reference import rounded
from . import policy as p


SET=(("routed-arm",p.routed_arm),("approach",p.approach),("progress",p.progress))
PLAN="session key length duration cruise reaction progress contact_code distance retreat frequency upper_amp h0 he0 e0 g0 g1".split()


def read_result(name):
    with (ARCHIVE/name).open() as f:return list(csv.DictReader(f))


def challenges():
    groups=defaultdict(dict)
    for r in read_result("command-fit-cases.csv"):
        groups[r["study"],r["case"]][r["axis"]]=r
    count=0
    for name,source in SET:
        refs=defaultdict(list)
        for r in read_result(name+"-traces.csv"):
            refs[r["case"]].append(r)
        for t in source.cases():
            if t.label not in source.SELECT:continue
            count+=1
            check=p.Check(t)
            check.contract()
            yield name,check,refs[t.label],groups[name,t.label]
    need(len(groups)==count==41,"replay inventory")


def compare(name,item,sig,expected):
    """Verify complete archived trajectories. Compare before scoring the observer."""
    data=list(p.F.display(item.spec,*sig[:-1]))
    if name!="routed-arm":
        for d in data:
            d.pop("H_target")
            d.pop("arm_target")
    got=list(csv.DictReader(io.StringIO(tab(data))))
    need(len(got)==len(expected),"old trajectory size")
    for a,b in zip(got,expected,strict=True):
        if a!=b:
            bad={k:(v,b.get(k)) for k,v in a.items() if v!=b.get(k)}
            need(False,f'{item.label} changed frame {a["ms"]} {bad}')
    return len(got)


def inputs(check,sig):
    y,*_,touch,mechanics,d=sig
    t=check.spec
    at=np.arange(0,t.frames,10)
    # Compare actual input words to separately rounded prior joint motion.
    # The first two samples see the known origin and the clamped joint.
    for src,key in (("H_q","h"),("arm_q","e")):
        measured=np.where(at>=11,y[src][np.maximum(0,at-11)],0.)
        code=np.rint(measured*65536./(2*np.pi)).astype(int)%65536
        need(np.array_equal(d[key][at],code),"undelivered joint sample")
    need(np.array_equal(d["sample"][at],np.rint(touch["seen"][at]*20.)),"force word")
    need(np.array_equal(d["joint_id"][at],at//10) and
         np.array_equal(d["hand_id"][at],at//10+1),"sensor age")
    fields="h e sample code_h code_e actual_h actual_e bad_h bad_e retreat denied".split()
    for k,j in enumerate(at):
        yield dict(case=t.label,slot=k,**{key:int(d[key][j]) for key in fields},
             h_uA=int(y["H_request_uA"][j]),e_uA=int(y["arm_request_uA"][j]))


def audit(name,check,sig,prior):
    y,*_,touch,mechanics,d=sig
    t=check.spec
    need(np.all((d["retreat"]==0.)|(d["retreat"]<=np.arange(t.frames)//10+1.)),"noncausal")
    lag=np.where(d["retreat"]==0,-1,(d["retreat"]-1)*10)
    for axis,key in (("H","h"),("arm","e")):
        old=prior[axis]
        count=int(old["reports"])
        enabled=y[axis+"_active"].astype(bool)
        need(int(sum(enabled[::10]))==count and int(old["full_ms"])==sum(enabled)//20,
             "old motion authority coverage")
        # Last active frame can have a valid request but no report, if the
        # pre-existing controller itself trips. Do not insert a synthetic word.
        usable=enabled & (y[axis+"_stop"]==0)
        ask=y[axis+"_request_uA"]*1.e-6
        expected=d["code_"+key]
        actual=d["actual_"+key]
        errors=d["bad_"+key]!=0
        lim=80 if key=="h" else 40
        delta=abs(actual-expected)
        instant=np.flatnonzero(usable & errors)
        need(np.all(abs(actual[usable]-ask[usable]*(13107.2/lim))<.504),
            "report is not the request")
        need(np.array_equal((delta>1.)[usable],errors[usable]),"decoder tolerance")
        # Check every enabled request even if a later frame has no serial report.
        calcerr=abs(d["amps_"+key]-ask)
        task=np.arange(0,t.frames,10)[:count]
        full=task[:2*int(old["full_ms"])]
        covered_ms=int((usable & ~errors)[:len(full)*10].reshape(-1,20).all(axis=1).sum())
        contact=int(touch["latch"][-1])
        event=contact if contact>=10 and contact in task else None
        yield rounded(dict(study=name,case=t.label,axis=axis,frames=t.frames,
             enabled=sum(enabled),slots=count,full_ms=int(old["full_ms"]),
             incompatible_ms=int(old["incompatible_ms"]),new_complete_ms=covered_ms,
             valid_reports=sum(usable),command_disagreements=len(instant),
             absent_report=sum(enabled & ~usable),rounding_frames=sum((delta==1.) & usable),
             first_disagreement=int(instant[0]) if len(instant) else -1,
             largest_code=max(delta[usable],default=0),max_error_uA=max(calcerr[enabled],default=0)*1.e6,
             full_fits=int(sum(abs(np.rint(ask[full]*13107.2/lim)-expected[full])<=1.)),
             change_requests=int(np.count_nonzero(np.diff(ask[task]))),
             enabled_plan_failures=sum(d["denied"][enabled]>0),
             bad_retreat=sum((lag[enabled]!=touch["latch"][enabled])),
             latch=contact,event=int(event is not None),
             jump=int(abs(actual[event]-actual[event-10])) if event is not None else "",
             veto_at=int(d["trip"][-1]),veto_cause=int(d["reason"][-1]),
             peak_N=max(y["force"])),9)


def main(record):
    rows=[];stimulus=[];plans=[]
    all_inputs=["command-fit-cases.csv"]+[k+"-traces.csv" for k,_ in SET]
    meta=dict(archives={k:digest(ARCHIVE/k) for k in all_inputs},
        sources={k:digest(p.WATCH/k) for k in p.ADDITIONS}|
             {k:digest(REV/k) for k in p.DRIVE},calls=[],archived_rows=0)
    tests=list(challenges())
    with p.fixture() as (wd,tool,info):
        meta["build"]=info
        meta["prepared"]={k:digest(wd/"m4"/k) for k in ("arm_trial.cpp","receive_pulse.h")}
        for name,check,expected,prior in tests:
            (data,),entry=p.packet(wd,tool,[check])
            meta["calls"].append(entry)
            meta["archived_rows"]+=compare(name,check,data,expected)
            stimulus.extend(inputs(check,data))
            plans.append(dict(case=check.label,**dict(zip(PLAN,check.contract(),strict=True))))
            result=list(audit(name,check,data,prior))
            print(name,check.label,*(tuple(r[k] for k in ("valid_reports","absent_report",
                "max_error_uA","largest_code","command_disagreements","bad_retreat")) for r in result),
                flush=True)
            rows.extend(result)
    totals="enabled slots full_ms incompatible_ms new_complete_ms valid_reports command_disagreements absent_report rounding_frames full_fits enabled_plan_failures bad_retreat event".split()
    meta["total"]={k:int(sum(r[k] for r in rows)) for k in totals}
    need(meta["total"]["full_ms"]==22626 and meta["total"]["incompatible_ms"]==20849,
         "incomplete old comparison")
    print(meta["total"])
    save(EVIDENCE/"policy_replay.csv",tab(rows),record)
    save(EVIDENCE/"policy_plans.csv",tab(plans),record)
    save(EVIDENCE/"policy_words.csv",tab(stimulus),record)
    save(EVIDENCE/"policy_replay.json",canonical(meta),record)


if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--record",action="store_true")
    main(ap.parse_args().record)
