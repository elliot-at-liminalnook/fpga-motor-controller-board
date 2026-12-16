"""Signal and latency budget for a real $6 scale cell. No board design.

All predicted noise is intrinsic, with nominal 25 C white inputs. We
propagate correlations from the ADC filter, not independent-code noise.
The mechanical scatter and interference challenges are separate.
"""
import argparse
import numpy as np
from . import EVIDENCE
from .learn import check
from ..reference import rounded
from ...baseline import save,tab

CAP=780.
MVV=.8
SUPPLY=3.3
KB=1.380649e-23
TEMP=298.15
VREF=1.2
RG=100.
RF=15000.
FRONT=1.+2.*RF/RG
TABLE={1024:(5.35,1.2),512:(7.56,1.69),256:(10.68,2.4)}


def weights(osr):
    # Third-order decimation impulse response from a cascade of boxcars.
    r=np.full(osr,1./osr)
    return np.convolve(np.convolve(r,r),r)


def noise_level(amp):
    # Input-referred density, nV / sqrt(Hz). Thermal source resistance
    # 1 kohm, then resistor network 2Rf || Rg and two independent buffers.
    r=1000.+(2*RF/FRONT if amp else 0.)
    return np.sqrt(4*KB*TEMP*r*1.e18+(2*7.**2+2*(100.e-6*500)**2 if amp else 0.))


def check_range(analog,bias,gain,stage,span=1.001,load=936.,shift=11.7):
    common=bias*.5
    # Include offset signs of both amplifiers. Output range at the
    # overload is only a calculation. Do not operate in overload.
    peak=stage*((load+shift)*span*bias*MVV*.001/CAP+(10.e-6 if stage>1. else 0.))
    check(gain in (1,2,4,8,16,32,64,128) and 2.7<=analog<=3.6 and
          0<bias<=5. and common-peak*.5>=-1.3 and
          common+peak*.5<=analog-(0. if gain<=4 else 1.8) and
          peak<VREF/gain,"illegal range")
    return peak


def stats(amp,osr=1024):
    rate=4096000./osr
    gain=1 if amp else 128
    excitation=3.3 if amp else 2.5
    stage=FRONT if amp else 1.
    peak=check_range(SUPPLY,excitation,gain,stage)
    slope=MVV*1.e3*excitation/CAP
    taps=weights(osr)
    # Equivalent noise bandwidth and lag autocovariance of a sinc^3 ADC.
    enbw=rate*osr*(taps@taps)*.5
    rho=np.array([taps[k*osr:]@taps[:len(taps)-k*osr]/(taps@taps) for k in range(3)])
    external=noise_level(amp)*np.sqrt(enbw)/1000
    convert=TABLE[osr][0 if amp else 1]/stage
    rms=np.hypot(external,convert)/slope
    for ms in (0.,1.,2.,5.,10.,45.):
        n=max(1,int(round(ms*.001*rate)))
        factor=np.sqrt((n+sum(2*max(0,n-k)*rho[k] for k in (1,2)))/n**2)
        delay=1000.*((len(taps)-1)/(2*osr)+(n-1)*.5)/rate
        yield rounded(dict(case="amplified" if amp else "direct",rate=int(rate),
                 stage=stage,gain=gain,excitation_V=excitation,limit_V=VREF/gain,max_V=peak,
                 nominal_uV_gf=slope,bandwidth_Hz=enbw,thermal_amp_uV=external,
                 adc_referred_uV=convert,code_rms_gf=rms,rho1=rho[1],rho2=rho[2],
                 n=n,window_ms=n*1000./rate,mean_delay_ms=delay,
                 averaged_rms_gf=factor*rms,step95_gf=1.96*np.sqrt(2)*factor*rms))


def run(record=False):
    rows=[row for osr in TABLE for amp in [False,True] for row in stats(amp,osr)]
    save(EVIDENCE/"bridge.csv",tab(rows),record)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    run(p.parse_args().record)
