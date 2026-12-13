"""Triangular sheets, with contacts on the actual pad and hole boundaries.

The mesh keeps the topology of the saved metal, including islands. Boundaries
may be simplified but every remaining edge must appear in the triangulation.
No current crosses an unmeshed clearance. Lengths are in mm.
"""
from dataclasses import dataclass
import math
from pathlib import Path

import numpy as np
from scipy.spatial import Delaunay,cKDTree
from scipy import sparse
import shapely as s
from metal import LAYERS,Metal

PRECISION=.00001


def ring_labels(g,barrels):
    """Match the interior ring of every drill by both position and diameter."""
    patches=s.get_parts(g)
    rings,parents=s.get_rings(patches,return_index=True)
    tags=np.full(len(rings),-1,dtype=np.int32)
    if barrels:
        a=s.bounds(rings)
        keys=np.c_[.5*(a[:,:2]+a[:,2:]),a[:,2:]-a[:,:2]]
        want=np.array([[x,y,d,d] for x,y,d,*_ in barrels])
        dist,ids=cKDTree(keys).query(want)
        assert dist.max()<1.6*PRECISION and len(np.unique(ids))==len(ids),(dist.max(),want[dist.argmax()])
        assert not np.isin(ids,np.r_[0,1+np.flatnonzero(np.diff(parents))]).any()
        tags[ids]=np.arange(len(barrels))
    return patches,rings,parents,tags


def segmented(coords,edges,step):
    """Split segments without moving any vertex. Keep the tag of each edge."""
    delta=np.roll(coords,-1,axis=0)-coords
    n=np.maximum(1,np.ceil(np.linalg.norm(delta,axis=1)/step-1.e-10).astype(int))
    a=np.repeat(np.arange(len(coords)),n)
    u=(np.arange(len(a))-(n.cumsum()-n)[a])/n[a]
    return coords[a]+delta[a]*u[:,None],edges[a]


def boundary(g,ringtags,pads,h,near):
    """Mark complete electrode edges only. Never infer a contact from a vertex."""
    allxy=[]
    tags=[]
    b=s.get_rings(g)
    assert len(b)==len(ringtags)
    for r,label in zip(b,ringtags):
        xy=s.get_coordinates(r)[:-1]
        edges=np.full(len(xy),label,np.int32)
        if label<0 and pads:
            # Use the midpoint as well as both ends. A chord crossing
            # outside a rounded pad must not become a copper bridge.
            test=(xy+np.roll(xy,-1,axis=0))*.5
            for k,p in pads:
                x,y,u,v=p.bounds
                hot=(xy[:,0]>=x-2*PRECISION)&(xy[:,1]>=y-2*PRECISION)&(xy[:,0]<=u+2*PRECISION)&(xy[:,1]<=v+2*PRECISION)
                if not hot.any():
                    continue
                hot[hot]=s.dwithin(s.points(xy[hot]),p,2*PRECISION)
                hot&=np.roll(hot,-1)
                hot[hot]=s.dwithin(s.points(test[hot]),p,2*PRECISION)
                assert (edges[hot]<0).all()
                edges[hot]=k
        cap=h*8
        if near is not None:
            d=near.query(xy)[0]
            cap=np.clip(.6*np.minimum(d,np.roll(d,-1)),h,h*8)
        pts,marks=segmented(xy,edges,cap)
        allxy.append(pts)
        tags.append(marks)
    sizes=np.array([len(a) for a in allxy])
    pos=np.arange(sizes.sum(),dtype=np.int32)
    nextt=pos+1
    nextt[sizes.cumsum()-1]=sizes.cumsum()-sizes
    return np.concatenate(allxy),np.c_[pos,nextt],np.concatenate(tags)


