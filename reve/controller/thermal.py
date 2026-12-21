"""Apply a station slope to a separately observed shunt temperature difference."""
from dataclasses import replace

import numpy as np

from .identify import require


def between(low,high,base_C,local_C):
    delta=np.array(local_C,dtype=float)-base_C
    require(0.<=base_C<=60. and delta.shape==(3,) and np.isfinite(delta).all() and
            max(abs(delta))<=18. and np.min(local_C)>=0. and np.max(local_C)<=60.,
            'Missing or out-of-range sensor temperature. A new service check is needed.')
    # Only the gain estimate uses the local probe. The transfer map follows
    # converter temperature. A gain slope can include other devices too.
    fraction=base_C/60.
    maps=tuple(replace(l,correction=l.correction+(h.correction-l.correction)*fraction)
               for l,h in zip(low.maps,high.maps,strict=True))
    per_leg=np.array(local_C)/60.
    return replace(low,maps=maps,slopes=low.slopes+(high.slopes-low.slopes)*per_leg)
