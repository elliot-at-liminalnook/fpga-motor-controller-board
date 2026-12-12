"""Measure independent Rev A stencil flashes. No modifications to CAM."""
from pathlib import Path
import argparse
import csv
import hashlib
import json
from math import pi
import numpy as np
from hole_review import artwork


def area(x,y,r):
    return 4*x*y+4*r*(x+y)+pi*r**2


def perimeter(x,y,r):
    return 4*(x+y)+2*pi*r


def study(cam):
    # At zero corner radius recover a rectangle. With no central core
    # recover a circular hole of diameter 3.10. All dimensions in mm.
    assert abs(area(.09,.31,0)/perimeter(.09,.31,0)-.06975)<1e-9
    assert abs(area(0,0,1.55)/perimeter(0,0,1.55)-.775)<1e-9
    hashes={line[66:]:line[:64] for line in (cam/'SHA256SUMS').read_text().splitlines()}
    def load(file):
        p=cam/file
        assert hashlib.sha256(p.read_bytes()).hexdigest()==hashes[file]
        return p.read_text()
    parts={r['Ref']:r for r in csv.DictReader(load('assembly/placement-review.csv').splitlines())}
    flashes=artwork(load('fabrication/dual-F_Paste.gbr'),'Paste','Top',2663)
    assert set(p[0] for p in flashes)=={k for k,v in parts.items() if 'no stencil' not in v['process']}
    digest=json.loads((cam/'audit.json').read_text())['source_sha256']['dual.kicad_pcb']
    refs=np.array([p[0] for p in flashes])
    power=np.array(['74650195' in parts[p]['Package'] for p in refs])
    assert power.sum()==54
    x,y,a,b,r=np.array([p[1:] for p in flashes]).T
    assert np.allclose(a[power]+b[power],0) and np.allclose(r[power],1.55)
    S=area(a,b,r)
    W=perimeter(a,b,r)
    rows=[]
    for i,name in enumerate(refs):
        # Exact outside distance between disjoint rounded rectangles:
        # shortest distance between cores minus both corner radii.
        u=(abs(x-x[i])-a-a[i]).clip(0)
        v=(abs(y-y[i])-b-b[i]).clip(0)
        gaps=np.hypot(u,v)-r-r[i]
        gaps[i]=np.inf
        assert gaps.min()>0,(i,name,refs[gaps.argmin()],gaps.min())
        other=np.where(refs!=name,gaps,np.inf).argmin()
        j=np.where(power!=power[i],gaps,np.inf).argmin()
        rows.append(dict(sha256=digest,ref=name,x_mm=x[i],y_down_mm=y[i],width_mm=round(2*(a[i]+r[i]),6),
                         height_mm=round(2*(b[i]+r[i]),6),radius_mm=r[i],opening_mm2=S[i],
                         web_mm=round(gaps.min(),6),neighbor=refs[other],neighbor_gap_mm=round(gaps[other],6),
                         other_step=refs[j],step_gap_mm=round(gaps[j],6),
                         **{f'area_ratio_{t}um':S[i]/(W[i]*t*.001) for t in (100,120,125,150)}))
    return rows


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('manufacturing',type=Path)
    p.add_argument('output',type=Path)
    args=p.parse_args()
    rows=study(args.manufacturing)
    with args.output.open('w') as f:
        writer=csv.DictWriter(f,fieldnames=rows[0])
        writer.writeheader()
        writer.writerows(rows)
    for key in ('web_mm','neighbor_gap_mm','step_gap_mm'):
        r=min(rows,key=lambda row:row[key])
        print(key,r[key],r['ref'],r['neighbor'],r['other_step'])
    for t in (100,120,125,150):
        k=f'area_ratio_{t}um'
        bad=[x for x in rows if x[k]<.66]
        print(t,round(min(x[k] for x in rows),5),len(bad),sorted({x['ref'] for x in bad})[:12])
