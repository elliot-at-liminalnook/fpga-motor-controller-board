"""Execute the witness policy as Thumb instructions and perturb its sensor inputs."""
import argparse,csv
from collections import defaultdict
from pathlib import Path
import numpy as np

from .. import arm_tools,m4run,earlier
from ..held import HERE as REV,need,canonical,digest,data_hash
from ..baseline import save,tab
from ..variants import unique
from . import EVIDENCE,OUT
from .policy import WATCH
from .policy_replay import PLAN
from .reference import rounded

INPUTS=("policy_plans.csv","policy_words.csv","policy_replay.csv")
TESTS=("minus_h","plus_h","minus_e","plus_e","minus_force","plus_force")
KEYS="slot count nominal busy reject".split()+[test+"_"+key for test in TESTS for key in ("h","e","flag")]


def prepare(wd,tool):
    src=(REV/"m4/execute.hpp").read_text()
    for old,new in (
        ('#include "step.c"','''#include "policy.c"
using Settings=Mandate;
using History=PolicyState;
using Measurements=Reading;
using Result=Predicted;'''),
        ("sizeof(Settings)==8256 && sizeof(Measurements)==228","sizeof(Settings)==68 && sizeof(Measurements)==40"),
        ("sizeof(History)==40","sizeof(History)==104"),("current_step(&s","evaluate_policy(&s")):
        src=unique(src,old,new)
    (wd/"execute.hpp").write_text(src)
    for f in [WATCH/"policy.c",WATCH/"run.cpp",REV/"m4/trace_cost.hpp"]:
        (wd/f.name).write_bytes(f.read_bytes())
    flags=arm_tools.THUMB+["-mllvm","-arm-restrict-it"]
    tool(*flags,"policy.c","-o","checker.o")
    symbols=tool("nm","-S","checker.o").split()
    need(symbols[0]=="00000000" and symbols[2:]==["T","evaluate_policy"] and
         "R_ARM_" not in tool("objdump","-r","-j",".text","checker.o"),"checker isolation")
    tool("objcopy","-j",".text","-O","binary","checker.o","checker.text")
    size=(wd/"checker.text").stat().st_size
    need(size==int(symbols[1],16),"unaccounted bytes")
    dump=tool("objdump","-d","checker.o")
    (OUT/"policy.asm").write_text(dump)
    (wd/"checker.cost").write_text(earlier.table(dump))
    tool(*m4run.CXX,"run.cpp","-l:libunicorn.so.2","-o","checker")
    return dict(files={n:digest(wd/n) for n in
        ("policy.c","run.cpp","trace_cost.hpp","execute.hpp","checker.cost","checker.text")},
        thumb=flags,host=m4run.CXX,bytes=size,dump=data_hash(dump.encode()))


def batch():
    plans,words,history=[[row for row in csv.DictReader((EVIDENCE/k).read_text().splitlines())] for k in INPUTS]
    cases=defaultdict(list)
    for x in words:
        need(int(x["slot"])==len(cases[x["case"]]),"input ordering")
        cases[x["case"]].append(x)
    first={x["case"]:int(x["veto_at"]) for x in history}
    lines=[]
    for plan in plans:
        k=plan["case"]
        need(len(cases[k])==int(plan["length"]),"complete slot history")
        lines.append(k+" "+" ".join(plan[v] for v in PLAN))
        lines.extend(" ".join(x[v] for v in ("h","e","sample","code_h","code_e","retreat","denied"))
                     for x in cases[k])
    return "\n".join(lines)+"\n",words,first


def evaluate(text,words,first):
    data=[]
    for row,x in zip(text.splitlines(),words,strict=True):
        label,*vals=row.split()
        need(label==x["case"] and vals[0]==x["slot"],"arm replay order")
        m=dict(zip(KEYS,map(int,vals),strict=True))
        m.update(case=label,bad=int(x["denied"]),event=int(x["retreat"])==m["slot"]+1,
                 live=first[label]<0 or 10*m["slot"]<first[label])
        data.append(m)
    return data


def sensitivity(data):
    # An early trip invalidates later commands even when a surviving motor
    # recorded them. Do not let dead branches dilute the differential study.
    selected=[d for d in data if d["live"] and not d["bad"] and d["slot"]>0]
    for tag in TESTS:
        h,e,change=[np.asarray([d[tag+"_"+k] for d in selected]) for k in ("h","e","flag")]
        good=change!=-1
        for label,subs in (("active",good),("on_retreat",good & np.array([d["event"] for d in selected]))):
            a,b=abs(h[subs]),abs(e[subs])
            need(len(a)>0,"sensitivity scope")
            ok=(a<=1)&(b<=1)
            yield rounded(dict(sensor=tag,window=label,n=len(a),outside=sum(~good),unchanged=sum((a+b)==0),
                both_within_one=sum(ok),trip_candidates=sum(~ok),branch_change=sum(change[subs]>0),
                med_h_A=np.median(a)/163.84,high_h_A=np.percentile(a,95)/163.84,max_h_A=max(a)/163.84,
                med_e_A=np.median(b)/327.68,high_e_A=np.percentile(b,95)/327.68,max_e_A=max(b)/327.68),8)


def run(record):
    OUT.mkdir(exist_ok=True,parents=True)
    payload,words,first=batch()
    with arm_tools.runtime() as (wd,tool,info):
        info["design"]=prepare(wd,tool)
        (wd/"inputs").write_text(payload)
        text=tool("bash","-ec","exec ./checker <inputs")
    data=evaluate(text,words,first)
    info.update(inputs={n:digest(EVIDENCE/n) for n in INPUTS},payload=data_hash(payload.encode()),
                result=data_hash(text.encode()),calls=len(data),
                invalid_host_or_thumb=15*sum(not d["bad"] for d in data),
                invalid_thumb=15*sum(not d["bad"] and (d["slot"]==1 or d["slot"]%111==37) for d in data))
    table=list(sensitivity(data))
    clocks=[]
    for label in first:
        subset=[d for d in data if d["case"]==label]
        largest=max(subset,key=lambda d:d["busy"])
        clocks.append(dict(case=label,n=len(subset),denied=sum(d["bad"]!=0 for d in subset),
            max_slot=largest["slot"],**{k:max(d[k] for d in subset) for k in ("count","nominal","busy","reject")}))
    save(EVIDENCE/"policy_exec.csv",tab(clocks),record)
    save(EVIDENCE/"policy_sensitivity.csv",tab(table),record)
    save(EVIDENCE/"policy_exec.json",canonical(info),record)
    (OUT/"policy_exec.log").write_text(text)
    print(tab(table))
    print(max(clocks,key=lambda x:x["busy"]))


if __name__=="__main__":
    opt=argparse.ArgumentParser(description=__doc__)
    opt.add_argument("--record",action="store_true")
    run(opt.parse_args().record)
