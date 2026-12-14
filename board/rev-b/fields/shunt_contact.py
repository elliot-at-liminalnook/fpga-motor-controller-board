"""Distributed solder paths to the CSS2H electrodes, in mV, mΩ, mm and A.

An experiment separate from the ideal contact used by dc_study and sense.
Reference each board-side pickup to the virtual metal electrode on its own
side of the resistor. Drive one ampere from the opposite board terminal.
Use superposition and sign reversal to reconstruct the full differential
gain for either direction through the resistor.
"""
from dataclasses import dataclass,replace
import math
import time
import numpy as np
from scipy import sparse
from scipy.sparse.csgraph import connected_components
from scipy.sparse.linalg import splu
import shapely as sh

from loads import links,ref
from mesh import form
from sheets import Network,Process


# The TCR of the soldered joint is unknown. SAC305 is a material
# comparison from AIM's REL22 data sheet, first page, 0.132 µΩ·m.
# µΩ·m and mΩ·mm have identical numerical values.
SAC=.132
SHUNT=.50


@dataclass(frozen=True)
class Case:
    label:str
    copper_C:float=100.
    joint_rho:float=SAC
    thickness:float=.100
    length:float=6.35
    width:float=3.05
    depth:float=.60
    shift:float=0.
    transverse:float=0.
    remove:str=''

    @property
    def specific(self):
        if self.joint_rho<=0. or self.thickness<=0.:
            raise ValueError('Check contact properties')
        return self.joint_rho*self.thickness

    def surface(self,x,y,side):
        # The two pads face each other. A component displacement is the
        # same in board coordinates on both sides, including a B leg.
        if side not in (-1,1) or not (6.20<=self.length<=6.50 and .45<=self.depth<=.75
                                         and 2.85<=self.width<=3.25):
            raise ValueError('Outside Bourns p2 geometry')
        a,b=self.length/2-self.depth,self.length/2
        lo,hi=-self.width/2,self.width/2
        if self.remove=='inner':
            a=(a+b)/2
        elif self.remove=='outer':
            b=(a+b)/2
        elif self.remove=='upper':
            lo=0.
        elif self.remove=='lower':
            hi=0.
        elif self.remove:
            raise ValueError('Unknown missing contact')
        q,r=sorted([x+self.shift+side*a,x+self.shift+side*b])
        return sh.box(q,y+self.transverse+lo,r,y+self.transverse+hi)


def trials():
    base=Case('reference')
    return [base,replace(base,label='cold',copper_C=20.),
            replace(base,label='thin',thickness=.050),
            replace(base,label='thick',thickness=.150,joint_rho=.18),
            replace(base,label='small_tip',length=6.50,depth=.45,width=2.85),
            replace(base,label='large_tip',length=6.20,depth=.75,width=3.25),
            replace(base,label='move_left',shift=-.10),
            replace(base,label='move_right',shift=.10),
            replace(base,label='move_up',transverse=-.10),
            replace(base,label='move_down',transverse=.10)]+[
            replace(base,label='lost_'+s,remove=s) for s in ('inner','outer','upper','lower')]


def coupon(length,width,r_sheet,contact):
    """Closed form at the feed and open ends of a uniform 1D contact."""
    if min(length,width,r_sheet,contact)<=0.:
        raise ValueError('Nonpositive coupon')
    a=math.sqrt(r_sheet/contact)
    r=math.sqrt(r_sheet*contact)/width
    return r/math.tanh(length*a),r/math.sinh(length*a)


class Patches:
    """Integrate the three linear shape functions over each clipped triangle.

    Use the centroid identity for a linear function and positive lumped
    nodal conductances. Validate total modeled area against the requested
    contact after clipping to the actual copper and stencil.
    """
    def __init__(self,pts,tri,nodes,around,count):
        self.count=count
        x,y,u,v=around.bounds
        arr=pts[tri]
        take=(np.max(arr[:,:,0],axis=1)>=x)&(np.min(arr[:,:,0],axis=1)<=u)
        take&=(np.max(arr[:,:,1],axis=1)>=y)&(np.min(arr[:,:,1],axis=1)<=v)
        self.pts=arr[take]
        self.nodes=nodes[tri[take]]
        _,self.dx,self.dy=form(pts,tri[take])
        self.triangles=sh.polygons(self.pts)

    def weights(self,surface):
        # For these cases the contact is rectangular. A fragmented area
        # would require integration of each clipped polygon separately.
        part=sh.intersection(self.triangles,surface)
        area=sh.area(part)
        hit=area>1.e-15
        cent=sh.centroid(part[hit])
        x=sh.get_x(cent)[:,None]
        y=sh.get_y(cent)[:,None]
        shape=1.+(x-self.pts[hit,:,0])*self.dx[hit]+(y-self.pts[hit,:,1])*self.dy[hit]
        weights=shape*area[hit,None]
        if not hit.any() or np.min(weights)<-1.e-11:
            raise ValueError('Negative or empty contact integration')
        lumped=np.bincount(self.nodes[hit].ravel(),weights.clip(min=0.).ravel(),minlength=self.count)
        if abs(lumped.sum()-surface.area)>max(1.e-6,surface.area*1.e-6):
            raise ValueError(f'Incomplete contact {lumped.sum()} vs {surface.area}')
        return lumped


