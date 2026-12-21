"""Separate the electrical orientation from the shaft coordinate.

Compute this on the host from independent recordings. Never use this as
proof that the rotor moved in a safe direction or the voltage scale is right.
"""
from dataclasses import replace
import numpy as np

from . import coast,spatial,repeat
from .identify import require


def register(turns,ctx,primary,other):
    """Use the independent optical map instead of fitting angle to the field."""
    why,_,_=repeat.compare(primary,other)
    require(not why,why)
    ref=coast.review(turns[:4],turns[4:],ctx,'detail')
    # The electrical fit is useful for the polarity, dominant pole count
    # and skew. A missing optical signature cannot rescue a bad recording.
    require(not ref.warning(ctx),ref.warning(ctx))
    seen=[coast.observe(z,ctx) for z in turns]
    m=ref.model.m
    projected=replace(ref.model,mode='optical',
        corrections=tuple(v*m for v in primary.fit.coeff),phi=0.)
    fundamental=sum(coast.phasor(projected,r)[0] for r in seen[:4])
    candidate=replace(projected,phi=float(np.angle(fundamental)))
    moments=np.asarray([coast.phasor(candidate,r) for r in seen])
    gain=float(np.mean(moments[:4,0].real))
    require(gain>1.e-4,'Weak measured field. Check the optical and electrical orientation.')
    z=moments/gain
    base=replace(candidate,K=gain,terms=tuple(np.mean(z[:4,1:],axis=0)))
    residue=0.
    for r in seen[4:]:
        field=r.flow*np.exp(-1j*base.axis(r.x,r.dx))/base.K
        kernel=np.stack(coast.modes(r.x,6),axis=1)
        residue=max(residue,np.linalg.norm(2*kernel.T@field.imag))
    return coast.Review(base,float(np.max(abs(np.angle(z[:,0])))),
             float(np.max(abs(abs(z[:,0])-1.))),float(residue),
             float(np.max(abs(z[:,1:]-base.terms))))


def anchored(turns,ctx,primary,other):
    result=register(turns,ctx,primary,other)
    require(not result.warning(ctx),result.warning(ctx))
    return spatial.learn(turns[:4],turns[4:],ctx,result)
