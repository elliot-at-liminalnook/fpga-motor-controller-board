"""Current basis for a two-switch leg, local capacitors and both RC dampers.

Use positive current from high drain, through both switches, to the lower
source and back through one capacitor. Each device snubber basis traverses
that switch and returns through its capacitor and resistor. The external
load current does not change within these incremental paths.
"""
from collections import defaultdict
from dataclasses import dataclass
from functools import lru_cache
import math
import time

import numpy as np
import shapely as s

from loads import model,ref
from metal import Cache,LEGS,Metal,Z
from sheets import Network,Process
from magnetics import Grid,Windings


@dataclass
class Device:
    key:str
    first:str
    second:tuple
    direction:np.ndarray
    kind:str
    gate:tuple|None=None


class Circuit:
    def __init__(self,leg,*,bulk=False,extras=True,gates=False,bypass='CG',gate_caps=None):
        assert leg in (*LEGS,'D1','D2')
        self.leg=leg
        phase=leg in LEGS
        caps=['DC0','DC1','DC2','DC3'] if phase else ['CBUS','CHF']
        bulk_caps=(['BK','BK2'] if phase else ['CL']) if bulk else []
        self.names=caps+bulk_caps+(['DAMP','SNH','SNL'] if phase and extras else [])
        power=set(self.names)
        if gates:
            self.names+=([t+s for s in 'HL' for t in ['ON','OFF','CL']] if phase else ['ON','OFF'])
        if gate_caps:
            assert gates and phase and gate_caps in ('GS','GX')
            self.names+=['GXH','GXL']
        self.devices=[]
        self.ports=defaultdict(dict)
        self.current=defaultdict(dict)
        self.count=len(self.names)
        self.basis=dict(zip(self.names,np.eye(self.count)))
        def terminal(key,pins,vec):
            node=tuple(ref(key,k) for k in pins)
            net=model().parts[key].net(pins[0])
            assert all(model().parts[key].net(k)==net for k in pins)
            old=self.ports[net].setdefault(node[0],list(node))
            assert old==list(node)
            prior=self.current[net].get(node[0],np.zeros(self.count))
            self.current[net][node[0]]=prior+vec
            return node

        def add(tag,pins,other,q,kind,gate=None):
            key=leg+'.'+tag
            first,=terminal(key,[pins],-q)
            end=terminal(key,other,q if gate is None else q+gate)
            control=None
            if gate is not None:
                g,=terminal(key,[1],-gate)
                control=(g,gate)
            self.devices.append(Device(key,first,end,q,kind,control))
        for name in caps+bulk_caps:
            add(name,2,[1],self.basis[name],'bulk' if name in bulk_caps else 'ceramic')
        for name in ('DAMP','SNH','SNL'):
            if name in self.names:
                resistor,cap=('RDC','CDC') if name=='DAMP' else (name,'SC'+name[-1])
                add(cap,2,[1],self.basis[name],'ceramic')
                add(resistor,2,[1],self.basis[name],'resistor')
        drives={}
        if gates and phase:
            assert bypass in ('CG','CB')
            for s in 'HL':
                on,off,cl=[self.basis[t+s] for t in ('ON','OFF','CL')]
                add(bypass+s,2,[1],on,'ceramic')
                add('DRV'+s,5,[4],on,'driver')
                add('ON'+s,1,[2],on,'resistor')
                add('DRV'+s,8,[6],off,'driver')
                add('OFF'+s,1,[2],off,'resistor')
                add('DRV'+s,8,[7],cl,'driver')
                drives['Q'+s]=on+off+cl
                if gate_caps:
                    # For a trial, use the existing 10k pad positions as
                    # an estimate of available geometry near the gate.
                    current=self.basis['GX'+s]
                    add(gate_caps+s,2,[1],current,'ceramic')
                    drives['Q'+s]+=current
        elif gates:
            on,off=[self.basis[t] for t in ('ON','OFF')]
            add('CDRV' if bypass=='CG' else 'CR',2,[1],on,'ceramic')
            add('DRV',6,[7],on,'driver')
            add('DRV',3,[7],off,'driver')
            add('RG',1,[2],on+off,'resistor')
            drives['Q']=on+off
        for tag,skip in [(('QH' if phase else 'CLAMP'),'SNL'),(('QL' if phase else 'Q'),'SNH')]:
            currents=np.array([float(n in power and n!=skip) for n in self.names])
            add(tag,9,list(range(2,9)),currents,'fet',drives.get(tag))
        for net,loads in self.current.items():
            assert np.max(abs(sum(loads.values())))<1.e-12,net


