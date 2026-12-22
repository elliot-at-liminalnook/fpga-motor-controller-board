"""Register an independent shaft counter with measured open-circuit voltages."""
from dataclasses import dataclass
import numpy as np

TURN=2*np.pi


@dataclass(frozen=True)
class Registration:
    edges:int
    pairs:int
    hand:int
    offset:float
    fraction:float

    def radians(self,count):
        return self.pairs*(np.asarray(count)%self.edges)*(TURN/self.edges)+self.offset


def register(edges,counts,line,dark,configured):
    """One indexed turn forward. Infer signed harmonic without a main encoder."""
    if type(edges) is not int or not 400<=edges<=16384 or not 1<=configured<=64:
        raise ValueError('counter configuration')
    n=len(counts)
    if not (n>=2*edges and counts.dtype.kind=='i' and line.shape==(n,3)
            and dark.ndim==2 and dark.shape[1]==3 and len(dark)>=32
            and np.isfinite(line).all() and np.isfinite(dark).all()):
        raise ValueError('capture needs signed edges and three line voltages')
    if abs(int(counts[-1])-int(counts[0])-edges)>1 or np.any(np.diff(counts)<0):
        raise ValueError('check turn direction, index and pulse count')
    v=line-np.mean(dark,axis=0)
    z=(v[:,0]-v[:,2])/3+1j*v[:,1]/np.sqrt(3)
    mag=np.abs(z)
    if np.mean(mag)<.015 or np.quantile(mag,.05)<.003 or np.sqrt(np.mean(v.sum(1)**2))>.05*np.mean(mag):
        raise ValueError('induced voltage too small or loops disagree')
    z/=np.maximum(mag,1.e-6)
    # Bins sum the elapsed samples with no need for constant shaft speed.
    bins=counts%edges
    field=np.bincount(bins,weights=z.real,minlength=edges)+1j*np.bincount(
            bins,weights=z.imag,minlength=edges)
    modes=np.fft.fft(field)/n
    peak=int(np.argmax(abs(modes)))
    q=peak-edges if peak>edges//2 else peak
    strength=float(abs(modes[peak]))
    if abs(q)!=configured or strength<.9:
        raise ValueError('check pole pairs, index or axis registration')
    hand=1 if q>0 else -1
    return Registration(edges,abs(q),hand,hand*float(np.angle(modes[peak])),strength)
