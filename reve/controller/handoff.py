"""Offline fit of an open moving machine. No automatic startup authority."""
from dataclasses import dataclass

import numpy as np

from .coast import ORDERS,Map
from .identify import require

STEP=50.e-6


@dataclass(frozen=True)
class Snapshot:
    # All channels at 20 kHz. Last line record is one period before the
    # intended initial observation time, aligned to the same window centers.
    tick:np.ndarray
    line:np.ndarray
    encoder_axis:np.ndarray
    encoder_turn:np.ndarray
    voltage_span:float
    rail:float
    uncertainty:float
    isolated:bool
    current_clear:bool


@dataclass(frozen=True)
class Proposal:
    angle:float
    turn:float
    acceleration:float
    peak:float
    quality:float
    phase:float
    speed_error:float
    uncertainty:float
    voltage_error:float
    warning:str

    @property
    def valid(self):
        return not self.warning


def wrap(a):
    return np.angle(np.exp(1j*a))


def field(theta,m):
    harmonics=np.asarray([1,*ORDERS[1:5]])
    values=np.asarray([1.,*m.terms[1:5]])
    if m.phase_sign<0:values=values.conj()
    terms=values*np.exp(1j*np.outer(theta,harmonics))
    return terms.sum(axis=1),terms@(1j*harmonics)


def fit(b:Snapshot,m:Map,window=12,fit_accel=True):
    """Compare independent sampled line differences with encoder and field.
    Use a hard-bounded number of least squares updates. Do not move, do not
    actuate and do not infer joint direction from unverified phase order.
    """
    require(type(window) is int and 5<=window<=80 and b.line.shape==(window,3)
            and b.encoder_axis.shape==b.encoder_turn.shape==b.tick.shape==(window,)
            and np.isfinite(b.line).all() and np.isfinite(b.encoder_axis).all()
            and np.isfinite(b.encoder_turn).all() and np.isfinite(b.tick).all()
            and np.all(np.diff(b.tick)==1) and b.tick[-1]==-1
            and b.voltage_span>1. and 1.<b.rail<=120. and .0001<=b.uncertainty<=.1
            and m.pairs in range(1,64) and m.phase_sign in (-1,1) and m.K>0
            and len(m.terms)>=5,'Need simultaneous, consecutive measurements and a calibrated motor.')
    t=np.asarray(b.tick,dtype=float)
    line=b.line
    peak=float(np.max(abs(line)))
    def refuse(note):
        return Proposal(0.,0.,0.,peak,-1.,-1.,-1.,-1.,-1.,note)
    if not (b.isolated is True and b.current_clear is True):
        return refuse('Require open terminals, independently verified zero current and support.')
    if peak>=.97*b.voltage_span:return refuse('Voltage input at range limit. Check sensing range.')
    if peak>.79*b.rail:return refuse('Insufficient rail margin for this moving start. Keep inhibited.')
    if np.max(abs(line.sum(axis=1)))>.013*peak+8*b.uncertainty:
        return refuse('Line voltages disagree. Check all three phase measurements and offsets.')
    a,u,w=line.T
    voltage=(a-w)/3.+1j*m.phase_sign*(2*u-a-w)/np.sqrt(27.)
    B=m.K/(1.5*m.pairs*STEP)
    magnitude=float(np.sqrt(np.mean(abs(voltage)**2)))
    if magnitude<max(.091,b.uncertainty*15.):
        return refuse('Motion signal too weak. Establish rest independently.')
    # Rate and acceleration in electrical radians per sample and per sample squared.
    slope=np.polyfit(t,b.encoder_turn,1)
    guess=slope[0] if fit_accel else 0.
    rate=slope[1] if fit_accel else np.mean(b.encoder_turn)
    start=np.angle(np.exp(1j*(b.encoder_axis-t*(rate+.5*t*guess))).sum())
    if abs(rate)<.25*magnitude/B:return refuse('Velocity conflicts with voltage. Check encoder freshness.')
    model=np.array([start,rate,guess])
    nvar=3 if fit_accel else 2
    for k in range(6):
        theta=model[0]+t*(model[1]+.5*t*model[2])
        speed=model[1]+t*model[2]
        G,dG=field(theta,m)
        delta=voltage-B*G*speed
        A=speed*dG
        J=B*np.column_stack([A,G+t*A,t*(G+.5*t*A)])[:,:nvar]
        normal=(J.conj().T@J).real
        right=(J.conj().T@delta).real
        if not np.isfinite(normal).all() or np.linalg.cond(normal)>1.e10:
            return refuse('Motion fit is ambiguous. Keep motion disabled.')
        cov=np.linalg.inv(normal)
        if k<5:
            step=cov@right
            model[:nvar]+=np.clip(step,[-.13,-.025,-.002][:nvar],[.13,.025,.002][:nvar])
    ave=float(np.sqrt(np.mean(abs(delta)**2)))
    quality=ave/magnitude
    speed_error=float(np.max(abs(b.encoder_turn-speed)))
    phase=float(np.max(abs(wrap(b.encoder_axis-theta))))
    # Linearized scatter proxy only. Common errors and model bias are invisible.
    future=np.array([0.,1.,2.])[:nvar]
    sigma=np.sqrt(max(0.,future@cov@future))*max(b.uncertainty,ave/np.sqrt(2.))
    prediction=B*float(sigma)
    warning=''
    if phase>.22 or speed_error>.003+.30*abs(model[1]):
        warning='Position and generated voltage disagree. Check direction, timing and keying.'
    elif ave>.017*magnitude+2.8*b.uncertainty:
        warning='Generated voltage shape changed. Check winding map, loading and timing.'
    elif abs(model[1])>.42 or abs(model[2])>.002:
        warning='Motion exceeds this alignment test. Wait for a verified stop.'
    elif np.min(speed)*np.max(speed)<=0. or speed[0]*model[1]<=0.:
        warning='Motion changes direction during the record. Wait for a stable interval.'
    return Proposal(float(wrap(model[0])),float(model[1]),float(model[2]),peak,quality,phase,
                    speed_error,prediction,ave,warning)
