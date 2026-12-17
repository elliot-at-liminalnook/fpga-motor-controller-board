"""Digital fit of the measuring beam and drive envelopes. Units millimeters."""
from __future__ import annotations
from dataclasses import dataclass,replace,asdict
import argparse
import itertools
from math import pi
import numpy as np
from . import study as T,shop


@dataclass(frozen=True)
class Stack:
    # Translation along X, neighboring finger along Y, base to tip along Z.
    slot:float=10.45       # internal width around the 9.25 beam
    body:float=19.0        # housing width
    pitch:float=22.
    stop:float=8.65
    wall:float=1.8
    bracket:float=3.2
    bore:float=3.9         # M3 clearance, owner-facing mounting plate
    head:float=5.7         # unverified low head envelope
    height:float=1.8
    screw:float=8.0        # engagement after bracket
    shoulder:float=1.5     # space behind sensing beam
    relief:float=1.4       # front overtravel beyond stop
    seat:float=7.          # plate thickness incl. recess
    recess:float=2.2
    drum:float=6.2
    rows:int=3
    row_spacing:float=20.


NOMINAL=Stack()
TIGHT=replace(NOMINAL,slot=9.6,bore=3.2,relief=.3,shoulder=.4,rows=1)
CUTS=(4.,11.5,33.5,41.)
DIAMETER=3.
THICK=5.95
WIDTH=9.25
LENGTH=45.
POS=[-1.,0.,4.,8.,8.65]  # first entry for negative test only


def box(x,y,z,w,d,h,**kwargs):
    return dict(at=[x,y,z],size=[w,d,h],**kwargs)


def tube(x,y,z,r,h,side=0):
    return dict(at=[x,y,z],radius=r,length=h,axis=[int(j==side) for j in range(3)])


def stack(s,x,*,translation=0.,deflection=0.):
    # Envelopes only. Solid beam retains unknown central material for mass
    # upper bound. Thread and screw crests share a nominal diameter.
    v=s
    ax=x+translation
    holes=[tube(ax-1.,0.,z,1.5,THICK+2.) for z in CUTS]
    p={'beam':box(ax,-WIDTH/2,0.,THICK,WIDTH,LENGTH,cuts=holes)}
    shoe=ax+THICK-deflection
    web=s.seat-s.recess
    bores=[tube(ax-s.bracket-1.,0.,z,s.bore/2,s.bracket+2.) for z in CUTS[:2]]
    front=[]
    for j,z in enumerate(CUTS):
        if j<2:
            p[f'root{j}']=tube(ax-s.bracket,0.,z,1.5,s.screw)
            p[f'base{j}']=tube(ax-s.bracket-s.height,0.,z,s.head/2,s.height)
        else:
            front.extend([tube(shoe-1.,0.,z,s.bore/2,s.seat+2.),
                          tube(shoe+web,0.,z,(s.head+1.)/2,s.recess+1.)])
            p[f'bolt{j}']=tube(shoe+web-s.screw,0.,z,1.5,s.screw)
            p[f'head{j}']=tube(shoe+web,0.,z,s.head/2,s.height)
    p['base']=box(ax-s.bracket,-6.,0.,s.bracket,12.,15.,cuts=bores)
    p['plate']=box(shoe,-6.,30.,s.seat,12.,15.,cuts=front)
    p['pad']=box(shoe+s.seat,-6.,30.,3.,12.,15.)
    p['spine']=box(ax-s.shoulder-s.wall,-5.,15.,s.wall,10.,30.)
    p['guard']=box(-10.,s.slot/2,16.,10.+s.stop+THICK,2.,13.)
    p['edge']=box(s.stop+THICK+s.relief,-5.,16.,2.,10.,13.)
    return p


def drive(s,n):
    # Lateral mounting, magnet and electronics keep-out behind extended shaft.
    # A spacer can separate the drum from the fixed boss. Drum OD includes 1 mm rim.
    y=n*s.pitch
    z=-60.-(n%s.rows)*s.row_spacing
    return {f'motor{n}':box(-6.,y-25.6,z-5.,12.,25.6,10.),
            f'encoder{n}':box(-6.,y-34.,z-6.,12.,8.4,12.),
            f'out{n}':tube(0.,y,z,1.5,10.,1),
            f'wheel{n}':tube(0.,y+1.4,z,s.drum+1.,7.5,1)}


def cases():
    rows=[]
    for key,s in [('tight',TIGHT),('nominal',NOMINAL),('long',replace(NOMINAL,screw=10.)),
                  ('high',replace(NOMINAL,height=2.6))]:
        for x in [0.,4.,s.stop]:
            p=stack(s,x)
            tests=[('beam','guard'),('beam','edge'),('beam','spine'),('head2','pad'),
                  ('head3','plate'),('root0','base'),('root0','beam'),('bolt2','beam'),
                  ('bolt3','spine'),('base','plate'),('base0','root0')]
            rows.append(dict(key=f'{key}@{x}',pieces=p,inspect=tests))
    for r in (1,2,3):
        s=replace(NOMINAL,rows=r)
        q=[drive(s,n) for n in range(4)]
        rows.append(dict(key=f'drive{r}',pieces={k:v for a in q for k,v in a.items()},
           inspect=[(a,b) for a in q[0] for j in range(1,4) for b in q[j]]))
    # Downstream relative displacement counterexample, deliberately large.
    p=stack(TIGHT,TIGHT.stop,translation=.38)
    rows.append(dict(key='jam',pieces=p,inspect=[('beam','edge')]))
    return rows


