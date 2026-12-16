"""First drive priors. Independent deployment and physical parameter objects."""
import numpy as np
from . import motors
from .lab import Profile,run
from .. import finger


def configuration(case,name="gm28"):
    d=motors.drives()[name]
    dc=d.pairs==0
    # Friction decomposition is uncertain. Match loss current at rated
    # no-load speed. Account for transmission inefficiency through dry
    # resistance proportional to actual spring force, not current.
    k=d.kt/d.mpr
    k_static=.52 if dc else .28
    dry=d.loss*k*k_static
    rub=.79 if dc else .90
    visc=(d.loss*k-dry*rub)/(d.free*d.radius)
    limit=1.80*d.transient if dc else 1.2*d.transient
    # Capacity for 0.36 seconds of the excess copper loss. This is a
    # conservative exploration bound. It has no physical qualification.
    heat=.36*(d.dissipation(d.transient)-d.dissipation(d.sustained))
    rig=dict(brushed=float(dc),carrier=4 if dc else 6,read_delay=1 if dc else 2,
        resolution=d.resolution,encoder_hz=20000. if dc else 10000.,
        threshold=limit,hold_limit=d.sustained,heat_j=heat,gate_loss=.001 if not dc else 0.,
        steps=1024 if dc else 1400,adc_A=2.*limit/3600.,adc_range=limit*1.15,
        rms_A=.0007 if dc else .0014,force_period=5,force_rms=.00104,
        harmonic=.025*k*d.loss if dc else .00072/d.mpr,
        detent=6. if dc else (264. if d.pairs==11 else 84.),
        cog_phase=.42,sensor_mass=.002)
    # Baseline test with the same progressive suspension and mechanical
    # stiffness as the previous specimen. Change the motor-end breakaway
    # load, free motion and electrical properties only.
    w=dict(r=d.R,l=d.L,kt=d.kt,inertia=d.J,radius=d.radius,
           ratio=d.ratio,bus=d.bus,feed=.16 if dc else .21,
           viscous=visc,dry=dry,per_load=1./d.efficiency-1.,
           sliding=rub,stribeck=.001 if dc else .00032,
           gap=.00013 if dc else .000008,commutation=0.,
           poles=d.pairs,guide_k=50.,guide_b=.09,
           sigma_deg=0. if dc else .03,shape_deg=0. if dc else .25,
           angle_bias=0. if dc else .16,third_deg=0. if dc else .05)
    law=dict(dc=float(dc),bus=d.bus,phase_R=d.R+w["feed"],phase_L=d.L,kt=d.kt,
        pairs=d.pairs,mpr=d.mpr,offset=0.,max_I=d.transient,
        mass=d.inertia+.010,newton_A=k,drag=visc,coulomb=dry,spring=600.,
        spring_curve=8e5,traction=w["per_load"],takeup=w["gap"],
        kd=2*.82*np.sqrt(d.inertia*6000.),tip=.002,
        max_speed=min(.09,d.free*d.radius*.85))
    return Profile(case,rig=rig,law=law,world=w)


def pulse(device,v=.3,duration=.05,gap=.10,**other):
    frames=finger.schedule(duration,current=v,surface=gap,**other)
    return run(device.modify(law={"mode":-1.}),frames)

def shaped(c):
    m=c.law["mass"]
    k=24000. if c.law["dc"] else 16000.
    return dict(mode=3,alpha=.090 if c.law["dc"] else .18,
                kd=1.52*np.sqrt(k*m),reference_k=k,slew=370.,fc=170.,
                omega=45. if c.law["dc"] else 85.,inertia_feed=.32)

def staged(q):
    return shaped(q)|dict(mode=4,omega=78. if q.law["dc"] else 95.,
                          near_rate=60.,near_speed=.009)


def respond(q,oscillate=False,angle=.30):
    settings=staged(q)
    if oscillate:
        settings.update(dither=.112,dither_hz=239.,dither_rad=angle)
    return q.modify(law=settings,rig=dict(regular=1))
