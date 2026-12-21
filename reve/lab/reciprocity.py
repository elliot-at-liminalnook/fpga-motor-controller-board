"""Isolate the inferred waveform limit from voltage and control dynamics."""
import numpy as np

from . import openrotor as p
from .records import check

STRATEGIES=(('magnitude',0),('magnitude',2),('magnitude',4),('vector',2),('vector',4))
INPUTS=[*p.INPUTS,__file__]


def physical(d,model,mapping,terms,n=8192,noise=None,magnet_shift=0.,voltage_scale=1.,
             ratio=1.,drag=0.,reluctance=0.,assembly_offset=0.):
    theta=np.arange(n)*p.T/n
    machine=d.machine
    sensor=d.sensor
    if noise is not None:
        x=sensor.raw(sensor.angle(theta)+magnet_shift+noise)*(p.T/(1<<p.SENSORS[sensor.kind][1]))
    else:
        x=sensor.quantized(theta)+magnet_shift
    axis=model.axis(x)
    # Unitless current relative to T_request/K_fitted. The unperturbed
    # reference is one ampere of true constant times ratio.
    target=machine.K*ratio
    norm=model.currents(axis,terms,mapping)
    command=norm*(target/model.K)
    currents=phase(command)
    coeff=machine.coefficient(theta)
    # Each physical phase's derivative of linked flux multiplies a
    # phase current. Include a static cogging load separately when requested.
    torque=(coeff*currents).sum(axis=1)*voltage_scale
    magnetic=machine.axis(theta)
    qu=command*np.exp(-1j*magnetic)
    reluctance_torque=1.5*machine.pairs*reluctance*qu.real*qu.imag
    actual=torque+reluctance_torque+drag*np.cos(6*machine.pairs*theta+assembly_offset)
    error=actual/target-1.
    total=p.rms(error)
    worst=float(max(abs(error)))
    peak=float(max(abs(norm)))
    success=(total<=.02 and worst<=.05 and peak<=1.20+1.e-12)
    return dict(rms_pct=100.*total,ripple_pct=100.*float(np.std(error)),
            bias_pct=100.*float(error.mean()),worst_pct=100.*worst,
            peak_ratio=peak,cu_pct=100.*(float(np.mean(abs(norm)**2))-1.),
            cu_vs_true_pct=100.*(float(np.mean(abs(command/ratio)**2))-1.),
            transverse_pct=100.*p.rms(qu.imag/ratio),within=int(success))


def phase(x):
    return np.stack((x.real,-x.real*.5+x.imag*np.sqrt(.75),
                         -x.real*.5-x.imag*np.sqrt(.75)),axis=-1)


def sine(m):
    # Independent exact fundamental moment of one lossless sinusoidal field.
    x=np.linspace(0,p.T,130,endpoint=False)
    angle=m.zero+x*m.order*m.pairs
    y=np.sum(m.coefficient(x)*phase(np.exp(1j*angle)),axis=1)
    check(np.ptp(y)<1.e-12 and np.max(abs(y-m.K))<1.e-12,'sinusoidal motor power')


def flux(m,theta):
    # Integrate the three spatial harmonics analytically, then use only
    # numerical differentiation of this linkage for the independent test.
    z=m.zero+m.pairs*m.order*theta[:,None]+np.array([0.,-p.T/3,p.T/3])
    fl=np.sin(z)
    for h,a,shift in m.wave:fl+=a/h*np.sin(h*z+shift)
    return fl*(m.K/(1.5*m.pairs*m.order))


def differential(m,n=256):
    x=np.linspace(-1.,4.,n)
    h=1.e-6
    check(not m.pitch,'no pitch term in independent derivative check')
    d=np.max(abs((flux(m,x+h)-flux(m,x-h))/(2*h)-m.coefficient(x)))
    check(d/m.K<1.e-7,'flux and terminal coefficient')
    return float(d/m.K)
