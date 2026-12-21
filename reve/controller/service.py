"""Prior bounds for the offline decay comparison. No hardware driver."""
from dataclasses import dataclass

import numpy as np

from .decay import Envelope
from .identify import require


@dataclass(frozen=True)
class Limits:
    approved:Envelope
    min_L:float                     # independent lower bound on incremental L
    max_K:float                     # includes reluctance and vector projection
    decay_s:float                   # approximate design value, never a limit
    slow_s:float                    # upper L/R bound for model spacing
    release_s:float                 # bound on extra high time after end
    gap_s:float                     # programmed command gap


@dataclass(frozen=True)
class Windows:
    lengths:np.ndarray
    samples:np.ndarray
    repeats:int
    energy:float
    duration:float
    peak:float
    effort:float


def budget(authority:Limits,repeats:int,fraction=.33,portion=.9,frequency=1_500_000.):
    """Give the experiment harness a bounded timing grid or refuse.

    Model assumes a known three-wire topology, a stopped, supported shaft,
    no initial energy and an independent current and time veto at every pulse.
    The vector calculation cannot bound an arbitrary damaged machine.
    """
    a=authority
    e=a.approved
    e.check()
    values=[a.min_L,a.max_K,a.decay_s,a.slow_s,a.release_s,a.gap_s,frequency]
    require(np.isfinite(values).all() and min(values)>0 and
            type(repeats) is int and 1<=repeats<=64 and
            1.<=e.bus_ceiling<=100. and .02<=e.current_ceiling<=100. and
            .12<=fraction<=.70 and .1<=portion<=.95 and a.slow_s>=a.decay_s and
            .5e6<=frequency<=3.e6,
            'Missing voltage, mechanical, timing or inductance bounds. Use an independently reviewed profile.')
    q=1./168e6
    v=e.bus_ceiling*2./3.
    longest=np.floor((portion*a.min_L*e.current_ceiling/v-a.release_s)/q)*q
    widths=np.floor(np.array([fraction,.5+.5*fraction,1.])*longest/q+.01)*q
    require(widths[0]>a.gap_s+2.e-7 and widths[-1]<.01 and min(np.diff(widths))>1.e-7,
            'Too little pulse time at the approved voltage. Review a lower supply or another test.')
    peak=v*(max(widths)+a.release_s)/a.min_L
    require(peak<=e.current_ceiling and e.current_ceiling*a.max_K<=e.reaction_Nm,
            'Current or reaction exceeds the external restraint budget.')
    stride=max(5,round(frequency*a.decay_s/32.))
    first=np.ceil((max(widths)+a.release_s+14.e-6)*frequency)
    bins=(first+np.arange(64)[:,None]*stride+np.arange(4))/frequency
    require(bins[-1,-1]<.1,'Use a longer stationary observation window.')
    duration=18*repeats*max(bins[-1,-1],max(widths)+12*a.slow_s)
    # Two high terminals source the return phase magnitude in a balanced
    # isolated star. Charge and driver losses require a separate supply bound.
    energy=6*repeats*e.bus_ceiling*e.current_ceiling*np.sum(widths+a.release_s)
    require(duration<=e.duration_s and energy<=e.energy_J,
            'Test time or winding energy exceeds the authorized envelope.')
    return Windows(widths,bins,repeats,float(energy),float(duration),
                   float(peak),float(e.current_ceiling*a.max_K))