def loaded(k,weights,specific,rhs,read=0):
    """Add distributed conductance to an ideal reference electrode at zero."""
    if specific<=0. or np.min(weights)<0. or np.sum(weights)<=0.:
        raise ValueError('No contact')
    n=k.shape[0]
    if rhs.shape[0]!=n or rhs.ndim!=2 or not np.allclose(rhs.sum(axis=0),1.):
        raise ValueError('Each test injects one ampere')
    g=weights/specific
    mat=(k+sparse.diags(g)).tocsc()
    # Isolated islands without test or contact do not participate.
    _,labels=connected_components(k,directed=False)
    keep=labels==labels[read]
    if np.any((g>0.)&~keep) or rhs[~keep].any():
        raise ValueError('Unconnected pickup, solder or source')
    free=np.flatnonzero(keep)
    factor=splu(mat[free,:][:,free].tocsc(),permc_spec='MMD_AT_PLUS_A',diag_pivot_thresh=0.,
                options={'SymmetricMode':True})
    v=np.zeros_like(rhs,dtype=float)
    v[free]=factor.solve(rhs[free])
    error=np.max(np.abs(mat@v-rhs))
    if error>1.e-8:
        v[free]+=factor.solve((rhs-mat@v)[free])
        error=np.max(np.abs(mat@v-rhs))
    currents=g[:,None]*v
    joint_mW=np.sum(v*currents,axis=0)
    supplied=np.sum(v*rhs,axis=0)
    thermal=np.sum(v*(k@v),axis=0)+joint_mW
    if error>1.e-6 or not np.allclose(currents.sum(axis=0),1.,atol=1.e-7,rtol=0.) or not np.allclose(
            supplied,thermal,atol=1.e-8,rtol=1.e-6):
        raise ValueError('Current or energy mismatch')
    return v,joint_mW,supplied,float(error)


def fixtures(cache,key,n):
    sensor=key+'.SH'
    branch=key=='IN'
    positive=n==1
    a,b=('FEED','LINK') if branch else (key+'_SW',key+'_MOTOR')
    net=a if positive else b
    main=cache.read(net)
    land=ref(sensor,n)
    an,bn=('SH_IN','SH_LINK') if branch else (key+'_GND_SENSE',key+'_SENSE_I')
    tip=cache.read(an if positive else bn).pads[ref(sensor,n+2)]
    # Use the actual shared copper strip at each pickup. The sensor's
    # separate return current and bias are accounted for in sense.py.
    area=main.pads[land]
    overlap=tip.intersection(area)
    if abs(overlap.area-.015)>1.e-7 or abs(area.area-1.8*3.4)>1.e-6:
        raise ValueError('Changed shunt attachment '+land)
    where=area.centroid
    side=1 if where.x>tip.centroid.x else -1
    x,y=where.x-2.60*side,where.y
    if abs(abs(where.x-tip.centroid.x)-1.35)>1.e-6 or abs(where.y-tip.centroid.y)>1.e-6:
        raise ValueError('Rotated or shifted pickup '+land)
    ports=links(net)
    ports.pop('branch' if branch and n==2 else 'shunt')
    if branch:
        patterns={'pair':{'pair':1.}} if positive else {
            'far':{'AW':.5,'BU':.5},'near':{'AU':.5,'BW':.5},
            'middle':{'AV':.5,'BV':.5},'single':{'AW':1.}}
    else:
        patterns={'upper':{'upper':1.},'lower':{'lower':1.}} if positive else {'motor':{'lead':1.}}
    main.pads[land]=overlap
    return main,{'pickup':[land],**ports},patterns,area,x,y,side


