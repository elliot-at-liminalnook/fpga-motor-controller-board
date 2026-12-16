"""Local proofs and exhaustive arithmetic for the six-sample adapter."""
from pathlib import Path
import argparse
import json
import tempfile
from .. import build,formal_run as formal
from ..held import need,digest,canonical
from ..baseline import save
from . import EVIDENCE,HERE,OUT

INPUT=HERE/"logic/force_input.sv"
TEST=HERE/"checks"


def exercise(record):
    target=build.Target("sample_top",(INPUT,TEST/"sample_top.sv"),TEST/"sample.cpp",
                        ("-Wno-WIDTH",))
    exe=build.compile_top("force_sample",target)
    result=json.loads(build.run(exe))
    need(result["values"]+result["out_of_range"]==262144 and
         result["angles"]==131072 and result["rails"]==120 and result["timing"]==118 and
         result["witness"]==32 and result["sticky"]>=260,"incomplete input exercise")
    print(result,flush=True)
    save(EVIDENCE/"sample_receipt.json",canonical(dict(inputs=build.inputs(target),
        tools=build.versions(),pins=build.PINS,flags=target.flags,result=result)),record)


def bind(name):
    src=INPUT.read_text()
    pos=src.rindex("endmodule")
    return src[:pos]+(TEST/name).read_text()+src[pos:]


def cases():
    test=bind("sample.svh")
    yield formal.Check("input_control",test,"force_input","prove")
    yield formal.Check("accept_then_trip",bind("sample_cover.svh"),"force_input","cover",39)
    for tag,was,new in (("no_latch","end else if(fault==0) begin","end else begin\n            fault<=0;"),
                        ("missing_witness","||rail(second_v);",";"),
                        ("lost_slot","(partial && !strobe)","1'b0")):
        yield formal.Check(tag,formal.change(test,was,new),"force_input","bmc",6,"FAIL")


def proof(record):
    OUT.mkdir(exist_ok=True,parents=True)
    wd=Path(tempfile.mkdtemp(prefix="input-proof-",dir=OUT))
    print("Proof logs",wd,flush=True)
    with formal.suite() as ctx:
        tools=ctx[2]
        tools["versions"]=formal.isolate(["bash","-ec","yosys -V; abc -c version; z3 --version"],
            wd,ctx[0],env=ctx[1]).stdout.splitlines()
        results=[formal.run_case(ctx,job,wd) for job in cases()]
    save(EVIDENCE/"sample_proof.json",canonical(dict(tools=tools,proofs=results,
        subject=digest(INPUT))),record)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    p.add_argument("--only",choices=["proof","exercise"])
    args=p.parse_args()
    if args.only!="proof":exercise(args.record)
    if args.only!="exercise":proof(args.record)
