#!/usr/bin/env python3
"""Write a standalone, searchable owner review of KiCad copper and placements."""
import argparse
import csv
import gzip
import hashlib
import json
from pathlib import Path

import pcbnew

HERE=Path(__file__).resolve().parent


def read(folder,name):
    with (folder/name).open(newline='') as f:
        return list(csv.DictReader(f))


def collect(folder,geometry,board):
    data=json.load(gzip.open(geometry))
    digest=hashlib.sha256(board.read_bytes()).hexdigest()
    audit=json.loads((folder/'audit.json').read_text())
    assert data['sha256']==digest and digest==audit['source_sha256']['dual.kicad_pcb']
    for line in (folder/'SHA256SUMS').read_text().splitlines():
        expected,path=line.split(None,1)
        assert hashlib.sha256((folder/path).read_bytes()).hexdigest()==expected,path
    places={r['Ref']:r for r in read(folder,'assembly/placement-review.csv')}
    holes=[[float(r['X_mm_right']),float(r['Y_mm_down']),float(r['drill_mm']),r['treatment']]
           for r in read(folder,'fabrication/hole-treatment.csv')]
    b=pcbnew.LoadBoard(str(board.resolve()))
    parts={}
    for f in b.GetFootprints():
        ref=f.GetReference()
        pins=[]
        boxes=[]
        for pad in f.Pads():
            box=pad.GetBoundingBox()
            boxes.append([q/1e6 for q in [box.GetLeft(),box.GetTop(),box.GetRight(),box.GetBottom()]])
            pins.append([pad.GetNumber(),pad.GetNetname(),*boxes[-1]])
        x,y=[q/1e6 for q in f.GetPosition()]
        r=places.get(ref,{})
        if r:
            assert abs(float(r['X_mm_right'])-x)<1e-4 and abs(float(r['Y_mm_down'])-y)<1e-4,ref
        assert ref not in parts and boxes
        bounds=[fn(item[i] for item in boxes) for i,fn in enumerate((min,min,max,max))]
        parts[ref]=dict(v=f.GetValue(),x=x,y=y,angle=f.GetOrientationDegrees(),pins=pins,
                        b=bounds,process=r.get('process','Board feature'),line=r.get('BOM_line'))
    assert len(places)==audit['placed'] and places.keys()<=parts.keys()
    nets={}
    for key,net in data['nets'].items():
        # Compact the geometry to 1 micron. Preserve all polygon voids.
        nets[key]=[[layer,[[round(q*1000) for pt in path for q in pt] for path in paths]]
                   for layer,paths in net['polys']]
    costs={r['line']:[r['part priced / to order'],r['unit $ at 1 board'],r['price kind']]
           for r in read(folder,'assembly/bom.csv')}
    return dict(parts=parts,nets=nets,holes=holes,sha=digest,costs=costs,placed=len(places))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('manufacturing',type=Path)
    parser.add_argument('geometry',type=Path)
    parser.add_argument('output',type=Path)
    parser.add_argument('--board',type=Path,default=HERE/'kicad/dual.kicad_pcb')
    args=parser.parse_args()
    data=collect(args.manufacturing,args.geometry,args.board)
    payload=json.dumps(data,separators=(',',':')).replace('<',r'\u003c')
    template=(HERE/'viewer.html').read_text()
    assert template.count('/*DATA*/')==1
    args.output.write_text(template.replace('/*DATA*/',payload))
    print(data['sha'],len(data['parts']),'footprints',len(data['nets']),'nets',len(data['holes']),'holes')
