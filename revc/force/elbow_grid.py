"""Frozen unloaded identification and a deliberately separate sensor population."""
import argparse
from dataclasses import replace
import numpy as np

from ..baseline import save,tab
from ..held import digest,canonical,need
from . import EVIDENCE
from .reference import rounded,rms
from . import elbow as obs

SEED=82810527
N=64
TRIALS=("central-mcu_normal","central-mcu_fast","region_fast","region_brake",
       "region_touch","short_30","sweep_12","sweep_24","sweep_36","slow_24",
       "slow_36","slow_rigid","sweep_rigid","fast_24","wall_both_blind_2790_1",
       "air_shared_fake_2790_1","slow_loaded","slow_free_load","slow_free_heavy_70",
       "extras_flex","extras_light","extras_soft","extras_fine","extras_heavy","extras_other")
FAULTS=("factory","gain","learned","weighed","reserve","delay5","delay25",
        "heat","wobble","worse","tip","bias")
CONTROL=("region_fast","region_touch","slow_24","fast_24","air_shared_fake_2790_1")
LOAD={"slow_free_load":.25,"slow_loaded":.25,"slow_free_heavy_70":.75,"extras_heavy":.75}
COMMAND=.1395
THRESHOLD=1.


def calibrate(d,i,seed=SEED):
    trial=obs.read(obs.CAL,d,i,seed)
    return dict(factory=obs.Coefficients(),gain=obs.fit(trial,1,0),learned=obs.fit(trial,6,0))


def weigh(model,m):
    return replace(model,weight=tuple(w*(1.+m*obs.END/obs.NOMINAL) for w in model.weight))


def changed(k,d):
    if k=="reserve":return replace(d,primary_only=True)
    if k=="delay5":return replace(d,accel_delay=d.accel_delay+5.e-6)
    if k=="delay25":return replace(d,accel_delay=d.accel_delay+25.e-6)
    if k=="wobble":return replace(d,wobble=.05)
    if k=="worse":return replace(d,wobble=.15)
    if k=="heat":return replace(d,tb=d.tb+20.*215.e-9*obs.ADC_NM/obs.SPAN,ab=d.ab+obs.G*.003)
    if k=="tip":return replace(d,point=obs.END)
    if k=="bias":return replace(d,tb=d.tb+.16)
    return d


def smooth(x):
    return .5*(x+np.r_[x[:1],x[:-1]])


def issued(name):
    a=obs.run(name)
    i=np.flatnonzero(a["decision"]>0.)
    return i[0]*obs.DT if len(i) else np.inf


def assess(model,p,name,row):
    w=model.predict(p)
    f=smooth(w)
    impact,end,active,before,after=obs.window(name,row,p)
    need(before.any(),"no empty reading")
    test=f[before]
    events=np.flatnonzero(after&(f>THRESHOLD))
    early=np.flatnonzero(before&(abs(f)>THRESHOLD))
    t0=issued(name)
    now=np.flatnonzero(before | after)
    vals=now[p.time[now]<=t0+1.e-14] if np.isfinite(t0) else []
    at=f[vals[-1]] if len(vals) else np.nan
    elapsed=p.time[events[0]]-impact if len(events) else np.nan
    lead=p.time[events[0]]-t0 if len(events) and np.isfinite(t0) else np.nan
    angle=obs.run(name)["touch"]
    index=np.minimum(len(angle)-1,np.maximum(0,(p.time/obs.DT).astype(int)-1))
    prior=np.maximum(0,((p.time-.000375)/obs.DT).astype(int)-1)
    raw=angle[index]
    late=angle[prior]
    return dict(clip=int(any(p.clip[active])),bad=int(bool(len(early))),peak=max(abs(test)),
        offset=float(np.mean(test)),rms=rms(test),instant=max(abs(w[before])),
        touched=int(np.isfinite(impact) and end>impact),detected=int(bool(len(events))),
        wait_us=elapsed*1.e6,confirm_us=lead*1.e6,force_at_command=at,
        now_rms=rms((f-raw)[after]) if after.any() else np.nan,
        earlier_rms=rms((f-late)[after]) if after.any() else np.nan,
        detected_N=raw[events[0]] if len(events) else np.nan)


