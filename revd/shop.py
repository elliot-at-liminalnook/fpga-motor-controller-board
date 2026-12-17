"""Synthetic build cohorts with shared tools, raw-stock lots and repeated assembly.

One array row is one actuator. Arrays are contiguous in robot order. Store
measurements separately from truth. Never release this object to a controller.
"""
from __future__ import annotations
from dataclasses import dataclass
from functools import lru_cache
import numpy as np
from .dimensions import dimensions
from .holes import measurements,DATA
from .study import require


@dataclass(frozen=True)
class Batch:
    seed: int
    robots: int
    width: int=48
    episode: int=0
    start: int=0

    @property
    def size(self):
        return self.robots*self.width

    def __post_init__(self):
        require(self.seed>0 and self.robots>0 and self.start>=0 and self.width>0 and self.episode>=0,
                'invalid build batch')

    def values(self,key,*,shared=False,renew=False,uniform=False):
        # Address each source independently to keep comparisons paired when
        # one mechanism eliminates a component or we add a new experiment.
        n=1 if shared else self.width
        ep=self.episode if renew else 0
        g=np.random.Generator(np.random.Philox([self.seed,key,ep,int(shared)]))
        # Discard exactly 4 uint64 samples per part (one Philox block).
        # Use inverse transforms to keep random access across robot shards.
        g.bit_generator.advance(self.start*n)
        vals=g.random((self.robots*n,4))[:,0]
        if not uniform:
            from scipy.special import ndtri
            vals=ndtri(np.clip(vals,1.e-12,1.-1.e-12))
        if shared: return vals.repeat(self.width)
        return vals

    def normal(self,key,fraction=0.,renew=False):
        # fraction = variance shared among units in one robot, not std. dev.
        a=self.values(key,renew=renew)
        if not fraction: return a
        b=self.values(key,shared=True,renew=renew)
        return np.sqrt(fraction)*b+np.sqrt(1.-fraction)*a

    def u(self,key,*,shared=False,renew=False):
        return self.values(key,uniform=True,renew=renew,shared=shared)

    def band(self,key,fraction=.8):
        """Uniform within tolerance with a correlated Gaussian copula."""
        from scipy.special import ndtr
        return 2.*ndtr(self.normal(key,fraction))-1.


@lru_cache
def sources(material):
    xy,_=measurements()
    # Select only 6 mm holes. Keep both directions on the SAME hole.
    dia=np.loadtxt(DATA/'bores.csv',delimiter=',',skiprows=1)[:,2].reshape(12,30)
    require((dia==dia[0]).all(),'different plates')
    return xy[:,dia[0]==6.],*dimensions(material)


def printed(cohort,material='PLA',scatter=1.):
    holes,mean,sd=sources(material)
    # Independent choices because these are two separate published studies.
    # Within one study a single setting follows the entire robot build.
    i=(cohort.u(1,shared=True)*len(holes)).astype(int)
    j=(cohort.u(2,shared=True)*len(mean)).astype(int)
    idx=(cohort.u(3)*holes.shape[1]).astype(int)
    other=(idx+1+(cohort.u(4)*(holes.shape[1]-1)).astype(int))%holes.shape[1]
    e=mean[j]+scatter*sd[j]*np.array([cohort.normal(k,.15) for k in (5,6,7)]).T
    return dict(plate=i,setting=j,first=holes[i,idx]*.001,second=holes[i,other]*.001,
                thin=e[:,0]*.001,long=e[:,1]/63.5,wide=e[:,2]*.001,
                # Additional local *position* error (m), an assumption.
                location=50.e-6*scatter*cohort.normal(8,.20))