def seeds(g,xy,h,near):
    """Use an 8h grid away from sources. Refine down to h near contacts."""
    x,y,u,v=g.bounds
    size=s.area(g)
    # A separate batch per target box avoids a dense board-wide fine grid.
    def grid(box,step):
        a,b,c,d=box
        X,Y=np.meshgrid(np.arange(math.ceil(a/step),math.ceil(c/step),dtype=np.int32),
                        np.arange(math.ceil(b/step),math.ceil(d/step),dtype=np.int32))
        return np.c_[X.ravel(),Y.ravel()]
    rows=[grid((x,y,u,v),h*8)*8]
    if near is not None:
        # near is an index of contact samples. Restrict each refinement to
        # tiles around these samples even for the two full ground planes.
        samples=near.data
        for factor,reach in [(4,16.),(2,7.),(1,2.5)]:
            delta=h*factor
            a=max(h*factor*4,reach)
            tile=np.unique(np.floor(samples/a).astype(int),axis=0)
            boxes=set()
            for i,j in tile:
                for l in range(i-1,i+2):
                    for k in range(j-1,j+2):
                        boxes.add((l,k))
            p=[]
            for i,j in sorted(boxes):
                box=max(x,i*a),max(y,j*a),min(u,(i+1)*a),min(v,(j+1)*a)
                if box[0]<box[2] and box[1]<box[3]:
                    p.append(grid(box,delta))
            if not p:
                continue
            pts=np.concatenate(p)*factor
            pts=pts[near.query(pts*h)[0]<=reach]
            rows.append(pts)
    points=np.unique(np.concatenate(rows),axis=0)*h
    if len(points):
        s.prepare(g)
        points=points[s.contains_xy(g,points[:,0],points[:,1])]
        points=points[cKDTree(xy).query(points)[0]>h*.25]
        # Reject points on or nearly on long straight sides. A point so
        # placed could prevent an edge being recovered by bisection.
        b=s.boundary(g)
        if len(points) and len(xy)<1200:
            points=points[~s.dwithin(s.points(points),b,.05*h)]
        else:
            # The large-plane grid can coincide with a long straight edge
            # to roundoff. A minute erosion is a robust filter here.
            inside=g.buffer(-.00002,quad_segs=1)
            s.prepare(inside)
            points=points[s.contains_xy(inside,points[:,0],points[:,1])]
    return points


def triangulate(g,xy,edges,mark,extra):
    """Recover missing segments by conforming bisection, then clip by face."""
    pts=np.concatenate([xy,extra])
    origin=np.array(g.bounds[:2])
    for iteration in range(24):
        d=Delaunay(pts-origin)
        indptr,indices=d.vertex_neighbor_vertices
        conn=sparse.csr_matrix((np.ones(len(indices),np.int8),indices,indptr),
                               shape=(len(pts),)*2)
        missed=np.asarray(conn[edges[:,0],edges[:,1]]).ravel()==0
        if not missed.any():
            break
        ix=np.flatnonzero(missed)
        a,b=edges[ix].T
        mid=(pts[a]+pts[b])*.5
        assert np.min(np.linalg.norm(pts[a]-pts[b],axis=1))>1.e-7,('unresolved edge',pts[a[:3]],pts[b[:3]],iteration)
        c=len(pts)+np.arange(len(ix))
        edges[ix,1]=c
        edges=np.r_[edges,np.c_[c,b]]
        mark=np.r_[mark,mark[ix]]
        pts=np.r_[pts,mid]
    else:
        raise ValueError(('Missing edges',pts[edges[missed][:3]] if len(missed)==len(edges) else mid[:3]))
    tri=d.simplices
    test=pts[tri].mean(axis=1)
    s.prepare(g)
    tri=tri[s.contains_xy(g,test[:,0],test[:,1])]
    # Qhull occasionally closes the convex hull with a collinear face
    # on a long sloping side. Its centroid can round just inside. Only
    # remove such a face when the triangulation still passes both the
    # area identity and the complete Euler characteristic below.
    a=pts[tri[:,1]]-pts[tri[:,0]]
    b=pts[tri[:,2]]-pts[tri[:,0]]
    tri=tri[np.abs(a[:,0]*b[:,1]-a[:,1]*b[:,0])>1.e-11]
    tag=np.full(len(pts),-1,np.int32)
    hot=mark>=0
    if hot.any():
        tag[edges[hot]]=mark[hot,None]
        assert (tag[edges[hot]]==mark[hot,None]).all(),'Overlapping contact tags'
    # Every vertex lies on/in the polygon. Compare both total area and
    # boundary edge counts. Never silently drop an isolated small hole.
    assert np.bincount(tri.ravel(),minlength=len(pts)).min()>0,('disconnected points',g.bounds)
    area,_,_=form(pts,tri)
    assert abs(area.sum()-g.area)<max(1.e-8,1.e-9*g.area),(g.bounds,g.area,area.sum())
    assert len(tri)==2*len(pts)-len(edges)-2+2*len(g.interiors),(len(tri),len(pts),len(edges))
    return pts,tri,tag


