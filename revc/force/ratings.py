"""Translate ambiguous GL30 catalog conventions into matched load cases."""
import argparse
import math

from ..baseline import save,tab
from ..held import need
from . import GF,EVIDENCE
from .reference import rounded

# CubeMars web specification and older catalog. No inputs from the controller.
BUS=12.
OHMS=1.530/2.
L=.000330/2.
PP=7
ROTOR=24.2e-7
RADIANS=2.*math.pi/60.
KM=.030721179
KT=.038
KE=3.73/(1000.*RADIANS)
LIMIT=.84
LEVER=.035
REFERENCE=.032909
FORCE=10.5


def hypotheses():
    # Always return torque per peak phase ampere of a balanced sine.
    yield "motor constant",KM*math.sqrt(1.5*OHMS)
    yield "six step",KT*math.sqrt(3.)/2.
    yield "phase peak",KT
    yield "phase rms",KT/math.sqrt(2.)
    yield "voltage peak",KE*math.sqrt(3.)/2.
    yield "voltage rms",KE*math.sqrt(1.5)
    for kv in (255,290):
        # Ideal sinusoidal limit set by the peak voltage between phases.
        yield f"ideal {kv}",math.sqrt(3.)/(2.*kv*RADIANS)


def requirement(kt,omega,iq,r=OHMS):
    # Constant velocity, direct-axis current zero, no field weakening.
    # Resistive drop, induced voltage and rotating inductive drop. Leads
    # and semiconductor dissipation enter only through explicitly added r.
    q=iq*r+(2./3.)*kt*omega
    d=-omega*PP*L*iq
    volts=math.hypot(d,q)
    return volts


def ceiling(kt,iq,r=OHMS,bus=BUS,mod=LIMIT):
    # Solve the positive-speed, positive-motoring boundary analytically.
    need(kt>0. and iq>=0. and r>0. and bus>0. and 0.<mod<=1.,"speed domain")
    maximum=bus*mod/math.sqrt(3.)
    u=r*iq
    if u>=maximum:return 0.
    a=(2./3.*kt)**2+(PP*L*iq)**2
    b=2.*u*2./3.*kt
    # Rationalized positive root reduces cancellation close to stall.
    c=maximum**2-u**2
    return 2.*c/(math.sqrt(b*b+4.*a*c)+b)


def compare():
    for name,k in hypotheses():
        rated=.08/k
        speed=1990*RADIANS
        thermal=1.5*rated**2*OHMS
        mechanical=.08*speed
        ceiling_v=requirement(k,speed,rated)*math.sqrt(3.)
        yield rounded(dict(convention=name,kt_Nm_A=k,km_Nm_rtW=k/math.sqrt(1.5*OHMS),
             peak_ll_V_krpm=k*2./math.sqrt(3.)*RADIANS*1000.,
             no_load_rpm=ceiling(k,0.,mod=1.)/RADIANS,nominal_A=rated,
             nominal_copper_W=thermal,mechanical_W=mechanical,
             rated_ll_peak_V=ceiling_v,minimum_fraction=ceiling_v/BUS,
             possible_bus_spare_W=BUS*2.13-mechanical-thermal,
             tau_ms=ROTOR*1.5*OHMS/k**2*1.e3,
             error_1gf=(k/REFERENCE-1.),open_miss_at_10N_gf=(k/REFERENCE-1.)*10./GF),10)


def envelope():
    for label,kt in hypotheses():
        for gear in (4.,6.,8.,10.,12.):
            for case,bus,extra,heat,eff in (
                      ("ideal",12.,0.,0.,1.),("bench",12.,.037,0.,1.),
                      ("stress",11.4,.037,60.,.85)):
                r=OHMS*(1.+heat*.00393)
                for push in (0.,GF,1.,4.,FORCE,20.,31.4):
                    iq=push*LEVER/(gear*kt*eff)
                    shaft=ceiling(kt,iq,r+extra,bus)
                    yield rounded(dict(kt=label,gear=gear,world=case,V=bus,heat_K=heat,eff=eff,
                        N=push,iq_A=iq,within_6A=int(iq<=6.),phase_loss_W=1.5*iq*iq*r,
                        line_loss_W=1.5*iq*iq*extra,no_saturation_m_s=shaft*LEVER/gear,
                        shaft_rpm=shaft/RADIANS,reflected_g=ROTOR*(gear/LEVER)**2*1.e3,
                        joule_at_half=.5*ROTOR*(gear/LEVER*.5)**2),9)


def main(record):
    rows=list(compare())
    save(EVIDENCE/"ratings.csv",tab(rows),record)
    save(EVIDENCE/"envelope.csv",tab(list(envelope())),record)
    print(tab(rows))


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    main(p.parse_args().record)