def verify(result):
    rows={x['key']:x['measure'] for x in result['rows']}
    T.require(len(rows)==len(cases()),'missing solid')
    for k,s in [('nominal',NOMINAL),('tight',TIGHT)]:
        for x in (0.,4.,s.stop):
            r=rows[f'{k}@{x}']
            expected={'beam+guard':(s.slot-WIDTH)/2,'beam+edge':s.stop-x+s.relief,
                      'bolt3+spine':THICK+s.seat-s.recess-s.screw+s.shoulder,
                      'head2+pad':s.recess-s.height,
                      'root0+base':(s.bore-DIAMETER)/2}
            for name,v in expected.items():
                T.require(abs(r[name][0]-v)<1.e-6 and r[name][1]==0.,f'{name} {v} {r[name]}')
            T.require(all(v==0. for _,v in r.values()),'nominal solid overlap')
    T.require(rows['high@0.0']['head2+pad'][1]>0. and rows['jam']['beam+edge'][1]>0.,
              'failed to detect interference')
    for n in (1,2,3):
        gap=rows[f'drive{n}']
        T.require(any(v>0. for _,v in gap.values())==(n==1),'drive spacing test')
    # The longer screw does not intersect the plate behind the nose in
    # these poses, but the mounting thread can extend beyond the root.
    T.require(10.-NOMINAL.bracket>THICK,'long substitution')


def fit(b,s,*,extra_bore=0.,bracket_sd=.08,bend=.16):
    # Offset from 6 mm hole measurements is an extrapolation at M3.
    # Each bracket installs two screws with a common Z pitch bias.
    z=shop.printed(b)
    fit=np.ones(b.size,dtype=bool)
    least=np.full(b.size,50.)
    for j in range(2):
        dia=s.bore+1000.*z[['first','second'][j]].min(1)+extra_bore
        opening=dia-DIAMETER
        depth=s.bracket if j==0 else s.seat-s.recess
        distance=(.05*b.normal(950+j,.12)+7.5*z['long'])
        perpendicular=.05*b.normal(956+j,.12)
        # Face locates the bracket. Through openings accommodate unknown
        # relative screw pattern, seat offset and nonparallel screw axes.
        error=.05*b.normal(952+j,.25,True)
        angle=.007*b.normal(954+j,.1,True)
        remain=opening/2.-np.hypot(distance,perpendicular)-abs(error)-abs(angle)*depth
        least=np.minimum(least,remain)
        fit&=remain>=0.
    # One assumed common offset across the sensor bracket and guard.
    registration=.065*b.normal(958,.15,True)
    sensor=WIDTH+.04*b.band(959)
    slot=s.slot+.11*b.normal(960,.40)
    side=(slot-sensor)/2.-abs(registration)-22.5*abs(.003*b.normal(961,.10,True))
    depth=s.recess+bracket_sd*b.normal(962,.35)
    head=s.height+.1*b.band(963)
    proud=depth-head
    web=s.seat+bracket_sd*b.normal(964,.4)-depth
    screw=s.screw+.15*b.band(965)
    back=THICK+.04*b.band(966)
    lower=s.bracket+bracket_sd*b.normal(967,.35)
    # Penetration into each tapped region. This tests geometrical fit
    # only. It does not calculate thread stripping force.
    entry=np.minimum(screw-lower,screw-web)
    exit=back+np.minimum(lower,web)-screw
    shoulder=s.shoulder+.10*b.normal(968,.40)-bend
    stroke=s.relief+.12*b.normal(969,.35)+.060*b.normal(970,.20,True)-bend
    metrics=dict(holes=fit,edge=side>.025,flush=proud>.08,back=shoulder>.10,
                 stroke=stroke>.10,engagement=(entry>=2.5)&(exit>.15))
    metrics['usable']=np.logical_and.reduce(list(metrics.values()))
    return metrics,dict(slack=least,side=side,entry=entry,exit=exit,free=stroke,below=proud)


def statistics():
    b=shop.Batch(47188923,1000)
    out={}
    for design,s in [('tight',TIGHT),('normal',NOMINAL),('short',replace(NOMINAL,screw=7.5)),
                     ('low',replace(NOMINAL,screw=7.5,seat=6.5,bracket=3.)),
                     ('deep',replace(NOMINAL,bore=4.3,slot=10.9)),
                     ('broad',replace(NOMINAL,bore=4.3,slot=10.9,bracket=3.4,seat=6.8)),
                     ('substitution',replace(NOMINAL,height=2.5))]:
        for tag,kw in [('base',{}),('large_error',dict(extra_bore=-.18)),
                       ('low_error',dict(extra_bore=.18)),('soft',dict(bend=.60))]:
            flags,gaps=fit(b,s,**kw)
            counts={k:int(v.sum()) for k,v in flags.items()}
            q={k:np.percentile(v,[.1,1,50,99,99.9]).round(5).tolist() for k,v in gaps.items()}
            out[design+'.'+tag]=dict(layout=asdict(s),counts=counts,percentiles_mm=q,
                 all_48=int(flags['usable'].reshape(-1,48).all(1).sum()),total=b.size)
            if tag=='base': print(design,counts)
    return out


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--record',action='store_true')
    T.check_or_save(T.EVIDENCE/'clearance.json',T.pack(statistics()),p.parse_args().record)
