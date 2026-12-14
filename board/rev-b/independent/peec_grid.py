"""Independent square-cell mesh. Distances mm, currents A and resistance mΩ.

The power loop current is impressed through both FETs. The return divides
among six capacitors and the series damper. Other device paths are open.
No resistance, triangulation, current field or inductance from fields/ is
used to construct the solution. The shared inputs are filled polygons,
pad identities, operating point, aperture and package assumptions.
"""
from pathlib import Path
from zipfile import ZipFile
import json
import math
import numpy as np
import shapely as s
from scipy import sparse
from scipy.sparse.csgraph import connected_components
from scipy.sparse.linalg import splu

N=7
Z=np.array([0.,.135,.570,.995,1.430,1.565])
RHO=.0172*(1+.0039*80.)
T=.035
WALL=.025
PORTS=['DC0','DC1','DC2','DC3','BK','BK2','DAMP']
# Manufacturer-simulated C(V) curve samples and assumed series losses used by both models.
CAP_NF=np.array([507.015707]*4+[1.e5,1.e5,35.04])
ESR=np.array([5.]*4+[22.,22.,352.])
PADS={
    'LINK':'C105.1 C106.1 C107.1 C108.1 C109.1 C110.1 R106.1 R103.1 Q101.9',
    'GND':'C105.2 C106.2 C107.2 C108.2 C109.2 C110.2 C111.2 C104.2 C116.2 U102.8 C103.2 Q102.2',
    'AU_SW':'C102.2 R105.1 C112.2 U101.8 C101.2 Q101.2 Q102.9',
    'AU_DAMP':'C111.1 R106.2',
    'AU_SNH':'C102.1 R103.2','AU_SNL':'C104.1 R105.2',
    'AU_FLOAT':'C112.1 U101.5','AU_ONH':'U101.4 R107.1',
    'AU_GH':'R107.2 R108.2 U101.7 C101.1 Q101.1','AU_OFFH':'U101.6 R108.1',
    'DRV15':'C116.1 U102.5','AU_ONL':'U102.4 R110.1',
    'AU_GL':'R110.2 R111.2 U102.7 C103.1 Q102.1','AU_OFFL':'U102.6 R111.1'}
ACTIVE=['LINK','GND','AU_SW','AU_DAMP']
COMPONENTS=[(f'C{i}.2',f'C{i}.1',np.eye(N)[i-105]) for i in range(105,112)]
COMPONENTS+=[('R106.2','R106.1',np.eye(N)[-1]),
             ('Q101.9','Q101.2',np.ones(N)),('Q102.9','Q102.2',np.ones(N))]


def members(key):
    if key in ('Q101.2','Q102.2'):
        return [key[:-1]+str(pin) for pin in range(2,9)]
    return [key]


def loads():
    amps={key:np.zeros(N) for names in PADS.values() for key in names.split()}
    for a,b,j in COMPONENTS:
        amps[a]-=j
        amps[b]+=j
    for names in PADS.values():
        assert not sum(amps[name] for name in names.split()).any()
    return amps


def laplace(n,a,b,g):
    """Factor the positive grounded operator, with one gauge per connected component."""
    y=sparse.coo_matrix((g,(a,b)),shape=(n,n)).tocsr()
    y=y+y.T
    count,part=connected_components(y,directed=False)
    mask=np.ones(n,dtype=bool)
    mask[np.unique(part,return_index=True)[1]]=False
    l=sparse.diags(np.asarray(y.sum(axis=1)).ravel())-y
    sub=l.tocsr()[mask][:,mask].tocsc()
    fac=splu(sub,permc_spec='MMD_AT_PLUS_A',diag_pivot_thresh=0.) if sub.shape[0] else None

    def solve(d):
        v=np.zeros_like(d)
        if fac is not None:
            if np.iscomplexobj(d):
                v[mask]=fac.solve(d[mask].real)+1j*fac.solve(d[mask].imag)
            else:
                v[mask]=fac.solve(d[mask])
        return v
    return solve,count,part


