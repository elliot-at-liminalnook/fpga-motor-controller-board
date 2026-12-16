"""Reconstruct final pressure from motion and check sensor and command histories."""
import argparse
import csv
import json
from pathlib import Path
import numpy as np
from . import EVIDENCE,GF,OUT
from .reference import rounded
from ..baseline import save,tab
from ..held import canonical,digest,data_hash,need

DT=1./20000.
MG=GF/1000.
FILES=("probe_arm","quieten","mounted_count","glide")


def read(name):
    with (EVIDENCE/(name+".csv")).open() as stream:return list(csv.DictReader(stream))


def evidence(name,entry):
    file=OUT/name/(str(entry["case"])+".npz")
    need(file.is_file(),f"Rebuild {name} before checking the saved time series")
    with np.load(file,allow_pickle=False) as archive:
        values={k:archive[k] for k in archive.files}
    for k,x in values.items():
        need(x.ndim==1 and x.shape==values["j"].shape and np.isfinite(x).all(),"signal dimension")
    need({k:data_hash(x.tobytes()) for k,x in values.items()}==entry["signals"],"trace identity")
    need(np.array_equal(values["j"],np.arange(len(values["j"]))),"clock discontinuity")
    return values


def frame_forces(k,c,m,d,w,dt):
    # Sum forces on the face. In linear response the two angular
    # contributions cancel. Average relative velocity is displacement
    # change divided by elapsed time. Approximate only the elastic mean.
    return np.vstack((.5*k*(d[1:]+d[:-1]),c*np.diff(d)/dt,-m*np.diff(w)/dt))


def contribution(terms,actual):
    # This uses signed covariances. A negative value indicates
    # cancellation, not negative energy or a causal sensitivity.
    a=actual-np.mean(actual)
    energy=np.mean(a*a)
    if energy<=1.e-12:return [None]*3
    return [np.mean(a*(row-np.mean(row)))/energy for row in terms]


def calculate(x,y):
    def val(k):return float(x[k])
    def same(a,k,tol=1.e-7):
        need(abs(a-val(k))<=max(tol,1.e-8*abs(a)),"independent readback "+k)
    start=round(val("time_ms")*.001/DT)
    end=round(val("close_ms")*.001/DT)
    goal=val("target_gf")*GF
    need(np.all(abs(y["target"][start:end]-goal)<1.e-15),"target at surface")
    n=round(.080/DT)
    w=slice(end-n,end)
    prior=slice(end-n-1,end)
    before=slice(0,start)
    force=y["force"][w]/MG
    advised=y["estimate"][w]/MG
    low=y["light"][w]/MG
    high=y["peak"][w]/MG
    same(np.mean(force)*.001,"delivered_gf")
    same(np.mean(advised)*.001,"seen_gf")
    same(np.max(y["peak"])/GF,"peak_gf")
    same(np.ptp(y["base"][w])*1.e6,"base_range_um")
    same(np.std(force),"true_sd_mgf")
    same(np.min(low)*.001,"raw_min_gf")
    same(np.max(high)*.001,"raw_max_gf")
    need((val("strict_hold")==1)==(np.min(low)>=.75*goal/MG and np.max(high)<=1.25*goal/MG),
         "strict force screen")
    same(1.e6*(y["level"][-1]-y["nose"][-1]),"release_um")
    need(np.all((low-1.e-6<=force)&(force<=high+1.e-6)),"mean outside mechanical extrema")

    face=y["head"]-y["face"]
    terms=frame_forces(val("stiffness"),val("face_damping"),val("mass_mg")*1.e-6,
                       face[prior],y["face_w"][prior],DT)/MG
    linear=not np.any(y["heavy"][w])
    err=max(abs(force-np.sum(terms,axis=0))) if linear else None
    fraction=contribution(terms,force) if linear else [None]*3
    # Windowed readings cannot capture the individual step extrema.
    # Require reconstruction only in a hold on the linear suspension.
    if x["accepted"]=="1":
        need(linear and err<.05,"face dynamics during an accepted hold")
        need(not np.any(y["peak"][-600:]) and not np.any(y["peak"][before]),"release or pre-hit")
    def swing(signal):
        return np.ptp(signal[w])
    def hz(v):
        # Discrete spectrum. Return no frequency on a constant signal.
        if np.ptp(v)<1.e-14:return None
        return (1+np.argmax(abs(np.fft.rfft(v-v.mean()))[1:]))/(n*DT)
    def transitions(k):
        v=y.get("watch_"+k)
        if v is None:return None
        return int(np.count_nonzero(np.diff(v[w][::10])))
    gap=low<=0.
    # A frame can contain both contact and separation. Count wholly
    # free intervals separately to avoid overstating time airborne.
    empty=high==0.
    run=np.diff(np.r_[0,empty,0])
    duration=max(np.flatnonzero(run<0)-np.flatnonzero(run>0),default=0)*DT
    strike=int(np.argmax(y["peak"]))
    onset=int(x["touch"])
    late=1000.*(strike-onset)*DT if onset>=0 else None
    return rounded(dict(travel_mm_s=1000.*max(abs(y["base_w"][before])),
             lead_um=1.e6*max(face[before]),launch_um=1.e6*max(face[:1000]),
             rotor_h_urad=swing(y["angle_h"]+y["twist_h"])*1.e6,
             rotor_e_urad=swing(y["angle_e"]+y["twist_e"])*1.e6,
             angle_h_urad=swing(y["angle_h"])*1.e6,angle_e_urad=swing(y["angle_e"])*1.e6,
             motion_um=swing(y["base"])*1.e6,velocity_mm_s=max(abs(y["base_w"][w]))*1.e3,
             peak_after_ms=late,peak_ms=1000.*strike*DT,frequency_Hz=hz(y["base"][w]),
             force_Hz=hz(force),estimate_sd_mgf=np.std(advised),force_sd_mgf=np.std(force),
             whole_free_ms=1000.*DT*sum(map(int,empty)),free_run_ms=1000.*duration,
             lost_frames=int(sum(gap)),demand_h_A=swing(y["request_h"]),demand_e_A=swing(y["request_e"]),
             crosses_h=transitions("h"),crosses_e=transitions("e"),
             rms_indication_mgf=np.sqrt(np.mean((advised-force)**2)),
             linear=int(linear),elastic_share=fraction[0],damping_share=fraction[1],
             acceleration_share=fraction[2],reconstruction_mgf=err))


