#!/usr/bin/env python3
"""Cache polygons actually present in a filled KiCad board, in mm."""
import argparse
import gzip
import hashlib
import json
from pathlib import Path

import pcbnew as pcb

LAYERS = ['F.Cu','In1.Cu','In2.Cu','B.Cu']


def poly(ps):
    def loop(c):
        return [[pt.x/1e6,pt.y/1e6] for k in range(c.PointCount()) if (pt:=c.CPoint(k)) is not None]
    for i in range(ps.OutlineCount()):
        yield [loop(ps.Outline(i)), *[loop(ps.Hole(i,j)) for j in range(ps.HoleCount(i))]]


def extract(path):
    b=pcb.LoadBoard(str(path.resolve()))
    assert b.GetCopperLayerCount()==4
    result=dict(sha256=hashlib.sha256(path.read_bytes()).hexdigest(),layers=LAYERS,nets={})
    lids=[b.GetLayerID(l) for l in LAYERS]

    def entry(net):
        return result['nets'].setdefault(net,dict(polys=[],barrels=[],pads={}))

    def add(item,ref=''):
        net=item.GetNetname()
        if not net:
            return
        data=entry(net)
        via=isinstance(item,pcb.PCB_VIA)
        drill=item.GetDrillValue() if via else item.GetDrillSize().x if ref else 0
        if drill:
            x,y=item.GetPosition()
            if ref:
                assert item.GetDrillSize().y==drill
            else:
                assert item.TopLayer()==lids[0] and item.BottomLayer()==lids[-1]
            data['barrels'].append([x/1e6,y/1e6,drill/1e6,ref])
        for i,l in enumerate(lids):
            if not item.IsOnLayer(l) or ((ref or via) and not item.FlashLayer(l)):
                continue
            ps=pcb.SHAPE_POLY_SET()
            item.TransformShapeToPolygon(ps,l,0,3000,pcb.ERROR_INSIDE)
            for contours in poly(ps):
                if ref and not drill:
                    data['pads'].setdefault(ref,[]).append([i,len(data['polys'])])
                data['polys'].append([i,contours])
    for z in b.Zones():
        if z.GetIsRuleArea() or not z.GetNetname():
            continue
        for i,l in enumerate(lids):
            if z.IsOnLayer(l):
                ps=z.GetFilledPolysList(l)
                entry(z.GetNetname())['polys'].extend([i,v] for v in poly(ps))
    for t in b.GetTracks():
        add(t)
    for f in b.GetFootprints():
        for a in f.Pads():
            add(a,f.GetReference()+'.'+a.GetNumber())
    print(result['sha256'],len(result['nets']),'nets')
    for n in ['VBUS','GND','M1_PH_A','M1_MOT_A']:
        e=entry(n)
        print(n,len(e['polys']),'polygons',len(e['barrels']),'barrels',len(e['pads']),'surface contacts')
    return result


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('board',type=Path)
    parser.add_argument('output')
    args=parser.parse_args()
    data=extract(args.board)
    with gzip.open(args.output,'wt') as f:
        json.dump(data,f,separators=(',',':'))
