"""Host estimation using an independent voltage test and a limited DC check."""
from dataclasses import dataclass
import numpy as np

from . import density,ladder
from .identify import require


@dataclass(frozen=True)
class Estimate:
    maps:tuple
    slopes:np.ndarray
    residual:float | None

    def table(self,dark):
        return density.tables(self.maps,dark,self.slopes)


def shape(hist,volts,algorithm,width):
    need=algorithm in ('common','quadratic','cubic')
    bare=density.bank(hist,method='both' if need else algorithm,width=width)
    if need:
        maps,rms=ladder.fit(bare,volts,order=3 if algorithm=='cubic' else 2,
                            share=algorithm=='common')
        require(rms<.15,'Inspect the divider, input signal and test connections.')
        return tuple(maps),rms
    return tuple(bare),None


def scale(maps,measurements,nominal,residual=None):
    """Ratio-weight each observed span. Use separate scale and shape witnesses."""
    require(len(measurements) in (1,3),'Use a complete set of current observations.')
    estimates=[]
    weights=[]
    for obs,amps in measurements:
        estimates.append(density.bridge(maps,obs,amps,nominal))
        weights.append(float(np.mean(np.diff(amps,axis=1)**2)))
    estimate=np.array(estimates)
    require(max(np.ptp(estimate,axis=0))<.004,'Check response at intermediate currents.')
    return Estimate(tuple(maps),np.average(estimate,axis=0,weights=weights),residual)
