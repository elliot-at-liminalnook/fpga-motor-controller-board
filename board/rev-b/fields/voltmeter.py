"""Observe an existing planar solution without introducing conductive pads.

Interpolate a linear triangular field at the centre of each extra pad.
A zero-current island with just one contact has that contact potential.
No nearest-neighbor extrapolation, including past slots and copper gaps.
"""
import numpy as np
from scipy.spatial import cKDTree
from mesh import PRECISION,ring_labels
import shapely as sh


class Linear:
    def __init__(self,sheet):
        self.face=sheet.mesh.pts[sheet.mesh.tri]
        self.nodes=sheet.elems()
        self.centers=self.face.mean(axis=1)
        self.tree=cKDTree(self.centers)
        self.radius=np.linalg.norm(self.face-self.centers[:,None,:],axis=2).max()

    def sample(self,x,y):
        point=np.array([x,y])
        # Any point in a triangle must be within its largest vertex
        # distance from the centroid. Keep only containing triangles.
        ii=self.tree.query_ball_point(point,self.radius+1.e-8)
        if not ii:
            return None
        faces=self.face[ii]
        keep=np.flatnonzero(((faces.min(axis=1)<=point+1.e-9)&
                             (faces.max(axis=1)>=point-1.e-9)).all(axis=1))
        for ix in keep:
            a,b,c=faces[ix]
            u,v=np.linalg.solve(np.column_stack((b-a,c-a)),point-a)
            w=np.array([1.-u-v,u,v])
            if np.min(w)>=-1.e-9:
                assert np.linalg.norm(w@faces[ix]-point)<1.e-8
                return self.nodes[ii[ix]],w
        return None


def dead_end(net,points):
    """Find the only electrode of an unmeshed one-terminal sheet."""
    m=net.m
    full=sh.set_precision(m.layers[0],PRECISION)
    g=full.difference(sh.union_all(net.pads,grid_size=PRECISION),grid_size=PRECISION)
    bodies,rings,parents,tags=ring_labels(g,m.barrels)
    idx=sh.STRtree(bodies)
    electrodes=sh.STRtree(net.pads)
    for pad,xy in points.items():
        ids=idx.query(sh.Point(xy),predicate='within')
        if len(ids)!=1:
            raise ValueError(f'No single attached conductor at {pad} {xy}')
        j,=ids
        pins=electrodes.query(bodies[j],predicate='dwithin',distance=2*PRECISION)
        holes=tags[(parents==j)&(tags>=0)]
        if len(pins)+len(holes)!=1:
            raise ValueError(f'Cannot assign a unique contact to {pad}, pins {pins}, holes {holes}')
        node=net.bar[holes[0],0] if len(holes) else net.contacts[pins[0]]
        yield pad,(np.array([node]),np.array([1.]))


def observe(mat,extras):
    """Return a map from pad identifiers to (node IDs, linear weights)."""
    net=mat.n
    extras=sorted(set(extras)-net.pin.keys())
    if not extras:
        return {}
    if not set(extras)<=net.m.pads.keys():
        raise KeyError(set(extras)-net.m.pads.keys())
    front,=[s for s in net.sheets if s.mesh.layer==0]
    sample=Linear(front)
    weights={}
    missing={}
    for pad in extras:
        center=net.m.pads[pad].centroid
        xy=(center.x,center.y)
        ref=sample.sample(*xy)
        if ref is None:
            missing[pad]=xy
        else:
            weights[pad]=ref
    if missing:
        weights.update(dead_end(net,missing))
    keep=np.zeros(net.size,dtype=bool)
    keep[mat.free]=True
    keep[0]=True
    for pad,(nodes,weight) in weights.items():
        if not keep[nodes].all() or abs(weight.sum()-1.)>1.e-9:
            raise ValueError(f'Unconnected pad {pad}')
    assert set(weights)==set(extras)
    return weights
