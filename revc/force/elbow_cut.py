"""Replay delivered codes through the first-contact veto, then let the arm fall.

Input words come from the already observed run. Require the original
trajectory up to the checked instant, including that instant's observations.
Discard all subsequent words. The ensuing physical state feeds back into
the original simulated arm and brake paths.
"""
import argparse,csv
from dataclasses import dataclass
import numpy as np

from ..held import need,canonical,digest,data_hash
from ..baseline import save,tab
from . import EVIDENCE
from . import percussion as a,elbow_guard as g,policy_fault as pf
from .reference import rounded

p=a.p
obs=g.obs
HORIZON=6000
PICK=("air_shared_fake_2790_1","wall_both_blind_2790_1","sweep_missing","slow_old",
    "slow_blind","sweep_blind","fast_blind","slow_end","slow_soft","slow_loaded",
    "slow_slow_sensor","sweep_slow_sensor")


@dataclass(frozen=True)
class Trial(p.Check):
    body:str=""
    finish:int=0

    @property
    def frames(self):return self.finish
    def line(self):return super().line().rstrip()+" "+str(self.finish)+" "+self.body+"\n"


def install(wd):
    a.instrument(wd)
    (wd/"m4/effect.h").write_bytes((p.WATCH/"effect.h").read_bytes())
    p.arm_bench.patch(wd,"arm_trial.cpp",
        ('#include "local.hpp"','#include "local.hpp"\n#include "effect.h"'),
        ("        for(int j=0;j<frames;j++) {",'''        int end,packets,wait;
        Scale scale{};
        Agreement status{};
        require(bool(std::cin>>end>>packets>>wait) && end<=16000 && packets>0
                 && packets<=3200 && (wait==10 || wait==0),"observation horizon");
        for(int& k:scale.tap)std::cin>>k;
        std::cin>>scale.bias;
        effect_start(&status,&scale);
        int input=0;
        Word word{};
        auto consume=[&](){
            if(input<packets)require(bool(std::cin>>word.frame>>word.id>>word.torque
                                          >>word.accel>>word.valid),"observation packet");
        };
        consume();
        for(int j=0;j<end;j++) {
            if(j>=frames)require(arm.cut>=0 && j>arm.cut && !h.c.active && !e.c.active,
                                "passive observation");'''),
        ("            review.conclude(*this,label,j);",'''
            if(review.trip<0) {
                bool arrives=input<packets && word.frame==j;
                int claim=!(j%10) && status.report<0 && touch.seen>=2.;
                int veto=effect_update(&status,&scale,j,arrives?&word:nullptr,claim,wait);
                if(arrives) {++input;consume();}
                if(veto) {
                    require(input==packets,"unused future sensor input");
                    review.trip=j;
                    review.why=(1u<<30)+unsigned(veto);
                    int off=j+1+review.after;
                    if(arm.cut<0 || arm.cut>off) {
                        arm.cut=off;
                        arm.cutoff=frame_s*off;
                    }
                }
            }
            review.conclude(*this,label,j);'''))


def scenarios():
    with (EVIDENCE/"elbow_guard.csv").open() as f:
        rows=list(csv.DictReader(f))
    for key in PICK:
        choices=[d for d in rows if d["case"]==key and d["change"]=="test"
                 and int(d["wait"])==g.WAIT]
        item=choices[0]
        yield item
        if key in ("wall_both_blind_2790_1","sweep_missing","fast_blind"):
            for at in (min,max):
                other=at(choices,key=lambda q:int(q["stop"]))
                if int(other["stop"])!=int(item["stop"]):yield other
    for name in ("region_touch","fast_24","slow_36","air_shared_fake_2790_1"):
        yield next(d for d in rows if d["case"]==name and d["change"]=="test"
                   and d["wait"]=="0" and int(d["stop"])>=0)
    for change in ("delay25","reserve"):
        yield next(d for d in rows if d["case"]=="region_fast" and d["change"]==change
                   and d["wait"]==str(g.WAIT) and int(d["stop"])>=0)


