"""Pack a proposed angular calibration for the C observer. No joint origin."""
from dataclasses import dataclass

import numpy as np

from .coast import Map,TAU
from .identify import require


@dataclass(frozen=True)
class Profile:
    sensor:int
    pairs:int
    transport_us:int
    algorithm:int
    encoder_sign:int
    phase_sign:int
    origin:float
    delay:float
    smoothing:float
    raw_limit:float
    curve:np.ndarray


def profile(m:Map,sensor,transport,method,pole_step,raw_limit):
    require(type(sensor) is int and sensor in range(1,6) and
            type(transport) is int and 0<transport<=48 and
            type(method) is int and method in (0,1,2) and
            m.pairs in range(1,64) and m.encoder_sign in (-1,1) and
            len(m.corrections)%2==0 and len(m.corrections)<=20 and
            np.isfinite([m.phi,m.skew_s,pole_step,raw_limit]).all() and
            abs(m.phi)<3.142 and -.12<=m.skew_s*20000<=3. and
            .004<=pole_step<=.65 and .002<=raw_limit<=.6,
            'Check calibration, interval and encoder type.')
    # The magnetic error table is indexed by raw count before sign change.
    x=np.arange(256)*TAU/256
    correction=(m.axis(x)-m.phi)/m.m-x
    require(np.max(abs(correction))<.12,'Position correction exceeds the table. Review mounting.')
    curve=np.rint(262144*correction).astype(np.int16)
    require(np.max(abs(np.diff(np.r_[curve,curve[0]].astype(np.int32))))<=1608,
            'The position scale changes too quickly. Recheck the encoder.')
    return Profile(sensor,m.pairs,transport,method,m.encoder_sign,m.phase_sign,
              m.phase_sign*m.phi,m.skew_s*20000,pole_step,raw_limit,curve)
