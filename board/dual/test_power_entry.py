#!/usr/bin/env python3
"""Keep both contacts and their traces clear of the M3 hardware.
Three ground vias once split a two millimetre VBUS tongue on In2.
Model their actual centres plus copper clearance on the design outline."""
import math
import numpy as np
from matplotlib.path import Path
import layout as L


def neck(points):
    x=np.arange(4.,17.,.025)
    y=np.arange(40.6,48.5,.025)
    X,Y=np.meshgrid(x,y)
    metal=Path(points).contains_points(np.c_[X.ravel(),Y.ravel()]).reshape(X.shape)
    for vx in (6.05,10.05,11.65):
        metal &= (X-vx)**2+(Y-45.65)**2>(.3+L.HV_GAP)**2
    return float(np.min(metal.sum(axis=1)*.025))


def clearance(point):
    return min(math.dist(point,c) for c in L.MOUNT_HOLES)-.5-L.HOLE_KEEP/math.cos(math.pi/8)


if __name__=='__main__':
    original=[(9,47),(9,44),(4,44),(4,38),(11,38),(11,47),(17,47),(17,50),(9,50)]
    assert neck(original)<.2
    assert clearance((2.4,60.)) < 0
    plane=L.Dual.vbus_plane(None)
    width=neck(plane)
    print(f'VBUS tongue remaining {width:.3f} mm after the three vias')
    assert width>=1.
    assert all(clearance(p)>.05 for p in L.RAIL_PROBES)
    assert min(math.dist(a,b) for i,a in enumerate(L.RAIL_PROBES) for b in L.RAIL_PROBES[:i]) >= 2.54
    print('PASS clear of hardware and at least 1 mm total supply width')
