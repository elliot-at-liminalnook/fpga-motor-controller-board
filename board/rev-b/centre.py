"""Route the central corridor of RevB-H. Search reads the local controls stage.
Only routes that pass a complete KiCad rebuild are retained.
"""
import argparse
from collections import Counter,defaultdict
import json
import math
import re
import time
import numpy as np
from centre_trial import work,SNAP,inspect,check_snapshot
from design import OUT,G,V,F,A,LEGS
from layout import TOP,MID,BOT,Cell,leg_cells,k,xy
from leg_routes import renamed,FRONT,BACK,END
from paths import engine,anchor,solve,store,replay
from route_grid import Mask,bounds,sample
from backbone import analog,corner,CORNER
from signal_audit import NETWORK

WINDOW=55.05,74.95,285.05,167.05
POWER_ENDS={'D1_PRESENT':(58.05,80.05,BOT),
            'D2_PRESENT':(63.05,163.05,BOT),
            'PG12':(60.05,86.05,TOP)}
FAST={n for ns in NETWORK.values() for n in ns}|{'TX_EN_SRC','TX_D0_SRC','TX_D1_SRC','XT_OUT','MDC_SRC'}
SENSITIVE={'BR_I','BR_V','IB_BUF','VB_BUF','B_LOAD_BUF','A_LOAD_BUF','B_LOAD_DIV','A_LOAD_DIV'}
SAMPLE={leg+'_'+tag for leg in LEGS for tag in ['SD','MCLK']}
FROZEN={'BR_V','BR_I','BR_ZERO'}


def open_signals():
    src=json.loads((SNAP/'drc.json').read_text())
    def net(item):
        return re.search(r'\[(.*?)\]',item['description'])[1]
    count=Counter(net(v['items'][0]) for v in src['unconnected_items'])
    check_snapshot(src)
    assert len(count)==208 and all(count[n]==1 for n in FROZEN)
    assert all(count[f'SENS{x}_ADC{k}']==1 for x in 'AB' for k in range(3))
    vias={net(v['items'][0]):tuple(v['items'][0]['pos'].values())
          for v in src['violations'] if v['type']=='via_dangling'}
    assert len(vias)==45
    return count,vias


def boundaries(b,shift=True):
    ends=defaultdict(list)
    for c in leg_cells(b):
        for layer,names in [(TOP,FRONT),(BOT,BACK)]:
            for net,x in names.items():
                name=renamed(c,net)
                pos=c.coord(x,END)
                if (c.name=='BU' or name=='BW_PWMH') and name in CORNER and shift:
                    assert layer==CORNER[name][0]
                    pos=CORNER[name][1][-1]
                ends[name].append((*pos,layer))
    for n,p in POWER_ENDS.items():
        ends[n].append(p)
    assert sum(map(len,ends.values()))==75
    return ends



def restrictions(neg,w,t,v):
    g=neg.g
    # Keep all new copper in the low-voltage area. Leave the two cable
    # barriers and the oscillator section alone. Vias stop short of the
    # solid feed strips for gate power and the safety supply.
    border=((g.X<55.7)|(g.X>282.4)|((g.X>266.4)&(g.Y>103)&(g.Y<135))|
            ((g.X>275.0)&(g.Y>=135))|((g.X>253.5)&(g.Y>=111)&(g.Y<130)))
    t[:,border]=-1
    v[border]=-1
    v[(g.Y<76.3)|(g.Y>165.70)]=-1
    inner=((g.X>87.1)&(g.X<234.0)&(g.Y>77)&(g.Y<144.45))
    inner|=(g.X>169)&(g.X<248)&(g.Y>89)&(g.Y<111)
    if MID in neg.layers:
        k=neg.layers.index(MID)
        t[k,~inner]=-1
    # The front is the only Ethernet routing layer. Do not drill through
    # the first reference plane below any part of the matched traces.
    for layers,n,shape,kind,value in neg.shapes:
        if (n in FAST or n in SAMPLE or n=='SAMPLE_CLK') and shape[0]=='seg':
            for s,d in sample(g,shape,.85):
                v[s][d<neg.via/2+(.34 if n in SAMPLE else .27)]=-1
        if n in SENSITIVE and shape[0]=='seg':
            for s,d in sample(g,shape,.94):
                v[s][d<.65]=-1
                for l in layers:
                    if l in neg.layers:
                        t[neg.layers.index(l)][s][d<.51+w/2]=-1


def intersects(shape,margin=3):
    x,y,u,v=bounds(shape)
    x0,y0,x1,y1=WINDOW
    return x<=x1+margin and u>=x0-margin and y<=y1+margin and v>=y0-margin



class View:
    """Present only the in-band terminals. Retain all fixed copper as obstacles."""
    def __init__(self,b,ends,signals):
        self.parts=defaultdict(list)
        self.tracks=defaultdict(list)
        self.net=None
        edges=defaultdict(set)
        for fp in b.pcb.GetFootprints():
            part=b.c.byref.get(fp.GetReference())
            if not part:
                continue
            domain=part.key.split('.')[0]
            if domain in (*LEGS,'D1','D2','DRV','SAFE','IN'):
                continue
            for n in sorted({p.GetNetname() for p in fp.Pads()}&signals):
                self.parts[n].append(fp)
        for t in b.pcb.GetTracks():
            n=t.GetNetname()
            if n not in signals:
                continue
            p,q=xy(t.GetStart()),xy(t.GetEnd())
            if n in ends:
                edges[n].update([p,q])
                if n=='BW_PWMH' or (n in CORNER and p[0]>271 and min(p[1],q[1])>=165.55):
                    continue
                if n in POWER_ENDS or min(p[1],q[1])<=END or max(p[1],q[1])>=242-END:
                    continue
            self.tracks[n].append(t)
        for n,points in ends.items():
            if n not in signals:
                continue
            for x,y,l in points:
                assert (x,y) in edges[n],(n,x,y,l)

    def GetFootprints(self):
        return self.parts[self.net]

    def GetTracks(self):
        return self.tracks[self.net]

    def Zones(self):
        return ()


