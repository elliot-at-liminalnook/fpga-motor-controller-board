"""Replace one column of plated holes at the branch shunt in the field model.

The selected holes lie entirely inside uniform filled metal on layers 0, 2, 3,
5 and entirely inside isolated flashes on 1 and 4. All other metal,
including the terminal and the two measurement lands, remains fixed.
The final candidate must still pass a fresh KiCad fill and inspection.
"""
from argparse import ArgumentParser
import numpy as np
import shapely as s
from metal import Cache,Metal,FOLDER,table,disk
from loads import links,loads
from sheets import Network
from windows import location


def column(x,step,half,d=.3,mid=True):
    return [(x,i*step,d) for i in (np.arange(-half,half+1) if mid else np.arange(-half,half)+.5)]


def pattern(tag):
    if tag=='base':
        return [(31.62,sign*(.6+k),.3) for sign in (-1,1) for k in range(5)]
    if tag=='single':
        return column(31.62,.9,5)
    if tag=='wider':
        return column(31.65,1.,4,.4)
    if tag=='double':
        return column(31.65,1.,4)+column(32.7,1.,4,mid=False)
    if tag=='move':
        return column(32.1,.92,5)
    if tag=='fork':
        return column(31.95,1.,4)+column(33.15,1.,3,mid=False)
    if tag=='split':
        return column(31.75,.88,5)+column(32.8,.88,4,mid=False)
    if tag=='deep':
        return column(31.9,1.,4,.4)+column(33.10,1.,3,.4,mid=False)
    raise KeyError(tag)


def revised(m,pattern):
    old=[q for q in m.barrels if q[0] in (31.62,31.65,32.70) and abs(q[1]-121)<5]
    assert len(old) in (10,17)
    new=[[x,round(y+121,6),d,'',list(range(6))] for x,y,d in pattern]
    olddrill=s.union_all([disk(x,y,d/2+.002) for x,y,d,*_ in old])
    oldflash=s.union_all([disk(x,y,d/2+.16) for x,y,d,*_ in old])
    newdrill=s.union_all([disk(x,y,d/2) for x,y,d,*_ in new])
    newflash=s.union_all([disk(x,y,d/2+.15) for x,y,d,*_ in new])
    out=[]
    for i,g in enumerate(m.layers):
        if i in (1,4):
            assert g.intersection(oldflash).area<len(old)*.216
            p=g.difference(oldflash).union(newflash)
        else:
            p=g.union(olddrill)
            assert p.covers(newflash) and p.covers(oldflash),i
        out.append(p.difference(newdrill,grid_size=.000001))
    return Metal(m.net,out,sorted([q for q in m.barrels if q not in old]+new),m.pads,m.tracks)


def trial(h,cases):
    c=Cache()
    m=c.read('LINK')
    rows=[]
    for tag in cases:
        r=revised(m,pattern(tag))
        sol=Network(r,links(r.net),h).compile().solve(loads(r.net)['far60'])
        a=sol.mat.area
        peak=np.max(abs(sol.barrel),axis=1)
        j=peak/a
        hot=np.max(sol.barrel_w,axis=1)
        edge=(sol.n.xy[:,0]<36)&(abs(sol.n.xy[:,1]-121)<8)
        region=sol.barrel_w[edge].sum()
        layer,x,y,window,_,_=location(sol)
        row=[tag,len(r.barrels),sol.watts,region,peak.max(),j.max(),hot.max()*1.e3,window,x,y,layer]
        print(*[round(float(s),4) if not isinstance(s,str) else s for s in row],flush=True)
        rows.append([c.header['sha256'],h,*row])
    table(FOLDER/f'branch-{h}.csv',
          'Input_PCB Mesh Option Holes Watt LocalBarrel_W Max_A Max_Amm2 MaxSegment_mW Square_mW X Y Layer',rows)


if __name__=='__main__':
    p=ArgumentParser()
    p.add_argument('--h',type=float,default=.14)
    p.add_argument('cases',nargs='*',default=['base','single','wider','double','move','fork','split','deep'])
    a=p.parse_args()
    trial(a.h,a.cases)
