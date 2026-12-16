"""How the fingertip moves under an imposed force, before attaching an object.

Evaluate sinusoidal responses directly from impedances. Keep the digital
laws sampled, the winding continuous and the mean phase and attenuation of
the converters. Ignore sidebands. Check the approximation against the
time-domain implementation and the exact clock schedule in stability.py.
"""
import argparse
import math
from types import SimpleNamespace

import numpy as np

from ..baseline import save, tab
from ..held import need
from . import EVIDENCE
from .finger import DT as H, FS, WORLD, LOOP, run, schedule
from .reference import rounded
from .routing import OBS, HIGH, SPRING
from .stability import mode
from .unseen import trial

# An illustrative law to test, with speed per force error = 1 / 7 (m/s)/N.
ANCHOR = OBS | dict(command=3.,anchor=17500.,integrate=2500.,push=1.,lead=0.,
                    damping=35.,force_hz=400.,bandwidth=210.,portion=.5)


def load(world):
    w=SimpleNamespace(**(WORLD|world))
    need(not w.beam_k,"use time model for instrument flexibility")
    need(not (w.start_us or w.gauge_turn or w.gauge_fast or w.gauge_slow or w.gauge_curve or w.converter_curve
         or w.gauge_zT or w.gauge_zT2 or w.gauge_gT),"use time model for nonideal bridge")
    need(not w.guide_k and not w.guide_b and not w.guide_read,"unsupported grounded guide")
    need(not (w.gap or w.curve or w.progressive or w.sense_link or (w.tip_mass and not w.series)
              or w.per_load or w.output_dry or w.dry),"assume sliding linear drive")
    return w


def control(law):
    c=SimpleNamespace(**(LOOP|law))
    need(not c.cal_span,"use time model for fitted force channel")
    need(not c.rate_share and not c.droop, "use pressure_modes for firm-grip damping")
    need(not (c.boost_below and c.boost) and not (c.follow_above and c.follow_hz)
         and 0.<=c.follow_share<=1. and (c.command==3 or not (c.follow_hz or c.boost)),
         "use a fixed local gain")
    need(c.command in (1,2,3) and c.damper==4 and c.drive!=0.
         and c.voltage==0. and c.advance==1 and c.delay==0,
         "unsupported small-signal controller")
    return c


def observation(c,p):
    """Propagate encoder position and applied force through the observer.

    Eliminate acceleration and the innovation from the three simultaneous
    equations. p is a one-frame delay. Return displacement and velocity
    gains in response to unit motion at the encoder and unit applied N.
    """
    d=1.-p
    a=-np.expm1(-math.tau*H*c.bandwidth)
    hold=(1.-a)**3
    b=1.5*a*a*(2.-a)
    r=b+p*a**3/d
    u=1.-p*hold-.5*b
    v=d+p*(H*c.drag/c.mass)
    t=.5*(1.+p)
    det=u*v+r*t
    dx=1.-hold*v*d/det
    vx=r*d/(H*det)
    dp=hold*t*(H*H/c.mass)/det
    vp=u*(H/c.mass)/det
    return dx,vx,dp,vp


def pole(hz,p):
    a=-np.expm1(-math.tau*H*hz)
    return a/(1.-(1.-a)*p)


def hold(s,dt):
    return -np.expm1(-s*dt)/(s*dt)


def path(s,w,c):
    # Use continuous harmonics and the average hold ages of the slower
    # samplers. No reception of a future measurement. The ADC sees the
    # previous frame except for the last 'advance' sample periods.
    p=np.exp(-s*H)
    r=w.ratio/w.radius
    k=r*w.kt
    a=H/c.samples
    adc=w.adc_gain*hold(s,H)/hold(s,a)*np.exp(-s*a*(1.+c.advance-w.sample_phase))
    adc/=1.+s*w.lag_us*1e-6
    age=.5*(1./w.rate-H)+w.read_us*1e-6
    encoder=np.exp(-s*age)*r/c.kinematic
    # Five 64-sample filters, a pair average and the last 7200 Hz update.
    window=64./921600.
    box=hold(s,window)/hold(s,1./921600.)
    f=w.gain*box**5*.5*(1.+np.exp(-s*window))*hold(s,1./7200.)*np.exp(-s*w.link_us*1.e-6)
    # The transmitted current sample is a force at the motor conversion
    # assumed by the controller. Electromotive damping remains physical.
    effort=adc*p*(c.factor/k)
    gain=c.strength*c.r*(1./(1.-p)+1./math.expm1(H*c.r/c.l))*w.bus/c.bus
    drive=gain*hold(s,H)
    denominator=w.r+w.feed+w.l*s+drive*adc
    current=drive/denominator*(k/c.factor)
    damping=(k*k/1.5)/denominator
    return encoder,f,effort,current,damping


