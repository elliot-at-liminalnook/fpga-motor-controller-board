"""Rebuild full-rate excerpts for the offline engineering review.

Generate these from machine inputs rather than drawings of expected signals.
One 50 us sample represents a controller frame. Keep the subframe minimum and
maximum contact load for the delicate tool. Do no smoothing for display.
"""
import argparse
from base64 import b64encode,b64decode
from contextlib import nullcontext
import csv
import json

import numpy as np
from . import EVIDENCE,OUT,GF,residual
from ..baseline import save
from ..held import need,digest,data_hash,canonical

DT=.05  # ms
MARK="precision_"
FAMILIES=("cycle","lift","rapid","wave","probe","level")
UNITS=dict(
    requested=("gf",1.e5),sensed=("gf",1.e5),delivered=("gf",1.e5),
    other=("gf",1.e5),read_right=("gf",1.e5),
    caused=("gf",1.e5),observed=("gf",1.e5),change=("gf",1.e5),
    caused_right=("gf",1.e5),observed_right=("gf",1.e5),
    arm=("mm",1.e5),height=("mm",1.e5),slip=("mm",1.e5),
    motor=("A",1.e5),coil=("mA",1.e3),speed=("mm/s",1.e3),
    travel=("mm",1.e5),low=("gf",1.e6),high=("gf",1.e6),
    shoulder=("A",1.e4),joint=("count",1),housing=("µm",1.e3),
    tilt=("°",1.e5),aim=("°",1.e5),rotation=("°",1.e5),optic=("°",1.e5),
    slide=("mm",1.e5),current=("mA",1.e3),
    gap=("µm",1.e3),bend=("µm",1.e3),raw=("gf",1.e6),
)


def lookup(source,**terms):
    with (EVIDENCE/(source+".csv")).open() as stream:
        match=[(n,row) for n,row in enumerate(csv.DictReader(stream))
                  if all(row[k]==str(v) for k,v in terms.items())]
    need(len(match)==1,"ambiguous replay "+str(terms))
    n,row=match[0]
    return row,dict(source=source,row=n+2,sha=digest(EVIDENCE/(source+".csv")))


def close(observed,row,*keys):
    for k in keys:
        need(np.isclose(observed[k],float(row[k]),atol=1.e-8,rtol=1.e-7),
             f"replay mismatch {k} {observed[k]} versus {row[k]}")


def compress(v):
    # Signed first differences. Reserve zero for a run of unchanged values.
    result=bytearray()
    def add(n):
        while n>127:
            result.append(128+(n&127))
            n>>=7
        result.append(n)
    x=np.diff(v,prepend=np.int64(0))
    previous=-1
    for i in np.flatnonzero(x).tolist():
        if i>previous+1:
            add(0)
            add(i-previous-1)
        step=int(x[i])
        add(2*step-1 if step>0 else -2*step)
        previous=i
    if previous+1<len(x):
        add(0)
        add(len(x)-previous-1)
    return b64encode(result).decode("ascii")


