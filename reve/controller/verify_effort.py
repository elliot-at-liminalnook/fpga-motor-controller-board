"""Check the installed strain response from the commissioning host.

Only the authorized waveform and received quantities are visible here.
The two proposed tones are separate from the rated task.
"""
from dataclasses import dataclass
import numpy as np
from .condition import Sweep,PERIOD
from .identify import require


@dataclass(frozen=True)
class Tone:
    bias:float
    amplitude:float
    Hz:float


@dataclass(frozen=True)
class Quality:
    error:float
    maximum:float
    gain:float
    delay_deg:float
    offset:float
    sensor_scale:float
    frames:int
    peak:float

    def score(self):
        if self.peak>1.15 or self.maximum>2.0 or self.sensor_scale>.045:
            return 1000.
        return self.error


def assess(data:Sweep,profile:Tone):
    require(data.clear is True and data.restrained is True and data.scale_checked is True,
           'Check restraint, reference and every stop before using the test.')
    require(.001<=abs(profile.bias)<=100. and .000001<=abs(profile.amplitude)<=.5*abs(profile.bias)
           and profile.amplitude*profile.bias>0 and profile.Hz in (37.5,62.5),
           'Unexpected qualification trajectory.')
    t,source,m,y,delay,position=(np.asarray(a,dtype=float) for a in
                  (data.clock,data.command,data.indicated,data.feedback,data.age,data.movement))
    require(all(a.shape==(3200,) and np.isfinite(a).all() for a in (t,source,m,y,delay,position))
           and np.max(abs(np.diff(t)-PERIOD))<1.e-9 and np.max(delay[20:])<=.00046
           and np.min(delay[20:])>=0.,'Incomplete pressure or clock history.')
    require(np.ptp(position)<=.001,'The output moved during the test.')
    # Estimate the source consistency on 2 ms blocks. Brief tracking
    # differences can occur around a change of current.
    offset=round(.010/PERIOD)
    dc_gap=abs(np.mean((m-source)[offset:]))
    # Align the transmitted current word with the physical sample window.
    clock=t-delay-t[0]
    v=np.interp(clock,t-t[0],source)
    gap=abs(np.mean((m-v)[offset:].reshape(-1,40),axis=1))
    level=abs(profile.bias)+abs(profile.amplitude)
    calibration=max(dc_gap,float(np.quantile(gap,.98)))/level
    changed=np.diff(clock,prepend=-1.)>1.e-6
    choose=changed&(clock>=.0794)
    when=clock[choose][-576:]
    observed=y[choose][-576:]
    require(len(when)==576 and np.max(abs(np.diff(when)-1./7200.))<1.e-7,
            'The pressure readings must follow the conversion clock.')
    phase=2.*np.pi*profile.Hz*(when-.060)
    wave=(observed-profile.bias)/profile.amplitude
    residual=wave-np.sin(phase)
    response=2.j*np.mean(wave*np.exp(-1j*phase))
    return Quality(float(100.*np.sqrt(2.*np.mean(residual**2))),
           float(max(abs(residual))),float(abs(response)),float(-np.angle(response,deg=True)),
           float(np.mean(observed)-profile.bias),float(calibration),len(observed),
           float(np.max(abs(y))/level))
