"""Cross-check three open-circuit channels and direction on a service host.

No peripheral access. Logical labels are useful only when the station's
orientation and actual connectivity have separate physical evidence.
"""
from dataclasses import dataclass

import numpy as np

from . import repeat,marks
from .identify import require


@dataclass(frozen=True)
class Voucher:
    # Each isolated stimulus is specified by a three-bit code for U,V,W.
    # Three different active labels plus both quiet states are mandatory.
    site:str
    run:int
    order:tuple
    samples:np.ndarray
    authorized_fixture:bool


def voltage(report,label,nonce):
    require(type(label) is str and label and report.site==label and
            type(nonce) is int and nonce>0 and type(report.run) is int and
            report.run==nonce and report.authorized_fixture is True,
            'Require the isolated fixture check for this instrument and run.')
    x=report.samples
    require(len(report.order)==8 and sorted(report.order)==list(range(8)) and
            all(type(k) is int for k in report.order) and
            x.ndim==3 and x.shape[0]==8 and x.shape[2]==3 and 16<=x.shape[1]<=512 and
            np.isfinite(x).all() and max(abs(x).ravel())<2.60,
            'Acquire all eight stable reference states in range.')
    values=x[np.argsort(report.order)]
    average=values.mean(axis=1)
    require(np.max(abs(values-average[:,None,:]))<.015,'Unsteady voltage readings. Inspect the pickup.')
    for state,(u,v,w) in enumerate(average):
        a,b,c=[(state>>k)&1 for k in range(3)]
        expected=np.array([a-b,b-c,c-a])*2.50
        for port,deviation in enumerate([u,v,w]-expected):
            if not abs(deviation)<.017:
                name=('U to V','V to W','W to U')[port]
                require(False,'Check '+name+' polarity, terminal order, voltage reference and gain.')
    return np.max(abs(average))


def direction(report,captures,configuration):
    """Second pickup lies less than half a turn in the positive direction."""
    require(report.fit.method=='pair' and not report.warning() and
            .3<report.nominal<2.75 and abs(configuration.nominal_gap-report.nominal)<1.e-6,
            'Check the marked side, pickup placement and shaft direction.')
    w=[marks.locate(configuration,sweep) for sweep in captures]
    raw=repeat.gap(report.fit,w)
    require(len(raw)>=4 and np.all(abs(abs(raw)-report.nominal)<.08) and
            (np.all(raw>0) or np.all(raw<0)),
            'The orientation of the two index channels is unclear. Confirm the fixture orientation.')
    return 1 if min(raw)>0 else -1


def verify(first,last,nonce,dut,reference,poses):
    # This is a fit cross-check, never a permission source.
    require(len(poses)==2 and type(nonce) is int and nonce>0 and
            first.run!=last.run and first.site==last.site==dut,
            'Repeat both instrument checks with a fresh setup identifier.')
    voltage(first,dut,nonce)
    voltage(last,dut,nonce+1)
    why,_,_=repeat.compare(poses[0][0],poses[1][0])
    require(not why,why)
    for result,wheel,cfg in poses:
        fitted=repeat.check_interval(wheel,cfg)
        require(fitted==result,'Use the optical fit for the current records.')
        require(direction(fitted,wheel,cfg)==reference.encoder_sign,
                'Turn direction disagrees with pickup order. Check labels and viewing side.')
