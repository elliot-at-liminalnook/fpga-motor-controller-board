"""Offline check of a marked, free movement against a sealed wheel calibration."""
from dataclasses import dataclass
import numpy as np
from . import sectors as s
from .identify import require

RAD=np.pi/180.


@dataclass(frozen=True)
class Observation:
    phase:float            # normalized positive physical direction at start
    span:float             # signed, mechanical
    center_error:float     # electrical radians from expected sector midpoint
    ratio:float
    wander:float
    hall_error:float
    changes:int
    uncovered:float

    def warning(self):
        if not .77<=self.ratio<=1.23:
            return 'Generated voltage disagrees with the count. Check the wheel profile and lead identity.'
        if self.wander>13.*RAD:
            return 'Field rotates differently. Check the phase order and count direction.'
        if self.center_error>40.*RAD or self.hall_error>5.*RAD:
            return 'Magnetic sector disagrees. Inspect Hall and phase connectors against the saved orientation.'
        return ''

    def crossing(self):
        if self.warning():return self.warning()
        if self.uncovered>5.*RAD:return 'Expected a Hall change. Inspect sensor power and signal liveness.'
        if self.changes<1 or abs(self.span)<6.*RAD:
            return 'Insufficient rotation to check the sector transition. Keep drive off.'
        return ''


def estimate(fit,turn,words,ctx):
    """The independent sign belongs to the real wheel. A/B steps alone cannot supply it.

    The initial arbitrary count is retained only as a reference for this record.
    All intervals use the same sample clock. Require a fixed indexed wheel profile.
    """
    ctx.check()
    m=fit.trained
    k=turn.sign
    require(turn.valid is True and turn.label==ctx.label and type(k) is int and abs(k)==1 and
            1.e-6<=turn.Ts<=.001 and m.pairs==15 and abs(m.encoder_sign)==1 and m.K>0.,
            'Verify the stored wheel, direction witness and service profile.')
    code=turn.code
    n=len(code)
    require(96<=n<=4000 and code.shape==(n,) and code.dtype.kind in 'ui' and
            code.min()>=0 and code.max()<3200 and words.shape==(n,) and
            words.dtype.kind in 'ui' and np.all(np.isin(words,fit.word)) and
            turn.line.shape==(n,3) and turn.quiet.ndim==2 and turn.quiet.shape[1]==3
            and len(turn.quiet)>=64 and np.isfinite(turn.line).all() and
            np.isfinite(turn.quiet).all(),
            'Require simultaneous Hall states, line voltages, zero and wheel count.')
    steps=(np.diff(code.astype(np.int32))+1600)%3200-1600
    step=s.TAU/3200.
    require(np.all(np.abs(steps)*step<=ctx.max_speed*turn.Ts+step),
            'A count jumped. Inspect the signal and timing.')
    require(np.all(steps*m.encoder_sign*k>=0),
            'Count runs backward. Check A/B wiring, shaft reversal and the independent mark.')
    x=np.r_[0,np.cumsum(steps)]*step*m.encoder_sign
    span=x[-1]
    require(8*step<=k*span<=17.*RAD,'Too little or too much movement to compare. Keep drive off.')
    require(max(float(abs(w).max()) for w in (turn.line,turn.quiet))<ctx.max_voltage,
            'Voltage tap outside range. Keep drive off.')
    v=turn.line-turn.quiet.mean(axis=0)
    noise=float(np.std(turn.quiet,axis=0).mean())
    u,y,w=v.T
    z=(u-w)*.5+1j*m.phase_sign*(2*y-u-w)*(np.sqrt(3.)/6.)
    rms=float(np.sqrt(np.mean(np.abs(z)**2)))
    require(rms>max(.005,8*noise) and
            np.sqrt(np.mean((u+y+w)**2))<.022*rms+3.0*noise,
            'Voltage channels disagree or are too quiet. Check isolation and measurement range.')
    alpha=m.pairs*x
    # Remove expected field advance, then fit a single origin independent
    # of Hall codes. Apply the stored signed harmonic shape to reduce bias.
    flow=z*np.exp(-1j*alpha)*turn.Ts/span
    flow[[0,-1]]*=.5
    phase=np.angle(flow.sum())
    for _ in range(4):
        shape=m.waveform((phase+alpha)*m.phase_sign)
        if m.phase_sign<0:shape=np.conj(shape)
        require(np.min(np.abs(shape))>.5,'Review the stored winding waveform.')
        result=flow/shape
        phase=np.angle(result.sum())
    gain=abs(result.sum())/m.K
    segments=np.array_split(result,3)
    wander=max(abs(float(s.difference(np.angle(a.sum()),phase))) for a in segments)
    index=fit.word.index(words[0])
    separation=abs(float(s.difference(phase,fit.center[index])))
    distance=0.
    edges=np.flatnonzero(np.diff(words))+1
    for j in edges:
        dest=fit.word.index(words[j])
        require((dest-index)%6==k%6,'Wrong Hall sequence. Inspect signal routing.')
        boundary=fit.positive[dest] if k>0 else fit.negative[index]
        prediction=phase+.5*(alpha[j-1]+alpha[j])
        distance=max(distance,abs(float(s.difference(prediction,boundary))))
        index=dest
    next_edge=fit.positive[(index+1)%6] if k>0 else fit.negative[index]
    center=fit.center[index]
    # Compare the final point to the furthest admissible boundary. A
    # wrapped comparison alone could pass an entire missing Hall turn.
    start=fit.center[fit.word.index(words[0])]
    span_centers=sum(k*float(s.difference(fit.center[fit.word.index(words[j])],
                       fit.center[fit.word.index(words[j-1])])) for j in edges)
    remaining=span_centers+k*float(s.difference(next_edge,center))
    limit=k*(float(s.difference(phase,start))+alpha[-1])-remaining
    return Observation(float(phase),float(span),separation,float(gain),wander,distance,len(edges),
                       float(limit))