def deposit(dest,xy,values):
    """Bilinear scatter of integrated current moments. Positions in grid-cell units."""
    i=np.floor(xy).astype(int)
    f=xy-i
    if not (np.all(i>=0) and np.all(i[:,0]+1<dest.shape[2]) and np.all(i[:,1]+1<dest.shape[1])):
        raise ValueError('Missing projection rim')
    for u in (0,1):
        for v in (0,1):
            w=(f[:,0] if u else 1.-f[:,0])*(f[:,1] if v else 1.-f[:,1])
            np.add.at(dest,(slice(None),i[:,1]+v,i[:,0]+u),values.T*w)


class Grid:
    def __init__(self,source,case,h,offset=(0.,0.)):
        self.h=h
        self.data=case
        self.z=list(Z)+[-case['height'],-case['bulk_height']]
        self.r=[0.]*6+[case['radius'],2*case['radius']]
        self.parts={}
        self.pins={}
        self.posts=[]
        self.bound=np.array(case['window'])
        self.xy0=np.floor(self.bound[:2])-h*3.+h*np.array(offset)
        nx,ny=np.ceil((self.bound[2:]-self.xy0)/h+4.).astype(int)
        self.shape=(ny,nx)
        self.x=self.xy0[0]+h*np.arange(nx)
        self.y=self.xy0[1]+h*np.arange(ny)
        self.field=np.zeros((N,2,len(self.z),ny,nx))
        self.res=np.zeros((N,N))
        self.loops=[]
        self.info={}
        self.inject=loads()
        self.fallback=[]
        with ZipFile(source) as z:
            meta=json.loads(z.read('manifest.json'))
            if meta['sha256']!=case['pcb'] or meta['format']!=2:
                raise ValueError('Stale or unsupported filled metal')
            t=np.array([float(layer[2]) for layer in meta['stack']])
            np.testing.assert_allclose(t[::2],T,atol=1.e-9,rtol=0.)
            np.testing.assert_allclose(np.cumsum(np.r_[0.,t[1::2]+T]),Z,atol=1.e-9,rtol=0.)
            data={m['net']:m for m in meta['nets']}
            for name in PADS:
                self.network(z,data[name])
        self.devices()
        self.check()

    def address(self,layer,axis,x,y):
        return np.ravel_multi_index((axis,layer,y,x),self.field.shape[1:])

    def lines(self,layer,a,b,current):
        # Direct midpoint integration, at least three panels per grid pitch.
        vec=b-a
        unit=(a-self.xy0)/self.h
        count=1+np.ceil(np.linalg.norm(vec,axis=1)*3./self.h).astype(int)
        index=np.repeat(np.arange(len(a)),count)
        f=(np.arange(len(index))-np.repeat(np.cumsum(count)-count,count)+.5)/count[index]
        sample=unit[index]+(f/self.h)[:,None]*vec[index]
        for j in range(2):
            shift=np.zeros(2)
            shift[j]=.5
            val=(current*(vec[:,j]/count)[:,None])[index]
            deposit(self.field[:,j,layer],sample-shift,val)

    def post(self,point,start,end,radius,amps):
        if abs(end-start)>1.e-12 and np.max(abs(amps))>1.e-12:
            self.posts.append([*point,start,end,radius,*amps])

    def network(self,z,m):
        name=m['net']
        def polygon(k):
            return s.from_wkb(z.read(f"{m['id']}/{k}.wkb"))
        def raster(g):
            mask=np.zeros(self.shape,bool)
            if g.is_empty:
                return mask
            a,b,c,d=g.bounds
            i,j=np.searchsorted(self.x,[a-1.e-8,c+1.e-8])
            k,l=np.searchsorted(self.y,[b-1.e-8,d+1.e-8])
            s.prepare(g)
            mask[k:l,i:j]=s.intersects_xy(g,self.x[None,i:j],self.y[k:l,None])
            return mask
        region=s.box(*self.bound)
        geos=[s.intersection(region,polygon(i)) for i in range(6)]
        occ=np.stack([raster(g) for g in geos])
        tags=np.full(occ.shape,-1,dtype=np.int32)
        xy=[]
        shared=[]
        labels=[]
        ports=[]
        names=PADS[name].split()
        for key in names:
            for pad in members(key):
                if pad not in m['pads']:
                    raise ValueError(f'{pad} absent on {name}')
                land=polygon(pad)
                mask=occ[0]&raster(land)
                c=np.array(land.centroid.coords[0])
                self.pins[pad]=c
                if not mask.any():
                    if np.any(self.inject[key]):
                        raise ValueError('Lost active terminal '+pad)
                    self.fallback.append('unresolved floating contact '+pad)
                    continue
                if (tags[0,mask]!=-1).any():
                    raise ValueError('Overlapping lands '+pad)
                tags[0,mask]=len(xy)
                xy.append(c)
                shared.append(names.index(key))
                labels.append(pad)
        for x,y,d,ref,flash in m['barrels']:
            if min(x-self.bound[0],y-self.bound[1],self.bound[2]-x,self.bound[3]-y)<=d/2+.02:
                continue
            # Represent the barrel by its actual 25 µm annular conductor.
            # Surface nodes touching the round hole share its rim potential.
            r=.5*d+.69*self.h
            i,j=np.searchsorted(self.x,[x-r,x+r])
            k,l=np.searchsorted(self.y,[y-r,y+r])
            dist=np.hypot(self.x[None,i:j]-x,self.y[k:l,None]-y)
            vid=[]
            for level in sorted(flash):
                area=occ[level,k:l,i:j]
                sub=tags[level,k:l,i:j]
                mask=area&(dist<=r)
                if not mask.any():
                    raise ValueError(f'Lost via contact at {name} {x},{y} layer {level}')
                if (sub[mask]!=-1).any():
                    raise ValueError(f'Overlapping via contacts at {name} {x},{y}')
                tag=len(xy)
                sub[mask]=tag
                xy.append((x,y))
                shared.append(len(names)+tag)
                labels.append(None)
                vid.append((tag,level))
            for (v,l1),(w,l2) in zip(vid,vid[1:]):
                ports.append((v,w,l1,l2,d))
        # Face currents use only metal connected across the whole centerline.
        u,v,idx=[],[],[]
        for axis in range(2):
            sl=(slice(None),slice(None),slice(None,-1)) if axis==0 else (slice(None),slice(None,-1),slice(None))
            for k,g in enumerate(geos):
                y,x=np.nonzero((occ&np.roll(occ,-1,axis=2-axis))[sl][k])
                if not len(x):
                    continue
                have=s.intersects_xy(g,self.x[x]+(.5*self.h if axis==0 else 0.),
                                      self.y[y]+(.5*self.h if axis==1 else 0.))
                x,y=x[have],y[have]
                a=np.ravel_multi_index((k,y,x),occ.shape)
                b=a+(1 if axis==0 else self.shape[1])
                ia=tags.ravel()[a]
                ib=tags.ravel()[b]
                keep=(ia!=ib)|(ia<0)
                u.append(a[keep])
                v.append(b[keep])
                idx.append(self.address(k,axis,x[keep],y[keep]))
        if not u:
            if name in ACTIVE:
                raise ValueError('No conducting faces on '+name)
            return
        a,b,index=map(np.concatenate,(u,v,idx))
        ta,tb=tags.ravel()[a],tags.ravel()[b]
        free=(ta<0)&(tb<0)
        self.loops.append((a[free],b[free],index[free]))
        summary=self.info[name]=dict(faces=int(len(a)),eddies=int(free.sum()),via_sections=len(ports))
        if name not in ACTIVE:
            return
        # Compress common terminals while remembering individual contact reactions.
        nt=len(names)
        ncode=np.full(occ.size,-1,dtype=np.int64)
        keys=np.flatnonzero(occ)
        ncode[keys]=np.arange(len(keys))+nt+len(shared)
        hit=tags.ravel()>=0
        ncode[hit]=np.array(shared)[tags.ravel()[hit]]
        i=ncode[a]
        j=ncode[b]
        r=np.full(len(i),RHO/T)
        if ports:
            i=np.r_[i,[shared[p[0]] for p in ports]]
            j=np.r_[j,[shared[p[1]] for p in ports]]
            r=np.r_[r,[RHO*(Z[l2]-Z[l1])/(np.pi*WALL*(d-WALL)) for _,_,l1,l2,d in ports]]
        if min(i.min(),j.min())<0:
            raise ValueError('Unassigned node')
        nodes=int(max(i.max(),j.max()))+1
        inj=np.zeros((nodes,N))
        inj[:nt]=np.stack([self.inject[k] for k in names])
        solve,components,part=laplace(nodes,i,j,1./r)
        for k in np.unique(part[:nt]):
            if np.any(inj[:nt][part[:nt]==k].sum(axis=0)):
                raise ValueError(f'Disconnected {name} ports '+str([p for p,t in zip(names,part) if t==k]))
        v=solve(inj)
        flow=(v[i]-v[j])/r[:,None]
        dc=inj.T@v
        np.testing.assert_allclose(dc,(flow.T*r)@flow,rtol=1.e-7,atol=1.e-9)
        err=inj.copy()
        np.add.at(err,i,-flow)
        np.add.at(err,j,flow)
        summary['kcl_A']=float(abs(err).max())
        assert summary['kcl_A']<1.e-8
        summary['dc0_mohm']=float(dc[0,0])
        self.res+=dc
        reaction=np.zeros((len(xy),N))
        film=flow[:len(a)]
        for endpoints,hits,direction in [(a,ta,1.),(b,tb,-1.)]:
            choose=hits>=0
            loc=hits[choose]
            level,y,x=np.unravel_index(endpoints[choose],occ.shape)
            j=film[choose]*direction
            np.add.at(reaction,loc,j)
            for layer in np.unique(level):
                own=level==layer
                self.lines(int(layer),np.asarray(xy)[loc[own]],np.c_[self.x[x[own]],self.y[y[own]]],j[own])
        for pad,q in zip(labels,reaction):
            if pad:
                self.parts[pad]=q
        for amps,(ii,jj,l1,l2,d) in zip(flow[len(a):],ports):
            self.post(xy[ii],Z[l1],Z[l2],d/2.,amps)
        row=self.field.reshape(N,-1)
        np.add.at(row,(slice(None),index),film.T*self.h)

    def devices(self):
        for a,b,amps in COMPONENTS:
            top=7 if a in ['C109.2','C110.2'] else 6
            back=members(b)
            start=self.pins[a]
            finish=np.array([self.pins[k] for k in back])
            q=np.array([self.parts[k] for k in back])
            np.testing.assert_allclose(self.parts[a],-amps,atol=1.e-8)
            np.testing.assert_allclose(q.sum(axis=0),amps,atol=1.e-8)
            self.post(start,0.,self.z[top],self.r[top],amps)
            self.lines(top,np.tile(start,(len(back),1)),finish,q)
            for end,row in zip(finish,q):
                self.post(end,self.z[top],0.,min(self.r[top],.33) if a.startswith('Q') else self.r[top],row)

    def check(self):
        p=np.array(self.posts)
        residue=np.c_[self.field.sum(axis=(2,3,4)),(p[:,3]-p[:,2])@p[:,5:]]
        self.closure=float(abs(residue).max())
        assert self.closure<1.e-6,residue
        assert np.min(np.linalg.eigvalsh(self.res))>0.
