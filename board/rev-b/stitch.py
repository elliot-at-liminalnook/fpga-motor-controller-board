"""Place through-board ground connections at the remaining fast signal transitions."""
import argparse
import json
from pathlib import Path
from collections import defaultdict
from math import hypot,dist
import numpy as np

from design import G, OUT, V, table
from layout import Cell,k,xy
from paths import store,replay
from clock_audit import ADC,OTHER
from spacing import HOT,CABLE
from route_grid import distance,bounds

R=.25
DRILL=.22
PITCH=.05


def obstacles(pcb):
    shapes=[]
    targets=defaultdict(list)
    links=[]
    def gap(n):
        return .625 if n in HOT else 3.1 if n in CABLE else .170
    for t in pcb.GetTracks():
        n=t.GetNetname()
        if isinstance(t,k.PCB_VIA):
            x,y=xy(t.GetPosition())
            w=t.GetWidth(k.F_Cu)/2e6
            shapes.append((('circle',x,y,w),R+gap(n)))
            if n in ADC+OTHER and 74<y<168:
                targets[n].append((x,y))
            if n==G:
                links.append((x,y))
        else:
            assert t.GetClass()=='PCB_TRACK'
            shapes.append((('seg',*xy(t.GetStart()),*xy(t.GetEnd()),t.GetWidth()/2e6),R+gap(n)))
    for fp in pcb.GetFootprints():
        for pad in fp.Pads():
            if not pad.GetLayerSet().CuStack() and pad.GetDrillSize().x==0:
                continue
            bb=pad.GetBoundingBox()
            shapes.append((('rect',bb.GetLeft()/1e6,bb.GetTop()/1e6,bb.GetRight()/1e6,
                            bb.GetBottom()/1e6),R+gap(pad.GetNetname())))
    return targets,links,shapes


def best(point,shapes,limit=3.50):
    x,y=point
    # Test all front, inner and back obstacles. Remain outside the CAN,
    # gate supply and independent supervisor. Keep the clock ground paths
    # together at the edge of each row of power stages.
    s=np.arange(-round(limit/PITCH),round(limit/PITCH)+1)*PITCH
    X,Y=np.meshgrid(s+x,s+y)
    D=np.hypot(X-x,Y-y)
    ok=((D<=limit)&(D>.73)&(X>=76)&(X<=275)&(Y>=76.3)&(Y<=165.70))
    ok|=((D<=limit)&(D>.73)&(X>=68)&(Y>=76.3)&(Y<=81))
    ok&=~((X<87.1)&(Y>87.9)&(Y<138.))
    ok&=~((X>=265)&(Y<135)&(Y>105))
    u,v,d=X[ok],Y[ok],D[ok]
    # Between near ties, prefer space for etch and drill tolerance.
    slack=np.full_like(u,.22)
    for obstacle,r in shapes:
        x0,y0,x1,y1=bounds(obstacle)
        dist0=limit+r+.22
        if x0>x+dist0 or y0>y+dist0 or x1<x-dist0 or y1<y-dist0:
            continue
        slack=np.minimum(slack,distance(u,v,obstacle)-r)
    ind=np.flatnonzero(slack>0)
    if not len(ind):
        return
    quality=d[ind]+1.25*(.22-slack[ind])
    i=ind[np.argmin(quality)]
    return round(float(u[i]),5),round(float(v[i]),5)


def improve(b):
    targets,links,shapes=obstacles(b.pcb)
    assert links
    new=[]
    rows=[]
    for n in ADC+OTHER:
        for point in sorted(targets[n]):
            near=min(dist(point,p) for p in links)
            site=best(point,shapes) if near>1.25 else None
            found=site and dist(site,point)<near-.15
            if found:
                links.append(site)
                shapes.append((('circle',*site,R),R+.17))
                new.append([G,'via',2*R,*site,DRILL])
            after=min(dist(point,p) for p in links)
            rows.append([n,*point,round(near,4),round(after,4),*(site if found else ('',''))])
    return new,rows


if __name__=='__main__':
    import backbone
    q=argparse.ArgumentParser()
    q.add_argument('route',type=Path)
    q.add_argument('tag')
    args=q.parse_args()
    from layout import Layout,populate
    b=Layout()
    populate(b,'controls')
    backbone.analog(b)
    backbone.corner(b)
    replay(Cell(b,'CENTRE'),json.loads(args.route.read_text()))
    new,rows=improve(b)
    store(OUT/(args.tag+'-stitches.json'),new)
    table(OUT/(args.tag+'-stitches.csv'),'Transition X_mm Y_mm Before_mm After_mm GroundX GroundY',rows)
    print(len(new),'new through ground vias')
    for name in [ADC,OTHER]:
        data=[a for a in rows if a[0] in name]
        if data:
            print(len(data),'transitions, worst after',max(data,key=lambda a:a[4]))
