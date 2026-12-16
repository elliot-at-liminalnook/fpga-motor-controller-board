"""Check pulsed winding current with an independent continuous time solver.

This is a virtual fixed-rotor circuit for numerical validation. No physical
stall test or continuous-current inference. Tolerances test arithmetic.
"""
import argparse
import numpy as np
from scipy.integrate import solve_ivp
from . import prototype as p,jobs,EVIDENCE
from .learn import check
from .. import finger as f
from ..reference import rounded
from ...baseline import save,tab


def oracle(R,L,bus,duty,freq):
    # Start in periodic steady state at the beginning of a centered pulse.
    # Independently integrate i, i^2 and the signed source current.
    phase=np.exp(-R/L/freq)
    a=.5*(1-abs(duty))
    ini=np.sign(duty)*(bus/R)*(1-phase**abs(duty))*phase**a/(1.-phase)
    y=np.array([ini,0.,0.,0.])
    peak=abs(ini)
    for fraction,pol in [(a,0.),(abs(duty),np.sign(duty)),(a,0.)]:
        if not fraction:continue
        def rhs(t,x):
            i=x[0]
            return ((bus*pol-R*i)/L,i,i*i,i*pol)
        s=solve_ivp(rhs,(0.,fraction/freq),y,method="DOP853",atol=1e-16,rtol=1e-11)
        check(s.success,"integrator")
        y=s.y[:,-1]
        peak=max(peak,abs(y[0]))
    check(abs(y[0]-ini)<1.e-9,"periodic closure")
    return y[1]*freq,peak,y[2]*freq,y[3]*freq*bus


def validate(a,name,carrier,duty,grid=1):
    # Zero rotor travel via ideal restraint. Triggering a trip would
    # invalidate the integration comparison. Keep each case below the
    # normal trip threshold and check explicitly.
    b=p.configuration(a,name).modify(world=dict(dry=1e4,ripple=0.,refine=grid),
                                     rig=dict(carrier=carrier))
    y=p.pulse(b,duty,duration=.005)
    check(not np.any(y.digital) and np.max(abs(y.x))==0,"circuit state")
    r=b.world["r"]
    R=r+b.world["feed"]
    hz=carrier*jobs.HZ
    mean,peak,ms,source=oracle(R,b.world["l"],b.world["bus"],duty,hz)
    actual=[np.mean(y.q[80:]),np.max(y.max_amp[80:]),(y.heat[-1]-y.heat[79])*1e3,
            (y.source[-1]-y.source[79])*1.e3]
    direct=[mean,peak,r*ms,source]
    error=np.max(np.abs(np.subtract(actual,direct)))
    check(abs(mean-duty*b.world["bus"]/R)<1e-10 and error<1e-8,"PWM cross-check")
    check(np.max(abs(f.balance(y)))<2e-11,"energy leak")
    return rounded(dict(motor=name,hz=hz,duty=duty,refine=grid,
            mean_A=actual[0],peak_A=actual[1],copper_W=actual[2],
            bus_W=actual[3],ivp_mean_A=mean,ivp_peak_A=peak,ivp_copper_W=r*ms,
            ivp_bus_W=source,winding_ratio=ms/mean**2))


def run(record=False):
    a=jobs.sample(jobs.POP["train"],8)
    rows=[validate(a,motor,k,d,grid) for motor in ("hpcb","micro")
          for k in (1,2,4,8) for d in (-.125,.25) for grid in (1,2)]
    save(EVIDENCE/"pulses.csv",tab(rows),record)


if __name__=="__main__":
    p_=argparse.ArgumentParser(description=__doc__)
    p_.add_argument("--record",action="store_true")
    run(p_.parse_args().record)
