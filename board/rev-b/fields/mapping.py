"""Project piecewise-constant fields onto mm cells without losing area.

Each matrix entry is the area in mm² of one triangle inside one cell.
Images are indexed as [row, column], with y increasing down the board.
"""
from dataclasses import dataclass
import math

import numpy as np
from scipy import sparse


def overlap(tri):
    """Counterclockwise triangle intersected with [0,1]².

    Integrate clip(x,0,1) dy over the parts of the three directed
    edges where 0 <= y <= 1. The curl of this vector field is 1
    inside the cell and 0 outside (Green's theorem).
    """
    out=np.zeros(len(tri))
    for i in range(3):
        x,y=tri[:,i].T
        dx,dy=(tri[:,(i+1)%3]-tri[:,i]).T
        den=np.where(dy==0,1.,dy)
        a=x+dx*((y.clip(0,1)-y)/den)
        b=x+dx*(((y+dy).clip(0,1)-y)/den)
        span=(y+dy).clip(0,1)-y.clip(0,1)
        # Mean of the bounded linear ramp. Split it at x=0 and x=1.
        lo,hi=np.minimum(a,b),np.maximum(a,b)
        width=hi-lo
        inside=(hi.clip(0,1)-lo.clip(0,1))
        right=(hi-np.maximum(lo,1)).clip(0)
        mean=np.divide(.5*(hi.clip(0,1)+lo.clip(0,1))*inside+right,width,
                       out=a.clip(0,1),where=width>1.e-10)
        out+=span*mean
    assert np.all(out>=-1.e-9) and np.all(out<=1+1.e-9)
    return out.clip(0,1)


@dataclass(frozen=True)
class Grid:
    left:float=0.
    top:float=0.
    right:float=294.
    bottom:float=242.
    pitch:float=1.

    def __post_init__(self):
        for a in ((self.right-self.left)/self.pitch,(self.bottom-self.top)/self.pitch):
            assert a>=1 and abs(a-round(a))<1.e-8

    @property
    def shape(self):
        return (round((self.bottom-self.top)/self.pitch),round((self.right-self.left)/self.pitch))

    @property
    def extent(self):
        return self.left,self.right,self.bottom,self.top

    def cell(self,xy):
        return np.floor((xy-[self.left,self.top])/self.pitch).astype(np.int64)

    def points(self,xy,weights):
        col,row=self.cell(xy).T
        ny,nx=self.shape
        take=(col>=0)&(col<nx)&(row>=0)&(row<ny)
        return np.bincount((row[take]*nx+col[take]),weights[take],minlength=nx*ny).reshape(ny,nx)

    def flat(self,tri,area,require_full=True):
        ny,nx=self.shape
        origin=np.array([self.left,self.top])
        low=np.floor((tri.min(axis=1)-origin)/self.pitch).astype(np.int32)
        high=np.ceil((tri.max(axis=1)-origin)/self.pitch).astype(np.int32)
        if require_full:
            assert np.all(low>=0) and np.all(high<=[nx,ny])
        # Handle a complete triangle within a cell without clipping.
        take=(low[:,0]<nx)&(low[:,1]<ny)&(high[:,0]>0)&(high[:,1]>0)
        simple=take&np.all(high-low==1,axis=1)
        i=np.flatnonzero(simple)
        rows=[low[i,0]+low[i,1]*nx]
        cols=[i]
        data=[area[i]]
        which=np.flatnonzero(take&~simple)
        low=np.maximum(low,0)
        high=np.minimum(high,[nx,ny])
        counts=np.prod((high-low)[which],axis=1)
        assert np.all(counts>0)
        # Bound temporary memory even for fine views of wide faces.
        ends=np.cumsum(counts)
        offsets=ends-counts
        start=0
        while start<len(which):
            k=ends[start]-counts[start]
            stop=max(start+1,np.searchsorted(ends,k+160000,side='right'))
            face=np.repeat(which[start:stop],counts[start:stop])
            across=high[face,0]-low[face,0]
            seq=np.arange(k,ends[stop-1])-np.repeat(offsets[start:stop],counts[start:stop])
            x,y=low[face,0]+seq%across,low[face,1]+seq//across
            q=(tri[face]-origin)/self.pitch-np.column_stack((x,y))[:,None,:]
            val=overlap(q)*self.pitch**2
            good=val>0
            rows.append((y*nx+x)[good])
            cols.append(face[good])
            data.append(val[good])
            start=stop
        mat=sparse.csr_matrix((np.concatenate(data),(np.concatenate(rows),np.concatenate(cols))),
                              shape=(ny*nx,len(tri)))
        got=mat.sum(axis=0).A1
        tol=3.e-9*self.pitch**2+area*1.e-8
        assert np.all(got<=area+tol)
        if require_full:
            assert np.all(abs(got-area)<tol),np.max(abs(got-area))
            assert math.isclose(got.sum(),area.sum(),rel_tol=1.e-8,abs_tol=1.e-10)
        return mat

    def weights(self,sheet,require_full=True):
        return self.flat(sheet.mesh.pts[sheet.mesh.tri],sheet.elements()[0],require_full)


def project(sol,grid=Grid(),full=True):
    """Per layer, one data array each for foil coverage, heat and current.

    Current in A/mm² is the square root of the mean square density over
    each cell including its void area. The drop in mV averages triangle
    centroid values over occupied area only. Hole losses stay separate.
    """
    ny,nx=grid.shape
    layers=(6,ny,nx)
    foil=np.zeros(layers)
    loss=np.zeros(layers)
    volts=np.zeros(layers)
    factor=sol.mat.rho*sol.mat.foil*.001
    for sheet in sol.n.sheets:
        f=sheet.mesh.layer
        weights=grid.weights(sheet,full)
        foil[f]=weights.sum(axis=1).A1.reshape(ny,nx)
        a,j=sol.fields(sheet)
        value=np.einsum('ij,ij->i',j,j)*factor
        loss[f]=(weights@value).reshape(ny,nx)
        means=sol.v[sheet.elems()].mean(axis=1)
        np.divide((weights@means).reshape(ny,nx),foil[f],out=volts[f],where=foil[f]>1.e-12)
    barrel=np.zeros((5,ny,nx))
    for i in range(5):
        barrel[i]=grid.points(sol.n.xy,sol.barrel_w[:,i])
    if full:
        assert math.isclose(sol.watts,loss.sum()+barrel.sum(),rel_tol=2.e-7,abs_tol=1.e-9)
    assert np.all(foil<=grid.pitch**2*1.000001)
    return {'area':foil,'loss_W':loss,'drop_mV':-volts,'barrel_W':barrel,
            'J_Amm2':np.sqrt(loss/(factor*grid.pitch**2))}
