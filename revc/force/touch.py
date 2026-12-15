"""Reproduce magnetic snaps and compare startup transients on a soft pad.

Use a separate actuator calibration. A simulated recorder compares the
controller estimate and the actual pad compression to a force request.
Normal trials start at first touch with no preload or current.
"""
import argparse
import math
import numpy as np

from ..baseline import save, tab
from ..held import need
from . import EVIDENCE, GF
from .cogging import simulation_map
from .detent import K, R, Readhead, directly, calibration_turns, learn
from .finger import FS, INPUT, balance, maps, tables, run, schedule
from .reference import rms, rounded
from .snap import solve


def replay():
    """Calibrate at rest and inject the exact pre-balance only for this reference."""
    rows=[]
    model=simulation_map()
    start=.1
    contact=.00157*start**.4
    scale=4./R
    theta=math.radians(296.)
    preload=start-directly(model,theta)*scale
    cfg=dict(theta=theta-scale*contact, x0=contact, i0=preload/(K*scale), kt=K)
    fitted=learn(calibration_turns(model,Readhead(),1337))
    a=theta+np.deg2rad(.25*np.sin(2*theta+.45)+.05*np.sin(3*theta-.31))
    correction=directly(fitted,a)
    reference=solve(model)
    for drive in (0,1,2):
        for gain in (0.,1.):
            # The request remains 0.1 N + 1 gf. Apply a fixed supporting
            # input in amperes, known only because this is an analytical test.
            u=schedule(.25,target=start+GF,current=(preload-start)/(K*scale)-gain*correction)
            l=dict(factor=K*scale,kt=K,cog=gain,drive=drive)
            y=run(u,cfg,l)
            dense=run(u,cfg|dict(refine=3),l)
            pos=np.maximum(0.,y.x[1::2])
            compare=(pos/.00157)**2.5
            diff=max(abs(compare-reference[1][1:]))/GF if not gain else None
            if drive==0 and gain==0.:
                need(diff<.001, "continuous model disagrees")
            rows.append(rounded(dict(drive=drive,gain=gain,applied_bias_A=u[0,list(INPUT).index("current")],
                    peak_gf=(max(y.peak)-start)/GF, final_gf=(y.actual[-1]-start)/GF,
                    difference_raw_gf=diff,refined_difference_gf=max(abs(y.actual-dense.actual))/GF,
                    energy_nJ=max(abs(balance(y)))*1e9, stopped=int(y.digital[-1])),7))
    return rows


def start(d=0.1, step_gf=1., wait=.22, length=.13):
    target=np.r_[np.full(round(FS*wait),d),np.full(round(FS*length),d+GF*step_gf),
                 np.full(round(FS*length),d)]
    return schedule(wait+2*length,target=target)


def measure(y, span=45., settle=.25):
    """Three constant intervals. Measure window and pointwise errors separately."""
    changes=np.flatnonzero(np.diff(y.request)!=0.)+1
    width=round(FS*span*.001)
    need(len(changes)==2 and min(np.diff(np.r_[0,changes,len(y)]))>width, "three intervals")
    starts=[0,*changes]
    ends=[*changes,len(y)]
    value=np.zeros(3)
    signal=y.actual/GF
    request=y.request/GF
    errors=[]
    settling=[]
    ripple=[]
    estimate=[]
    peaks=[]
    for j,(a,b) in enumerate(zip(starts,ends)):
        g=signal[b-width:b]
        value[j]=np.mean(g)
        errors.extend(g-request[a])
        ripple.append(np.std(g))
        estimate.append(np.mean(y.estimated[b-width:b])/GF-value[j])
        # A transient is settled only if it stays in the band to the
        # end. Mark observation windows that are too short explicitly.
        bad=np.flatnonzero(abs(signal[a:b]-request[a])>settle)
        entry=(bad[-1]+1 if len(bad) else 0)
        settling.append(entry/20. if b-a-entry>=width else np.inf)
        peak=max(y.peak[a:b])/GF-request[a]
        peaks.append(peak)
    error=value-request[starts]
    increase=value[1]-value[0]
    decrease=value[1]-value[2]
    desired=request[starts[1]]-request[0]
    increment=max(abs(increase-desired),abs(decrease-desired))
    return dict(level_gf=max(abs(error)), first_gf=error[0],
                rise_gf=increase, fall_gf=decrease, step_error_gf=increment,
                ripple_gf=max(ripple), estimate_gf=max(abs(np.array(estimate))),
                rms_gf=rms(np.asarray(errors)), peak_error_gf=max(abs(np.asarray(errors))),
                settle_ms=max(settling), initially_ms=settling[0],
                overshoot_gf=peaks[0], above_gf=max(peaks), travel_mm=max(abs(y.x))*1.e3,
                current_A=max(y.max_amp), stopped=int(y.digital[-1]), overload=int(y.over[-1]),
                energy_uJ=max(abs(balance(y)))*1.e6)


