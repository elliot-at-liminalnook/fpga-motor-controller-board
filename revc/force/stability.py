"""Independent linear stability calculation for a sustained push.

Linearize the contact, transmission, balanced windings, motion
estimator, filters and sampled controller. Multiply the state transitions
over a whole repeating sensor schedule. Keep timing aliasing visible.
No new plant trajectories or outputs from the nonlinear bench are used.
"""
import argparse
from functools import lru_cache
import math
from types import SimpleNamespace

import numpy as np
from scipy.linalg import expm

from ..baseline import save, tab
from ..held import need
from . import EVIDENCE
from .finger import DT as H, FS, LOOP, WORLD
from .reference import rounded
from .touch import OBS
from .unseen import trial, select

# [x(k) .. x(k-12), v, i, sensor_current, adc, extra, q_prior,
#  q_integral, force_filter, position, velocity, accel_bias, lead_state,
#  lowpass_rate, force_integral]. Units of the states differ by orders
#  of magnitude. Work in normalized coordinates when finding modes.
PAST=13
SCALE=np.array([.001]*PAST+[.1, 1.,1.,1.,1.,1.,1.,1.,.001,.1,10.,1.,100.,1.])
DIM=len(SCALE)


def response(hz):
    return -math.expm1(-math.tau*H*hz)


def left_hold(ages, length=PAST):
    """Linear interpolation between recorded frame boundary positions."""
    ages=np.asarray(ages)
    need(ages.min()>=-1.e-8 and ages.max()<length-1,"history length")
    return np.maximum(0.,1.-abs(ages[...,None]-np.arange(length)))


def fir():
    # Five moving averages of 64 modulator samples. The final pair of
    # decimated readings are 64 modulator ticks apart.
    y=np.ones(1)
    for _ in range(5):
        y=np.convolve(y,np.full(64,1./64))
    return .5*(np.r_[y,np.zeros(64)]+np.r_[np.zeros(64),y])


