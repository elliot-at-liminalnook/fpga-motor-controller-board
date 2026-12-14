"""Reduce a real driven route and one neighboring branched route to coupled lines.

The field slice uses the same stack assumptions as microstrip.py. Capacitance
is the Maxwell matrix, hence the negative off-diagonal. A mutual capacitor in
SPICE is positive. A pair with both arrows right has positive mutual inductance.
"""
from collections import Counter,defaultdict
from dataclasses import dataclass
import math
import numpy as np
import shapely as sh
from scipy.constants import c

from metal import Cache,LAYERS,Z
from microstrip import grid,capacitance,Strip

DATA='AU_SD'
SENSOR='AU_TEMP'
LEAD='AU_DOUT'
NAMES={DATA:{'R121.2':'tx','J2501.10':'rx'},
       SENSOR:{'TH101.1':'sensor','R1406.2':'pull','C1403.1':'filter','U1401.5':'hot',
               'U1401.6':'openwire','R1920.1':'adc'},
       LEAD:{'U105.6':'dout','R121.1':'src'}}
MAX_GAP=1.8


@dataclass(frozen=True)
class LC:
    # nH/mm, pF/mm
    l:float
    c:float
    lm:float=0.
    cm:float=0.

    def __post_init__(self):
        if not self.l>self.lm>=0. or not self.c>self.cm>=0.:
            raise ValueError('Non-passive cross section')

    def line(self,mode=0):
        ll=self.l+mode*self.lm
        cc=self.c-mode*self.cm
        return math.sqrt(ll/cc*1000.),math.sqrt(ll*cc*1000.) # ohms, ps/mm


def modes(gap_mm,step=2.5,boundary=2600.):
    """Even and odd half-models. Symmetry plane is open or grounded."""
    gap=gap_mm*1000.
    if gap<=20.:
        raise ValueError('Mask coats overlap')
    x=grid([-gap/2.,-10.,0.,160.,170.,160.+boundary],step)
    y=grid([0.,100.,110.,135.,145.,135.+boundary],step)
    X,Y=np.meshgrid(x,y)
    bc=np.full(X.shape,np.nan)
    bc[0,:]=bc[-1,:]=bc[:,-1]=0.
    bc[(X>=0.)&(X<=160.)&(Y>=100.)&(Y<=135.)]=1.
    u,v=np.meshgrid((x[1:]+x[:-1])*.5,(y[1:]+y[:-1])*.5)
    film=(v<110.)|((u>-10.)&(u<170.)&(v<145.))
    er=np.where(v<100.,4.3,np.where(film,3.6,1.))
    def solve():
        ca=capacitance(x,y,np.ones_like(er),bc)
        return 1.e6/(c*c*ca),capacitance(x,y,er,bc)*1.e9
    le,ce=solve()
    bc[:,0]=0.
    lo,co=solve()
    return LC((le+lo)/2.,(ce+co)/2.,(le-lo)/2.,(co-ce)/2.)


def isolated(layer,width,step=2.5):
    if layer in (0,5):
        _,cp,ca,_,_=Strip(width*1000.).evaluate(step=step)
        return LC(1.e18/(c*c*ca),cp*.001)
    if layer!=3:
        raise ValueError('Check return stack')
    # Approximate In3 by a uniform strip between ideal AC references.
    w=width*1000.
    x=grid([-2600.,0.,w,w+2600.],step)
    y=grid([0.,390.,425.,825.],step)
    X,Y=np.meshgrid(x,y)
    bc=np.full(X.shape,np.nan)
    bc[0,:]=bc[-1,:]=bc[:,0]=bc[:,-1]=0.
    bc[(X>=0.)&(X<=w)&(Y>=390.)&(Y<=425.)]=1.
    ca=capacitance(x,y,np.ones((len(y)-1,len(x)-1)),bc)
    return LC(1.e6/(c*c*ca),ca*4.3e9)


@dataclass(frozen=True)
class Parallel:
    victim:int
    data:int
    layer:int
    gap:float
    start_v:float
    start_d:float
    length:float
    same:bool


