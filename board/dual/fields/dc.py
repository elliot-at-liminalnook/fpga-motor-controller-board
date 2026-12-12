"""Thin-sheet, four-layer DC volume network in mm, A, mOhm, mV.

A cell represents one square of copper. Face-to-face links join centers.
Filled polygons, pad flashes and tracks are ORed after even/odd rasterization.
Only same-net metal joins. A plated hole has an equipotential circumference
at each contacted foil and an axial conductance through every interlayer step.
Surface contacts are equipotential under the specified soldered land. A post
joins plated entrances on its front at common voltage. No solder spreading
or contact loss is credited outside those contacts.
"""
import math
import numpy as np
from scipy import sparse
from scipy.sparse.csgraph import connected_components
from scipy.sparse.linalg import spsolve

RHO=.0172*(1+.0039*80)   # mOhm mm at 100 C, matched to layoutcheck.py
FOIL=np.array([.070,.035,.035,.070])
Z=np.array([.035,.2875,1.3125,1.565])  # nominal foil center z
WALL=.025


def ring_area(d):
    return math.pi*(d-WALL)*WALL


def raster(contours,h,x0,y0,shape=None):
    """Cell centres satisfying left <= x < right, bottom-exclusive y.
    Horizontal ray crossing parity includes voids and coincident seam edges."""
    lines=[]
    for path in contours:
        a=np.asarray(path,dtype=float)/h - [x0+.5,y0+.5]
        b=np.roll(a,-1,axis=0)
        lines.append(np.c_[a,b])
    x,y,u,v=np.concatenate(lines).T
    ends=np.ceil(np.maximum(y,v)).astype(int)
    starts=np.ceil(np.minimum(y,v)).astype(int)
    if shape is not None:
        ends=ends.clip(0,shape[0])
        starts=starts.clip(0,shape[0])
    lengths=ends-starts
    ix=np.repeat(np.arange(len(x)),lengths)
    if not len(ix):
        return
    yy=starts[ix]+np.arange(len(ix))-(lengths.cumsum()-lengths)[ix]
    xx=np.ceil(x[ix]+(u[ix]-x[ix])*(yy-y[ix])/(v[ix]-y[ix])).astype(int)
    if shape is not None:
        xx=xx.clip(0,shape[1])
    sel=np.lexsort((xx,yy))
    cols=xx[sel].reshape(-1,2)
    rows=yy[sel].reshape(-1,2)
    assert np.all(rows[:,0]==rows[:,1])
    left,right=cols.T
    top=rows[0,0]
    ys=slice(top,rows[-1,0]+1)
    xs=slice(left.min(),right.max())
    img=np.zeros((ys.stop-top,xs.stop-xs.start+1),dtype=bool)
    np.logical_xor.at(img,(yy-top,xx-xs.start),True)
    # uint8 parity avoids compiler-specific vectorized logical accumulate.
    np.bitwise_xor.accumulate(img.view(np.uint8),axis=1,out=img.view(np.uint8))
    return ys,xs,img[:,:-1]


