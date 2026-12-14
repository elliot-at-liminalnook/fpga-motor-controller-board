"""Read the ground artwork of both TI DQA drawings and locate the RMQ datum.

Only extract the specified technical figures locally. Derive the scale from
the dimensioned pitch, never from KiCad, the stencil or a screen resolution.
Do not use the illustration as an additional tolerance specification.
"""
from pathlib import Path
import math
from xml.etree import ElementTree as ET
import subprocess
import tempfile

import shapely as s
from shapely import affinity as move

from part_evidence import ROOT,need,verify_sha

TVS="TPD4E05U06DQAR"
PHY="DP83825IRMQR"


def convert(temp,src,page):
    source=ROOT/src["path"]
    verify_sha(source,src["sha256"])
    path=temp/(str(page)+".svg")
    subprocess.run(["pdftocairo","-svg","-f",str(page),"-l",str(page),str(source),str(path)],check=True)
    return path


def art(path,n=32):
    """Undo the PDF transformation, including reversed axes. Points in page units."""
    for a in ET.parse(path).getroot().iter():
        if not a.tag.endswith('}path') or 'stroke-width' not in a.attrib:
            continue
        t=a.get("transform")
        if t is None or not t.startswith('matrix('):continue
        x,r,h,y,u,v=map(float,t[7:-1].split(','))
        d=iter(a.get("d").split())
        def point():
            px,py=float(next(d)),float(next(d))
            return px*x+py*h+u,px*r+py*y+v
        last=None
        for k in d:
            if k in ('M','L'):
                pt=point()
                if k=='L' and last:yield (a.get("stroke"),float(a.get("stroke-width")),[last,pt])
                last=pt
            elif k=='C':
                pa,pb,pc=point(),point(),point()
                pts=[]
                for j in range(n+1):
                    t=j/n
                    pts.append(tuple((1-t)**3*A+3*t*(1-t)**2*B+3*t**2*(1-t)*C+t**3*D for A,B,C,D in zip(last,pa,pb,pc)))
                yield a.get("stroke"),float(a.get("stroke-width")),pts
                last=pc
            elif k!='Z':
                raise ValueError(k)


def profile(path,page,n):
    # Extract land metal, or only the red holes in the stencil. At p32
    # the center ring is the tenth contour. Page 33 includes a fine black
    # overlay of the underlying ground which must not enter the print area.
    need(page in (29,30,32,33) and n>=8,'DQA page or curve sampling')
    for stroke,width,p in art(path,n):
        if width!=(11.811 if page<31 else 7.874):
            continue
        if page in (29,32) and stroke not in ('rgb(0%, 0%, 0%)','rgb(0%, 50.19989%, 100%)'):
            continue
        if page in (30,33) and stroke!='rgb(100%, 0%, 0%)':
            continue
        if all(160<x<320 and 110<y<365 for x,y in p):
            yield p


def closed(segs):
    # Poppler rounds separate endpoints. Allow 0.026 page points
    # (<0.4 µm at the coarser of the two figure scales) to join pieces.
    while segs:
        a=segs.pop()
        while math.dist(a[0],a[-1])>.026:
            candidates=[(i,j) for i,v in enumerate(segs) for j in (0,-1) if math.dist(a[-1],v[j])<=.026]
            need(len(candidates)==1,'Open or ambiguous DQA outline')
            i,d=candidates[0]
            b=segs.pop(i)
            a.extend((b[::-1] if d<0 else b)[1:])
        shape=s.Polygon(a[:-1])
        need(shape.is_valid and shape.area>0.,'Invalid DQA ring')
        yield shape


def dim(g,axis):
    return g.bounds[axis+2]-g.bounds[axis]


def section(g,x):
    return g.intersection(s.LineString([(x,-1.),(x,1.)])).length


