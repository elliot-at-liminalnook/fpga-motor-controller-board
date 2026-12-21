"""Can we see a changed mark interval? Use only captured pairs and maps."""
from dataclasses import dataclass

import numpy as np

from . import marks
from .identify import require


def gap(fit,windows):
    output=[]
    for w in windows:
        r=fit.correct(w.b)-fit.correct(w.a)
        output.append(np.angle(np.mean(np.exp(1j*r))))
    return np.asarray(output)


def excursion(fit,windows):
    g=gap(fit,windows)
    result=[]
    for sign in (-1,1):
        active=g[[w.sign==sign for w in windows]]
        require(len(active)>=2,'Compare at least two turns per direction.')
        result.append(np.max(abs(marks.wrap(active[:,None]-active))))
    return max(result)


@dataclass(frozen=True)
class Consistency:
    fit:marks.Scale
    spacing:float
    nominal:float
    order:int

    def warning(self):
        return self.fit.warning() or ('The two edges shifted. Check clock stability and mounting.'
                                       if self.spacing>.003 else '')


def check_interval(readings,cfg):
    require(len({r.serial for r in readings})==len(readings),
            'Require unique turns before comparing gates.')
    w=[marks.locate(cfg,r) for r in readings]
    f=marks.solve(w,cfg)
    return Consistency(f,excursion(f,w),cfg.nominal_gap,cfg.order)


def compare(a,b):
    require(a.order==b.order and abs(a.nominal-b.nominal)>.25,
            'Use a different pickup position for the independent check.')
    x=np.arange(2048)*(marks.TAU/2048)
    e=a.fit.correct(x)-b.fit.correct(x)
    e=e-e.mean()
    rms=np.sqrt(np.mean(e*e))
    peak=max(abs(e))
    reason=a.warning() or b.warning()
    if not reason and (rms>np.deg2rad(.05) or peak>np.deg2rad(.15)):
        reason='Second position disagrees. Recheck both radii, sensor timing and edge quality.'
    return reason,float(rms),float(peak)
