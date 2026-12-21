"""Optional whole-turn amplitude correction on open-circuit recordings.

Host side only. A pattern can reflect the underlying angular coordinate,
not just strength. An independent angular witness is required to separate them.
"""
from dataclasses import dataclass
import numpy as np
from . import coast
from .identify import require


@dataclass(frozen=True)
class Ripple:
    base:coast.Map
    cycles:tuple
    coefficient:tuple
    held_rms:float
    held_peak:float
    agreement:float

    @property
    def K(self):
        return self.base.K

    def axis(self,x,dx=0.):
        return self.base.axis(x,dx)

    def strength(self,angle):
        origin=(angle-self.base.phi)/self.base.m
        return np.ones_like(angle)+sum((v*np.exp(1j*n*origin)).real
                    for n,v in zip(self.cycles,self.coefficient,strict=True))

    def currents(self,angle,orders=0,strategy='magnitude'):
        require(strategy=='magnitude' and orders==0,'Wrong current map.')
        return np.exp(1j*angle)*np.clip(1./np.maximum(.1,self.strength(angle)),.8,1.2)

    def warning(self):
        if self.held_rms>.021 or self.held_peak>.060 or self.agreement>.035:
            return 'Inconsistent field shape. Check angular reference and motion. Leave correction off.'
        return ''


def terms(sensor_theta,orders):
    return np.exp(1j*np.outer(sensor_theta,orders))


def field_integral(frame,base,frequencies,metric=None):
    alpha=base.axis(frame.x,frame.dx)
    x=(alpha-base.phi)/base.m
    # Without an external length reference this is the effective angle
    # inferred from voltage *direction*. Metric can supply an alternative.
    if metric is None:
        measure=x
    else:
        measure=metric.correct(frame.x+frame.dx*base.skew_s)
    y=(frame.flow*np.exp(-1j*alpha)).real/base.K
    rate=np.max(abs(frame.dx))*frame.width
    require(np.isfinite(rate) and np.isfinite(y).all(),'Invalid motion record.')
    return 2.*(y@terms(-measure,frequencies))


def learn(training,withheld,ctx,review):
    require(not review.warning(ctx) and len(training)==4 and len(withheld)==2,
            'Require an accepted angular model and independent validation turns.')
    base=review.model
    orders=np.array([1,2,3,4,6*base.pairs,12*base.pairs,18*base.pairs,24*base.pairs])
    values=[]
    for turn in [*training,*withheld]:
        f=coast.observe(turn,ctx)
        require(max(orders)*np.max(abs(f.dx))*turn.Ts<np.pi,
                'The highest spatial order is unresolved at this sample rate.')
        values.append(field_integral(f,base,orders))
    values=np.array(values)
    estimates=values[:4]
    mean=estimates.mean(axis=0)
    dispersion=np.max(abs(estimates-mean),axis=0)
    active=(abs(mean)>.004)&(dispersion<.005+.45*abs(mean))
    response=np.where(active,mean,0.)
    # Validation only rejects a model. No re-tuning to its observations.
    test=values[4:]
    errors=test-response
    rms=np.max(np.linalg.norm(errors,axis=1)/np.sqrt(2.))
    table=terms(np.linspace(0.,coast.TAU,4096,endpoint=False),orders)
    peak=np.max(abs((errors@table.T).real))
    discrepancy=np.max(abs(test-mean))
    return Ripple(base,tuple(int(v) for v in orders[active]),tuple(response[active]),
                  float(rms),float(peak),float(discrepancy))