def endpoint(hz,world,law, mag_slope=0.):
    """Return speed per external N, speed per requested N and bare determinant.

    A positive velocity pushes into the object. The admittance uses
    external force in the direction of travel. A resisting force enters
    the controller positively and the mechanical balance negatively.
    """
    w,c=load(world),control(law)
    s=2j*np.pi*np.asarray(hz)
    p=np.exp(-s*H)
    enc,pad,effort,current,drag=path(s,w,c)
    dx,vx,dp,vp=observation(c,p)
    scale=c.balance_fraction if c.command==2 else 0.
    integ=H/(1.-p)
    omega=c.integrate/(1.+c.push)
    velocity=c.damping*(1.+scale*omega*integ)
    velocity+=scale*omega*(c.mass+(c.drag-omega*c.mass)*integ)
    position=c.anchor if c.command==3 else 0.
    if c.follow_hz:
        position*=1.-c.follow_share*pole(c.follow_hz,p)
    correction=c.push+c.integrate*integ
    if c.boost:
        correction+=c.boost*c.integrate*integ*pole(c.boost_hz,p)
    rate=c.lead*pole(c.rate_hz,p)**2*(1.-p)/H
    measured=correction*pole(c.force_hz,p)+rate*(1.+scale*omega*integ)
    bias=vp*velocity+dp*position
    motion=(vx*velocity+dx*position)*enc/s
    denom=1.+bias*current*effort
    impedance=w.inertia*(w.ratio/w.radius)**2*s+w.viscous-mag_slope/s
    impedance+=(drag+current*motion)/denom
    resistance=current*pad*(measured-bias*c.portion)/denom
    request=current*(1.+correction)/denom
    if w.series:
        link=w.series/s+w.transfer
        # A transducer behind moving material sees both contact and the
        # force required to accelerate only that material. The measured
        # inertial load enters the feedback separately from true inertia.
        det=impedance*(link+w.load_mass*s)+link*w.load_mass*s
        if w.tip_mass:
            det+=link*resistance*w.tip_mass*s
        return (impedance+link*(1.+resistance))/det, link*request/det, det
    det=impedance+w.load_mass*s
    return (1.+resistance)/det,request/det,det


def critical(hz,free):
    # A spring with Z=k/s is on the boundary of sustained oscillation
    # if 1+Y Z=0. Find positive stiffnesses at real-part crossings.
    out=[]
    for j in np.flatnonzero(np.diff(np.signbit(free.real))):
        ratio=free[j].real/(free[j].real-free[j+1].real)
        f=hz[j]+ratio*(hz[j+1]-hz[j])
        v=free[j].imag+ratio*(free[j+1].imag-free[j].imag)
        if v<0.:
            out.append((float(-math.tau*f/v),float(f)))
    return sorted(out)


def margin(hz,y,lo=50.,hi=30000.):
    """Minimum distance to the critical point for any spring in the band."""
    value=y/(2j*np.pi*hz)
    k=np.clip(-np.real(value)/abs(value)**2,lo,hi)
    sep=abs(1.+k*value)
    i=np.argmin(sep)
    return float(sep[i]),float(k[i]),float(hz[i])


SOFT=dict(series=800.,transfer=2.)
CHECKS=(("existing",SPRING,OBS),("aggressive",SPRING,HIGH),("anchor",SOFT,ANCHOR))


def refine(hz,world,law):
    from scipy.optimize import brentq
    raw=endpoint(hz,world,law)[0]
    out=[]
    for j in np.flatnonzero(np.diff(np.signbit(raw.real))):
        f=brentq(lambda h: float(endpoint(h,world,law)[0].real),hz[j],hz[j+1])
        v=endpoint(f,world,law)[0].imag
        if v<0.:
            out.append((float(-math.tau*f/v),float(f)))
    return sorted(out)


def crossings():
    rows=[]
    for i in (5,13,21,29):
        for label,stage,law in CHECKS:
            w=trial(i,True)|stage
            grid=np.geomspace(.1,4000,1000)
            free=endpoint(grid,w,law)[0]
            sep,k,f=margin(grid,free)
            base=dict(index=i,law=label,distance=sep,near_k=k,near_hz=f)
            roots=[(k,v) for k,v in refine(grid,w,law) if 50.<=k<=150000.]
            if not roots:
                rows.append(rounded(dict(**base,critical_N_m=None,critical_hz=None,
                    growth_per_s=None,clock_hz=None,offset_hz=None),8))
            for k,v in roots:
                g,x=mode(w,law,k)
                rows.append(rounded(dict(**base,critical_N_m=k,critical_hz=v,
                    growth_per_s=g,clock_hz=x,offset_hz=abs(x-v)),8))
    return rows


