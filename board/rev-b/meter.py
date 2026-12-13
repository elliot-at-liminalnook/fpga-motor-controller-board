"""Offline decoder for board-voltage and branch-current samples. No permission outputs.

The Kelvin shunt voltage sets signed branch current. The reference sample
is a separate measurement, not a substitute for a supervised supply. Counts
must already be unpacked and tagged with their actual conversion channel.
"""
import math


def decode(a5,a6,b5,b6,*,source_V=3.3,zero_fraction=.5,volts_per_amp=.010,divider=21.):
    """Legacy dual-current mapping only. Returns volts, amps and raw cross-check.

    For the Rev B board with a 2.5 V standard on B6, use calibrated().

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
    if not all(math.isfinite(x) for x in (va,vb,volts,amps)):
        raise ValueError('invalid legacy conversion span or result')
    return volts,amps,vb-va


def calibrated(a5,a6,b5,b6,*,ref_V=2.5,zero_fraction=.5,current_zero=.5,
               volts_per_amp=.010,divider=21.,delta_ab_V=0.):
    """Use the separate B6 voltage standard. Return link V, branch A and local V.

    Use only a matched group of four settled readings. The A5 divider
    measures the remote half-supply. The two ADC spans differ slightly
    with the ground gradient. By default take them equal. An independent
    measurement can supply A minus B as delta_ab_V. Current_zero gives
    the fraction seen at zero input current by the amplifier alone.
    """
    if (not all(math.isfinite(x) and 0.<x<1. for x in (a5,a6,b5,b6,zero_fraction,current_zero))
            or not all(math.isfinite(x) and x>0. for x in (ref_V,volts_per_amp,divider))
            or not math.isfinite(delta_ab_V)):
        raise ValueError('clipped sample or invalid calibration')
    vb=ref_V/b6
    va=vb+delta_ab_V
    source=va*(1.-a5)/(1.-zero_fraction)
    amps=(va*(a6-a5)+(zero_fraction-current_zero)*source)/volts_per_amp
    volts=divider*(source+vb*(b5-1.))
    if min(va,vb,source)<=0. or not all(math.isfinite(x) for x in (va,vb,source,amps,volts)):
        raise ValueError('invalid conversion span or result')
    return volts,amps,source