@lru_cache(None)
def metal(net):
    return Cache().read(net)


def window(circuit,margin,pitch,read=metal):
    """Crop about the extents of all contacted pads. Reserve a deposition rim."""
    extents=np.array([read(n).pads[p].bounds for n,a in circuit.ports.items()
                      for ps in a.values() for p in ps])
    lo=extents[:,:2].min(axis=0)-margin
    hi=extents[:,2:].max(axis=0)+margin
    # Expand the physical window to miss all conducted barrels. A cut
    # tangent to a drill leaves a zero-width neck. Keep the same metal
    # for every projection pitch and reserve an integer-mm field rim.
    left=np.floor(lo)
    right=np.ceil(hi)
    holes=np.array([v[:3] for n in circuit.ports for v in read(n).barrels])
    if len(holes):
        for k in range(100):
            xy=holes[:,:2]
            r=holes[:,2:3]*.5+.046
            keep=np.all((xy>left-r)&(xy<right+r),axis=1)
            if not keep.any():
                break
            a=np.minimum(left,(xy-r)[keep].min(axis=0))
            b=np.maximum(right,(xy+r)[keep].max(axis=0))
            if np.array_equal(a,left) and np.array_equal(b,right):
                break
            left,right=a,b
        else:
            raise ValueError('could not find an outer window clear of holes')
    a,b=np.floor(left)
    x,y=np.ceil(right)
    rim=3*pitch
    return (*left,*right),Grid(a-rim,b-rim,x+rim,y+rim,pitch)


def crop(m,limits):
    outline=s.box(*limits)
    # Only a hole whose entire wall survives has a closed contact ring.
    # An incomplete barrel at the edge contributes no vertical current.
    a,b,x,y=limits
    barrel=[p for p in m.barrels
            if min(p[0]-a,x-p[0],p[1]-b,y-p[1])>p[2]/2+.02]
    def clip(g):
        area=s.intersection(g,outline)
        if area.geom_type=='GeometryCollection':
            area=s.union_all([p for p in area.geoms if p.area>0])
        return area
    return Metal(m.net,[clip(g) for g in m.layers],barrel,m.pads)


def contact(m,p):
    c=m.pads[p].centroid
    return np.array([c.x,c.y])


