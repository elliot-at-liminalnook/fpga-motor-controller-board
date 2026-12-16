"""Linearize a firm grip independently of the discrete contact solver.

For small motion about a loaded equilibrium the drive, carrier and face
are three different inertias. Resolve current lag, the zero-order hold,
individual phase-current sample times, bridge filter, decimation, cable
delay and encoder update phase. Test growth over one complete schedule.
"""
import argparse
from dataclasses import dataclass
from functools import lru_cache
import math
from types import SimpleNamespace

import numpy as np
from scipy.linalg import expm
from scipy.optimize import brentq

from ..baseline import save,tab
from ..held import need
from . import GF,EVIDENCE,OUT
from .adaptive import LOCAL,WIRE
from .damp import change,design,choices
from .delicate import sequence
from .finger import LOOP,WORLD,DT,FS,run
from .observer import conditions
from .reference import rounded
from .reversal import TEST
from .stability import fir,response,poles,left_hold
from .unseen import spectrum

# 20 kHz control, 921600 modulator clocks per second and conversion
# every 128 modulator ticks. Use 1/23040000 s to represent all three.
PERIOD=25
TICKS=1152
DIV=25
HISTORY=6
DEPTH=14
UNITS=np.array([.001,.1,1.,1.,.001,.1,.0001,.1,1.])
# Continuous state X,V,I,filtered I,Y,U,Z,W and held winding voltage.
# Scale unequal numerical ranges for exponentiation and eigendecomposition.


def face_load(w,z):
    a=max(0.,z-w.face_knee)
    r=w.face_ramp
    share=min(1.,a/r)**3
    value=w.face_stiff*(a*share*.25 if a<=r else a-.75*r)
    k=2.*w.face_web*w.face_span**2
    ratio=w.face_span/math.hypot(w.face_span,z)
    elastic=w.face_spring+k*(1.-ratio)
    tangent=w.face_spring+k*(1.-ratio**3)
    return z*elastic+value,tangent+share*w.face_stiff,w.face_dash+w.face_visc*value


def mechanics(w,f,k,drag=0.,restoring=0.):
    """Return state derivative and ideal force sensor, including its carried mass."""
    need(not w.beam_k,"use time model for instrument flexibility")
    need(not (w.start_us or w.gauge_turn or w.gauge_fast or w.gauge_slow or w.gauge_curve or w.converter_curve
         or w.gauge_zT or w.gauge_zT2 or w.gauge_gT),"use time model for nonideal bridge")
    need(not w.guide_k and not w.guide_b and not w.guide_read,"grounded guide absent from local model")
    need(w.face_mass>0. and w.face_web and w.face_grade==1. and w.face_ramp>0.
         and w.face_curve==0. and w.series and not w.progressive and not w.sense_link
         and not w.gap and w.lag_us>0. and w.transfer>0.,"taut graded support required")
    need(f>0. and k>0. and w.l>0. and w.load_mass>0.
         and 0.<=w.tip_mass<=w.load_mass,"positive load, masses and contact stiffness")
    stroke=brentq(lambda z:face_load(w,z)[0]-f,0.,.01,xtol=1.e-15)
    _,face_k,face_b=face_load(w,stroke)
    tangent=math.sqrt(w.series**2+2.*w.curve*f)
    m=w.inertia*(w.ratio/w.radius)**2
    thrust=w.kt*w.ratio/w.radius
    x,v,i,s,y,u,z,a,volts=np.eye(9)
    link=tangent*(x-y)+w.transfer*(v-u)
    face=face_k*(y-z)+face_b*(u-a)
    accel=(link-face)/w.load_mass
    mat=np.array([v,(thrust*i-link-(w.viscous+drag)*v-restoring*x)/m,
             (volts-i*(w.r+w.feed)-thrust*v/1.5)/w.l,
             (i-s)/(w.lag_us*1.e-6),u,accel,a,(face-k*z)/w.face_mass,np.zeros(9)])
    read=(face+w.tip_mass*accel)*w.gain
    return mat,read,tangent,face_k


@lru_cache(maxsize=16)
def reception(link_us):
    # A frame of held voltage can influence several later controller
    # reads through conversion delay and the overlapping moving averages.
    need(0.<=link_us<138.,"converter link latency")
    coeff=fir()
    r=np.arange(len(coeff))
    target=np.arange(PERIOD)
    late=target*TICKS-link_us*1.e-6*FS*TICKS
    last=np.floor(late/(128*DIV)+1.e-10).astype(int)*128
    clocks=(last[:,None]-r[None,:])*DIV
    # Samples on the right boundary belong to the frame just ended.
    src=(clocks-1)//TICKS
    delay=target[:,None]-src-1
    need(delay.min()>=0 and delay.max()<DEPTH,"history depth")
    within=clocks-src*TICKS
    which=(src%PERIOD)*DEPTH+delay
    return which.ravel(),within.ravel(),np.broadcast_to(coeff,clocks.shape).ravel()


