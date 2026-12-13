"""Offline decoder for board-voltage and branch-current samples. No permission outputs.

The Kelvin shunt voltage sets signed branch current. The reference sample
is a separate measurement, not a substitute for a supervised supply. Counts
must already be unpacked and tagged with their actual conversion channel.
"""
import math


def decode(a5,a6,b5,b6,*,source_V=3.3,zero_fraction=.5,volts_per_amp=.010,divider=21.):
    """Calibrated normalized samples [0,1]. Returns volts, amps and raw cross-check.

    Use a settled group taken under stationary conditions. This estimate
    assumes that the ADC positive rail and sensor positive rail are identical
    and that the ADC negative terminals may move. See the errors study.
    """
    if (not all(math.isfinite(x) and 0.<x<1. for x in (a5,a6,b5,b6,zero_fraction))
            or not all(math.isfinite(x) and x>0. for x in (source_V,volts_per_amp,divider))):
        raise ValueError('clipped sample or invalid calibration')
    # z = 1 - (1 - zero_fraction) * Vsource / VA
    # 1 - ai = (Vpositive - Vsignal) / VA, similarly for B.
    va=source_V*(1.-zero_fraction)/(1.-a5)
    vb=va*(1.-a6)/(1.-b6)
    amps=(va*(a6-a5)+(zero_fraction-.5)*source_V)/volts_per_amp
    # Voltage relative to the local branch return. Assumes divider ground
    # coincides with the shunt-amplifier ground.
    volts=divider*(vb*b5+source_V-vb)
    return volts,amps,vb-va