class Mesh:
    def __init__(self,data,h,contacts,offset=(0.,0.),bounds=None):
        self.data=data
        self.h=h
        low,high=np.array([xy for layer,c in data['polys'] for xy in c[0]]).reshape(-1,2).T
        self.x0=x0=math.floor(low.min()/h)-2+offset[0]
        self.y0=y0=math.floor(high.min()/h)-2+offset[1]
        nx=math.ceil(low.max()/h-x0)+2
        ny=math.ceil(high.max()/h-y0)+2
        if bounds is not None:
            xmin,ymin,xmax,ymax=bounds
            self.x0=x0=xmin/h+offset[0]
            self.y0=y0=ymin/h+offset[1]
            nx=round((xmax-xmin)/h)
            ny=round((ymax-ymin)/h)
        # 0 air, 1 metal. Negative numbers initially label electrode groups.
        label=self.label=np.zeros((4,ny,nx),dtype=np.int32)
        contacts=sorted(set(contacts))
        self.ports={k:i for i,k in enumerate(contacts)}
        self.pads={}
        portpoly={n:k for k in contacts for _,n in data['pads'].get(k,[])}
        for n,(i,c) in enumerate(data['polys']):
            region=raster(c,h,x0,y0,(ny,nx) if bounds is not None else None)
            if region is None:
                continue
            sy,sx,mask=region
            if not mask.size:
                continue
            if n in portpoly:
                key=portpoly[n]
                self.pads.setdefault(key,[]).append((i,sy,sx,mask))
            label[i,sy,sx] |= mask
        for name,parts in self.pads.items():
            for i,sy,sx,mask in parts:
                label[i,sy,sx][mask]=-1-self.ports[name]
        npin=len(contacts)
        topids=[]
        self.vias=[]
        seen=set(self.pads)
        for x,y,d,name in data['barrels']:
            # Cells inside the bore stand for a single (zero area for loss)
            # wall electrode. The closest cell also works for subcell holes.
            u,v=x/h-x0-.5,y/h-y0-.5
            if bounds is not None and not (0<=u+.5<nx and 0<=v+.5<ny):
                continue
            r=d/(2*h)
            ys=slice(max(0,math.floor(v-r)),min(ny,math.ceil(v+r)+1))
            xs=slice(max(0,math.floor(u-r)),min(nx,math.ceil(u+r)+1))
            Y,X=np.mgrid[ys,xs]
            rr=(X-u)**2+(Y-v)**2
            use=rr<=max(r*r,rr.min()+1e-9)
            seg=[]
            for i in range(4):
                view=label[i,ys,xs]
                ring=use & (view!=0)
                existing=np.unique(view[ring & (view<0)])
                if i==0 and name in contacts:
                    pin=self.ports[name]
                    seen.add(name)
                elif len(existing):
                    assert len(existing)==1
                    pin=-1-int(existing[0])
                else:
                    pin=npin
                    npin+=1
                view[ring]=-1-pin
                seg.append(pin)
            topids.append(seg)
            self.vias.append((x,y,d,name))
        if seen!=set(contacts):
            raise ValueError(f"unresolved contacts {set(contacts)-seen}")
        blank=label==0
        new=label==1
        group=label<0
        label[group]=-1-label[group]
        label[blank]=-1
        label[new]=np.arange(npin,npin+new.sum(),dtype=np.int32)
        self.n=int(npin+new.sum())
        del blank,new,group
        via_ids=np.array(topids,dtype=np.int32).reshape(-1,4)
        self.va,self.vb=via_ids[:,:-1],via_ids[:,1:]
        area=np.array([ring_area(d) for _,_,d,_ in self.vias])
        self.vg=area[:,None]/(RHO*np.diff(Z))
        self.solve_info={}
        self.ready=False

    def graph(self,boundary=None):
        parts=[]
        for i,p in enumerate(self.label):
            for a,b in ((p[:,:-1],p[:,1:]),(p[:-1],p[1:])):
                m=(a>=0)&(b>=0)&(a!=b)
                parts.append(sparse.csr_matrix((np.full(m.sum(),-FOIL[i]/RHO),(a[m],b[m])),shape=(self.n,self.n)))
        grid=sum(parts)
        del parts
        grid+=sparse.csr_matrix((-self.vg.ravel(),(self.va.ravel(),self.vb.ravel())),shape=grid.shape)
        grid=grid+grid.T
        grid.setdiag(-np.asarray(grid.sum(axis=1)).ravel())
        grid.eliminate_zeros()
        ncomp,comp=connected_components(grid,directed=False)
        if any(comp[j]!=comp[0] for j in self.ports.values()):
            raise ValueError(f"split at pitch {self.h}: {[(k,int(comp[j])) for k,j in self.ports.items()]}")
        alive=(comp==comp[0])
        self.solve_info.update(nodes=int(alive.sum()),islands=ncomp-1,unused=int((~alive).sum()))
        self.boundary=boundary
        if boundary is None:
            alive[0]=False
        else:
            # Specified voltages at the crop edge. Keep the interior
            # electrode current fixed. Reject a floating interior.
            pins=np.isfinite(boundary)&alive
            if not pins.any() or any(pins[i] for i in self.ports.values()):
                raise ValueError('missing edge potential or cropped terminal')
            alive[pins]=False
            self.coupling=grid[pins,:].tocsr()
            self.pins=pins
            self.offset=(self.coupling.T@boundary[pins])[alive]
        self.active=alive
        self.a=grid[alive,:][:,alive].tocsr()
        del grid
        self.amg=None
        if len(self.a.indptr)>30000:
            try:
                import pyamg
            except ModuleNotFoundError as exc:
                if exc.name != "pyamg" or self.a.shape[0] > 50000:
                    raise
            else:
                self.amg=pyamg.ruge_stuben_solver(self.a,max_coarse=100)
        self.ready=True

    def solve(self,currents):
        if not self.ready:
            self.graph()
        b=np.zeros(self.n)
        for name,current in currents.items():
            b[self.ports[name]]=current
        assert (self.boundary is not None or abs(b.sum())<1e-9) and np.any(b)
        rhs=b[self.active]
        v=np.zeros(self.n)
        if self.boundary is not None:
            v[self.pins]=self.boundary[self.pins]
            rhs=rhs-self.offset
        if self.amg is None:
            u=spsolve(self.a,rhs)
            its=1
        else:
            hist=[]
            u=self.amg.solve(rhs,tol=1e-9,accel='cg',maxiter=160,residuals=hist)
            its=len(hist)-1
        err=np.linalg.norm(self.a@u-rhs)/np.linalg.norm(rhs)
        if not err<1e-7:
            raise ArithmeticError(f"relative current residual {err}, iterations {its}")
        v[self.active]=u
        self.solve_info.update(iterations=its,residual=float(err))
        if self.boundary is not None:
            b[self.pins]=self.coupling@v
            self.solve_info['imbalance_A']=float(b.sum())
        return v,float(b@v/1000)

    def flow(self,v,layer):
        p=self.label[layer]
        voltage=v[p]
        def face(a,b,diff):
            return np.where((a>=0)&(b>=0),diff*(FOIL[layer]/RHO),0.)
        return (face(p[:,:-1],p[:,1:],voltage[:,:-1]-voltage[:,1:]),
                face(p[:-1],p[1:],voltage[:-1]-voltage[1:]))

    def barrel_flow(self,v):
        return self.vg*(v[self.va]-v[self.vb])

    def quantities(self,v):
        """Power from face currents, independent of terminal VI, and peak face density."""
        currents=self.barrel_flow(v)
        via_w=float(np.sum(currents**2/self.vg)*.001)
        peaks=[]
        layer_w=[]
        for i in range(4):
            x,y=self.flow(v,i)
            layer_w.append(float((np.sum(x*x)+np.sum(y*y))*(RHO/FOIL[i])*.001))
            for a,dx,dy in ((x,1.,.5),(y,.5,1.)):
                pos=np.argmax(abs(a))
                yi,xi=np.unravel_index(pos,a.shape)
                peaks.append((float(abs(a[yi,xi])/(self.h*FOIL[i])),i,float((self.x0+xi+dx)*self.h),
                              float((self.y0+yi+dy)*self.h)))
        return dict(foil_W=layer_w,barrels_W=via_w,loss_W=via_w+sum(layer_w),max_face=max(peaks))