PI=dict(command=1, drive=2, push=.5, integrate=25.)
OBS=dict(command=2, drive=2, cog=1., damper=4, damping=11., bandwidth=40.,
         integrate=70.,push=.65,drag=1.,force_hz=350.,lead=.002)
STYLES={
    "bare":dict(drive=1),
    "map":dict(drive=1, cog=1.),
    "pi":PI,
    "map_pi":PI|dict(cog=1.),
    "voltage":PI|dict(cog=1.,voltage=1.),
    "encoder":PI|dict(cog=1.,damper=1,damping=12.,bandwidth=160.),
    "fusion_pi":OBS|dict(command=1),
    "two_state":OBS|dict(damper=2),
    "balance":OBS|dict(lead=0.),
    "lead":OBS,
}
JOBS={
    "damped":dict(viscous=8.),
    "light":dict(viscous=.2),
    "dead":dict(viscous=.2,dead=60.e-9),
    "changed":dict(viscous=.2,magnet=.9,r=.93),
    "stiff":dict(viscous=3.,pad=.0004,power=1.),
    "hard":dict(viscous=2.,pad=.00005,power=1.),
    "soft":dict(viscous=8.,pad=.003,power=.6),
    "residual07":dict(viscous=.8),
    "residual60":dict(viscous=.8),
}


def different(scale_mNm, sign=1., phase=.39):
    # Impose independent unlearned periodic torque, of similar scale
    # to published *total* residuals. No claim to their exact spectrum.
    base=simulation_map()
    order=np.array([7,13,29,43,84])
    extra=np.zeros_like(base)
    extra[order]=np.exp(1j*(np.arange(5)*1.83+phase))*np.array([1.,.8,1.,.35,.20])
    extra*=scale_mNm*.001/np.sqrt(.5*np.sum(abs(extra)**2))
    fit=learn(calibration_turns(base,Readhead(),1337))
    return tables(base+sign*extra,fit)


def scenario(job, j, count=24):
    w=JOBS[job]|dict(theta=math.radians(360.*j/count+.12),seed=1337+j*139)
    lookup=maps()
    if job.startswith("residual"):
        lookup=different(int(job[-2:])/100.)
    return w, lookup


def stats(job,style,rows):
    def column(key):
        return np.array([r[key] for r in rows])
    def worst(key):
        return max(column(key))
    good=(column("stopped")==0) & (column("overload")==0)
    settled=column("settle_ms")
    passed=good & np.isfinite(settled)
    return rounded(dict(task=job,control=style,n=len(rows),
        mean_within_quarter=int(np.sum(good & (column("level_gf")<=.25))),
        step_within_quarter=int(np.sum(good & (column("step_error_gf")<=.25))),
        holds_last_quarter=int(np.sum(passed)),
        worst_settle_if_held_ms=max(settled[passed]) if any(passed) else None,
        worst_overshoot_gf=worst("overshoot_gf"), worst_all_gf=worst("above_gf"),
        worst_theta_deg=rows[np.argmax(column("above_gf"))]["deg"],
        worst_mean_error_gf=worst("level_gf"), worst_step_error_gf=worst("step_error_gf"),
        worst_ripple_gf=worst("ripple_gf"), worst_est_error_gf=worst("estimate_gf"),
        median_rms_gf=np.median(column("rms_gf")), worst_rms_gf=worst("rms_gf"),
        worst_peak_error_gf=worst("peak_error_gf"),
        travel_mm=worst("travel_mm"), peak_A=worst("current_A"),
        overtravel=int(np.sum(column("travel_mm")>5.)),
        fault=int(np.sum(~good)), balance_uJ=worst("energy_uJ")),7)


def compare(count=24):
    table=[]
    u=start()
    named={j:scenario(j,0,count)[1] for j in JOBS}
    for job,world in JOBS.items():
        for style,loop in STYLES.items():
            rows=[]
            for j in range(count):
                deg=360.*j/count+.12
                w=world|dict(theta=math.radians(deg),seed=1337+j*139)
                y=run(u,w,loop,named[job])
                rows.append(dict(deg=deg,**measure(y)))
            table.append(stats(job,style,rows))
            if style=="lead":
                a=table[-1]
                print(job, a["mean_within_quarter"], a["step_within_quarter"],
                      a["worst_overshoot_gf"], a["worst_ripple_gf"])
    return table


def main(record=False):
    snap=replay()
    result=compare()
    failed=next(r for r in result if r["task"]=="light" and r["control"]=="map_pi")
    need(failed["worst_all_gf"]>100. and failed["overtravel"]>0, "lost unstable example")
    save(EVIDENCE/"preload.csv",tab(snap),record)
    save(EVIDENCE/"first_touch.csv",tab(result),record)


if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--record",action="store_true")
    main(ap.parse_args().record)
