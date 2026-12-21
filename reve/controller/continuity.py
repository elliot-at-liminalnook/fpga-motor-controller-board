"""Last-instant consistency conditions for a moving-start proposal."""
from dataclasses import dataclass
import numpy as np

from .handoff import field,STEP
from .identify import require


@dataclass(frozen=True)
class Continuity:
    recent:float
    step:float
    amplitude:float
    noise:float

    def note(self,fraction=.025,noise=1.65):
        limit=fraction*self.amplitude+self.noise*noise
        if self.step>limit:return 'Terminal response changed abruptly. Hold for a fresh independent record.'
        if self.recent>limit:return 'Motion or voltage is inconsistent. Wait for a quiet interval.'
        return ''


def assess(snapshot,m,g,width=20):
    t=snapshot.tick[-width:]
    raw=snapshot.line[-width:]
    require(g.valid and width>=8 and t.shape==(width,) and np.all(np.diff(t)==1)
            and t[-1]==-1 and raw.shape==(width,3) and np.isfinite(raw).all(),
            'No current alignment fit or voltage continuity.')
    turn=g.turn+g.acceleration*t
    theta=g.angle+t*(g.turn+.5*g.acceleration*t)
    B=m.K/(1.5*m.pairs*STEP)
    actual=(raw[:,0]-raw[:,2])/3.+1j*m.phase_sign*(2*raw[:,1]-raw[:,0]-raw[:,2])/np.sqrt(27.)
    expected=field(theta,m)[0]*B*turn
    r=actual-expected
    return Continuity(float(np.max(abs(r))),float(np.max(abs(np.diff(r)))),
           float(np.median(abs(expected))),snapshot.uncertainty)