def main(record):
    results=[]
    groups=[]
    hashes={"method":digest(Path(__file__))}
    for name in FILES:
        results_here=read(name)
        runs=json.loads((EVIDENCE/(name+".json")).read_text())["cases"]
        hashes[name]=[digest(EVIDENCE/(name+ext)) for ext in (".json",".csv")]
        for x,r in zip(results_here,runs,strict=True):
            need(int(x["case"])==r["case"] and x["group"]==r["group"] and
                 int(x["device"])==r["device"],"different trial")
            values=evidence(name,r)
            line=calculate(x,values)
            results.append(dict(source=name,case=r["case"],group=x["group"],device=r["device"],
                 accepted=int(x["accepted"]),**line))
        for group in dict.fromkeys(row["group"] for row in results_here):
            members=[v for v in results_here if v["group"]==group]
            selected=[v for v in results if v["source"]==name and v["group"]==group]
            ok=[v for v in selected if v["accepted"]]
            def col(k):
                return np.array([float(v[k]) for v in members if v[k]!=""])
            def mid(k):return np.median([v[k] for v in selected])
            def passed(k):
                a=[v[k] for v in ok if v[k] is not None]
                return np.median(a) if a else None
            groups.append(rounded(dict(source=name,group=group,n=len(selected),passed=len(ok),
               early=int(sum(col("early"))),hit_ok=int(sum(col("hit_ok"))),
               hold_ok=int(sum(col("strict_hold"))),reading_ok=int(sum(col("indication_ok"))),
               sensed_trip=int(sum(col("trip")>=0)),max_peak_gf=max(col("peak_gf")),
               median_ripple_mgf=mid("force_sd_mgf"),max_travel_mm_s=max(z["travel_mm_s"] for z in selected),
               median_motion_um=mid("motion_um"),median_pre_um=mid("lead_um"),
               passed_damping_share=passed("damping_share"),passed_acceleration_share=passed("acceleration_share"),
               passed_elastic_share=passed("elastic_share"),
               passed_sd_mgf=passed("force_sd_mgf"),passed_seen_mgf=passed("estimate_sd_mgf"),
               passed_motion_um=passed("motion_um"))))
        print(name,len(runs),flush=True)
    save(EVIDENCE/"residual.csv",tab(results),record)
    save(EVIDENCE/"residual_summary.csv",tab(groups),record)
    save(EVIDENCE/"residual.json",canonical(hashes),record)


if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--record",action="store_true")
    main(ap.parse_args().record)