def forced():
    # A test fixture imposes a sinusoidal force at the tip. The fault
    # input injects the same signed value into the physical converter.
    # No additional surface is allowed to act in this test.
    rows=[]
    t=np.arange(FS//2)*H
    last=slice(FS*3//10,None)
    for name,stage,c in CHECKS:
        for head,rate,delay in [("fast",FS,30.),("slow",FS/2,100.)]:
            w=stage|dict(magnet=0.,bits=22,shape_deg=0.,third_deg=0.,sigma_deg=0.,
                        rate=rate,read_us=delay,viscous=2.,noise_uV=0.,lag_us=.85)
            for hz in (10,40,80,150,250,400,800,1300):
                u=.08*np.cos(2*np.pi*hz*(t+H*.5))
                guess=endpoint(hz,w,c)[0]
                frame=schedule(.5,external=u,fault=u,surface=.5)
                for mismatch in ([0.,1.] if hz==10 else [0.]):
                    y=run(frame,w,c|dict(cog=mismatch))
                    need(not y.digital[-1] and not max(y.actual),"unloaded test invalid")
                    observed=-(2/.08)*np.mean(np.exp(-2j*np.pi*hz*(t[last]+H))*y.speed[last])
                    rows.append(rounded(dict(law=name,encoder=head,frequency_hz=hz,
                        wrong_magnet=int(mismatch),calc_real=guess.real,calc_imag=guess.imag,
                        measured_sim_real=observed.real,measured_sim_imag=observed.imag,
                        relative_error=abs(observed/guess-1.),
                        phase_error_deg=np.angle(observed/guess,deg=True)),8))
    return rows


def hidden():
    from .unseen import stimulus,spectrum
    from .switched import outcome
    w=trial(29,True)|SOFT
    cases=[]
    for stiffness in (1000.,2400.,4000.,6500.,9200.,12000.,28000.):
        g,f=mode(w,ANCHOR,stiffness)
        for dry in (0.,.082):
            setting=w|dict(pad=1/stiffness,switched=1.,refine=2.,pole_nf=.8,
                           sample_phase=0.,dry=dry)
            y=run(stimulus("gentle"),setting,ANCHOR,spectrum(29,True))
            cases.append(dict(k_N_m=stiffness,resistance_N=dry,
                    **rounded(dict(sliding_growth=g,linear_hz=f),7),**outcome(y)))
    return cases


def bounce():
    from .routing import ROUTES,summary
    from .unseen import spectrum,stimulus
    from .switched import outcome
    rows=[]
    for i in (5,13,21,29):
        for name,law in [("existing",OBS),("aggressive",HIGH),("anchor",ANCHOR)]:
            stage=SOFT if name=="anchor" else SPRING
            w=trial(i,True)|stage
            growth,hz=mode(w,law,1./w["pad"])
            w|=ROUTES["small"]|stage
            for ref in (1,2,4):
                detail={} if ref==1 else dict(switched=1.,sample_phase=0.,pole_nf=.8)
                y=run(stimulus("gentle"),w|detail|dict(refine=ref),law,spectrum(i,True))
                m=summary(y)
                rows.append(rounded(dict(index=i,law=name,substeps=ref,switched=int(ref!=1),
                   k_N_m=1./w["pad"],sliding_growth=growth,linear_hz=hz,
                   step_error_gf=m["step_error_gf"],peak_error_gf=m["peak_error_gf"],
                   **outcome(y)),7))
    return rows


def main(record=False):
    data=forced()
    cross=crossings()
    hidden_rows=hidden()
    lost=bounce()
    normal=[r["relative_error"] for r in data if not r["wrong_magnet"]]
    alias=[abs(r["growth_per_s"]) for r in cross if r["critical_N_m"]]
    print("harmonics",len(normal),max(normal),"crossings",len(alias),max(alias))
    print("largest phase error",max(abs(r["phase_error_deg"]) for r in data if not r["wrong_magnet"]))
    print("largest alias correction",max(r["offset_hz"] for r in cross if r["critical_N_m"]))
    for name,rows in (("admittance",data),("crossings",cross),
                      ("in_between",hidden_rows),("bearing",lost)):
        save(EVIDENCE/(name+".csv"),tab(rows),record)


if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--record",action="store_true")
    main(ap.parse_args().record)
