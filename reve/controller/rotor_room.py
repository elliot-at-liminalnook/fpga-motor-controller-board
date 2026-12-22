"""Steady-state voltage feasibility for a previously reviewed three-phase motor."""
from dataclasses import dataclass
from math import sqrt,pi
import numpy as np
from .coast import ORDERS


@dataclass(frozen=True)
class Rating:
    floor:float        # V at the local drive
    peak:float         # A maximum commanded magnitude
    R:float            # upper effective phase resistance, ohms
    L:float            # upper effective q inductance, H
    reserve:float      # V of line span for switching & regulation
    extra:float        # EMF space vector uncertainty as fraction of nominal
    modulation:float=.84

    def validate(self):
        if not (0.<self.floor<=100. and 0.<=self.peak<=500. and
                0.<self.R<100. and 0.<self.L<1. and 0.<=self.reserve<=self.floor
                and 0.<=self.extra<1. and 0.<self.modulation<=.84):
            raise ValueError('Check the imported winding, authorized voltage floor and headroom.')


def cap(data,limits,mode='mapped',samples=720):
    """Largest allowed absolute rad/s in the stated steady voltage model.

    Include both directions of rotation and torque and every current up
    to the effort limit. Assumes constant rotating-frame current with no
    weakening. No startup, commutation, transient or safety permission.
    """
    b=limits
    b.validate()
    if not (samples>=72 and type(samples)==int and 0.<data.K<10. and 0<data.pairs<=1000 and
            abs(data.phase_sign)==1 and len(data.terms)==len(ORDERS) and
            np.all(np.isfinite(data.terms))):
        raise ValueError('Check the generator calibration.')
    v=b.floor*b.modulation-b.reserve
    k=data.K/1.5
    rid=b.peak*b.R
    spin=b.peak*data.pairs*b.L
    if v<=sqrt(3.)*rid:return 0.
    if mode=='sine':
        # Current, inductive and generator components at constant q.
        a=np.hypot(k,spin)**2
        d=k*rid
        return float((np.sqrt(d*d+a*(v*v/3.-rid**2))-d)/a)
    if mode=='sum':
        return float((v/sqrt(3.)-rid)/(k*(1.+sum(abs(x) for x in data.terms)+b.extra)+spin))
    if mode!='mapped':raise ValueError('Unsupported voltage model.')
    angles=np.arange(samples)*2.*pi/samples
    # Signed spatial frequencies include the negative-sequence fifth.
    # Reserve the unresolved fundamental and possible calibration error.
    phase=np.exp(1j*angles)
    wave=data.waveform(angles)
    nudge=pi/samples
    scale=sqrt(3.)*k
    slope=scale*(1.+sum(abs(q*r) for q,r in zip(data.terms[1:],ORDERS[1:],strict=True)))
    dc_grid=sqrt(3.)*rid*nudge
    margin=(b.extra+abs(data.terms[0]))*scale
    limit=np.inf
    # The voltage gap between a pair of phases is a projection of the
    # rotating space vector onto one of these normals times sqrt(3).
    for shift in (pi/6.,pi/2.,5.*pi/6.):
        z=phase*np.exp(1j*shift)*sqrt(3.)
        for sense in (-1,0,1):
            # For either sign of speed the maximum absolute gap is
            # |resistive| + |speed|*|generator + inductive coefficient|.
            res=np.abs(z.real)*rid*abs(sense)
            for level in (0.,spin):
                coefficient=np.abs((z*(wave*k+1j*sense*data.phase_sign*level)).real)
                error=margin+nudge*(slope+sqrt(3.)*level)
                limit=min(limit,float(np.min((v-res-dc_grid)/(coefficient+error))))
    return max(0.,limit)


def travel_counts(shaft_speed,interval=400.e-6):
    """One full interval at this speed, in AS5047 counts, rounded down."""
    if not (0.<shaft_speed<3000. and interval==.0004):
        raise ValueError('Use a positive measured speed ceiling and the validated observation window.')
    words=int(shaft_speed*interval*16384./(2.*pi))
    if words<1 or words>=4096:raise ValueError('Choose a suitable encoder interval.')
    return words
