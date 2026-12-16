"""Keep recording after a coordinated trip. Extra time can never extend authority."""
import argparse
from dataclasses import dataclass
import csv
import numpy as np

from ..baseline import save,tab
from ..held import digest,canonical,need
from . import EVIDENCE
from . import policy as p,policy_fault as fault
from .reference import rounded

WINDOWS=(20,60,100,120,300,500)
KEEP=("air_retreat_2790_1","refine_retreat_2790_1","slow_retreat_2790_1",
      "commute_retreat_2790_1","none_retreat_2790_1","heavy_one_stop_530_1",
      "sweep_one_stop_3100_1","wall_blind_2790_1")


@dataclass(frozen=True)
class Stopped(p.Check):
    @property
    def frames(self):return self.when+max(WINDOWS)*20+10

    def line(self):
        return super().line().rstrip()+" "+str(self.frames)+"\n"


def capture(wd):
    fault.capture(wd)
    p.arm_bench.patch(wd,"arm_trial.cpp",
       ("        for(int j=0;j<frames;j++) {",'''        int recording=0;
        require(bool(std::cin>>recording) && recording>frames && recording<=16000,
                "tail length");
        for(int j=0;j<recording;j++) {
            if(j>=frames)require(arm.cut>=0 && j>arm.cut && !h.c.active && !e.c.active,
                                "post-trip observation only");'''))


def analyse(c,data,ref):
    row=fault.measure(c,data)
    y,_,_,_,touch,mech,state=data
    first=int(ref["cut"])
    need(first==row["cut"] and 1<=first<c.spec.frames,"cutpoint")
    for k in ("cause","cut","H_stop","arm_stop","H_code","arm_code","H_before","arm_before"):
        need(row[k]==float(ref[k]),"changed stop")
    x,z=p.arm_trial.fingertip(y["H_q"],y["arm_q"],c.spec.body())
    t0=first-1
    dist=np.hypot(x-x[t0],z-z[t0])*1.e3
    descent=(z[t0]-z)*1.e3
    a=c.spec.frames
    need(abs(np.max(dist[first:a])-float(ref["travel_mm"]))<1.e-5 and
         abs(np.max(descent[first:a])-float(ref["drop_mm"]))<1.e-5,"unmatched early motion")
    need(not any(y["H_active"][first:]) and not any(y["arm_active"][first:]),
         "axis resumed")
    need(max(state["through"][a:])==0 and all(state["denied"][a:]>0),
         "software expiry on the passive tail")
    # Mechanical limits are unknown. Keep the maximum excursion in the result.
    def deg(u):return np.degrees(u)
    for length in WINDOWS:
        j=first+length*20
        interval=slice(first,j)
        tail=slice(j-100,j)
        heat=sum(mech[k+"_heat"][j-1] for k in p.F.BRANCHES)
        peak=max(np.max(mech[k+"_max_speed"][interval]) for k in p.F.BRANCHES)
        speed=max(np.max(abs(mech[k+"_w"][tail])) for k in p.F.BRANCHES)
        raw=max(np.max(np.abs(y[k][interval])) for k in ("H_q","arm_q"))
        mm=max(dist[interval])
        yield rounded(dict(case=c.label,duration_ms=length,cut_frame=first,
            travel_mm=mm,drop_mm=max(0.,max(descent[interval])),rise_mm=max(0.,-min(descent[interval])),
            end_mm=dist[j-1],end_drop_mm=descent[j-1],peak_contact_N=max(y["force"][interval]),
            peak_deg=deg(raw),motor_branch_rad_s=peak,brake_J=heat,last5_rad_s=speed,
            last5_mm=np.hypot(np.ptp(x[tail]),np.ptp(z[tail]))*1000.,
            time_to_low_ms=(np.argmax(descent[interval])+1)*.05,
            last5_deg=max(np.ptp(deg(y[n][tail])) for n in ("H_q","arm_q")),
            balance_J=row["spring_error_J"]),9)


def main(record):
    with (EVIDENCE/"policy_fault.csv").open() as f:
        prior={r["case"]:r for r in csv.DictReader(f)}
    selected={t.label:Stopped(**vars(t)) for t in fault.conditions() if t.label in KEEP}
    results=[];runs=[]
    with p.fixture(capture) as (wd,tool,info):
        receipt=dict(build=info,changed={x:digest(wd/"m4"/x) for x in
            (*p.ADDITIONS,"arm_trial.cpp","receive_pulse.h","request_stage.c","share_request.h")},
            force=digest(wd/"plant/hand_stop.hpp"),cases=runs)
        for k in KEEP:
            t=selected[k]
            (data,),note=p.packet(wd,tool,[t])
            runs.append(note)
            d=list(analyse(t,data,prior[k]))
            results.extend(d)
            print(k,[(v["duration_ms"],v["drop_mm"],v["last5_mm"]) for v in d],flush=True)
    save(EVIDENCE/"policy_rest.csv",tab(results),record)
    save(EVIDENCE/"policy_rest.json",canonical(receipt),record)


if __name__=="__main__":
    opt=argparse.ArgumentParser(description=__doc__)
    opt.add_argument("--record",action="store_true")
    main(opt.parse_args().record)
