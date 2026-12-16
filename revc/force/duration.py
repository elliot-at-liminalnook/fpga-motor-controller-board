"""Is the transition back to continual learning causing the later misses?"""
import argparse
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import numpy as np
from . import preview as p,GF,EVIDENCE,OUT
from .reference import rounded
from ..held import need,digest,canonical,data_hash
from ..baseline import save,tab

m=p.m
SPAN=4000


def update(previous,request,indication):
    # Same alignment, kernel, advance and update as opening.revise.
    t=np.arange(len(request))
    gap=request-np.interp(t+6.5,t,indication)
    kernel=np.exp(-.5*(np.arange(-84,85)/18.)**2)
    filtered=np.convolve(gap,kernel/sum(kernel),mode="same")
    i=np.arange(SPAN)
    fade=.5+.5*np.cos(np.pi*np.maximum(0.,(i-1999.)/2000.))
    return np.clip(previous+.48*np.interp(i+38.9,t,filtered)*fade,-.035,.035)


def source():
    return dict(base=p.source(),compute=digest(Path(__file__)),prior=digest(EVIDENCE/"preview.csv"),
                span=SPAN,header=digest(m.LAYERS))


def main(record=False):
    controls=p.controls()
    _,mean=m.originals()
    method=source()
    entries=[]
    reports=[]
    with TemporaryDirectory(dir=OUT) as tmp:
        hdr=Path(tmp)/"opening.hpp"
        code=m.LAYERS.read_text()
        need(code.count("1600")==1,"wrong span")
        hdr.write_text(code.replace("1600",str(SPAN)))
        execute=p.r.execute
        traces={}
        def measured(*args,**kw):
            y,n,event=execute(*args,**kw)
            x=(y.actual[n:]-y.request[n:])/GF
            levels=np.sqrt(np.mean(x.reshape(37,400)**2,axis=1))
            traces[data_hash(y.tobytes())]=levels
            return y,n,event
        with patch.object(m,"SPAN",SPAN),patch.object(m,"LAYERS",hdr),patch.object(m,"revise",update),\
             patch.object(p.r,"execute",measured),p.active() as (enter,build):
            for i in range(m.FRESH):
                traces.clear()
                trial=p.series(i,1,enter,mean["arm"],controls)
                for r,s in trial["items"]:
                    if r["round"]!=6:continue
                    levels=traces[s["series"]]
                    need(abs(r["first_gf"]-levels[0])<1.e-8 and r["entire"]==int(max(levels)<=.25),
                         "unmatched cycle score")
                    result=rounded({**r,**{f"period_{k+1}":v for k,v in enumerate(levels)}},10)
                    entries.append(result)
                reports.append(trial)
                print(i,[(x["prepared"],x["entire"],round(max(x["period_"+str(k)] for k in range(1,38)),4))
                         for x in entries[-6:-4]],flush=True)
    need(len(entries)==72 and method==source(),"incomplete extended study")
    save(EVIDENCE/"duration.csv",tab(entries),record)
    save(EVIDENCE/"duration.json",canonical(method|dict(build=build,series=reports)),record)


if __name__=="__main__":
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument("--record",action="store_true")
    main(a.parse_args().record)