def spans(victim,data,limit=MAX_GAP):
    for i,(layer,w,x,y,u,z) in enumerate(victim):
        length=math.hypot(u-x,z-y)
        tx,ty=(u-x)/length,(z-y)/length
        for j,(ll,ww,xx,yy,uu,zz) in enumerate(data):
            if ll!=layer or abs((uu-xx)*ty-(zz-yy)*tx)>1.e-6:
                continue
            gap=abs((xx-x)*ty-(yy-y)*tx)-.5*(w+ww)
            if gap>limit:
                continue
            a=(xx-x)*tx+(yy-y)*ty
            b=(uu-x)*tx+(zz-y)*ty
            lo=max(min(a,b),0.)
            hi=min(max(a,b),length)
            if hi>lo+.01:
                if (w,ww)!=(.16,.16) or layer not in (0,5) or gap<=0.:
                    raise ValueError('Pair requires a different field model')
                yield Parallel(i,j,layer,round(gap,9),lo,lo-a if b>a else a-hi,hi-lo,b>a)


def point(track,offset):
    _,_,x,y,u,v=track
    length=math.hypot(u-x,v-y)
    if not -1.e-6<=offset<=length+1.e-6:
        raise ValueError('Point off route')
    return x+offset*(u-x)/length,y+offset*(v-y)/length


def route(metal,aliases):
    if set(metal.pads)!=set(aliases):
        raise ValueError('Unexpected terminal '+metal.net)
    vertices={(l,x,y) for l,w,x1,y1,x2,y2 in metal.tracks for x,y in [(x1,y1),(x2,y2)]}
    label={}
    for n,(l,x,y) in enumerate(sorted(vertices)):
        touches=[aliases[p] for p,g in metal.pads.items() if l==0 and g.covers(sh.Point(x,y))]
        if len(touches)>1:
            raise ValueError('More than one terminal')
        label[l,x,y]=touches[0] if touches else metal.net.lower()+str(n)
    links=[]
    for x,y,drill,pad,flashes in metal.barrels:
        layers=sorted(l for l in flashes if (l,x,y) in vertices)
        if len(layers)!=2 or pad:
            raise ValueError('Unexpected via')
        a,b=layers
        links.append((label[a,x,y],label[b,x,y],float(Z[b]-Z[a]),drill))
    edges=[(label[l,x,y],label[l,u,v]) for l,w,x,y,u,v in metal.tracks]
    # Traversal must visit every segment and intended pad. No inferred
    # short through an omitted drill or a missing connector terminal.
    graph=defaultdict(set)
    for a,b in [*edges,*[(a,b) for a,b,*_ in links]]:
        if a==b:
            raise ValueError('Segment wholly within a pad')
        graph[a].add(b)
        graph[b].add(a)
    seen=set()
    pending=[next(iter(aliases.values()))]
    while pending:
        k=pending.pop()
        if k not in seen:
            seen.add(k)
            pending.extend(graph[k]-seen)
    if seen!=set(label.values()) or not set(aliases.values())<=seen or len(seen)!=len(edges)+len(links)+1:
        raise ValueError('Unexpected disconnected or cyclic line '+metal.net)
    return edges,links


