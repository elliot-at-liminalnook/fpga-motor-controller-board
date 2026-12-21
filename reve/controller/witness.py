"""A second relationship between a remote encoder and open terminal voltage.
Only an independent external direction reference can break common polarity.
"""
from dataclasses import dataclass,replace
import numpy as np

from . import handoff as h
from .identify import require


@dataclass(frozen=True)
class Error:
    gain:float
    angle:float
    mismatch:float
    phase_advance:float
    bad_last:int
    still:bool
    backward:bool

    def verdict(self,margin=.04,angle=.05,minimum=.8):
        if self.still:return 'Voltage record repeats. Check independent update times.'
        if self.backward:return 'Velocity and the voltage direction conflict.'
        if self.phase_advance<minimum:return 'Insufficient movement for an independent gain comparison.'
        if self.bad_last:return 'Last voltage observations disagree with predicted motion.'
        if abs(self.gain-1.)>margin:return 'Check terminal gain and encoder scale.'
        if abs(self.angle)>angle:return 'Check terminal timing, phase order and physical indexing.'
        if self.mismatch>.092:return 'Generated voltage does not track the rotor.'
        return ''


def tail(s,n=6):
    return replace(s,tick=s.tick[-n:],encoder_turn=s.encoder_turn[-n:],
                     encoder_axis=s.encoder_axis[-n:],line=s.line[-n:])


def error(m,s,g,length=12):
    """Integrate change in magnet flux over each subwindow, with a second
    comparison on the last six points for new faults. Angles are electrical.
    """
    n=len(s.tick)
    require(n>=2*length>=8 and s.line.shape==(n,3) and np.isfinite(s.line).all() and
          s.encoder_axis.shape==s.encoder_turn.shape==(n,) and np.isfinite(s.encoder_turn).all()
          and np.isfinite(s.encoder_axis).all() and np.all(np.diff(s.tick)==1) and s.tick[-1]==-1
          and np.isfinite(s.uncertainty) and .0001<=s.uncertainty<=.1,'Check voltage history.')
    k=np.array([1,*h.ORDERS[1:5]])
    coef=np.array([1.,*m.terms[1:5]])
    if m.phase_sign<0:coef=coef.conj()
    t=s.encoder_axis
    phi=np.exp(1j*np.outer(t,k))@(coef/(1j*k))
    diff=np.diff(t)
    change=np.unwrap(t)
    N=float(np.ptp(change))
    B=m.K/(1.5*m.pairs*h.STEP)
    proposed=B*(phi[length:]-phi[:-length])
    a,b,c=s.line.T
    volts=(a-c)/3.+1j*m.phase_sign*(2*b-a-c)/np.sqrt(27.)
    integral=np.r_[0.,np.cumsum(.5*(volts[1:]+volts[:-1]))]
    observed=integral[length:]-integral[:-length]
    divisor=max(1.e-16,np.linalg.norm(proposed))
    ratio=np.vdot(proposed,observed)/(divisor**2)
    mismatch=np.linalg.norm(observed-ratio*proposed)/divisor
    # The selected six-point model is a separate test. Reject orientation
    # mismatches even if the absolute speed error lies below the noise floor.
    expected,_=h.field(s.encoder_axis[-6:],m)
    rate=np.median(s.encoder_turn[-6:])
    backwards=rate*g.turn<=0. or np.vdot(expected,volts[-6:]).real*g.turn<=0.
    r=volts[-6:]*expected.conjugate()
    bad=int(abs(r.sum().imag)>.155*abs(r.sum().real)+8.*s.uncertainty)
    stuck=bool(np.all(s.line[-1]==s.line[-6:]))
    return Error(float(abs(ratio)),float(np.angle(ratio)),float(mismatch),N,bad,stuck,bool(backwards))