def prepare(c,case):
    i=int(case["device"])
    j=int(case["stop"])
    end=int(case["cut"])+HORIZON
    need(0<j<j+g.CUTOFF<min(c.frames,end),"must be an independent denial")
    sensor=obs.device(i,g.SEED)
    model=g.grid.calibrate(sensor,i,g.SEED)["learned"]
    m=g.grid.weigh(model,g.grid.LOAD.get(c.label,0.))
    packets=g.messages(obs.read(c.label,g.grid.changed(case["change"],sensor),i,g.SEED))
    before=packets[packets[:,0]<=j]
    config=[len(before),int(case["wait"]),*g.get_weights(m),*before.flat]
    text=" ".join(map(str,config))
    t=Trial(**(vars(c)|dict(wait=g.CUTOFF-1)),body=text,finish=end)
    return t


def score(row,trial,data,array):
    y,*_,state=data
    j=int(row["stop"])
    shut=int(row["cut"])
    name=row["case"]
    prior=obs.run(name)
    # Replacing the response can change this run's label. Both have identical
    # dynamics and measurements up to detection, tested here byte for byte.
    z=dict(zip(a.HEAD,array,strict=True))
    for key in a.HEAD:
        end=j if key=="trip" else j+1
        need(np.array_equal(z[key][:end],prior[key][:end]),"changed prefix "+key)
    need(np.all(state["trip"][j:]==j) and
         state["reason"][j]==(1<<30)+int(row["cause"]),"different observer decision")
    result=pf.measure(trial,data)
    need(result["cut"]==shut and max(result["H_stop"],result["arm_stop"])<=shut,
         "latency")
    x,h=p.arm_trial.fingertip(y["H_q"],y["arm_q"],trial.spec.body())
    k=shut-1
    drop=h[k]-h
    dist=1000.*np.hypot(drop,x-x[k])
    after=slice(shut,None)
    overlap=min(len(prior["direct"]),len(y["force"]))
    return rounded(dict(case=name,device=row["device"],change=row["change"],wait=row["wait"],
        report=row["claim"],effect=row["appears"],denied=j,cut=shut,
        prior_N=np.max(prior["direct"][:overlap]),same_span_N=np.max(z["direct"][:overlap]),
        overlap_ms=overlap*.05,all_mean_peak_N=np.max(z["direct"]),
        peak_N=np.max(y["force"]),before_N=np.max(y["force"][:shut]),
        after_N=np.max(y["force"][after]),elapsed_ms=(len(h)-shut)*.05,
        winding_A=max(y["H_peak"][j-1:]),rise_mm=max(0.,-min(drop[after])*1.e3),
        drop_mm=max(0.,max(drop[after])*1.e3),travel_mm=max(dist[after]),
        end_span_mm=1000.*np.ptp(h[-100:]),balance_J=result["spring_error_J"]),9)


def main(record):
    cases={c.label:c for c,_,_ in a.cases()}
    setups=list(scenarios())
    rows=[]
    history=[]
    with p.fixture(install) as (wd,tool,info):
        meta=dict(build=info,control=digest(wd/"m4/effect.h"),circuit=digest(wd/"m4/arm_trial.cpp"),
              setup=digest(EVIDENCE/"elbow_guard.csv"),physics=digest(EVIDENCE/"percussion.json"),runs=history)
        for d in setups:
            t=prepare(cases[d["case"]],d)
            (data,),receipt=p.packet(wd,tool,[t])
            impulses=np.loadtxt(wd/"impulse.log")
            array=a.record_case(t,data,impulses)
            history.append(dict(name=d["case"],device=d["device"],run=receipt,
                                array=data_hash(array.tobytes())))
            result=score(d,t,data,array)
            rows.append(result)
            print(*(result[k] for k in ("case","device","change","wait","denied",
                 "prior_N","same_span_N","drop_mm")),flush=True)
    save(EVIDENCE/"elbow_cut.csv",tab(rows),record)
    save(EVIDENCE/"elbow_cut.json",canonical(meta),record)


if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--record",action="store_true")
    main(ap.parse_args().record)