def window(mat,read,link_us):
    # Compute every possible phase of the tick within a voltage hold.
    # Each doubling appends R exp(A*h) through R exp(A*2h).
    u=mat*UNITS[None,:]/UNITS[:,None]
    advance=expm(u*DT/TICKS)
    rows=(read*UNITS)[None,:]
    while len(rows)<=TICKS:
        rows=np.vstack((rows,rows@advance))
        advance=advance@advance
    which,when,weights=reception(link_us)
    g=np.zeros((PERIOD*DEPTH,9))
    np.add.at(g,which,rows[when]*weights[:,None])
    return g.reshape(PERIOD,DEPTH,9)/UNITS


@dataclass(frozen=True)
class Loaded:
    w: object
    f: float
    spring: float
    face: float
    tone: float
    finish: np.ndarray
    current: np.ndarray
    pad: np.ndarray
    encoder: np.ndarray


def plant(world,force,stiffness,drag=0.,samples=6,restoring=0.):
    w=SimpleNamespace(**(WORLD|world))
    need(w.rate in (16000.,20000.) and w.sample_phase==.5 and samples==6
         and not (w.g1 or w.g2 or w.g3 or w.dissipation or w.contact_law)
         and w.power==1. and not w.switched,"elastic linear contact and averaged voltage")
    mat,read,kt,kf=mechanics(w,force,stiffness,drag,restoring)
    finish=expm(mat*DT)[:8]
    current=np.array([expm(mat*DT*(j+.5)/samples)[3]*w.adc_gain for j in range(samples)])
    pad=window(mat,read,w.link_us)
    frames=np.arange(PERIOD)*DT
    stamp=np.floor(frames*w.rate+1.e-9)/w.rate-w.read_us*1.e-6
    angles=left_hold((frames-stamp)/DT,HISTORY)
    # A low-frequency estimate with the motor fixed and the face mass neglected.
    tone=math.sqrt((kt+kf*stiffness/(kf+stiffness))/w.load_mass)/math.tau
    return Loaded(w,force,kt,kf,tone,finish,current,pad,angles)


def transitions(load,law,scale,encoder_slope=1.):
    """Hold the learned travel ratio fixed near a steady loaded condition.

    At rest the detected travel is zero, the command is constant and the
    follower and light-load boost are inactive. Input noise and dry
    transitions do not enter the small-signal calculation.
    """
    c=SimpleNamespace(**(LOOP|law))
    w,f=load.w,load.f
    need(not c.cal_span,"use time model for fitted force channel")
    need(c.command==3. and c.damper==4. and c.drive in (1.,2.) and c.advance==1
         and c.samples==6 and not c.delay and not c.voltage and not c.lead and not c.soften
         and (not c.boost or (c.boost_below and f>=2.*c.boost_below))
         and (not c.follow_hz or c.follow_gate in (1.,3.)) and 0.<=encoder_slope<=1.2
         and .35<=scale<=2. and 0.<f<=40. and c.rate_min>0.,"controller outside local model")
    part=min(1.,max(0.,f/c.rate_min-1.))
    if c.hold_i:
        c.integrate+=(c.hold_i-c.integrate)*part
        c.push+=(c.hold_p-c.push)*part
        c.damping+=(c.hold_b-c.damping)*part
    gain=c.rate_share*part
    pressure=max(c.rate_min,f)
    compression=(1./math.sqrt(360000.+1600000.*pressure)
                 +c.plan_surface/(2.*math.sqrt(pressure)))*scale*c.rate_scale
    if c.rate_limit: compression=min(compression,c.rate_limit)
    # State is evaluated immediately before processing the delivered
    # force. The ADC sum spans the preceding frame except its last sample,
    # plus the final sample from one frame earlier.
    units=np.r_[UNITS[:8],np.full(HISTORY-1,.001),np.ones(DEPTH),
                1.,1.,1.,1.,1.,.001,.1,10.,1.,100.,1.]
    a=np.eye(len(units))
    recent=np.vstack((a[0],a[8:8+HISTORY-1]))
    j=8+HISTORY-1
    pending=a[j:j+DEPTH]
    force=pending[0]
    adc,extra,previous,flux,est,pos,speed,bias,slow,slope,memory=a[j+DEPTH:]
    pressure=est+response(c.force_hz)*(force-est)
    dv=DT*((c.factor*previous-c.portion*force-c.drag*speed)/c.mass+bias)
    expected=pos+DT*(speed+.5*dv)
    fast=response(c.rate_cutoff)
    smooth=slow+fast*(force-slow)
    deriv=slope+fast*((smooth-slow)/DT-slope)
    inferred=deriv*compression
    q=response(c.bandwidth)
    matrices=[]
    for h,p in zip(load.encoder,load.pad,strict=True):
        angle=h@recent*encoder_slope*w.ratio/(w.radius*c.kinematic)
        residual=angle-expected
        point=expected+(1.-(1.-q)**3)*residual
        velocity=speed+dv+1.5*q*q*(2.-q)*residual/DT
        disturb=bias+q**3*residual/DT**2
        braking=c.damping*(velocity*(1.-gain)+gain*inferred)
        share=gain*c.rate_stroke
        retreat=c.anchor*((1.-share)*(point-pos)+share*DT*inferred)
        anchor=memory-retreat-DT*c.integrate*pressure
        command=(anchor-c.push*pressure-braking)/c.factor
        delta=command-adc
        # Under constant mixing, exclude r * previous target from
        # flux so this realization has no extra command history.
        if c.droop:
            share=c.droop*part
            ki=c.r*((1.-share)*c.strength+share*math.tau*c.current_corner*DT)
            kp=c.r*((1.-share)*c.strength/math.expm1(DT*c.r/c.l)+share*(c.resist-1.))
            integral=flux+ki*delta
            volts=(integral+kp*delta+share*c.r*command)*(w.bus/c.bus)
        else:
            integral=flux+c.strength*c.r*delta
            volts=(integral+delta*c.strength*c.r/math.expm1(DT*c.r/c.l))*(w.bus/c.bus)
        src=np.vstack((a[:8],volts))
        arrival=load.current@src
        mean=(arrival[:-1].sum(0)+extra)/c.samples
        later=np.vstack((pending[1:],np.zeros(len(units))))+p@src
        nxt=np.vstack((load.finish@src,recent[:-1],later,mean,arrival[-1],
                      adc,integral,pressure,point,velocity,disturb,smooth,deriv,anchor))
        matrices.append(nxt*units[None,:]/units[:,None])
    return np.array(matrices)


