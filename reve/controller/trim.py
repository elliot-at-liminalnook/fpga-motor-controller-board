"""Estimate relative scale drift on completed, independently approved records.

Reject observations with inadequate directional coverage or disagreement.
No motion authority. A proposed change must be checked outside the drive.
"""
from dataclasses import dataclass,replace
import numpy as np

from .identify import require


@dataclass(frozen=True)
class Suggestion:
    correction:np.ndarray
    rms_A:float
    disagreement:float
    condition:float
    common_A:float

    def propose(self,profile):
        return replace(profile,slopes=profile.slopes*(1.+self.correction))


def analyze(phase,span_A):
    x=np.array(phase,dtype=float)
    require(1.<span_A<=1000. and x.ndim==2 and x.shape[1]==3 and 2000<=len(x)<=20000 and
            len(x)%2==0 and np.isfinite(x).all() and np.max(abs(x))<=.9*span_A,
            'Check current range, sample count and phase alignment.')
    def estimate(segment):
        # Constrain the three corrections to add to zero. With no outside
        # measurement, the original overall current scale must be preserved.
        a=segment-segment.mean(axis=0)
        basis=a[:,:2]-a[:,2:]
        delta,_,rank,s=np.linalg.lstsq(basis,-a.sum(axis=1),rcond=None)
        require(rank==2 and s[-1]>=.035*span_A*np.sqrt(len(segment)) and s[0]<3*s[1],
                'The record needs sufficient variation on two independent current axes.')
        b=np.r_[delta,-sum(delta)]
        y=segment@(1.+b)
        rms=np.std(y)
        require(max(abs(b))<.005 and rms<.0006*span_A and abs(y.mean())<.00035*span_A,
                'Large phase disagreement. Check sensor connections, current paths and zero.')
        return Suggestion(b,float(rms),0.,float(s[0]/s[1]),float(y.mean()))
    all_data=estimate(x)
    first,last=(estimate(z) for z in np.split(x,2))
    difference=float(max(abs(first.correction-last.correction)))
    require(difference<.00055,'Readings changed within the test. Repeat after conditions stabilize.')
    return replace(all_data,disagreement=difference)