def split_patch(mesh,nodes,count,region):
    """Refine triangular elements over the solder without moving an edge.

    Share each new midpoint across both incident elements. Split complete
    triangles into four copies. Join a partially divided neighbor to its
    centroid so that the surrounding mesh has no hanging nodes. Only a
    boundary edge with both endpoints on the same electrode may extend
    that equipotential constraint to the new node.
    """
    pts=mesh.pts
    tri=mesh.tri
    x,y,u,v=region
    a=pts[tri]
    take=((a[:,:,0].max(axis=1)>=x)&(a[:,:,1].max(axis=1)>=y)&
          (a[:,:,0].min(axis=1)<=u)&(a[:,:,1].min(axis=1)<=v))
    if not take.any():
        raise ValueError('Missing target area')
    j=np.roll(tri,-1,axis=1)
    key=np.minimum(tri,j).astype(np.int64)*len(pts)+np.maximum(tri,j)
    codes=np.unique(key[take])
    hit=np.isin(key,codes,kind='sort')
    index=np.searchsorted(codes,key[hit])
    copies=np.bincount(index)
    if not (1<=copies.min() and copies.max()<=2):
        raise ValueError('Nonmanifold copper')
    left,right=np.divmod(codes,len(pts))
    extend=(copies==1)&(mesh.tag[left]>=0)&(mesh.tag[left]==mesh.tag[right])
    if not np.array_equal(nodes[left[extend]],nodes[right[extend]]):
        raise ValueError('Inconsistent electrode numbering')
    ids=np.where(extend,nodes[left],count+np.cumsum(~extend)-1)
    marks=np.where(extend,mesh.tag[left],-1)
    q=len(pts)+len(codes)
    mid=np.full_like(tri,-1)
    mid[hit]=len(pts)+index
    center=(hit.any(axis=1)&~hit.all(axis=1))
    cntr=np.arange(q,q+center.sum())
    face=hit.all(axis=1)
    parts=[tri[~hit.any(axis=1)],mid[face]]
    for i in range(3):
        parts.append(np.c_[tri[face,i],mid[face,i],mid[face,i-1]])
        ab=tri[center,i]
        bc=j[center,i]
        s=mid[center,i]
        hot=s>=0
        parts.extend([np.c_[ab,np.where(hot,s,bc),cntr],np.c_[s[hot],bc[hot],cntr[hot]]])
    new=np.concatenate(parts)
    points=np.vstack((pts,(pts[left]+pts[right])*.5,a[center].mean(axis=1)))
    labels=np.r_[mesh.tag,marks,np.full(len(cntr),-1,dtype=np.int32)]
    count+=int((~extend).sum())
    mapping=np.r_[nodes,ids,count+np.arange(len(cntr))]
    count+=len(cntr)
    prior=form(pts,tri[hit.any(axis=1)])[0].sum()
    after=form(points,new[len(parts[0]):])[0].sum()
    if abs(after-prior)>1.e-8 or len(mapping)!=len(points) or len(new)!=len(tri)+hit.sum()+2*len(cntr):
        raise ValueError('Nonconforming local refinement')
    return replace(mesh,pts=points,tri=new,tag=labels),mapping,int(count)


def refine(net,face,area,levels=2):
    # Use 0.2 mm of guard around the contact on the finest pass. The two
    # global resolutions remain independent on distant approach copper.
    for i in range(levels):
        box=area.buffer(.2*(levels-i)).bounds
        face.mesh,face.node,net.size=split_patch(face.mesh,face.node,net.size,box)


def one(cache,key,n,h,cases,proc=Process(),levels=2):
    start=time.monotonic()
    m,ports,patterns,area,x,y,side=fixtures(cache,key,n)
    net=Network(m,ports,h)
    face=next(row for row in net.sheets if row.mesh.layer==0)
    refine(net,face,area,levels)
    patch=Patches(face.mesh.pts,face.mesh.tri,face.node,area,net.size)
    # Reuse the ungrounded Galerkin matrix with no shunt pad short.
    # Keep all hole walls and copper sheets at the chosen temperature.
    # Geometry and plating are fixed across the temperature trials.
    base=net.compile(proc)
    k=base.k
    del base
    rhs=np.zeros((net.size,len(patterns)))
    for i,load in enumerate(patterns.values()):
        for src,amps in load.items():
            rhs[net.index[src],i]=amps
    out=[]
    for case in cases:
        surface=case.surface(x,y,side).intersection(area)
        w=patch.weights(surface)
        rho=replace(proc,celsius=case.copper_C).rho
        voltage,loss,total,error=loaded(k*(proc.rho/rho),w,case.specific,rhs)
        for i,drive in enumerate(patterns):
            resistance=float(voltage[net.index['pickup'],i])
            peak=float(np.max(voltage[w>1.e-15,i]/case.specific))
            out.append(dict(key=key,ref=ref(key+'.SH').split('.')[0],side=n,net=m.net,
                trial=case.label,path=drive,h_mm=h,foil_C=case.copper_C,
                splits=levels,local_mm=h/2**levels,contact_mm2=float(surface.area),nodes=int((w>0.).sum()),max_residual_A=error,
                uniform_uOhm=1000.*case.specific/surface.area,
                pickup_uOhm=1000.*resistance,board_joint_mOhm=float(total[i]),
                joint_uOhm=1000.*float(loss[i]),peak_A_mm2_per_A=peak))
    print(key,n,h,'nodes',net.size,'trials',len(cases),'seconds',round(time.monotonic()-start,2),
          'first µΩ',round(out[0]['pickup_uOhm'],4),flush=True)
    return out
