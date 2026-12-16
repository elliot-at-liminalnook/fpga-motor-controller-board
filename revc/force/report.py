"""Build or check the offline study and validate every displayed signal.

The body of each excerpt is stored only once in version control, inside
index.html. To rebuild from full trials run revc.force.replays first.
"""
import argparse
import csv
import json
from pathlib import Path
import re
import numpy as np

from . import DOC,HERE,EVIDENCE,C_INPUT,replays as rp
from ..held import need,canonical,digest,data_hash
from ..baseline import save

UI=HERE/"review"
PAGE=DOC/"index.html"
RECEIPT=EVIDENCE/"review.json"
PARTS=("base","scope","rig","replay","laboratory","steps","analysis","main")
FILES=[UI/(f+".js") for f in PARTS]
START='<script id="replays" type="application/json">'
BLOCKS=dict(arm="take_precision_cases",fpga="clock_lift_cases")
FAULTS=("air_ok","wall_ok","air_retreat","air_shared_fake","wall_both_blind","air_copy","air_reverse")


def compact(value):
    return json.dumps(value,sort_keys=True,allow_nan=False,separators=(",",":")).replace("<",r"\u003c")


def field(v):
    if v=="":return None
    if re.fullmatch(r"-?\d+",v):return int(v)
    try:f=float(v)
    except ValueError:return v
    need(np.isfinite(f),"invalid number")
    return f


def rows(name):
    with (EVIDENCE/(name+".csv")).open() as data:
        return [{k:field(v) for k,v in row.items()} for row in csv.DictReader(data)]


def receipt(family):
    return json.loads((EVIDENCE/(rp.MARK+family+".json")).read_text())


def check_packet(packet):
    n=packet["n"]
    need(0<n<500000 and packet["tick"]==.05,"replay duration")
    origin=packet["origin"]
    src=origin["source"]
    need(re.fullmatch(r"[a-z_0-9]+",src) and digest(EVIDENCE/(src+".csv"))==origin["sha"],
         "outdated excerpt "+src)
    need(2<=origin["row"]<=1+len(rows(src)),"missing trial "+src)
    signed={k:v for k,v in packet.items() if k!="channels"}
    signed["channels"]={}
    channels=packet["channels"]
    need({"requested","sensed","delivered"}<=channels.keys(),"missing force series")
    need(all(0<=t<n and int(t)==t for t in packet["markers"].values()),"event out of range")
    for name,descriptor in channels.items():
        need(rp.UNITS[name]==(descriptor["unit"],descriptor["scale"]),"changed units")
        v=rp.expand(descriptor["data"],n)
        need(data_hash(v.tobytes())==descriptor["words"] and max(abs(v))<2**43,
             "signal mismatch "+name)
        signed["channels"][name]={k:v for k,v in descriptor.items() if k!="data"}
    return signed


def checked(family,packets):
    sig=receipt(family)
    need(data_hash(compact(packets).encode())==sig["payload"],"wrong replay data "+family)
    need([check_packet(p) for p in packets]==sig["samples"],"mismatched metadata "+family)
    return packets


def read_back(source):
    need(source.count(START)==1,"cannot identify replay bundle")
    return json.loads(source.split(START)[1].split("</script>")[0])


def extract(fresh):
    # Normal verification never needs ignored scratch files and never
    # invokes a compiler. Fresh mode forbids using the page as input.
    if fresh:
        bundle={k:json.loads(rp.scratch(k).read_text()) for k in rp.FAMILIES}
    else:bundle=read_back(PAGE.read_text())
    need(set(bundle)==set(rp.FAMILIES),"replay families")
    names=[p["name"] for cases in bundle.values() for p in cases]
    need(len(names)==len(set(names)),"ambiguous recording")
    for k in rp.FAMILIES:checked(k,bundle[k])
    return bundle


def conditions():
    def label(row):
        return row["index"],row["level_N"],row["mu"]
    group={k:sorted(rows(source),key=label) for k,source in BLOCKS.items()}
    for k,trials in group.items():
        need(len(trials)==len({label(t) for t in trials})==48,"incomplete matrix "+k)
        need([sum(t[col] for t in trials) for col in ("step","held","full_mean","full_both")]==
             [48,38,32,2],"revisit the lift narrative")
        need(all(t["slip_um"]<100 and t["minimum_mm"]>=18 and t["travel_mm"]<=8
                 for t in trials if t["held"]),"transport screen")
    for a,b in zip(*group.values(),strict=True):
        need(label(a)==label(b) and all(a[n]==b[n] for n in (
             "step","held","full_both","full_mean","ratio","pad_N_m","seed")),"processor pair")
    return group


