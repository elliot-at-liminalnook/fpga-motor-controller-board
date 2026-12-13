"""Share fixed-copper clearance calculations within the RevB control corridor.

Every new signal in this window is in the low-voltage domain and has the
same spacing rule. A cell may therefore be available to everyone, available
only to its own net, or blocked. KiCad remains the independent checker.
"""
import numpy as np
from layout import TOP,BOT,MID,P2,G1,G4
from design import F,G,V,A
from spacing import HOT,CABLE


def bounds(shape):
    if shape[0]=='rect':
        return shape[1:5]
    if shape[0]=='circle':
        _,x,y,r=shape
        return x-r,y-r,x+r,y+r
    _,x,y,u,v,r=shape
    return min(x,u)-r,min(y,v)-r,max(x,u)+r,max(y,v)+r


def distance(x,y,shape):
    if shape[0]=='rect':
        x0,y0,x1,y1=shape[1:5]
        return np.hypot(np.maximum(np.maximum(x0-x,x-x1),0),np.maximum(np.maximum(y0-y,y-y1),0))
    if shape[0]=='circle':
        return np.hypot(x-shape[1],y-shape[2])-shape[3]
    _,ax,ay,bx,by,r=shape
    dx,dy=bx-ax,by-ay
    l2=dx*dx+dy*dy
    f=np.clip(((x-ax)*dx+(y-ay)*dy)/l2,0,1) if l2 else 0.
    return np.hypot(x-(ax+f*dx),y-(ay+f*dy))-r


def cover(a,mask,n):
    np.copyto(a,np.where((a==0)|(a==n),n,-1).astype(a.dtype),where=mask)


def sample(g,shape,reach):
    x0,y0,x1,y1=bounds(shape)
    i,j=g.cell(x0-reach,y0-reach)
    m,n=g.cell(x1+reach,y1+reach)
    i,j,m,n=max(i,0),max(j,0),min(m,g.nx-1),min(n,g.ny-1)
    if m>=i and n>=j:
        s=np.s_[j:n+1,i:m+1]
        yield s,distance(g.xs[i:m+1][None,:],g.ys[j:n+1,None],shape)


class Mask:
    def __init__(self,restrictions=None):
        self.codes={}
        self.baked={}
        self.restrict=restrictions

    def build(self,neg,w):
        g=neg.g
        assert not neg.area
        t=np.zeros((len(neg.layers),g.ny,g.nx),np.int16)
        v=np.zeros((g.ny,g.nx),np.int16)
        names={layer:k for k,layer in enumerate(neg.layers)}
        for layers,net,shape,kind,value in neg.shapes:
            gap=neg.gap('LV_TEST',kind,value)
            reach=max(neg.hole_gap,gap)+max(w,neg.via)/2+neg.slack+2*g.pitch
            for s,d in sample(g,shape,reach):
                owner=self.codes.setdefault(net,len(self.codes)+1) if net else -1
                if shape[0]=='rect':
                    v[s][d<.15]=-1
                track=gap+w/2+neg.slack
                via=gap+neg.via/2
                if kind=='hole':
                    via=max(via,neg.hole_gap+neg.drill/2)
                cover(v[s],d<via+neg.slack,owner)
                block=d<track
                for layer in layers:
                    if layer in names:
                        cover(t[names[layer]][s],block,owner)
        # All signals share the same obstacle zones, including barriers. Clip
        # before computing fields so off-board power regions cost no memory.
        import negotiate
        zones=negotiate.bl.reserved_areas(neg.full_board,g.free_nets,g.plane_layers)
        self.zones=set()
        margin=max(neg.gap('LV_TEST',kind,val) for kind,val in neg.groups)
        for layers,n,pts in zones:
            self.zones.add(n)
            x,y=zip(*pts)
            dummy=('rect',min(x),min(y),max(x),max(y))
            for s,_ in sample(g,dummy,margin+neg.via):
                d=g._zone_distance(g.X[s],g.Y[s],pts)
                for layer in layers:
                    if layer in names:
                        t[names[layer]][s][d<margin+w/2+neg.slack]=-1
                v[s][d<margin+neg.via/2+neg.slack]=-1
        for x,y,xx,yy in g.blocks:
            stop=(g.X>=x)&(g.X<=xx)&(g.Y>=y)&(g.Y<=yy)
            t[:,stop]=-1
            v[stop]=-1
        assert g.xs[0]>5 and g.ys[0]>5 and g.xs[-1]<g.edges[2]-5 and g.ys[-1]<g.edges[3]-5
        t[:,neg.to_edge<neg.edge_clearance+w/2+neg.slack+neg.pitch]=-1
        v[neg.to_edge<neg.edge_clearance+neg.via/2+neg.slack+neg.pitch]=-1
        if self.restrict is not None:
            self.restrict(neg,w,t,v)
        return t,v

    def __call__(self,neg,net):
        w=neg.w(net)
        assert neg.side(net)=='other',net
        if w not in self.baked:
            self.baked[w]=self.build(neg,w)
        assert net and net not in self.zones
        t,v=self.baked[w]
        n=self.codes.get(net,0)
        return (t==0)|(t==n),(v==0)|(v==n)
