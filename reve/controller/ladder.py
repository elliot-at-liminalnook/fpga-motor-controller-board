"""Check a voltage map using combinations of ordinary resistors.

This offline estimator assumes constant branch conductance under reversal.
A common difference in fractional conductance between high and low can
mimic converter error. The experiment includes that escape explicitly.
"""
from dataclasses import replace
import numpy as np

from .density import reduce_count,RAW,SIZE,smooth_codes,require

LEVELS=((np.arange(1,15)[:,None]>>np.arange(4))&1).astype(float)


def subtract_linear(x):
    linear=np.c_[np.ones(len(x)),LEVELS]
    return x-linear@np.linalg.lstsq(linear,x,rcond=None)[0]


def fit(maps,counts,order=2,share=False):
    """Enforce an additive voltage up to offset, scale and four unknown weights.

    Return a corrected mapping and a check on the voltage residual. Neither
    quantity has been calibrated in amperes.
    """
    y=reduce_count(counts,maps)
    require(y.shape==(14,3) and np.max(abs(y))<.44*SIZE and
            np.min(np.ptp(y,axis=0))>.57*SIZE,'Check the resistor bank and analog supply.')
    require(order in (2,3,4,5),'Use a supported response order.')
    design=np.c_[np.ones(len(y)),LEVELS]
    weights=np.linalg.lstsq(design,y,rcond=None)[0][1:]/SIZE
    require(np.min(weights)>.067 and np.max(weights)<.54,
            'Check open resistor branches, supply and pattern order.')
    # Exclude slope and intercept from the polynomial. They require
    # independent current measurements. Do not infer them from the taps.
    def powers(axis):
        x=np.asarray(axis)/(SIZE/2)
        return np.column_stack([x**i for i in range(2,order+1)])
    data=[subtract_linear(powers(signal)) for signal in y.T]
    right=subtract_linear(y)
    matches=[np.linalg.lstsq(m,-v,rcond=None) for m,v in zip(data,right.T)]
    require(all(r==order-1 and v[-1]>.005 for _,_,r,v in matches),
            'Insufficient separation. Repeat the independent divider check.')
    if share:
        joint=np.linalg.lstsq(np.vstack(data),-right.T.ravel(),rcond=None)[0]
    result=[]
    for k,record in enumerate(maps):
        poly=joint if share else matches[k][0]
        change=powers(RAW+record.correction)@poly
        require(np.max(abs(change))<12,'Source curvature too large. Check parts and switch resistance.')
        curve=smooth_codes(record.correction+change,0.)
        result.append(replace(record,correction=curve))
    rest=reduce_count(counts,result)
    return result,float(np.sqrt(np.mean(subtract_linear(rest)**2)))