def turning():
    # Each pair has the same motors, object, orientation and sensor errors.
    # The carried block may have its mass shifted 1 mm within the same shape.
    base=rows("turning")
    pairs=rows("level")
    need(len(base)==324 and len(pairs)==656,"missing free lifts")
    inventory={}
    for row in base:
        if row["refine"]!=1 or row["strategy"]!="same" or row["body"]=="guide":continue
        inventory[row["seed"],row["index"],row["body"]]=row
    need(len(inventory)==72,"missing free lift controls")
    table=[]
    for row in pairs:
        if row["refine"]!=1 or row["strategy"]!="same":continue
        if row["law"] not in {"locked","search","angle","search_prior","live","copper","wound","dim2","sum_error"}:continue
        old=inventory[row["seed"],row["index"],row["body"]]
        if row["law"]=="locked":
            need(all(row[k]==old[k] for k in ("held","step","complete","individual_gf","slip_um")),
                 "unmatched reference")
        table.append({k:row[k] for k in ("body","law","seed","index","held","complete","step",
                  "individual_gf","sustained_deg","slide_mm","slip_um","half_gf","common_gf")})
    need(len(table)==360,"unpaired lift")
    rates=[v for v in rows("level_cost") if (v["pairs"],v["rate_USD_h"],v["budget_scale"])==(4,45,1)]
    need(len(rates)==8,"missing cost basis")
    return dict(trials=table,costs={r["case"]:r for r in rates})


def observations():
    summary={}
    summary["matrix"]=conditions()
    summary["turning"]=turning()
    outcomes=rows("loaded_summary")
    decisions=rows("discern")
    optics=rows("flow_gain")
    need((len(outcomes),len(decisions),len(optics))==(18,180,216),"small steps or optics missing")
    summary["smaller"]=dict(scores=outcomes,readings=decisions,
        optics=[{k:q[k] for k in ("index","seed","policy","complete","held","unseen")} for q in optics])
    prices=rows("grip_price")
    need(len(prices)==252,"incomplete cost comparison")
    summary["smaller"]["prices"]=prices
    summary["coilPairs"]=rows("coil_comparison")
    voltage=rows("terminal_sample")
    need(len(voltage)==12*195,"incomplete terminal trials")
    comparison={}
    for example in sorted({row["sensor"] for row in voltage}):
        panel=[row for row in voltage if row["sensor"]==example]
        passed=[r for r in panel if r["regime"]=="passed"]
        failed=[r for r in panel if r["regime"]=="fault"]
        need(len(passed)==186 and len(failed)==9,"voltage group mismatch")
        comparison[example]={kind:[sum(int(r[kind]>=0) for r in passed),
                 sum(int(r[kind+"_before"]) for r in failed)] for kind in ("fixed","corrected")}
    summary["voltage"]=comparison
    summary["geometry"]=rows("distribution")
    summary["orientation"]=rows("repeat_pose")
    summary["harmonic"]=rows("common_command")
    pre=[{k:v[k] for k in ("cpu","initial","i","sign","first_gf","first_pass","settled_ms")}
         for v in rows("repeat_transfer") if v["task"]=="continue" and
            v["refine"]==1 and v["compliance"]==1]
    need(len(pre)==192 and len({(r["cpu"],r["initial"],r["i"],r["sign"]) for r in pre})==192,
         "missing startup pair")
    summary["warm"]=pre
    timing=rows("preview")
    first=rows("opening")
    longer={(q["i"],q["sign"],q["scale"]):q for q in rows("duration")}
    need(len(longer)==72,"incomplete long correction trials")
    launch=[]
    for row in timing:
        if row["refine"]!=1 or row["round"]!=6:continue
        same=[q for q in first if q["cpu"]=="arm" and all(q[k]==row[k] for k in
                   ("refine","seed","i","sign","scale")) and q["method"] in ("wave","onset")]
        limits={q["method"]:q["first_gf"] for q in same}
        need(len(same)==len(limits)==2,"opening not matched")
        extended=longer[row["i"],row["sign"],row["scale"]]
        need(extended["first_gf"]==row["first_gf"],"unmatched first period")
        limits["longer"]=extended["entire"]
        limits["worst"]=max(extended["period_"+str(k)] for k in range(1,38))
        launch.append(limits|{k:row[k] for k in ("i","scale","sign","first_gf","before_peak_gf","prepared","entire")})
    need(len(launch)==72,"missing starts")
    summary["starts"]=launch
    new=[{k:x[k] for k in ("seed","i","sign","scale","prepared","entire","first_gf","worst_gf")}
         for x in rows("new_fingers") if x["refine"]==1 and x["round"]==6]
    need(len(new)==72 and len({(x["i"],x["scale"],x["sign"]) for x in new})==72,
         "incomplete startup holdout")
    summary["validation"]=new
    summary["probe"]=rows("glide")
    summary["monitor"]=rows("surface_watch")
    summary["gauge"]=rows("mounted_count")
    summary["policy"]={row["case"][:-7]:row for row in rows("policy_fault")
                         if row["case"] in {f+"_2790_1" for f in FAULTS}}
    need(set(summary["policy"])==set(FAULTS),"incomplete fault review")
    clocks=rows("policy_fault_traces")
    timeline={key:[row for row in clocks if row["case"]==key+"_2790_1" and 2780<=row["frame"]<=2830]
              for key in FAULTS}
    for key,history in timeline.items():
        need([row["frame"] for row in history]==list(range(2780,2831)) and
             bool(history[10]["bad"])==(summary["policy"][key]["bad"]==2790),"fault snapshot")
    summary["timeline"]=timeline
    summary["records"]={name:rows(name) for name in ("grip_drive","span_summary","shop","shop_tasks","shop_whole","shop_tools",
             "way_ceiling","segments_grip","slip","strong_static","load_gains")}
    summary["records"]["human"]=[v for v in rows("way_lifts") if v["group"]=="all"]
    summary["records"]["nist"]=[v for v in rows("nist") if v["input_N"]==1]
    return summary