def summarize(k,name,records):
    def values(field):
        x=np.asarray([r[field] for r in records])
        return x[np.isfinite(x)]
    def pct(field,q=50):
        x=values(field)
        return np.percentile(x,q) if len(x) else ""
    return rounded(dict(method=k,case=name,devices=len(records),clipped=sum(values("clip")),
        false_alarm=sum(values("bad")),worst_one_N=pct("instant",100),worst_N=pct("peak",100),
        typical_N=pct("peak"),rms_N=pct("rms"),worst_rms_N=pct("rms",100),
        absolute_bias_N=max(abs(values("offset"))),contact=sum(values("touched")),
        detected=sum(values("detected")),lag_us=pct("wait_us"),p95_us=pct("wait_us",95),
        max_us=pct("wait_us",100),effective_N=pct("detected_N"),min_at_event=pct("force_at_command",0),
        max_at_event=pct("force_at_command",100),already=sum(values("confirm_us")<=1.e-8),
        max_wait_us=pct("confirm_us",100),contact_rms_N=pct("now_rms"),
        delayed_rms_N=pct("earlier_rms")),8)


def inspect(i,name,k,model,p):
    data=obs.run(name)
    t=p.time
    impulse=data["touch"]
    j=np.minimum(len(impulse)-1,np.maximum(0,(t/obs.DT).astype(int)-1))
    f=smooth(model.predict(p))
    unloaded=(p.moment-obs.NOMINAL*p.acceleration)/obs.END
    center=COMMAND
    if name=="region_fast":center=t[np.argmax(abs(unloaded)*(t>obs.START))]
    if name=="fast_24":center=issued(name)
    if name=="slow_loaded":center=.2326
    if name=="extras_other":center=.12
    for z in np.flatnonzero((t>=center-.003)&(t<=center+.006)):
        q=j[z]
        yield rounded(dict(device=i,case=name,method=k,arrival_ms=t[z]*1000.,
             impulse_N=impulse[q],meter_N=data["observed"][q],moment_Nm=p.moment[z],
             acceleration_g=p.acceleration[z]/obs.G,ideal_gain_N=unloaded[z],
             predicted_N=f[z],clip=int(p.clip[z])),9)


def nominal_runs(i,d,k,model,cs,channels):
    for name in (TRIALS if k in ("factory","learned","weighed") else CONTROL):
        if k=="weighed" and name not in LOAD:continue
        applied=weigh(model,LOAD[name]) if k=="weighed" else model
        key=(name,d)
        if key not in channels:channels[key]=obs.read(name,d,i,SEED)
        p=channels[key]
        yield name,p,applied,assess(applied,p,name,cs[name])


def main(record):
    cs=obs.cases()
    need(obs.CAL not in TRIALS and set(TRIALS)<=cs.keys(),"calibration leak")
    rows={};profiles=[];traces=[]
    for i in range(N):
        d=obs.device(i,SEED)
        models=calibrate(d,i)
        m=models["learned"]
        profiles.append(rounded(dict(device=i,**vars(d),bias=m.bias,
            **{"weight"+str(j):v for j,v in enumerate(m.weight)}),10))
        channels={}
        for k in FAULTS:
            unit=changed(k,d)
            # At the tip and on the primary-only instrument, refit the same
            # unloaded motion. Faults and drift happen after calibration.
            model=(calibrate(unit,i)["learned"] if k in ("reserve","tip")
                   else models.get(k,m))
            for name,p,x,score in nominal_runs(i,unit,k,model,cs,channels):
                rows.setdefault((k,name),[]).append(score)
                if i==0 and k in ("learned","weighed") and name in (
                       "region_fast","region_touch","air_shared_fake_2790_1",
                       "wall_both_blind_2790_1","fast_24","slow_loaded","extras_other"):
                    traces.extend(inspect(i,name,k,x,p))
        if i%8==0:print("instrument",i,flush=True)
    table=[summarize(*key,data) for key,data in rows.items()]
    meta=dict(seed=SEED,n=N,threshold=THRESHOLD,calibration=obs.CAL,
              inputs={k:digest(EVIDENCE/k) for k in ("percussion.csv","percussion.json")})
    for k,items in (("elbow_grid",table),("elbow_profiles",profiles),("elbow_traces",traces)):
        save(EVIDENCE/(k+".csv"),tab(items),record)
    save(EVIDENCE/"elbow_grid.json",canonical(meta),record)


if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--record",action="store_true")
    main(ap.parse_args().record)
