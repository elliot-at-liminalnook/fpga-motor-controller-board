"""Power in 1 x 1 mm squares, on a 0.25 mm grid, per foil.

Bound the maximum rigorously: charge the whole power of every overlapping
triangle bounding box to each candidate square, then clip actual triangles
until no upper bound can exceed the best actual value. This avoids depending
on the singular value at a sharp pad corner.
"""
import argparse
import math
from pathlib import Path
import numpy as np
import shapely as s
from metal import BOARD,FOLDER,LAYERS,Cache,table
from loads import links,loads
from sheets import Network


def bounds(xy,power,side=1.,step=.25):
    start=xy.min(axis=1)
    end=xy.max(axis=1)
    lo=np.floor((start-side)/step).astype(int)+1
    hi=np.ceil(end/step).astype(int)
    assert np.all(hi>lo)
    origin=lo.min(axis=0)
    lo-=origin
    hi-=origin
    nx,ny=hi.max(axis=0)+1
    def idx(a,b):
        return a*ny+b
    x,y=lo.T
    u,v=hi.T
    a,b,c,d=[np.bincount(k,weights=power,minlength=nx*ny) for k in
             [idx(x,y),idx(u,y),idx(x,v),idx(u,v)]]
    # Each rectangle contributes exactly once to the cumulative sum.
    bound=(a-b-c+d).reshape(nx,ny).cumsum(0).cumsum(1)
    return bound,origin,start,end


def square(xy,power,area,side=1.,step=.25):
    bound,origin,start,end=bounds(xy,power,side,step)
    best=0.
    where=None
    count=0
    # Use descending batches to avoid fully sorting large empty planes.
    for limit in (.9,.7,.4,.1,.01,0.):
        threshold=max(limit*bound.max(),best)
        a=np.flatnonzero(bound.ravel()>threshold)
        for j in a[np.argsort(-bound.ravel()[a])]:
            if bound.ravel()[j]<=best+1.e-13:
                break
            x,y=(np.array(np.unravel_index(j,bound.shape))+origin)*step
            u,v=x+side,y+side
            q=(start[:,0]<u)&(start[:,1]<v)&(end[:,0]>x)&(end[:,1]>y)
            interior=q&(start[:,0]>=x)&(start[:,1]>=y)&(end[:,0]<=u)&(end[:,1]<=v)
            p=power[interior].sum()
            fringe=q&(~interior)
            if fringe.any():
                cut=s.intersection(s.polygons(xy[fringe]),s.box(x,y,u,v))
                p+=np.dot(s.area(cut)/area[fringe],power[fringe])
            count+=1
            assert p<=bound.ravel()[j]+1.e-10,(p,bound.ravel()[j])
            if p>best:
                best=p
                where=(x+side/2,y+side/2)
        if best>=threshold-1.e-13:
            break
    assert where is not None and best>0.
    return best,where,count


def location(sol):
    proc=sol.mat.proc
    highest=0.
    result=None
    work=[]
    # The sum of a layer is another valid upper bound.
    for sheet in sol.n.sheets:
        a,j=sol.fields(sheet)
        p=np.einsum('ij,ij->i',j,j)*a*proc.rho*proc.foil*.001
        work.append((p.sum(),sheet,a,p))
    for w,sheet,a,p in sorted(work,key=lambda t:-t[0]):
        if w<highest or w<1.e-12:
            continue
        g=sheet.mesh
        best,xy,count=square(g.pts[g.tri],p,a)
        if best>highest:
            highest=best
            effective=math.sqrt(best*1000/(proc.foil*proc.rho))
            result=[LAYERS[g.layer],*xy,best*1.e3,effective,count]
    assert result is not None
    return result


DEFAULT={'FEED':['branch60'],'AU_MOTOR':['wire'],'BU_MOTOR':['wire'],
         'AU_SW':['upper','lower','exchange'],'BU_SW':['upper','lower','exchange'],
         'D1_SW':['dump','release'],'D2_SW':['dump','release'],
         'LINK':['far60','single60','return120'],'GND':['far60','return120']}


def run(c,h,keys,out):
    rows=[]
    for name in keys:
        mat=Network(c.read(name),links(name),h).compile()
        for key in DEFAULT[name]:
            sol=mat.solve(loads(name)[key])
            data=location(sol)
            print(name,key,*data,flush=True)
            rows.append([name,key,sol.total,*data])
            del sol
        del mat
    table(out/f'{h:g}'/'windows.csv','Net Case A Layer Xcenter_mm Ycenter_mm Heat_mW Effective_Amm2 FinalLayerCandidates',rows)


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--board',type=Path,default=BOARD)
    p.add_argument('--folder',type=Path,default=FOLDER)
    p.add_argument('--h',type=float,nargs='+',default=[.14,.07])
    p.add_argument('--nets',nargs='+',default=list(DEFAULT))
    a=p.parse_args()
    for h in a.h:
        run(Cache(a.folder/'metal.zip',a.board),h,a.nets,a.folder/'dc')
