"""Commissioning candidate. Estimate a smooth inverse response on uniform bins.

Raw, simultaneous channel plateaus are the only numerical evidence. Rank and
interpolation limits are checked before any optional outside reference is used.
This program proposes a table to a host. It never permits energization.
"""
from dataclasses import replace
import math

import numpy as np

from .identify import readings, require


def design(x,grid):
    """Sparse hat interpolation. Each plateau has at most six nonzero entries."""
    n=len(grid)
    lower=np.clip(np.searchsorted(grid,x,side='right')-1,0,n-2)
    fraction=np.clip((x-grid[lower])/(grid[lower+1]-grid[lower]),0.,1.)
    indices=lower+n*np.arange(3)
    return (np.concatenate((indices,indices+1),axis=1),
            np.concatenate((1-fraction,fraction),axis=1))


def inverse(base,raw,*,pitch=8.,smooth=.8,check_limit=1.5):
    """Map measured to corrected values. Keep the aggregate gain unobserved."""
    require(base.residual is None and not base.absolute,'Use a fresh zero before shape estimation.')
    require(3<=pitch<=32 and .02<=smooth<20 and .01<=check_limit<=3,
            'Review the calibration profile.')
    data=readings(raw)
    require(360<=len(data)<=65536,'Use a bounded capture with varying phase currents.')
    x=data-base.zero
    holdout=np.arange(len(x))%5==0
    train=x[~holdout]
    s=np.linalg.svd(train[:,:2]-train[:,2:],compute_uv=False)
    require(s[-1]>.12*s[0],'Inspect missing phases and repeat the variation check.')
    radius=np.minimum(-train.min(axis=0),train.max(axis=0)).min()
    require(radius>120,'Calibration covered too little of the requested current range.')
    half=math.floor(.95*radius/pitch)
    require(half<=180,'Narrow the training range or select a wider interpolation interval.')
    grid=np.arange(-half,half+1)*pitch
    n=grid.size
    count=3*n
    # Solve for gain separately from detail so the correction stays usable
    # at endpoints and does not extrapolate a final steep segment.
    left=train[:,:2]-train[:,2:]
    y=-train.sum(axis=1)
    idx,wt=design(train,grid)
    m=np.zeros((count+2,count+2))
    rhs=np.zeros(count+2)
    rhs[:2]=left.T@y
    m[:2,:2]=left.T@left+np.eye(2)*25
    def scatter(v):
        return np.bincount(idx.ravel(),weights=(wt*v[:,None]).ravel(),minlength=count)
    rhs[2:]=scatter(y)
    m[0,2:]=m[2:,0]=scatter(left[:,0])
    m[1,2:]=m[2:,1]=scatter(left[:,1])
    pairs=(idx[:,:,None]*count+idx[:,None,:]).ravel()
    cross=(wt[:,:,None]*wt[:,None,:]).ravel()
    gram=np.bincount(pairs,weights=cross,minlength=count**2).reshape(count,count)
    # Discourage curvature without paying for a dense fit per incoming sample.
    eye=np.eye(n)
    diff=np.diff(eye,n=2,axis=0)
    penalty=diff.T@diff*smooth**2+.015*eye
    for k in range(3):
        sl=slice(n*k,n*(k+1))
        gram[sl,sl]+=penalty
    m[2:,2:]=gram
    # Quiet measurement fixes the three otherwise ambiguous offsets.
    for k in range(3):
        i=2+k*n+half
        m[i,:]=0
        m[:,i]=0
        m[i,i]=1
        rhs[i]=0
    w=np.linalg.solve(m,rhs)
    gain=1+np.r_[w[:2],-w[:2].sum()]
    detail=w[2:].reshape(3,n)
    local=gain[:,None]+np.diff(detail,axis=1)/pitch
    require(np.min(gain)>.94 and np.max(gain)<1.06 and np.max(abs(detail))<9,
            'Excess correction. Verify current sensor and shunt part numbers.')
    require(np.min(local)>.65 and np.max(local)<1.35,
            'Implausible local slope. Check range and converter stability.')
    # Distinguish a fit over a limited range from a full-current calibration.
    span=np.array([np.full(3,grid[0]),np.full(3,grid[-1])])
    p=replace(base,knots=grid,slope=gain,correction=detail,span=span)
    res=p.convert(data[holdout]).sum(axis=1)/base.code_A
    score=float(np.sqrt(np.mean(res**2)))
    require(score<check_limit,'Fresh observations fail the calibration check.')
    return replace(p,residual=score)
