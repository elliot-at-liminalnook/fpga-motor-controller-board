"""Read back high-speed geometry and sample the nearest return-plane fill."""
import argparse
import math
from collections import defaultdict

import numpy as np
from scipy.spatial import cKDTree

from design import BASE,CAD,OUT,G,circuit,table
from layout import k,TOP,BOT,MID,G1,G4,pt,xy

NETWORK={
    'PHY to jack TX': ['MDI_TP','MDI_TN'],
    'PHY to jack RX': ['MDI_RP','MDI_RN'],
    'FPGA to PHY TX':['TX_D0','TX_D1','TX_EN'],
    'PHY to FPGA RX':['RX_D0','RX_D1','CRS_DV','RX_ER','CLK50'],
    'PHY control clock':['MDC'],
    'Oscillator':['XT25']}
SERIES={'TX_D0','TX_D1','TX_EN','MDC','XT25'}


def ground(b,layer):
    n=b.GetLayerID(layer)
    return [z.GetFilledPolysList(n) for z in b.Zones()
            if z.GetNetname()==G and z.IsOnLayer(n) and z.IsFilled()]


def cross_check(b,step=.125):
    groups=defaultdict(list)
    holes=defaultdict(list)
    for s in b.GetTracks():
        groups[s.GetNetname()].append(s)
        if isinstance(s,k.PCB_VIA):
            holes[s.GetDrillValue()/2e6].append(xy(s.GetPosition()))
    connectors={}
    for f in b.GetFootprints():
        for p in f.Pads():
            d=max(xy(p.GetDrillSize()))
            if d==0:
                continue
            holes[d/2].append(xy(p.GetPosition()))
            if p.GetNetname().startswith('MDI_'):
                connectors[p.GetNetname()]=xy(p.GetPosition())
    cutters={r:cKDTree(points) for r,points in holes.items()}
    ref=ground(b,G1)
    assert ref
    for p in ref:
        p.BuildBBoxCaches()
    data=[]
    bad=[]
    for title,nets in NETWORK.items():
        spans=[]
        for net in nets:
            raw=['XT_OUT' if net=='XT25' else net+'_SRC',net] if net in SERIES else [net]
            assert all(groups[n] for n in raw),raw
            copper=0.
            samples=[]
            widths=set()
            for name in raw:
                for s in groups[name]:
                    assert not isinstance(s,k.PCB_VIA),name
                    assert s.GetLayer()==k.F_Cu,name
                    a=np.array(xy(s.GetStart()))
                    d=np.array(xy(s.GetEnd()))-a
                    length=math.hypot(*d)
                    width=s.GetWidth()/1e6
                    widths.add(width)
                    steps=math.ceil(length/step)
                    centre=a+np.linspace(0,1,steps+1)[:,None]*d
                    dy=np.array([-d[1],d[0]])/length*(width/2)
                    for pts in [centre-dy,centre,centre+dy]:
                        samples.extend(pts)
                    copper+=length
            pts=np.array(samples)
            if net in connectors:
                # Stop at the local annular-pad transition. No continuous
                # reference is possible directly inside the signal hole.
                pts=pts[np.linalg.norm(pts-np.array(connectors[net]),axis=1)>1.4]
            hit=np.zeros(len(pts),bool)
            for rad,tree in cutters.items():
                hit|=tree.query(pts,distance_upper_bound=rad)[0]<rad
            for i,(x,y) in enumerate(pts):
                if not hit[i] and not any(p.Contains(pt(x,y),-1,0,True) for p in ref):
                    hit[i]=True
            # Distances measured between terminal centres. Include the
            # physical gap along the series resistor once in the path.
            series=0.
            if net in SERIES:
                refdes=circuit().parts['ETH.'+('XT' if net=='XT25' else net)].ref
                f=b.FindFootprintByReference(refdes)
                series=math.dist(*(xy(f.FindPadByNumber(k).GetPosition()) for k in ('1','2')))
            spans.append(copper+series)
            data.append([title,net,round(copper,5),round(series,5),round(copper+series,5),
                         '|'.join(map(str,sorted(widths))),len(hit),int(hit.sum())])
            if hit.any():
                bad.extend((net,round(x,5),round(y,5)) for x,y in pts[hit])
        print(title,'%g to %g mm, difference %.5f'%(min(spans),max(spans),max(spans)-min(spans)))
        assert max(spans)-min(spans)<=.01,title
    return data,bad


if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('name',nargs='?',default='physical')
    cli.add_argument('--step',type=float,default=.125)
    opt=cli.parse_args()
    d=CAD if opt.name=='physical' else OUT/opt.name
    board=k.LoadBoard(str(d/(BASE+'.kicad_pcb')))
    rows,bad=cross_check(board,opt.step)
    out=OUT/opt.name
    print(f'{sum(l[-2] for l in rows)} samples. {len(bad)} without reference',bad[:6])
    table(out/'ethernet-trace.csv','Group Signal Copper_mm Series_mm Total_mm Width_mm Samples No_reference',rows)
    table(out/'ethernet-return-gaps.csv','Signal X_mm Y_mm',bad)
    assert not bad,'inspect return reference below signal'
