"""Host fit for the first mechanical harmonic. A diagnostic model, never a permit."""
from dataclasses import dataclass
import numpy as np
from . import disc_zero as z

T=z.TURN


@dataclass(frozen=True)
class Correction:
    register:z.Registration
    constant:float
    cosine:float
    sine:float

    def offset(self,theta):
        return self.constant+self.cosine*np.cos(theta)+self.sine*np.sin(theta)

    def angle(self,counts):
        theta=(counts%self.register.edges)*(T/self.register.edges)
        return self.register.radians(counts)+self.offset(theta)

    @property
    def size_rad(self):return np.hypot(self.cosine,self.sine)/self.register.pairs

    def table(self):
        q=self.angle(np.arange(self.register.edges))
        return (np.rint(q*(65536/T)).astype(np.int32)&65535).astype(np.uint16)


def estimate(n,counts,lines,dark,pairs):
    register=z.register(n,counts,lines,dark,pairs)
    v=lines-dark.mean(axis=0)
    signal=(v[:,0]-v[:,2])/3+1j*v[:,1]/np.sqrt(3)
    delta=register.hand*np.angle(signal*np.exp(-1j*register.hand*register.radians(counts)))
    # Uniform per-slot weighting stops a slow pole or a long pause from
    # dominating the fit. No shaft speed or latent trajectory is supplied.
    c=counts%n
    duration=np.bincount(c,minlength=n)
    if duration.min()<2 or np.max(np.abs(delta))>1.1:
        raise ValueError('missing index bin or field distortion')
    mean=np.bincount(c,weights=delta,minlength=n)/duration
    harmonic=np.fft.rfft(mean)/n
    fit=Correction(register,float(harmonic[0].real),float(2*harmonic[1].real),
                   float(-2*harmonic[1].imag))
    if fit.size_rad>.035 or abs(fit.constant)>.12:
        raise ValueError('check concentricity and the independent mounting')
    return fit


def limit(edges,heads,pairs):
    """Two opposing heads can cross a mark together. Use single-head spacing."""
    if heads not in (1,2) or edges not in (816,1632,3264) or not 1<=pairs<=24:
        raise ValueError('unregistered scale')
    return max(1536,round((360*heads*pairs/edges+4)*65536/360))
