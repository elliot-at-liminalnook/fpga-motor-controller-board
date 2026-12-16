"""Challenge the paired gate on real command changes and deliberate protocol failures."""
import argparse
import json
import tempfile
from pathlib import Path
from .. import build,formal_run as formal
from ..held import need,canonical,digest
from ..baseline import save
from . import EVIDENCE,OUT
from .policy import WATCH
from .policy_exec import batch

RTL=WATCH/"paired_gate.sv"


def stimulus():
    import csv
    _,words,first=batch()
    limits={r["case"]:int(float(r["upper_amp"])*163.84+.5) for r in
            csv.DictReader((EVIDENCE/"policy_plans.csv").read_text().splitlines())}
    seen=set()
    lengths={}
    for r in csv.DictReader((EVIDENCE/"policy_replay.csv").read_text().splitlines()):
        label=r["case"]
        old=first[label]
        end=old if old>=0 else int(r["frames"])
        need(end<=int(r["enabled"]),"late veto")
        need(int(r["first_disagreement"])==-1 or int(r["first_disagreement"])>=end,
           "disagreement before trip")
        lengths[label]=end
    for r in words:
        label=r["case"]
        slot=int(r["slot"])
        if label not in seen:
            yield f"{label} {lengths[label]} {limits[label]}"
            seen.add(label)
        if slot*10>=lengths[label]:continue
        need(not (int(r["denied"]) or int(r["bad_h"]) or int(r["bad_e"])),"rejected pre-trip report")
        yield " ".join(r[k] for k in ("code_h","code_e","actual_h","actual_e"))+" "+str(
            int(int(r["retreat"])==slot+1))


def exercise(record):
    target=build.Target("paired_gate",(RTL,),WATCH/"paired.cpp")
    binary=build.compile_top("force_paired",target)
    payload="\n".join(stimulus())+"\n"
    msg=OUT/"gate-arm.txt"
    msg.write_text(payload)
    report=json.loads(build.run(binary,[str(msg)]))
    need(report["cases"]==41 and report["motor_frames"]==438196 and report["retreat"]==23 and
         report["bounds"]==65536 and report["admitted"]>3000 and report["damaged"]>=110,"gate cases")
    print(report,flush=True)
    save(EVIDENCE/"policy_gate.json",canonical(dict(inputs=build.inputs(target),firmware=False,
            tools=build.versions(),pins=build.PINS,frames=digest(msg),result=report)),record)


def bind(s):
    src=RTL.read_text()
    pos=src.rindex("endmodule")
    return src[:pos]+(WATCH/s).read_text()+src[pos:]


def cases():
    test=bind("paired.svh")
    yield formal.Check("boundary",test,"paired_gate","prove")
    yield formal.Check("reverse_and_rearm",bind("paired_cover.svh"),"paired_gate","cover",24)
    for name,before,after in (
        ("retreat_masks_wrong_sign","&& close_h && close_e;","&& close_e;"),
        ("stale_tag"," && cmd_boot==session &&"," &&"),
        ("reused_test","tested && confirmed && !old_manual","confirmed && !old_manual"),
        ("support_bypass","rails_ok && support_ok && power_ok &&\n","rails_ok && power_ok &&\n"),
        ("repeat","&& sequence_id==frame &&","&&"),
        ("dead_axis","running<=0;","running<=running && !reset;"),
        ("doubled_error","delta_e<=17'sd1;","delta_e<=17'sd2;")):
        yield formal.Check(name,formal.change(test,before,after),"paired_gate","bmc",8,"FAIL")


def proof(record):
    root=Path(tempfile.mkdtemp(prefix="policy-proof-",dir=OUT))
    print("Staging proofs",root,flush=True)
    with formal.suite() as ctx:
        tools=ctx[2]
        tools["versions"]=formal.isolate(["bash","-ec","yosys -V; abc -c version; z3 --version"],
            root,ctx[0],env=ctx[1]).stdout.splitlines()
        outcomes=[formal.run_case(ctx,x,root) for x in cases()]
    save(EVIDENCE/"policy_proof.json",canonical(dict(tools=tools,proofs=outcomes,subject=digest(RTL))),record)


if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--record",action="store_true")
    ap.add_argument("--only",choices=["exercise","proof"])
    opt=ap.parse_args()
    OUT.mkdir(exist_ok=True,parents=True)
    if opt.only!="proof":exercise(opt.record)
    if opt.only!="exercise":proof(opt.record)