def terminals(b,neg,counts,vias):
    start=time.monotonic()
    ends=boundaries(b)
    view=View(b,ends,set(counts))
    todo={}
    board=neg.board
    try:
        neg.board=view
        for n,num in sorted(counts.items()):
            view.net=n
            items=neg.islands(n)
            if n in vias:
                px,py=vias[n]
                i,j=neg.g.cell(px,py)
                pos=j*neg.nx+i
                candidates=[q for q in items if isinstance(q,frozenset) and (1,pos) in q]
                assert len(candidates)==1,(n,px,py)
                items.remove(candidates[0])
                stubs=neg.stubs.setdefault(n,{})
                cells=set()
                for k0,l in enumerate(neg.layers):
                    if l==TOP:
                        continue
                    point=(k0,float(neg.g.xs[i]),float(neg.g.ys[j]))
                    cells.add((k0,pos))
                    if max(abs(point[1]-px),abs(point[2]-py))>1e-6:
                        stubs[k0,pos]=[(k0,px,py),point]
                items.append(frozenset(cells))
            for x,y,l in ends[n]:
                items.append(anchor(neg,x,y,l))
            if len(items)!=num+1:
                print('Inventory mismatch',n,'expected',num+1,'found',len(items),
                      [f.GetReference() for f in view.GetFootprints()],len(view.GetTracks()))
            todo[n]=items
    finally:
        neg.board=board
    assert all(len(todo[n])==num+1 for n,num in counts.items())
    assert all(0<=p<neg.nx*neg.ny for items in todo.values() for el in items
               if isinstance(el,frozenset) for k,p in el)
    print('Mapped',len(todo),'signals,',sum(counts.values()),'connections in',
          round(time.monotonic()-start,2),'seconds',flush=True)
    return todo



def make(b,pitch=.1,layers=(TOP,BOT,MID),name='centre',cost=6,track=.16):
    neg=engine(b.pcb,name,window=WINDOW,layers=layers,mapmaker=Mask(restrictions),
               free=(V,F,G),track=track,min_width=track,pitch=pitch,slack=.018,
               via=.50,drill=.22,via_cost=cost,costs={MID:1.35,BOT:1.03})
    # Cache only shapes reachable within this map. Leave board objects
    # untouched for final rule checks against all copper and fills.
    neg.shapes=[s for s in neg.shapes if intersects(s[2])]
    print(neg.nx,'x',neg.ny,'cells,',len(neg.shapes),'fixed shapes',flush=True)
    return neg


def policy(neg,signals):
    for name in signals:
        if name in SAMPLE:
            neg.protect.add(name)
            neg.net_via_cost[name]=max(26.,2.6*neg.via_cost)
            neg.net_yield[name]=.32
        elif name.endswith('_TEMP'):
            neg.net_kind[name]='quiet'
            neg.net_via_cost[name]=max(10.,1.1*neg.via_cost)
        elif name in ('MON_CLK','SCAN_CLK','A_SSI','B_SSI'):
            neg.net_kind[name]='noisy'
            neg.net_via_cost[name]=max(neg.via_cost,1.9*neg.via_cost if neg.via_cost>10 else 0)
        elif 'PWM' in name:
            neg.net_kind[name]='noisy'
    neg.protect.update({'ALLOW_A','BLOCK_B','DRIVER_EN','A_LIVE','B_LIVE','ARM_REQ'}&signals)
    for name in SAMPLE&signals:
        neg.net_kind[name]='noisy'
    if MID in neg.layers:
        # Preserve the nearest return plane on all high-speed lengths.
        m=np.ones_like(neg.penalty)
        m[neg.layers.index(MID)]=3.2
        neg.extra_maps['phase']=m
        for name in SAMPLE&signals:
            neg.net_extra[name]='phase'


def main():
    p=argparse.ArgumentParser()
    from pathlib import Path
    p.add_argument('--reserve',type=Path,action='append',default=[])
    p.add_argument('--inventory',action='store_true')
    p.add_argument('--name',default='centre')
    p.add_argument('--select',default='.*')
    p.add_argument('--rounds',type=int,default=50)
    p.add_argument('--timeout',type=int,default=600)
    p.add_argument('--cost',type=float,default=6.)
    p.add_argument('--pack',action='store_true')
    p.add_argument('--check',action='store_true')
    p.add_argument('--tidy',type=int,default=0)
    args=p.parse_args()
    counts,vias=open_signals()
    counts={n:v for n,v in counts.items() if n not in FROZEN and re.fullmatch(args.select,n)}
    b=work()
    analog(b)
    corner(b)
    prefix=[]
    for path in args.reserve:
        fixed=json.loads(path.read_text())
        replay(Cell(b,'CENTRE'),fixed)
        for n in {i[0] for i in fixed}:
            if n not in (G,V,F):
                assert n in counts,n
                counts.pop(n)
        prefix.extend(fixed)
    neg=make(b,name=args.name,cost=args.cost)
    todo=terminals(b,neg,counts,vias)
    policy(neg,set(todo))
    neg.tidy_sweeps=args.tidy
    if not args.inventory:
        pieces=solve(neg,todo,rounds=args.rounds,timeout=args.timeout,pack=args.pack,partial=True)
        store(OUT/(args.name+'-candidate.json'),prefix+pieces)
        print('Cost breakdown',neg.clock)
        if args.check:
            inspect(b,args.name)


if __name__=='__main__':
    main()