def expand(text,n):
    raw=iter(b64decode(text,validate=True))
    y=[]
    amount=0
    run=False
    u=k=0
    for b in raw:
        u+=(b&127)<<k
        if b&128:
            k+=7
            need(k<49,"long delta")
            continue
        if run:
            need(1<=u<=n-len(y),"invalid repeat")
            y.extend([amount]*u)
            run=False
        elif u==0:
            run=True
        else:
            amount+=((u+1)//2 if u%2 else -(u//2))
            y.append(amount)
        k=u=0
    need(not run and not k and len(y)==n,"truncated replay")
    return np.array(y,dtype="<i8")


def package(name,origin,markers,arrays):
    n=len(arrays["requested"])
    need(all(isinstance(v,(int,np.integer)) for v in markers.values()),"fractional event")
    packet=dict(name=name,origin=origin,n=n,tick=DT,markers={k:int(v) for k,v in markers.items()},channels={})
    need(n>0 and all(0<=v<n for v in markers.values()),"event out of range")
    for key,x in arrays.items():
        unit,scale=UNITS[key]
        x=np.asarray(x,dtype="<f8")
        need(x.shape==(n,) and np.all(np.isfinite(x)) and max(abs(x))*scale<2.**43,
             "invalid signal for "+key)
        v=np.rint(x*scale).astype("<i8")
        data=compress(v)
        need(np.array_equal(expand(data,n),v) and max(abs(x-v/scale))<.5001/scale,
             "signal display changed by more than half a unit")
        packet["channels"][key]={"unit":unit,"scale":int(scale),"raw":data_hash(x.tobytes()),
                          "words":data_hash(v.tobytes()),"data":data}
    return packet


def grip_data(d,w,a,b,quiet=None,start=0):
    stop=len(w.left)
    z=w.block
    command=d.commands[0][:stop,0]
    need(np.array_equal(command,d.commands[1][:stop,0]),"unequal grip requests")
    signals=dict(requested=command/GF,sensed=a/GF,delivered=w.left.actual/GF,
        other=w.right.actual/GF,read_right=b/GF,arm=z.lift*1000.,height=z.height*1000.,
        motor=w.left.q,travel=1000.*w.left.x)
    if quiet is not None:
        ref,c,e=quiet
        j,count=(d.moves[1][k] for k in ("at","count"))
        t=d.plan.marks()[1]+1900
        slip=np.maximum(abs(z.slip_a-z.slip_a[t-1]),abs(z.slip_b-z.slip_b[t-1]))
        step=np.zeros(stop)
        step[j:j+count]=command[j:j+count]-command[j-1]
        signals.update(caused=(w.left.actual-ref.left.actual)/GF,
            observed=(a-c)/GF,change=step/GF,caused_right=(w.right.actual-ref.right.actual)/GF,
            observed_right=(b-e)/GF,slip=1000.*slip)
    return {k:v[start:] for k,v in signals.items()}


def cycle():
    from . import sharing,flight
    row,origin=lookup("share",name="new",place="loaded")
    command=sharing.tune(4)
    command.meta["method"]="new"
    w=command.run()
    result=flight.witness(w,command)
    details=[flight.causal(command,w,m,result) for m in command.moves]
    need(row["total"]=="30" and all(v["bilateral"] and v["both"] and v["feasible"]
         and not v["premature"] and v["other_lift"] for v in details),"whole grasp")
    origin.update(device=4,seed=sharing.OTHER,mass=command.block["mass"]*1000.,
          first=result["first_gf"],peak=result["peak_N"],entry=result["initial_ms"],
          pulse=[{k:v[k] for k in ("place","left_gf","right_gf","worst_side_gf")} for v in details])
    events={}
    for move in command.moves:
        j=move["at"]
        events[move["place"]]=j
        events[move["place"]+"End"]=j+move["count"]
    events["touch"]=int(np.argmax(w.left.peak+w.right.peak>0.))
    events["free"]=int(len(w.left)-np.argmax((w.left.peak+w.right.peak)[::-1]>0.))
    yield package("cycle",origin,events,grip_data(command,w,w.left.estimated,w.right.estimated))


def lift_case(i,mu,level,logic):
    from . import take_precision as p
    # Replay the exact random inputs. Never recover them by inverting
    # the rounded output table.
    rng=np.random.default_rng(p.FRESH)
    for index in range(4,i+1,5):
        k=float(np.exp(rng.uniform(np.log(1000.),np.log(5400.))))
        shape=rng.uniform(.90,1.10)
    need(index==i,"unknown lift")
    row,origin=lookup("clock_lift_cases" if logic else "take_precision_cases",
              index=i,mu=mu,level_N=level)
    s,ka,prefix=p.equip(i,k,p.DRIFT,p.FRESH,mu,shape)
    law=p.SHORT if level==5. else p.GLIDE
    d=p.shift(p.permission(s,level),law)
    m=d.moves[1]
    j,n=m["at"],m["count"]
    w=d.run(j+2*n)
    ref=d.run(omit=m)
    for a,b,c in zip(w,ref,prefix,strict=True):
        need(np.array_equal(a[:j],b[:j]) and np.array_equal(a[:len(c)],c),"replay diverged")
    start=d.plan.marks()[1]+1900
    onset=start-400  # 20 ms before scheduled rise
    a,b=p.readings(d,w)
    c,e=p.readings(d,ref)
    signals=grip_data(d,w,a,b,(ref,c,e),onset)
    result={}
    for key,new,old in (("left_gf",w.left,ref.left),("right_gf",w.right,ref.right)):
        u=slice(j+n-900,j+n)
        result[key]=np.mean(new.actual[u]-old.actual[u])/GF
    last=slice(j-900,j+2*n)
    z=w.block
    result.update(minimum_mm=min(float(min(y.block.height[last])) for y in (w,ref))*1000.,
           pad_N_m=k,known_N_m=ka,ratio=shape**2,
           slip_um=max(np.max(abs(x[start:]-x[start-1])) for y in (w,ref)
                       for x in (y.block.slip_a,y.block.slip_b))*1.e6)
    close(result,row,*result)
    need(max(abs(signals["change"][:j-onset]))==0 and
         np.allclose(signals["change"][j-onset:j+n-onset],1.,rtol=0.,atol=1.e-10),
         "paired force units")
    origin.update(device=i,seed=p.FRESH,level=level,mu=mu,logic=logic,offset=int(onset),
        held=int(row["held"]),full=int(row["full_both"]),peak=float(row["peak_N"]),
        left=result["left_gf"],right=result["right_gf"],absolute=float(row["individual_gf"]),
        minimum=result["minimum_mm"],mass=d.block["mass"]*1000.,extra=law.extra*1000.)
    label=("rtl" if logic else "lift")+str(i)+"_"+str(round(100*mu))+"_"+str(round(level*10))
    return package(label,origin,dict(loaded=j-onset,loadedEnd=j+n-onset,moving=start-onset),signals)


def lift():
    from .clocked import rtl
    for logic in (False,True):
        with (rtl() if logic else nullcontext()):
            for i in (54,4):
                for mu,level in ((.50,4.),(.50,4.5),(.55,4.),(.50,5.)):
                    if logic and (i!=54 or mu!=.50 or level>4.5):continue
                    print("paired lift",i,mu,level,logic,flush=True)
                    yield lift_case(i,mu,level,logic)

def level():
    # Use the same article as in the independent resonance prediction.
    # Regenerate all 10 streams per intervention and compare their original
    # hashes before taking a single sample for the animated diagram.
    from . import level_study as study
    trial=study.pilot
    f=study.f
    stage=study.stage
    part=f.article(34)
    d,scan,remain=f.settings(part,"same")
    j,n=f.base.frames(d)
    moving=int(d.plan.marks()[1])+1900
    start=moving-400
    prior=trial.prior(f.anchor()[part.seed,part.i,"same"][0])
    receipt=json.loads((EVIDENCE/"level.json").read_text())
    items=receipt.pop("items")
    need(receipt==study.sources(),"old posture model")
    body=f.BODIES["centre"]
    for law in ("locked","stationary","search","live","blind_flow","copper"):
        row,origin=lookup("level",seed=part.seed,index=part.i,strategy="same",refine=1,
                          body="centre",law=law)
        log=items[origin["row"]-2]
        spec=stage.generate(part,d,study.options()[law],prior)
        y,r,u=stage.run(body,d,spec)
        ref,other,v=stage.run(body,d,spec,True)
        hashes=[data_hash(z.tobytes()) for pair in zip((*y,r,u),(*ref,other,v),strict=True) for z in pair]
        need(hashes==log["signals"],"rotation replay "+law)
        result=f.score(d,y,ref)
        check=trial.verify(body,spec,d,y,r,u)
        close(result,row,"slip_um","average_gf","individual_gf","minimum_mm")
        close(check,row,"release","unlock")
        signals=grip_data(d,y,*f.p.readings(d,y),(ref,*f.p.readings(d,ref)),start)
        tilt=.5*(d.block["tilt_a"]-d.block["tilt_b"])+r.mid
        signals.update(tilt=np.rad2deg(tilt[start:]),aim=np.rad2deg(u.ideal[start:]),
            rotation=np.rad2deg(r.theta[start:]),slide=u.travel[start:]*1.e3,
            current=u.current[start:]*1.e3)
        if law not in ("locked","stationary"):
            signals.update(optic=np.rad2deg(u.seen[start:]))
        flags=dict(loaded=j-start,loadedEnd=j+n-start,moving=moving-start,
              free=check["release"]-start,worst=int(row["worst"])-start)
        if law!="locked":flags["unlock"]=check["unlock"]-start
        if check["stop"]>=0:flags["cut"]=check["stop"]-start
        if law=="blind_flow":flags["frozen"]=spec.spec["freeze"]-start
        origin.update(device=part.i,seed=part.seed,level=4.5,mu=.50,logic=False,offset=start,
            setting=law,full=int(row["complete"]),held=result["held"],step=result["step"],
            left=result["left_gf"],right=result["right_gf"],absolute=result["individual_gf"],
            slip=result["slip_um"],mass=d.block["mass"]*1000.,stop=check["reason"],
            shape=float(row["shape_deg"]),signal=digest(EVIDENCE/"level.json"))
        yield package("level_"+law,origin,flags,signals)


def rapid():
    from . import linkage as l,coil_driver
    for i in (13,3):
        for label,t in zip(("light","firm","strong"),l.TASKS,strict=True):
            original=None
            for choice in ("main","tracking","trimmed"):
                if choice=="main":parts=l.trial(i,t,None,l.TEST,None)
                elif choice=="trimmed":parts=coil_driver.stage(i,t)
                else:parts=l.trial(i,t)
                case,h,rig,y,law=parts
                score=l.measure(*parts)
                source="coil_driver_cases" if choice=="trimmed" else "balance_cases"
                row,origin=lookup(source,i=i,law=choice,loaded=t.baseline)
                close(score,row,"rms_gf","peak_gf","extreme_gf","rotor_mm","trigger")
                markers=rig[-1]
                start,end=markers["start"],markers["end"]
                on=slice(start,end)
                requested=markers["objective"][:end-start]
                if original is None:original=requested
                need(np.array_equal(original,requested) and
                     np.allclose(y.request[on],requested,atol=1.e-13,rtol=0.),"different pressure command")
                peak=np.maximum(y.peak[on]-requested,requested-y.least[on])
                origin.update(device=i,setting=choice,offset=int(start),seed=l.TEST,
                    level=t.baseline,step=t.gf,peak=score["extreme_gf"],trigger=score["trigger"],
                    rms=score["rms_gf"],travel=score["rotor_mm"],surface=score["material"],
                    usable=int(row["usable"]),inside=int(row["inside"]))
                yield package(f"{label}{i}_{choice}",origin,dict(worst=int(np.argmax(peak))),dict(
                    requested=requested/GF,sensed=y.corrected[on]/GF,delivered=y.actual[on]/GF,
                    low=y.least[on]/GF,high=y.peak[on]/GF,motor=y.q[on],
                    coil=y.aux_current[on]*1000.,travel=y.x[on]*1000.))


def wave():
    from . import common_command as m
    book=json.loads((EVIDENCE/"common_command.json").read_text())
    for cpu in m.JOINTS:
        for stage in ("clamp",*m.STAGES):
            i=-1 if stage=="clamp" else m.DISPLAY
            row,origin=lookup("common_command",cpu=cpu,setting=stage,i=i,refine=1)
            name=row["name"]
            entry,=[x for x in book["series"] if x["name"]==name]
            with np.load(OUT/"common"/(name+".npz"),allow_pickle=False) as f:
                v={k:f[k] for k in f.files}
            need(entry["signals"]=={k:data_hash(x.tobytes()) for k,x in v.items()},"wrong command trace")
            channels={k:v["1_"+k] for k in ("requested","sensed","delivered","motor")}
            start=m.TASK.window.start
            gap=channels["delivered"]-channels["requested"]
            close(dict(rms_gf=np.sqrt(np.mean(gap[start:]**2)),peak_gf=max(abs(gap[start:]))),
                  row,"rms_gf","peak_gf")
            origin.update(logic=cpu=="fpga",setting=stage,device=i,level=4.,
                peak=float(row["peak_gf"]),rms=float(row["rms_gf"]),gain=float(row["pair_gain"]),
                smooth=float(row["smooth_gf"]),passed=int(row["met"]))
            yield package(name,origin,dict(late=start,worst=int(np.argmax(abs(gap)))),channels)


SAMPLE_PROBES=(
    ("mounted_count","raw25",9),("mounted_count","fused25",9),
    ("glide","original_interval",9),("glide","same_time",9),("glide","interval",9),
    ("mounted_count","blank",0),("glide","same_time",0),("glide","both_unchecked",0),
    ("glide","zero",0),("glide","both",0),("glide","scale",0),("glide","sign",0),
    ("mounted_count","excess",0),("mounted_count","fused25",1),("glide","same_time",1),
    ("surface_watch","scale",0),("surface_watch","fading",0),("surface_watch","joint",0),
    ("surface_watch","early",0),("surface_watch","already_half",0),("surface_watch","one",0),
    ("extension","fading",0),("extension","paired",0),("coil_motion","paired",0),
)


def probe():
    for source,tag,i in SAMPLE_PROBES:
        row,origin=lookup(source,group=tag,device=i)
        index=int(row["case"])
        run=json.loads((EVIDENCE/(source+".json")).read_text())["cases"][index]
        z=residual.evidence(source,run)
        audit=residual.calculate(row,z)
        start=round(float(row["time_ms"])/DT)
        end=round(float(row["close_ms"])/DT)
        origin.update(case=index,device=i,setting=tag,hold=float(row["delivered_gf"]),
              peak=float(row["peak_gf"]),passed=int(row["accepted"]),target=float(row["target_gf"]),
              lost=audit["whole_free_ms"],reason=int(row["mask"]),cause=int(row["cause"]),
              missing=int(audit["lost_frames"]),motion=audit["motion_um"],
              signal=digest(EVIDENCE/(source+".json")))
        events=dict(advance=start,release=end,worst=int(np.argmax(z["peak"])),hold=end-1600)
        for key in ("touch","declared","injection","trip","independent_trip"):
            if int(row[key])>=0:events[key]=int(row[key])
        # A negative command means withdraw, never negative contact pressure.
        requested=np.maximum(0.,z["target"])/GF
        y=dict(requested=requested,sensed=z["estimate"]/GF,delivered=z["force"]/GF,
            high=z["peak"]/GF,low=z["light"]/GF,coil=z["current"]*1000.,
            shoulder=z["request_h"],housing=(z["base"]-z["level"])*1.e6,
            gap=(z["level"]-z["nose"])*1.e6,bend=(z["head"]-z["face"])*1.e6,
            raw=z["indicated"]/GF)
        if "watch_h" in z:y["joint"]=z["watch_h"]
        prefix={"surface_watch":"checked_","extension":"travel_","coil_motion":"coil_"}
        name=prefix.get(source,"")+f"{tag}{i}"
        yield package(name,origin,events,y)


def scratch(family):
    return OUT/(MARK+family+".json")


def build(family,record):
    need(family in FAMILIES,"bad family")
    packets=list(globals()[family]())
    blob=json.dumps(packets,allow_nan=False,separators=(",",":"),sort_keys=True)
    for packet in packets:
        print(packet["name"],packet["markers"],packet["n"],flush=True)
        for v in packet["channels"].values():del v["data"]
    OUT.mkdir(parents=True,exist_ok=True)
    save(EVIDENCE/(MARK+family+".json"),canonical(dict(samples=packets,
        payload=data_hash(blob.encode()))),record)
    scratch(family).write_text(blob)


if __name__=="__main__":
    arg=argparse.ArgumentParser(description=__doc__)
    arg.add_argument("--record",action="store_true")
    arg.add_argument("--only",choices=FAMILIES)
    opts=arg.parse_args()
    for name in [opts.only] if opts.only else FAMILIES:build(name,opts.record)