def example(paths,page,n=32):
    pieces=list(closed(list(profile(paths[page],page,n))))
    need(len(pieces)==10,'DQA signal and ground count')
    # Identify the eight ordinary contact positions by row. Their outer
    # centers are 4 intervals of 0.5 mm apart. Use the printed pitch.
    by_y=sorted(pieces,key=lambda g:g.centroid.y)
    signal=by_y[:4]+by_y[-4:]
    y0=sum(v.centroid.y for v in signal)*.125
    x0=sum(v.centroid.x for v in signal)*.125
    scale=.25*sum(v.centroid.y-u.centroid.y for u,v in zip(signal[:2],signal[-2:],strict=True))
    need(66.<scale<90.,'TI page scaling')
    def normalize(g):
        return move.affine_transform(g,[1/scale,0.,0.,1/scale,-x0/scale,-y0/scale])
    contacts=[normalize(g) for g in signal]
    def close(a,b):
        need(abs(a-b)<.0007,'Different dimension on page '+str(page))
    for g,dy in zip(contacts,[-1.,-1.,-.5,-.5,.5,.5,1.,1.],strict=True):
        close(abs(g.centroid.x),.835*.5)
        close(g.centroid.y,dy)
        close(dim(g,0),.565)
        close(dim(g,1),.200)
    need(sum(g.centroid.x>0 for g in contacts)==4,'DQA columns')
    rings=sorted([normalize(g) for g in by_y[4:6]],key=lambda g:-g.area)
    hole=s.Polygon()
    if page==32:
        outer,hole=rings
        need(outer.contains(hole),'Missing p32 ground opening')
        close(dim(hole,0),.20)
        close(dim(hole,1),.20)
        close(hole.centroid.x,0.)
        close(hole.centroid.y,0.)
        close(section(outer,0.),.40)
        close(section(outer,.60),.30)
        close(dim(outer,0),1.40)
        g=outer.difference(hole)
    else:
        g=s.union_all(rings)
        need(g.geom_type=='MultiPolygon','Missing gap between ground openings')
        for z in rings:
            close(dim(z,0),.600 if page==33 else .565)
            close(dim(z,1),.360 if page==30 else .400)
            close(section(z,math.copysign(.60,z.centroid.x)),.30 if page==33 else dim(z,1))
        close(rings[0].distance(rings[1]),.200 if page==33 else .270)
    return dict(page=page,drawing='4220328/A' if page<31 else '4230307/A',
         package='DQA0010A' if page<31 else 'DQA0010B',
         layer='metal' if page in (29,32) else 'paste',points_per_mm=scale,
         signal_area_mm2=sum(v.area for v in contacts)/8,ground_mm2=g.area,
         full_center_height_mm=section(g.union(hole),0.),outer_height_mm=section(g,.60),
         center_hole_mm=dim(hole,0) if not hole.is_empty else 0.,
         gap_mm=rings[0].distance(rings[1]) if page!=32 else 0.),g


def datum(path):
    """Distinguish the extension lines at pin 6 from the unscaled text."""
    lines=[(c,w,a[0],a[1])for c,w,a in art(path) if len(a)==2 and abs(a[0][1]-a[1][1])<.01]
    # Select the blue body edge and the two metal segments at pin 6.
    bx,=[r for r in lines if r[1]==8 and '100%' in r[0] and
        405<r[2][1]<406 and abs(r[3][0]-r[2][0])>140.]
    scale=abs(bx[3][0]-bx[2][0])/3.
    base=bx[2][1]
    yy=sorted(a[1] for _,w,a,b in lines if w==8 and
              179.<min(a[0],b[0])<191. and max(a[0],b[0])<191. and 406.<a[1]<419.)
    marks=sorted(a[1] for _,w,a,b in lines if w==3 and
                   156.<min(a[0],b[0])<159. and 173.<max(a[0],b[0])<178. and 405.<a[1]<419.)
    need(len(yy)==len(marks)==2,'Ambiguous corner datum')
    body,metal=yy[1]-base,yy[1]-yy[0]
    need(max(abs(marks[0]-base),abs(marks[1]-yy[1]))<.02 and abs(yy[0]-base)>2.,
         'Reassess the dimension leaders on the corner')
    need(abs(body/scale-.25)<.002 and abs(metal/scale-.20)<.002,'RMQ projection changed')
    return dict(drawing='4221088/B',page=96,pin=6,body_edge_pt=base,inset_edge_pt=yy[0],
            inner_edge_pt=yy[1],first_leader_pt=marks[0],second_leader_pt=marks[1],
            drawn_recess_mm=(yy[0]-base)/scale,body_depth_mm=body/scale,metal_depth_mm=metal/scale,
            origin='body',kind='Illustration anchored to the body. The inset remains a reference dimension.')


def read_art(ti):
    with tempfile.TemporaryDirectory() as tmp:
        folder=Path(tmp)
        paths={i:convert(folder,ti[TVS]['source'],i) for i in (29,30,32,33)}
        first=datum(convert(folder,ti[PHY]['source'],96))
        out={}
        for p in paths:
            old=example(paths,p,16)[1]
            r,g=example(paths,p,64)
            r['refinement_mm2']=abs(g.area-old.area)
            need(r['refinement_mm2']<.00012,'Refine the curved area')
            out[p]=r,g
    return first,out
