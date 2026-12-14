"""Read the 53 primary outlines in Infineon's PG-HSOF-8-1 drawing.

Keep separate from the footprint generator and its manual drawing check.
The stencil and copper views have independent origins. In both views the
gate lead is at the left of the row. Use the long axis from the lead row
to the drain as local +X. In the footprint +Y runs from gate to last source.
"""
from collections import Counter
import hashlib
import math
from pathlib import Path
import re
import statistics
import subprocess
import xml.etree.ElementTree as ET

import shapely as sh

DRAWING=Path(__file__).resolve().parents[3]/'docs/datasheets/revb/HSOF8-1.pdf'
TOL=.008 # mm. AutoCAD points are rounded before Cairo emits the vector strokes.


def vectors(file=DRAWING):
    svg=subprocess.check_output(['pdftocairo','-svg','-f','1','-l','1',str(file),'-'])
    outlines=[]
    circles=[]
    for elem in ET.fromstring(svg).iter():
        if not elem.tag.endswith('path') or elem.get('stroke-width')!='47':
            continue
        if elem.get('transform')!='matrix(0.03, 0, 0, -0.03, 0, 595)':
            raise ValueError('Unrecognized PDF coordinate transform. Review vector units.')
        path=elem.get('d')
        coords=list(map(float,re.findall(r'-?(?:\d*\.)?\d+',path)))
        points=list(zip(coords[::2],coords[1::2],strict=True))
        if 'C' in path:
            if path.count('C')!=4:
                raise ValueError('Unexpected curve in maker drawing')
            x,y=zip(*points)
            if abs((max(x)-min(x))-(max(y)-min(y)))>2.:
                raise ValueError('Noncircular thermal aperture')
            circles.append(((max(x)+min(x))/2,(max(y)+min(y))/2,max(x)-min(x)))
        else:
            shape=sh.Polygon(points)
            if not shape.is_valid:
                raise ValueError('Bad outline in maker drawing')
            outlines.append(shape)
    if len(circles)!=42 or len(outlines)!=11:
        raise ValueError('Expected 42 round and 8 lead apertures plus three mask boundaries')
    # On page 1 the right-hand view contains the stencil. Separate the two
    # views using the measured gap between their path envelopes.
    cols=sorted(outlines,key=lambda g:g.centroid.x)
    if max(p.bounds[2] for p in cols[:3])>=min(p.bounds[0] for p in cols[3:]):
        raise ValueError('Ambiguous drawing views')
    def box(g):
        x,y,w,h=g.bounds
        return ((x+w)/2,(y+h)/2,w-x,h-y)
    leads=[box(g) for g in cols[3:]]
    origin_u=statistics.mean(x for x,y,w,h in leads)
    origin_v=statistics.mean(y for x,y,w,h in leads)
    scale=(leads[-1][0]-leads[0][0])/(7*1.2) # Dimensioned pitch, p1
    # Board origin is midway between the extreme copper edges. The PDF
    # specifies 6.69 to the outer lead edge and 6.61 to the end of the tab.
    gate_axis=(6.69+6.61)/2-2.8/2
    paste_axis=gate_axis+(5.34-5.29)
    def stencil(u,v,w,h,shape):
        return ((v-origin_v)/scale-paste_axis,(u-origin_u)/scale,h/scale,w/scale,shape)
    paste=[stencil(*q,'rect') for q in leads]+[stencil(u,v,d,d,'circle') for u,v,d in circles]
    if min(x for x,y,w,h,s in paste if s=='circle')<=max(x for x,y,w,h,s in paste if s=='rect'):
        raise ValueError('Drain points towards leads')
    gate,source,tab=sorted(cols[:3],key=lambda g:g.area)
    zero=box(tab)[0]
    reference=box(gate)[1]
    mask=sh.union_all([sh.Polygon([((v-reference)/scale-gate_axis,(u-zero)/scale)
                         for u,v in g.exterior.coords]) for g in (gate,source,tab)])
    rows=Counter(round(x,2) for x,y,w,h,s in paste if s=='circle')
    if len(rows)!=6 or abs(mask.area-97.)>5:
        raise ValueError('Recheck plotted source and tab scale')
    return dict(hash=hashlib.sha256(file.read_bytes()).hexdigest(),units_per_mm=scale,
                rows=sorted(rows.items()),mask=mask,paste=paste)


def evaluate(items,expected):
    """items are the actual board's top paste and mask in package coordinates."""
    actual=[(*p['xywh'],p['shape'].lower()) for p in items if 'F.Paste' in p['layers']]
    mask=[]
    for p in items:
        if 'F.Mask' in p['layers']:
            x,y,w,h=p['xywh']
            e=p.get('mask_margin_mm',0.)
            if p['shape'].lower()!='rect':
                raise ValueError('Unexpected MOSFET opening')
            mask.append(sh.box(x-w/2-e,y-h/2-e,x+w/2+e,y+h/2+e))
    mask=sh.union_all(mask)
    residuals=[]
    missing=[]
    for *dims,kind in expected['paste']:
        distance,idx=min(((max(abs(a-b) for a,b in zip(dims,v[:4],strict=True)),i)
                         for i,v in enumerate(actual) if v[4]==kind),default=(math.inf,None))
        if distance<=TOL:
            residuals.append(distance)
            actual.pop(idx)
        else:
            missing.append(dims)
    model=expected['mask']
    # Two-sided containment. Maximum point distance is controlled on all
    # edges rather than sampling the corners of a bounding rectangle.
    same=(model.buffer(TOL).covers(mask) and mask.buffer(TOL).covers(model))
    boundary=mask.symmetric_difference(model).area
    return dict(passed=not (missing or actual) and same,matched=len(residuals),
                max_delta_mm=round(max(residuals,default=0.),6),missing=missing,
                extra=actual,mask_covered=same,mask_difference_mm2=round(boundary,6))


def replay(parts,file=DRAWING):
    origin=vectors(file)
    if len(parts)!=16:
        raise ValueError('Require all 16 transistors')
    return dict(drawing_sha256=origin['hash'],cairo=subprocess.run(['pdftocairo','-v'],capture_output=True,
        text=True,check=True).stderr.splitlines()[0],tolerance_mm=TOL,rows_from_leads=origin['rows'],
        mask_area_mm2=round(origin['mask'].area,6),units_per_mm=origin['units_per_mm'],
        results={k:evaluate(v,origin) for k,v in sorted(parts.items())})

def defect(items):
    """Replay the old error without changing count, pitch or deposit area."""
    from copy import deepcopy
    wrong=deepcopy(items)
    moved=0
    for p in wrong:
        x,y,w,h=p['xywh']
        if 'F.Paste' in p['layers'] and p['shape'].lower()=='circle' and abs(x-1.03)<.001 and abs(y)>4.:
            p['xywh']=(4.63,y,w,h)
            moved+=1
    audit=evaluate(wrong,vectors())
    return (moved==2 and not audit['passed'] and audit['matched']==48 and len(audit['missing'])==2
            and len(audit['extra'])==2 and audit['mask_covered'])
