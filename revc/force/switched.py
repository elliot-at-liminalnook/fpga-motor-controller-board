"""Resolve the hard-contact instabilities with actual phase switching events."""
import argparse
import numpy as np

from ..baseline import save, tab
from ..held import need
from . import EVIDENCE, GF
from .finger import FS, balance, run
from .reference import rounded
from .stability import candidates, mode
from .unseen import spectrum, stimulus, trial


def outcome(a):
    # A matched final 200 ms window after the descending step.
    n=FS//5
    x=a.actual[-n:]
    f=np.fft.rfftfreq(n,1./FS)
    vibration=abs(np.fft.rfft(x-np.mean(x)))
    return rounded(dict(max_N=max(a.peak),min_last_N=min(x),max_last_N=max(x),
              tail_mean_N=np.mean(x),tail_sd_gf=np.std(x)/GF,
              no_contact_fraction=np.mean(x<=0.),signal_Hz=f[np.argmax(vibration)],
              pulse_fraction=np.mean(a.close_samples)/6.,
              nearest_edge_ns=min(a.edge_margin_ns) if max(a.edge_margin_ns)>0. else None,
              pk_phase_A=max(a.max_amp),pk_winding_q_pp_A=max(a.current_pp),
              avg_q_A=np.mean(a.q[-n:]),avg_sensed_A=np.mean(a.q_adc[-n:]),
              sensor_difference_mA=1.e3*np.mean(a.q_adc[-n:]-a.q[-n:]),
              total_charge_mJ=a.charge_J[-1]*1e3,total_diode_mJ=a.diode_J[-1]*1e3,
              energy_error_uJ=max(abs(balance(a)))*1.e6,
              stopped=int(a.digital[-1])),7)


def pole_compare(fine):
    w=trial(61,fine)
    options=candidates(fine)
    rows=[]
    for label in ("search","reduced","initial"):
        law=options[label]
        for phase in (.5,0.):
            for cap in (0.,.5,.8,1.14,2.,6.3):
                # Derivative at i=0 of two unsaturated constant-C
                # transition areas. cap=0 denotes ideal switching here.
                resistance=FS*3*w["dead"]**2/(cap*1.e-9) if cap else 0.
                g,f=mode(w|dict(r=w["r"]+resistance,sample_phase=phase),law,1/w["pad"])
                rows.append(rounded(dict(fine=int(fine),law=label,phase=phase,
                    cap_nF=cap,resistance_ohm=resistance,growth_per_s=g,hertz=f),7))
    return rows


def spot(fine, force, label="search", cap=.8, phase=0., edge=1, refine=2, **extra):
    w=trial(61,fine)
    law=candidates(fine)[label]
    u=stimulus(force)
    if cap is not None:
        w|=dict(switched=1.,pole_nf=cap,sample_phase=phase,edge_steps=edge)
    return run(u,w|dict(refine=refine)|extra,law,spectrum(61,fine))


def grid():
    rows=[]
    for fine in (False,True):
        for force in ("gentle","pinch"):
            for label in ("search","reduced","initial"):
                for cap in (None,0.,.125,.5,.8,1.14,2.,6.3):
                    if label!="search" and cap not in (None,.5,.8,1.14):
                        continue
                    for phase in ((.5,0.) if cap is not None else (.5,)):
                        m=outcome(spot(fine,force,label,cap,phase))
                        rows.append(dict(fine=int(fine),force=force,law=label,cap_nF=cap,
                                         phase=phase,**m))
                        if force=="gentle" and cap==.8:
                            print("gentle",int(fine),label,phase,m["tail_sd_gf"],
                                  m["nearest_edge_ns"],m["pulse_fraction"],flush=True)
    return rows


def convergence():
    rows=[]
    for fine in (False,True):
        for force in ("gentle","pinch"):
            for phase in (.5,0.):
                for edge,refine in ((1,1),(3,1),(1,2),(2,4)):
                    m=outcome(spot(fine,force,"search",.8,phase,edge,refine))
                    rows.append(dict(fine=int(fine),force=force,phase=phase,edge_steps=edge,
                                     mechanical_steps=refine,**m))
    return rows


def main(record=False):
    rows=grid()
    checks=convergence()
    faults=[a for a in checks if not a["fine"] and a["force"]=="pinch"]
    need(max(a["energy_error_uJ"] for a in faults if a["mechanical_steps"]>=2)<2.,
         "refine coupled switching and motion")
    need(len(faults)==8 and all(a["no_contact_fraction"]>.1 and
         320.<=a["signal_Hz"]<=420. and not a["stopped"] for a in faults),
         "lost current-limited oscillation")
    save(EVIDENCE/"transition.csv",tab(rows),record)
    save(EVIDENCE/"substeps.csv",tab(checks),record)
    save(EVIDENCE/"electrical_shift.csv",tab(pole_compare(False)+pole_compare(True)),record)


if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--record",action="store_true")
    main(ap.parse_args().record)