class Paths:
    def __init__(self,cache=None):
        self.cache=cache or Cache()
        self.metals={k:self.cache.read(k) for k in NAMES}
        self.arcs={k:route(m,NAMES[k]) for k,m in self.metals.items()}
        self.near=list(spans(self.metals[SENSOR].tracks,self.metals[DATA].tracks))
        self.cuts=defaultdict(list)
        for i,g in enumerate(self.near):
            self.cuts[SENSOR,g.victim].append((g.start_v,g.length,i))
            self.cuts[DATA,g.data].append((g.start_d,g.length,i))
        self.lengths={k:sum(math.dist(t[2:4],t[4:]) for t in m.tracks) for k,m in self.metals.items()}
        self.single={(l,w) for m in self.metals.values() for l,w,*_ in m.tracks}

    def coverage(self):
        gnd=self.cache.read('GND')
        for n,g in enumerate(self.near):
            count=math.ceil(g.length/.05)
            d=(np.arange(count)+.5)*g.length/count
            def points(net,i,offset,t):
                track=self.metals[net].tracks[i]
                return np.asarray([point(track,offset+s) for s in t])
            v=points(SENSOR,g.victim,g.start_v,d)
            a=points(DATA,g.data,g.start_d,d if g.same else d[::-1])
            if not np.allclose(np.linalg.norm(v-a,axis=1),.16+g.gap):
                raise ValueError('Offset mismatch')
            mid=.5*(v+a)
            reference=gnd.layers[4 if g.layer==5 else 1]
            pct=lambda plane,t:round(100.*sh.contains_xy(plane,*t.T).mean(),5)
            yield dict(index=n,layer=LAYERS[g.layer],gap_mm=g.gap,length_mm=g.length,
                       x_mm=v[0,0],y_mm=v[0,1],x_end_mm=v[-1,0],y_end_mm=v[-1,1],samples=count,
                       victim_reference_pct=pct(reference,v),data_reference_pct=pct(reference,a),
                       mid_reference_pct=pct(reference,mid),mid_top_ground_pct=pct(gnd.layers[g.layer],mid))

    def netlist(self,sections,pairs,pitch,*,loss=1.,via=1.,inner=1.,disable=False):
        """One symmetric pi per cell. Resistive and via terms are assumptions."""
        output=[]
        pieces=defaultdict(list)
        lengths=Counter()
        total=0
        def arm(a,b,r,ll,cp):
            nonlocal total
            total+=1
            tag=str(total)
            output.extend([f'rr{tag} {a} mid{tag} {r:.11g}',f'll{tag} mid{tag} {b} {ll:.11g}n',
                           f'cl{tag} {a} 0 {cp/2:.11g}p',f'cr{tag} {b} 0 {cp/2:.11g}p'])
            return a,b,'ll'+tag
        for name,m in self.metals.items():
            edges,links=self.arcs[name]
            for x,y,d,drill in links:
                span=d/1.565
                arm(x,y,.002*span*loss,.9*span*via,.25*span)
            for i,(layer,w,*xy) in enumerate(m.tracks):
                x,y=edges[i]
                tool=sections[layer,w]
                length=math.dist(xy[:2],xy[2:])
                blocks=[]
                off=0.
                for start,size,key in sorted(self.cuts[name,i]):
                    if start<off-1.e-6 or start+size>length+1.e-6:
                        raise ValueError('Overlapping parallel sections')
                    if start>off+1.e-7:
                        blocks.append((start-off,None))
                    blocks.append((size,key))
                    off=start+size
                if length>off+1.e-7:
                    blocks.append((length-off,None))
                steps=[(size/count,k) for size,k in blocks for count in [math.ceil(size/pitch)] for j in range(count)]
                for j,(d,key) in enumerate(steps):
                    nxt=y if j+1==len(steps) else 'seg'+str(total+1)
                    section=tool if key is None else pairs[self.near[key].gap]
                    cm=0. if disable else section.cm
                    # Use 22 nΩ m as the warm-copper reference.
                    resistance=22.e-6*d/(.035*w)*loss
                    inductance=section.l*d*(inner if layer==3 else 1.)
                    left,right,inductor=arm(x,nxt,resistance,inductance,d*(section.c-cm))
                    if key is not None:
                        pieces[name,key].append((left,right,inductor,d))
                    lengths[name]+=d
                    x=nxt
        for k,length in self.lengths.items():
            if abs(lengths[k]-length)>1.e-5:
                raise ValueError('Route length drift')
        if not disable:
            ix=0
            for key,g in enumerate(self.near):
                mode=pairs[g.gap]
                branch=pieces[DATA,key][::1 if g.same else -1]
                for (a,b,l1,dt),(u,v,l2,d) in zip(pieces[SENSOR,key],branch,strict=True):
                    if not math.isclose(d,dt):
                        raise ValueError('Mutual segments differ')
                    if not g.same:
                        u,v=v,u
                    ix+=1
                    coeff=(1. if g.same else -1.)*mode.lm/mode.l
                    output.extend([f'km{ix} {l1} {l2} {coeff:.12g}',
                                   f'cm{ix}a {a} {u} {mode.cm*d/2.:.12g}p',
                                   f'cm{ix}b {b} {v} {mode.cm*d/2.:.12g}p'])
        return output
