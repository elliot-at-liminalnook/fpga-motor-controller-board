"""Audit ADC clock and data tracks on the finished assembly.

Lengths exclude packages and holes. Report ground coverage separately
from transition distance to
a stitched return. Do not infer signal integrity from just continuity.
"""
from collections import defaultdict
from math import ceil
import argparse

import numpy as np
from scipy.spatial import cKDTree

from design import CAD,BASE,OUT,G,LEGS,table
from layout import k,TOP,BOT,MID,G1,G4,pt,xy
from signal_audit import ground

ADC=[leg+'_'+signal for leg in LEGS for signal in ('MCLK','SD')]
OTHER=['SAMPLE_CLK','SCAN_CLK','MON_CLK','A_SSI','B_SSI']
ORIGIN={TOP:G1,BOT:G4,MID:G4}


def chunks(t,pitch):
    a=np.array(xy(t.GetStart()))
    d=np.array(xy(t.GetEnd()))-a
    length=np.linalg.norm(d)
    steps=max(1,ceil(length/pitch))
    line=a+(np.arange(steps)[:,None]+.5)/steps*d
    shift=np.array([-d[1],d[0]])*t.GetWidth()/2e6/length
    return line,shift,length/steps


def reference(b):
    by={}
    for l in (G1,G4):
        masks=ground(b,l)
        assert masks,l
        for f in masks:
            f.BuildBBoxCaches()
        by[l]=masks
    return by


def hits(pls,points):
    return np.array([any(p.Contains(pt(x,y),-1,0,True) for p in pls) for x,y in points])


def inspect(b,step=.1,names=None):
    tracks=defaultdict(list)
    vias=defaultdict(list)
    drills=defaultdict(list)
    mask=reference(b)
    for t in b.GetTracks():
        n=t.GetNetname()
        if isinstance(t,k.PCB_VIA):
            loc=xy(t.GetPosition())
            vias[n].append(loc)
            drills[t.GetDrillValue()/2e6].append(loc)
        else:
            tracks[n].append(t)
    for f in b.GetFootprints():
        for p in f.Pads():
            d=max(xy(p.GetDrillSize()))
            if d:
                drills[d/2].append(xy(p.GetPosition()))
    tree=cKDTree(vias[G])
    holes={r:cKDTree(pts) for r,pts in drills.items()}
    row,changes,gaps=[],[],[]
    for n in ADC+OTHER if names is None else names:
        assert tracks[n],n
        transitions=np.asarray(vias[n]).reshape((-1,2))
        sep,ix=tree.query(transitions)
        for d,point,near in zip(sep,transitions,ix):
            changes.append([n,*point,round(d,4),*vias[G][near]])
        total=0.
        mid=0.
        skipped=0.
        inside=0
        unbacked=0.
        any_edge=0.
        via=cKDTree(transitions)
        for t in tracks[n]:
            layer=b.GetLayerName(t.GetLayer())
            total+=t.GetLength()/1e6
            if layer==MID:
                mid+=t.GetLength()/1e6
            v,shift,dl=chunks(t,step)
            # Over the annulus and its own plane relief a via necessarily
            # lacks a reference. Report this distance in its own column.
            valid=via.query(v)[0]>.65
            skipped+=dl*int(np.sum(~valid))
            if not np.any(valid):
                continue
            line=v[valid]
            cloud=np.concatenate((line,line-shift,line+shift),axis=0)
            present=hits(mask[ORIGIN[layer]],cloud)
            for r,index in holes.items():
                present&=index.query(cloud,distance_upper_bound=r+1e-8)[0]>r
            flags=~present.reshape(3,-1)
            bad=np.any(flags,axis=0)
            unbacked+=dl*int(flags[0].sum())
            any_edge+=dl*int(bad.sum())
            inside+=int(valid.sum())
            for (x,y),c in zip(line[bad],flags[0,bad]):
                gaps.append([n,layer,round(x,4),round(y,4),int(c),round(dl,5)])
        row.append([n,round(total,4),len(vias[n]),round(mid,4),round(float(max(sep,default=0)),4),
                    round(skipped,4),inside,round(unbacked,4),round(any_edge,4)])
    return row,changes,gaps


if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('name',nargs='?',default='physical')
    cli.add_argument('--step',type=float,default=.10)
    opt=cli.parse_args()
    f=CAD if opt.name=='physical' else OUT/opt.name
    board=k.LoadBoard(str(f/(BASE+'.kicad_pcb')))
    rows,changes,gaps=inspect(board,opt.step)
    target=OUT/opt.name
    names='Signal Length_mm Vias In3_mm MaxReturnVia_mm LocalTransition_mm Stations MissingCenter_mm MissingAny_mm'
    table(target/'clock-inspection.csv',names,rows)
    table(target/'clock-transitions.csv','Signal X_mm Y_mm ReturnDistance_mm GroundX_mm GroundY_mm',changes)
    table(target/'clock-gaps.csv','Signal Layer X_mm Y_mm CenterMissing Segment_mm',gaps)
    print(names)
    for r in rows:
        print(*r)
    if opt.name=='physical':
        assert not any(row[-1] or row[3] for row in rows if row[0] in ADC+['SAMPLE_CLK'])