class Currents:
    """Deposit the sheet, hole and contact contributions of multiple circuits."""
    def __init__(self,circuit,limits,grid,read=metal,observer=None):
        self.observer=observer
        self.circuit=circuit
        self.limits=limits
        self.field=Windings(grid,circuit.count)
        self.xy={}
        self.amps={}
        self.read=read
        self.resistances={}
        self.residual=0.
        self.error=0.
        self.maxhole={}

    def net(self,net,h,proc,verbose=False):
        src=self.read(net)
        m=crop(src,self.limits)
        ports=self.circuit.ports[net]
        loads=np.array(list(self.circuit.current[net].values()))
        active=np.flatnonzero(np.any(loads,axis=0))
        system=Network(m,ports,h,verbose=verbose).compile(proc)
        n=system.n
        assert list(n.index)==list(ports)
        count=self.circuit.count
        self.resistances[net]=r=np.zeros((count,count))
        sols={}
        nh=len(n.bar)
        for p in n.smt:
            self.xy[p]=contact(m,p)
            self.amps[p]=np.zeros(count)
        assert not n.posts,'all selected contacts are on the top surface'
        for k in active:
            sol=system.solve(dict(zip(ports,loads[:,k])))
            sols[k]=sol
            detail=sol.summary()
            self.error=max(self.error,detail['energy_error_W'])
            self.residual=max(self.residual,sol.residual)
            for p,v in detail['pin_A'].items():
                self.amps[p][k]=v
            r[:,k]=loads.T@sol.v[:len(ports)]
            assert math.isclose(r[k,k],sol.watts*1000.,abs_tol=1.e-8,rel_tol=1.e-8)
        assert np.allclose(r,r.T,atol=5.e-8,rtol=1.e-7)
        if nh:
            axial=np.zeros((nh,len(Z)-1,count))
            for k,sol in sols.items():
                axial[:,:,k]=sol.barrel
            for j in range(len(Z)-1):
                self.field.vertical(n.xy,Z[j],Z[j+1],axial[:,j],n.diam/2.)
            self.maxhole[net]=np.max(abs(axial),axis=(0,1))
        else:
            self.maxhole[net]=np.zeros(count)
        centers=np.array([*n.xy.reshape(-1,2),*(self.xy[p] for p in n.smt)])
        for sheet in n.sheets:
            mesh=sheet.mesh
            j=mesh.layer
            use=mesh.tag>=0
            rays=np.zeros((use.sum(),count))
            z=Z[j]
            radius=math.hypot(self.field.grid.pitch/2.9732,proc.foil/3.)
            image=self.field.plane(z,radius)
            projector=self.field.grid.weights(sheet)
            record=None
            if self.observer is not None:
                record=self.observer(sheet,projector,proc)
            for k,sol in sols.items():
                area,current=sol.fields(sheet)
                if record is not None:
                    record(current)
                data=projector@(current*proc.foil)
                image[k]+=data.T.reshape(2,*self.field.grid.shape)
                flow=sol.reactions(sheet,current)
                rays[:,k]=flow[use]
                # For a linear FE basis integration by parts is exact
                # for x and y. Free surface residuals enter this check.
                assert np.max(abs(area@current*proc.foil+flow@mesh.pts))<2.e-8
            take=np.max(abs(rays),axis=1)>1.e-13
            self.field.segments(centers[mesh.tag[use][take]],mesh.pts[use][take],
                                rays[take],z,radius)

    def devices(self,height=1.,radius=.60,bulk_height=4.,gate_position=0.):
        """Assumed paths through the packages. Each source lead carries its
        actual solution current from the drain center. These do not include
        a vendor die model or separate package lead inductances.
        """
        for element in self.circuit.devices:
            a=element.first
            pos=self.xy[a]
            if element.kind=='driver':
                # Pins VEE and OUT can participate in two separate circuits.
                rows=element.direction[None,:]
            else:
                assert np.allclose(self.amps[a],-element.direction,atol=2.e-6)
                rows=np.array([self.amps[p] for p in element.second])
                expected=element.direction if element.gate is None else element.direction+element.gate[1]
                assert np.allclose(rows.sum(axis=0),expected,atol=2.e-6)
            b=np.array([self.xy[p] for p in element.second])
            z=Z[0]-(bulk_height if element.kind=='bulk' else height)
            r=radius if element.kind!='bulk' else 2*radius
            if element.gate is not None:
                gate,amps=element.gate
                assert np.allclose(self.amps[gate],-amps,atol=2.e-6)
                g=self.xy[gate]
                # Keep the same drain-to-sources power path. Vary the gate
                # lead's assumed route to the die. No separate sense pin.
                rg=min(r,.22)
                self.field.vertical(g,Z[0],z,amps,rg)
                corner=g+gate_position*(pos-g)*np.array([1.,0.])
                self.field.segments([g,corner],[corner,pos],[amps,amps],z,rg)
            self.field.vertical(pos,Z[0],z,element.direction,r)
            self.field.segments(np.tile(pos,(len(b),1)),b,rows,z,r)
            self.field.vertical(b,z,Z[0],rows,min(r,.33) if element.kind=='fet' else r)

    def matrices(self):
        r=sum(self.resistances.values())
        xy,z=self.field.matrices()
        assert np.linalg.eigvalsh(r).min()>0.
        assert np.linalg.eigvalsh(xy+z).min()>0.
        return r,xy,z


def build(circuit,h=.15,pitch=.25,margin=8.,proc=Process(),verbose=False,read=metal,observer=None):
    tick=time.monotonic()
    selected,grid=window(circuit,margin,pitch,read)
    job=Currents(circuit,selected,grid,read,observer)
    for name in circuit.ports:
        job.net(name,h,proc,verbose=verbose)
        if verbose:
            print(name,round(time.monotonic()-tick,2),'s',flush=True)
    return job
