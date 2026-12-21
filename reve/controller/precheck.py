"""Offline screening before a longer identification pulse. Can only refuse."""
from dataclasses import dataclass
from math import floor,isfinite
import numpy as np

from .service import Limits,Windows,budget
from .identify import require
from .decay import CLARKE,EXCITE


@dataclass(frozen=True)
class Probe:
    widths:tuple
    extra_energy:float
    extra_time:float


def schedule(a:Limits,w:Windows,extras:int):
    """Prepend individual short witnesses where the prior grant permits it."""
    require(type(extras) is int and 0<=extras<=2,'Unrecognized diagnostic sequence.')
    actual=budget(a,w.repeats)
    require(np.array_equal(actual.lengths,w.lengths) and np.array_equal(actual.samples,w.samples)
            and (actual.duration,actual.energy)==(w.duration,w.energy),
            'The measurement plan does not match the grant.')
    more=[]
    time=energy=0.
    for n in range(1,extras+1):
        extra=floor(w.lengths[0]*168.e6/2**n+.000001)/168.e6
        if extra<=a.gap_s+200.e-9:break
        duration=6*max(w.samples[-1,-1],extra+12*a.slow_s)
        added=6*a.approved.bus_ceiling*a.approved.current_ceiling*(extra+a.release_s)
        if time+duration+w.duration>a.approved.duration_s or energy+added+w.energy>a.approved.energy_J:
            break
        time+=duration
        energy+=added
        more.insert(0,extra)
    return Probe((*more,*w.lengths),float(energy),float(time))


def warning(a:Limits,width,amp,step):
    """Return an instruction to refuse or an empty string, never permission.

    One group of four simultaneous samples after a pulse in each direction.
    Absolute scale and the independent cutoff require different witnesses.
    """
    a.approved.check()
    require(all(isfinite(x) and x>0. for x in (width,a.min_L,step,a.release_s))
           and amp.shape==(6,4,3) and np.isfinite(amp).all(),
           'Current evidence incomplete. Leave the test off.')
    measured=amp.mean(axis=1)
    magnitude=np.linalg.norm(measured@CLARKE,axis=1)
    max_response=2./3.*a.approved.bus_ceiling*(width+a.release_s)/a.min_L
    if float(max(magnitude))>1.01*max_response+2*step:
        return 'Current rose too fast. Stop and check the motor identity and wiring.'
    if float(max(abs(measured.sum(axis=1))))>4*step+.02*max_response:
        return 'The phase currents disagree. Check the sensor connections and calibration.'
    axes=1.5*(EXCITE@CLARKE)
    aligned=np.sum((measured@CLARKE)*axes,axis=1)
    if min(aligned)<=step:
        return 'Signal too small or reversed. Check the connections and test level.'
    return ''