def form(pts,tri):
    """Counter-clockwise linear elements. Return mm² and shape gradients 1/mm."""
    q=pts[tri]
    diff=np.roll(q,-1,axis=1)-np.roll(q,1,axis=1)
    area2=diff[:,0,0]*diff[:,1,1]-diff[:,0,1]*diff[:,1,0]
    assert np.all(area2>0),area2.min()
    return .5*area2,diff[:,:,1]/area2[:,None],-diff[:,:,0]/area2[:,None]


@dataclass
class Mesh:
    layer:int
    pts:np.ndarray
    tri:np.ndarray
    tag:np.ndarray
    area:float
    error:float
    skipped:float
    h:float

    @classmethod
    def build(cls,metal,i,electrodes,h=.20,tol=None):
        # Tags 0..n-1 are holes. Subsequent tags are top contact lands.
        n=len(metal.barrels)
        contacts=[(n+j,pad) for j,pad in enumerate(electrodes)] if i==0 else []
        if tol is None:
            tol=min(h/18,.014)
        full=metal.layers[i]
        g=s.set_precision(full,PRECISION)
        if contacts:
            total=s.union_all([p for j,p in contacts],grid_size=PRECISION)
            g=g.difference(total,grid_size=PRECISION)
            assert abs(full.area-total.area-g.area)<max(.01,full.area*1.e-5),(full.area,total.area,g.area)
        bodies,rings,parents,tags=ring_labels(g,metal.barrels)
        # For each remaining patch determine which surface terminals touch
        # it. Detached flash rings with one hole carry no sheet current.
        pads=[[] for p in bodies]
        if contacts:
            tree=s.STRtree(bodies)
            for k,p in contacts:
                for j in tree.query(p,predicate='dwithin',distance=2*PRECISION):
                    pads[j].append((k,p))
        ptr=np.r_[0,np.cumsum(s.get_num_interior_rings(bodies)+1)]
        grids=[]
        indexes=[]
        labels=[]
        count=0
        skipped=0.
        area=0.
        error=0.
        for j,body in enumerate(bodies):
            rt=tags[ptr[j]:ptr[j+1]]
            if (rt>=0).sum()+len(pads[j])<2:
                skipped+=body.area
                continue
            # Keep inside-ring ordering. Simplification must retain hole
            # count and never remove a terminal or a connecting neck.
            q=body.simplify(tol,preserve_topology=True)
            assert q.is_valid and q.geom_type=='Polygon' and len(q.interiors)==len(body.interiors)
            for r in np.flatnonzero(rt>=0):
                x,y,d=metal.barrels[rt[r]][:3]
                assert s.Polygon(q.interiors[int(r)-1]).contains(s.Point(x,y))
            area+=body.area
            error+=abs(q.area-body.area)
            samples=[s.get_coordinates(p.segmentize(.65)) for _,p in pads[j]]
            for r in np.flatnonzero(rt>=0):
                x,y,d,ref,*_=metal.barrels[rt[r]]
                if ref:
                    samples.append(s.get_coordinates(q.interiors[int(r)-1].segmentize(.65)))
            near=cKDTree(np.concatenate(samples)) if samples else None
            xy,edges,mark=boundary(q,rt,pads[j],h,near)
            extra=seeds(q,xy,h,near)
            pts,tri,lab=triangulate(q,xy,edges,mark,extra)
            grids.append(pts)
            labels.append(lab)
            indexes.append(tri+count)
            count+=len(pts)
        if not grids:
            return cls(i,np.empty((0,2)),np.empty((0,3),int),np.empty(0,int),area,error,skipped,h)
        t=np.concatenate(labels)
        if i==0:
            assert set(t[t>=n])==set(range(n,n+len(electrodes))),('missing electrode',metal.net,set(range(n,n+len(electrodes)))-set(t[t>=n]))
        return cls(i,np.concatenate(grids),np.concatenate(indexes),t,area,error,skipped,h)
