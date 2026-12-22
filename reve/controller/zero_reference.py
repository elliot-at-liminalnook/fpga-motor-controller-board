"""Draft a bridge zero for review after a separate unloaded exposure."""
import numpy as np
from .identify import require


def proposed_zero(time,estimate,old,gain,*,unloaded,stationary):
    """Correct an offset in N using observations through the existing calibration."""
    require(unloaded is True and stationary is True,
            'Supply an independent unloaded and still reference. Preserve the current zero.')
    t=np.asarray(time,float)
    y=np.asarray(estimate,float)
    require(t.shape==y.shape==(400,) and np.isfinite(t).all() and np.isfinite(y).all()
            and .7<=gain<=1.3 and abs(old)<1. and np.max(abs(np.diff(t)-.00025))<2.1e-6,
            'Review bridge identity, sample timing, position and calibration.')
    delta=y.mean()
    require(np.max(abs(y))<.012 and abs(delta)<.006 and np.std(y)<.0015 and
            abs(y[200:].mean()-y[:200].mean())<.0006,
            'Check for a loaded, moving or drifting sensor and keep the old zero.')
    return float(old+delta/gain)