def dominant(load,law,scale,encoder_slope=1.):
    return poles(transitions(load,law,scale,encoder_slope))[0]


def fixture(i,f,route=LOCAL,seed=TEST):
    q=design(f,"motion")
    gap,w,label=conditions(i,"fixtures",seed,q)
    route.physical(w)
    return q,w,gap


def guess(ld,law):
    # Tangent compliance of the physical stack versus the nominal
    # learned target. The actual filter sees only the measured motion.
    d=1./ld.spring+1./ld.face+ld.w.pad
    e=1./math.sqrt(360000.+1600000.*ld.f)+law["plan_surface"]*.5/math.sqrt(ld.f)
    return d/e


def hold_tone(y,plan,moves):
    # Discard the first 100 ms after each increment. Select the hold
    # with the largest excursion. A zero-padded discrete Fourier
    # transform resolves the main tone, with ~10 Hz natural resolution.
    a,b,c,d,e,n=plan.marks()
    k=moves[1]["at"]
    holds=[slice(j-2000,j) for j in (k,k+4000,c)]
    window=max(holds,key=lambda t:np.ptp(y.actual[t]))
    z=y.actual[window]
    fft=abs(np.fft.rfft(np.hanning(len(z))*(z-np.mean(z)),n=40000))
    j=1+np.argmax(fft[1:])
    return dict(estimated_scale=np.mean(y.scale[window]),observed_Hz=.5*j,
                excursion_gf=np.ptp(z)/GF,stuck=np.mean(y.stuck[window]),
                gain=np.mean(y.portion[window]))


def diagnose(i,f,label,seed=TEST):
    q,w,gap=fixture(i,f,LOCAL,seed)
    ld=plant(w,f,1./w["pad"])
    law=q["law"]|choices()[label]
    u,moves,plan=sequence(q,gap)
    a,b,c,d,e,n=plan.marks()
    y=run(u[:c],w,law,spectrum(i,True,seed))
    record=hold_tone(y,plan,moves)
    ratio=guess(ld,law)
    g0,h0=dominant(ld,law,ratio)
    g1,h1=dominant(ld,law,record["estimated_scale"])
    g2,h2=dominant(ld,law,record["estimated_scale"],0.)
    return rounded(dict(name=label,seed=seed,i=i,force_N=f,fixture_N_m=1./w["pad"],
            nominal_scale=ratio,immobile_Hz=ld.tone,generic_growth_s=g0,generic_Hz=h0,
            linear_growth_s=g1,linear_Hz=h1,stale_growth_s=g2,stale_Hz=h2,**record),8)


def tests():
    for label in ("angle","fast","slow"):
        for i in range(24):
            yield diagnose(i,10.5,label)
        print(label,flush=True)


def main(record=False):
    save(EVIDENCE/"pressure_modes.csv",tab(list(tests())),record)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    main(**vars(p.parse_args()))