def files():
    # Include the case summaries, source receipts and research notes.
    # Exclude our own output and receipt to avoid circular hashes.
    sheets=sorted(p for p in EVIDENCE.iterdir() if p.is_file() and p!=RECEIPT and p.suffix in (".csv",".json"))
    notes=sorted(DOC.glob("*.md"))
    library=[]
    for note in notes:
        title=next(line[2:].strip() for line in note.read_text().splitlines() if line.startswith("# "))
        library.append([note.name,title])
    sources=[Path(__file__).resolve(),Path(rp.__file__).resolve(),UI/"review.html",UI/"style.css",*FILES]
    def fingerprint(items):
        return data_hash(canonical({file.name:digest(file) for file in items}).encode())
    identity=dict(baseline=C_INPUT,notes=fingerprint(notes),ui=fingerprint(sources),
            evidence=fingerprint(sheets),entries=len(sheets))
    return library,identity


def build(fresh=False):
    bundle=extract(fresh)
    library,meta=files()
    details=observations()
    meta.update(records=sum(map(len,bundle.values())),frames=sum(
        entry["n"] for family in bundle.values() for entry in family))
    details.update(library=library,identity=meta)
    text=(UI/"review.html").read_text()
    program="(() => {\n'use strict';\n"+"\n".join(path.read_text() for path in FILES)+"\n})();"
    replacements={"/* REVIEW_STYLE */":(UI/"style.css").read_text(),
            "/* REVIEW_SCRIPT */":program,"@@FINDINGS@@":compact(details),"@@REPLAYS@@":compact(bundle)}
    for token,body in replacements.items():
        need(text.count(token)==1 and "</script" not in body.lower(),"ambiguous template "+token)
        text=text.replace(token,body)
    need(compact(read_back(text))==compact(bundle),"archive readback")
    return text,meta|dict(page=data_hash(text.encode()))


def verify(record=False,fresh=False):
    text,meta=build(fresh)
    save(PAGE,text,record)
    save(RECEIPT,canonical(meta),record)
    print(f'{meta["records"]} recordings, {meta["frames"]:,} frames, {meta["entries"]} evidence files')
    print(PAGE.name,meta["page"],len(text.encode()),"bytes")


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true",help="update the study and its checksum")
    p.add_argument("--fresh",action="store_true",help="require rebuilt controller excerpts in revc/out/force")
    opt=p.parse_args()
    verify(opt.record,opt.fresh)
