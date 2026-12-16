"""Drive the new fingertip with the *sample-held* waveform from Revision C."""
import argparse
from contextlib import nullcontext
from dataclasses import replace
from pathlib import Path
import json

import numpy as np
from ..held import need,canonical,digest,data_hash
from ..baseline import tab,save
from . import EVIDENCE,GF,OUT,finger,reference as old,harmony as h,agitation
from .clocked import rtl
from .reference import rounded,rms

SIZE=.020
TONE=h.Tone(50,size=SIZE)
LOAD=4.
STAGES=("direct","light","learning","calibrated")
JOINTS=("arm","fpga")
DISPLAY=6


class Held(h.Tone):
    def draw(self,n):
        return self.size*np.sin(np.pi*2.*self.Hz/20000.*(10*(np.arange(n)//10)))


TASK=Held(50,size=SIZE)


def evaluate(y,reference,indicator):
    # Use the actual held reference to evaluate tracking. Quote error
    # to the smooth requested motion separately, as in the original.
    theta=2.*np.pi*np.arange(len(y))/400.
    late=TASK.window
    need(y.shape==reference.shape==indicator.shape==(late.stop,),"signals of different lengths")
    def coefficient(u):
        v=u[late]
        return 2.*np.mean((v-np.mean(v))*np.exp(-1j*theta[late]))
    a=coefficient(reference)
    b=coefficient(y)
    seen=coefficient(indicator)
    gap=y-reference
    ideal=LOAD+TONE.draw(len(y))
    need(abs(abs(a)/SIZE-np.sin(np.pi/40.)/(10.*np.sin(np.pi/400.)))<1.e-7,
         "held fundamental gain")
    return dict(rms_gf=rms(gap[late])/GF,smooth_gf=rms((y-ideal)[late])/GF,
        peak_gf=max(abs(gap[late]))/GF,whole_gf=max(abs(gap))/GF,first_gf=rms(gap[:400])/GF,
        bias_gf=np.mean(gap[late])/GF,indication_gf=rms((indicator-y)[late])/GF,
        gain=abs(b/a),lag_deg=-np.angle(b/a,deg=True) if abs(b/a)>.001 else None,
        apparent=abs(seen/a),input_gf=rms((reference-ideal)[late])/GF)


def scored(cpu,mode,i,trace,folder=OUT/"common",refine=1):
    goal=LOAD+TASK.draw(TASK.window.stop)
    a,s,q,m=trace[1]
    need(np.max(abs(goal-q))<5.e-9 and np.max(abs(LOAD-trace[0][2]))<5.e-9 and
         np.max(abs((q+trace[-1][2])-2.*LOAD))<1.e-8,"unmatched trajectory")
    result=evaluate(a,q,s)
    inverse=evaluate(2.*LOAD-trace[-1][0],q,2.*LOAD-trace[-1][1])
    flat=trace[0][0]-LOAD
    odd=(a-trace[-1][0])*.5
    null_gain=abs(h.direct(flat[TASK.window],TONE))/SIZE
    response=h.direct(odd[TASK.window],TONE)/h.direct(q[TASK.window],TONE)
    packets={}
    for sign,(actual,sensed,request,motor) in trace.items():
        for label,u in (("delivered",actual/GF),("sensed",sensed/GF),
                        ("requested",request/GF),("motor",motor)):
            packets[str(sign)+"_"+label]=u
    name=f"{cpu}_{mode}_{i}_{refine}"
    if i in (-1,DISPLAY) and refine==1:
        folder.mkdir(parents=True,exist_ok=True)
        np.savez_compressed(folder/(name+".npz"),**packets)
    record=dict(name=name,signals={k:data_hash(v.tobytes()) for k,v in packets.items()})
    row=dict(name=name,cpu=cpu,setting=mode,i=i,refine=refine,negative_gf=inverse["rms_gf"],
             null_gain=null_gain,pair_gain=abs(response),
             pair_lag_deg=-np.angle(response,deg=True) if abs(response)>.001 else None)
    return row|result,record


def original(cpu):
    _,axis,triplet=next(old.replay(cpu,long=True))
    need(axis==0,"reference axis")
    traces={}
    for sign,raw in zip((1,0,-1),triplet,strict=True):
        sl=slice(old.START,None)
        traces[sign]=tuple(raw[k][sl]/.035 for k in ("load","seen","target"))+(raw["current"][sl],)
    row,record=scored(cpu,"clamp",-1,traces)
    with (EVIDENCE/"reference.csv").open() as source:
        import csv
        reference,=[r for r in csv.DictReader(source) if r["controller"]==cpu and r["mode"]=="raw"
              and r["axis"]=="0" and r["fixture"]=="P" and float(r["from_ms"])==720.]
    need(abs(row["smooth_gf"]-float(reference["tracking_rms_gf"]))<1.e-6,"old RMS correspondence")
    return row|dict(uninterrupted=1,peak_N=None,travel_mm=None),record


def moving(cpu,case,i,refine=1):
    sensor=replace(h.BEAM if case=="direct" else h.LIGHT,refine=refine)
    law=h.RAW if case in ("direct","light") else h.LEARN
    correction=agitation.EXTRA.apply if case=="calibrated" else None
    rig,ys=h.play(i,TASK,sensor,law,which=(1,0,-1),change=correction)
    n=rig[-1]["first"]
    traces={sign:tuple(y[k][n:] for k in ("actual","corrected","request","q"))
            for sign,y in ys.items()}
    row,record=scored(cpu,case,i,traces,refine=refine)
    span=max(max(abs(t[k])) for k in ("x","carrier","finger") for t in ys.values())
    peak=max(max(t.peak) for t in ys.values())
    uninterrupted=span<.008 and peak<1.1*LOAD and all(min(t.least[n:])>0. and
                          not max(t.over) and not max(t.digital) and
                          not max(t.repeat_block) for t in ys.values())
    return row|dict(uninterrupted=int(uninterrupted),peak_N=peak,travel_mm=1000.*span),record


def main(record):
    output=[]
    meta=[]
    builds={}
    for cpu in JOINTS:
        with (rtl() if cpu=="fpga" else nullcontext()):
            builds[cpu]=finger.library()[1]
            rows=[original(cpu)]
            for kind in STAGES:
                results=[moving(cpu,kind,i) for i in range(15)]
                rows+=results
                print(cpu,kind,np.median([x[0]["rms_gf"] for x in results]),flush=True)
            for i in (0,4,8,DISPLAY):rows.append(moving(cpu,"calibrated",i,refine=4))
        for result,entry in rows:
            result["met"]=int(result["uninterrupted"] and max(result["rms_gf"],result["negative_gf"])<=.25)
            output.append(rounded(result,10))
            meta.append(entry)
    save(EVIDENCE/"common_command.csv",tab(output),record)
    signal=json.loads((EVIDENCE/"settling.json").read_text())
    save(EVIDENCE/"common_command.json",canonical(dict(
        command="P A 35 mm, 2 kHz held 4 N with +/-20 mN at 50 Hz",
        series=meta,raw={k:v["trace"] for k,v in signal["runs"].items()},
        builds=builds,algorithm=digest(Path(__file__)),
        inputs={Path(f.__file__).name:digest(Path(f.__file__)) for f in (old,h,agitation)})),record)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--record",action="store_true")
    main(parser.parse_args().record)