@lru_cache
def weights(rate, us, link):
    need(rate in (10000.,20000.),"encoder rate outside lifted model")
    count=math.lcm(25,FS//int(rate))
    t=np.arange(count)*H
    encoder=(np.floor(t*rate+1.e-9)/rate-us*1.e-6)
    z=left_hold((t-encoder)/H)
    pad=np.floor((t-link*1.e-6)*7200.+1.e-9)/7200.
    coeff=fir()
    ages=((t-pad)[:,None]+np.arange(len(coeff))[None,:]/921600.)/H
    f=(left_hold(ages)*coeff[None,:,None]).sum(1)
    need(np.allclose(f.sum(1),1.,atol=1.e-12,rtol=0.) and
         np.allclose(z.sum(1),1.,atol=1.e-12,rtol=0.),"sensor weights")
    return z,f


def interval(w,c,k,mag_slope=0.):
    """Continuous dynamics for a linear spring and one held q voltage."""
    ratio=w.ratio/w.radius
    mass=w.load_mass+w.inertia*ratio*ratio
    thrust=w.kt*ratio
    # Add the distal position and velocity after [position, velocity,
    # q current, sensor current, volts] in the two-mass problem. Use
    # the tangent of a taut linear spring while sliding. No slack,
    # pre-sliding or velocity-dependent dry resistance in this check.
    a=np.zeros((7,7)) if w.series else np.zeros((5,5))
    a[0,1]=1.
    if w.series:
        motor=w.inertia*ratio*ratio
        spring=np.array([w.series,w.transfer,0.,0.,0.,-w.series,-w.transfer])
        a[1]=-spring/motor
        a[1,:3]+=np.array([mag_slope,-w.viscous,thrust])/motor
        a[5,6]=1.
        a[6]=spring/w.load_mass
        a[6,5]-=k/w.load_mass
    else:
        a[1,:3]=np.array([mag_slope-k,-w.viscous,thrust])/mass
    a[2,1:3]=np.array([-thrust/1.5,-(w.r+w.feed)])/w.l
    a[2,4]=1./w.l
    if w.lag_us>0.:
        a[3,2:4]=np.array([1.,-1.])/(w.lag_us*1.e-6)
    else:
        a[3]=a[2]
    n=int(c.samples)
    half=expm(a*(H*.5/n))
    full=half@half
    samples=[]
    matrix=half.copy() if w.sample_phase==.5 else expm(a*(H*w.sample_phase/n))
    for _ in range(n):
        samples.append(matrix[3 if w.lag_us else 2]*w.adc_gain)
        matrix=full@matrix
    finish=expm(a*H)
    if not w.lag_us:
        finish[3]=finish[2]
    return finish,np.array(samples)


def schedule(world,law,stiffness,mag_slope=0.):
    w,c=SimpleNamespace(**(WORLD|world)),SimpleNamespace(**(LOOP|law))
    need(not c.cal_span,"use time model for fitted force channel")
    need(not c.rate_share and not c.droop, "use pressure_modes for firm-grip damping")
    need(not (c.boost_below and c.boost) and not (c.follow_above and c.follow_hz)
         and 0.<=c.follow_share<=1. and (c.command==3 or not (c.follow_hz or c.boost)),
         "use a fixed local gain")
    need(c.command in (1,2,3) and c.damper==4 and c.voltage==0.
         and c.drive in (1,2) and c.advance==1 and not c.delay,
         "law outside lifted model")
    need(stiffness>0.,"positive elastic tangent required")
    finish,samples=interval(w,c,stiffness,mag_slope)
    alpha=response(c.bandwidth)
    fl=response(c.force_hz)
    diff=response(c.rate_hz)
    enc,pad=weights(w.rate,w.read_us,w.link_us)
    # Algebraic rows encode one basis response per column. Only current
    # and previous input signals enter a controller transition.
    need(not w.beam_k,"use time model for instrument flexibility")
    need(not (w.start_us or w.gauge_turn or w.gauge_fast or w.gauge_slow or w.gauge_curve or w.converter_curve
         or w.gauge_zT or w.gauge_zT2 or w.gauge_gT),"use time model for nonideal bridge")
    need(not w.guide_k and not w.guide_b and not w.guide_read,"unsupported grounded guide")
    need((not w.tip_mass or (w.series and not w.sense_link)) and not w.dissipation and not w.curve and not w.progressive
         and not w.dry and not w.per_load and not w.output_dry and not w.gap
         and not w.g1 and not w.g2 and not w.g3,"use a local linear sliding state")
    scale_vector=np.r_[SCALE,.001,.1,np.ones(PAST-1)] if w.series else SCALE
    if c.boost:
        scale_vector=np.r_[scale_vector,1.]
    if c.follow_hz:
        scale_vector=np.r_[scale_vector,1.]
    state=np.eye(len(scale_vector))
    history=state[:PAST]
    x=history[0]
    v,i,filtered,adc,extra,qprev,integral,f,pos,vel,bias,low,slope,z=state[PAST:DIM]
    if w.series:
        y,u=state[DIM:DIM+2]
        link=w.series*(x-y)+w.transfer*(v-u)
        value0=link if w.sense_link else y*stiffness
        if w.tip_mass:
            value0+=w.tip_mass*(link-y*stiffness)/w.load_mass
        measured=np.vstack((value0,state[DIM+2:DIM+1+PAST]))
    frames=[]
    for e_weights,p_weights in zip(enc,pad,strict=True):
        observed=e_weights@history*(w.ratio/w.radius/c.kinematic)
        force=(p_weights@measured)*w.gain if w.series else (p_weights@history)*(stiffness*w.gain)
        sensed=f+fl*(force-f)
        accel=(qprev*c.factor-c.portion*force-c.drag*vel)/c.mass+bias
        estimate=pos+H*vel+.5*H*H*accel
        residual=observed-estimate
        newpos=estimate+(1.-(1.-alpha)**3)*residual
        newvel=vel+H*accel+(3.-1.5*alpha)*alpha**2/H*residual
        newbias=bias+(alpha**3/(H*H))*residual
        slow=low+diff*(force-low)
        rate=slope+diff*((slow-low)/H-slope)
        brake=c.damping*newvel+c.lead*rate
        scale=c.balance_fraction if c.command==2 else 0.
        omega=c.integrate/(1.+c.push)
        outer=z-H*(c.integrate*sensed+scale*omega*(brake+(c.drag-omega*c.mass)*newvel))
        if c.command==3:
            outer-=c.anchor*(newpos-pos)
        if c.boost:
            past=state[-2 if c.follow_hz else -1]
            delayed=past+response(c.boost_hz)*(sensed-past)
            outer-=H*c.integrate*c.boost*delayed
        if c.follow_hz:
            change=state[-1]+response(c.follow_hz)*(c.anchor*(newpos-pos)-state[-1])
            outer+=c.follow_share*change
        request=outer-c.push*sensed-brake-scale*omega*c.mass*newvel
        err=request/c.factor-adc
        inner=integral+c.strength*c.r*err
        volts=(inner+c.strength*c.r/math.expm1(H*c.r/c.l)*err)*(w.bus/c.bus)
        source=np.array([x,v,i,filtered,volts,y,u] if w.series else [x,v,i,filtered,volts])
        arrivals=samples@source
        value=(extra+arrivals[:-1].sum(0))/c.samples
        x1,v1,i1,s1=finish[:4]@source
        after=np.vstack((x1,history[:-1],v1,i1,s1,value,arrivals[-1],
                         adc,inner,sensed,newpos,newvel,newbias,slow,rate,outer))
        if w.series:
            y1,u1=finish[5:7]@source
            after=np.vstack((after,y1,u1,measured[:-1]))
        if c.boost:
            after=np.vstack((after,delayed))
        if c.follow_hz:
            after=np.vstack((after,change))
        frames.append(after*scale_vector[None,:]/scale_vector[:,None])
    return np.asarray(frames)


def poles(frames):
    """Report continuous decay/growth and unalias by the within-cycle motion."""
    n=len(frames)
    states=[]
    product=np.eye(len(frames[0]))
    for frame in frames:
        states.append(product[0].copy())
        product=frame@product
    values,vectors=np.linalg.eig(product)
    keep=abs(values)>1.e-11
    modes=[]
    for multiplier,shape in zip(values[keep],vectors[:,keep].T,strict=True):
        growth=math.log(abs(multiplier))*FS/n
        alias=np.angle(multiplier)*FS/(math.tau*n)
        # A 360 Hz mode can look like -40 Hz when sampled only once
        # every 50 frames. Recover the dominant oscillation in x(t).
        phase=np.arange(n)/FS
        motion=np.asarray(states)@shape
        profile=motion*np.exp(-(growth+1j*math.tau*alias)*phase)
        bins=np.fft.fftfreq(n,H)
        base=bins[np.argmax(abs(np.fft.fft(profile)))]
        modes.append((growth,abs(alias+base)))
    return sorted(modes,reverse=True)


def mode(world, law, k, **options):
    return poles(schedule(world,law,k,**options))[0]


def candidates(fine):
    optimized=select(fine)
    return {"initial":OBS,"search":optimized,"no_lead":optimized|dict(lead=0.),
            "reduced":optimized|dict(lead=.002)}


def sweep():
    rows=[]
    for fine in (False,True):
        w=trial(61,fine)
        for label,c in candidates(fine).items():
            for stiffness in [400.,2500.,6000.,10000.,15000.,20000.,25000.,
                              1./w["pad"],35000.,50000.,100000.]:
                g,f=mode(w,c,stiffness)
                rows.append(rounded(dict(fine=int(fine),label=label,
                    stiffness_N_m=stiffness, growth_per_s=g,
                    hertz=f, amplitude_after_10ms=math.exp(g*.01),
                    damped=int(g<0.)),7))
                if stiffness==1./w["pad"]:
                    print(fine,label,round(g,2),round(f,2))
    return rows


if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--record",action="store_true")
    save(EVIDENCE/"poles.csv",tab(sweep()),ap.parse_args().record)
