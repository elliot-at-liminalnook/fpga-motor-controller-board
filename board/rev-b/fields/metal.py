"""Read the six filled layers and actual flashes. Units here are mm.

Run after ERC, parity and a filled DRC. This code does not fill a zone or
interpret the placement source. It reads KiCad's saved result. Each net's
mask is a union before subtracting drill voids. A net with no name can
include disconnected tabs and tooling metal. Only named nets conduct.
"""
from collections import defaultdict
from dataclasses import dataclass,field
from hashlib import sha256
import json
import re
from pathlib import Path
import sys
from zipfile import ZipFile, ZIP_DEFLATED

import numpy as np
import shapely as s
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from design import BASE,CAD,OUT,LEGS,table

BOARD=CAD/(BASE+'.kicad_pcb')
FOLDER=OUT/'fields'
CACHE=FOLDER/'metal.zip'
LAYERS=['F.Cu','In1.Cu','In2.Cu','In3.Cu','In4.Cu','B.Cu']
# Nominal positions of the foil centers in a 1.60 mm board.
FOIL=np.array([.035]*6)
Z=FOIL/2+np.r_[0.,np.cumsum(FOIL[:-1]+[.10,.40,.39,.40,.10])]
assert abs(Z[-1]+FOIL[-1]/2-1.6)<1.e-12


def stack(path):
    """Reject coefficient tables for a different laminate."""
    text=path.read_text()[:16384].split('(stackup',1)[1].split('(copper_finish',1)[0]
    data=re.findall(r'\(layer "([^"]+)"\s+\(type "(copper|core|prepreg)"\)\s+\(thickness ([0-9.]+)\)',text)
    assert len(data)==11 and [a[0] for a in data[::2]]==LAYERS
    foil=np.array([float(a[2]) for a in data[::2]])
    gaps=np.array([float(a[2]) for a in data[1::2]])
    assert np.array_equal(foil,FOIL)
    assert np.allclose(foil*.5+np.r_[0.,np.cumsum(foil[:-1]+gaps)],Z,atol=1.e-12,rtol=0)
    return data


def digest(path=BOARD):
    return sha256(path.read_bytes()).hexdigest()


@dataclass
class Metal:
    net:str
    layers:list=field(default_factory=list)
    barrels:list=field(default_factory=list)   # x,y,diameter,pad or empty,flash layers
    pads:dict=field(default_factory=dict)      # REF.PAD -> union on F.Cu
    tracks:list=field(default_factory=list)    # layer, width, x1, y1, x2, y2

    def write(self,z,n):
        def put(key,g):
            z.writestr(f'{n}/{key}.wkb',s.to_wkb(g,byte_order=1))
        for i,g in enumerate(self.layers):
            put(i,g)
        for p,g in self.pads.items():
            put(p,g)
        return dict(net=self.net,id=n,barrels=self.barrels,
                    tracks=self.tracks,pads=sorted(self.pads))


class Cache:
    def __init__(self,path=CACHE,board=BOARD):
        self.path=path
        with ZipFile(path) as z:
            self.header=json.loads(z.read('manifest.json'))
        assert self.header['format']==2 and self.header['layers']==LAYERS
        if board is not None:
            assert self.header['sha256']==digest(board),'Stale geometry, rebuild the cache'
        self.nets={n['net']:n for n in self.header['nets']}

    def read(self,name):
        m,=self.many([name])
        return m

    def many(self,names=None):
        with ZipFile(self.path) as z:
            for name in (self.nets if names is None else names):
                a=self.nets[name]
                def geom(key):
                    return s.from_wkb(z.read(f"{a['id']}/{key}.wkb"))
                # A trial may remove a trace or alter which layers carry a
                # via. Give each read fresh records, including the nested
                # list of flashed layers. Never mutate the source manifest.
                barrels=[[*b[:-1],b[-1].copy()] for b in a['barrels']]
                yield Metal(name,[geom(i) for i in range(6)],barrels,
                            {p:geom(p) for p in a['pads']},[v.copy() for v in a['tracks']])


def patches(ps):
    def loop(r):
        return [(p.x*1.e-6,p.y*1.e-6) for j in range(r.PointCount()) if (p:=r.CPoint(j)) is not None]
    for i in range(ps.OutlineCount()):
        g=s.Polygon(loop(ps.Outline(i)),[loop(ps.Hole(i,j)) for j in range(ps.HoleCount(i))])
        if not g.is_valid:
            # Filled KiCad holes can use a seam traversed in both directions.
            # Require the resulting area to match the oriented loop integral.
            a=g.area
            g=g.buffer(0)
            assert abs(a-g.area)<1.e-6 and g.is_valid,(a,g.area)
        if not g.is_empty:
            yield g


def disk(x,y,r):
    # Chord error under 0.5 um for ordinary 0.30 mm drills.
    return s.Point(x,y).buffer(r,quad_segs=12 if r<=.4 else 48)


def polys(g):
    if g.geom_type=='Polygon':
        if g.area>0:
            yield g
    elif g.geom_type in ('MultiPolygon','GeometryCollection'):
        for a in g.geoms:
            yield from polys(a)


def collect(board,only=None):
    import pcbnew as k
    ids=[board.GetLayerID(n) for n in LAYERS]
    assert len(set(ids))==6 and board.GetCopperLayerCount()==6
    nets={}
    holes=[]
    def metal(net):
        if net not in nets:
            nets[net]=Metal(net,[[] for i in ids])
        return nets[net]
    for z in board.Zones():
        if z.GetIsRuleArea() or (only is not None and z.GetNetname() not in only):
            continue
        assert z.GetNetname() and z.IsFilled()
        m=metal(z.GetNetname())
        for i,l in enumerate(ids):
            if z.IsOnLayer(l):
                m.layers[i].extend(patches(z.GetFilledPolysList(l)))
    print('Zones read',flush=True)
    def add(a,ref=''):
        if only is not None and a.GetNetname() not in only:
            return
        via=isinstance(a,k.PCB_VIA)
        x,y=(i/1.e6 for i in a.GetPosition())
        d=(a.GetDrillValue() if via else a.GetDrillSize().x if ref else 0)/1.e6
        if ref and d:
            assert a.GetDrillSize().x==a.GetDrillSize().y and a.GetDrillShape()==k.PAD_DRILL_SHAPE_CIRCLE
            if a.GetAttribute()==k.PAD_ATTRIB_NPTH:
                assert not a.GetNetname()
                holes.append([x,y,d,ref])
                return
        if via:
            assert a.TopLayer()==ids[0] and a.BottomLayer()==ids[-1]
        m=metal(a.GetNetname())
        if not (via or ref):
            assert type(a)==k.PCB_TRACK
            m.tracks.append([ids.index(a.GetLayer()),a.GetWidth()/1.e6,
                             *(u/1.e6 for u in [*a.GetStart(),*a.GetEnd()])])
        flashed=[]
        for i,l in enumerate(ids):
            if not a.IsOnLayer(l) or ((via or ref) and not a.FlashLayer(l)):
                continue
            flashed.append(i)
            if via or (ref and a.GetShape()==k.PAD_SHAPE_CIRCLE):
                r=(a.GetWidth(l) if via else a.GetSize().x)/2.e6
                if ref:
                    assert a.GetSize().y==a.GetSize().x and a.GetOffset().x==a.GetOffset().y==0
                p=disk(x,y,r)
            elif ref:
                ps=k.SHAPE_POLY_SET()
                a.TransformShapeToPolygon(ps,l,0,1000,k.ERROR_INSIDE)
                p=s.union_all(list(patches(ps)))
            else:
                p=s.LineString([(u.x/1e6,u.y/1e6) for u in (a.GetStart(),a.GetEnd())]).buffer(
                        a.GetWidth()/2.e6,quad_segs=12)
            assert p.area>0
            m.layers[i].append(p)
            if ref and i==0:
                m.pads[ref]=p if ref not in m.pads else m.pads[ref].union(p)
        if d:
            assert m.net and flashed==list(range(6))
            m.barrels.append([x,y,d,ref,flashed])
        elif ref:
            assert flashed in ([],[0]),('unexpected assembly side',ref,flashed)
    for t in board.GetTracks():
        add(t)
    for f in board.GetFootprints():
        for p in f.Pads():
            add(p,f.GetReference()+'.'+p.GetNumber())
    for g in board.GetDrawings():
        assert g.GetLayer() not in ids
    return nets,holes


def consolidate(m):
    m.barrels.sort()
    m.tracks.sort()
    drills=s.union_all([disk(x,y,d/2) for x,y,d,*_ in m.barrels])
    for i,items in enumerate(m.layers):
        if not items:
            assert not m.barrels
            m.layers[i]=s.Polygon()
            continue
        # Snap coincident endpoints to the KiCad 1 nm integer grid.
        g=s.union_all(items,grid_size=.000001)
        assert g.is_valid
        if m.barrels:
            u=g.difference(drills,grid_size=.000001)
            assert abs(g.area-u.area-drills.area)<.003,(m.net,i,g.area-u.area,drills.area)
            g=u
        assert g.is_valid and g.area>0
        m.layers[i]=g
    return m


def run(board,folder):
    import pcbnew as k
    folder.mkdir(exist_ok=True,parents=True)
    rev=digest(board)
    print(k.GetBuildVersion(),board,rev)
    nets,holes=collect(k.LoadBoard(str(board.resolve())))
    print(len(nets),'net names',len(holes),'mechanical holes',flush=True)
    rows=[]
    head=dict(format=2,sha256=rev,layers=LAYERS,holes=holes,nets=[],stack=stack(board))
    temp=folder/'new-metal.tmp'
    with ZipFile(temp,'w',compression=ZIP_DEFLATED,compresslevel=3) as z:
        for i,name in enumerate(sorted(nets)):
            m=consolidate(nets[name])
            head['nets'].append(m.write(z,i))
            row=[name,len(m.barrels),len(m.pads),len(m.tracks),
                 *(round(p.area,6) for p in m.layers),
                 sum(s.get_num_coordinates(p) for p in m.layers)]
            rows.append(row)
            if name in ['AU_SW','AU_MOTOR','LINK','FEED','GND','3V3','DRV15','5V']:
                print(*row,flush=True)
        z.writestr('manifest.json',json.dumps(head,sort_keys=True,separators=(',',':')))
    assert digest(board)==rev
    c=Cache(temp,board)
    assert list(c.nets)==sorted(nets)
    for name in ['LINK','GND','AU_SW','FEED']:
        m=c.read(name)
        assert all(g.equals_exact(h,0.) for g,h in zip(m.layers,nets[name].layers))
    table(folder/'copper.csv','Net Holes Pads Tracks '+' '.join(LAYERS)+' Points',rows)
    temp.replace(folder/'metal.zip')
    print('Plated holes',sum(a[1] for a in rows),'tracks',sum(a[3] for a in rows),
          'copper area by layer mm²',np.round(np.array([r[4:10] for r in rows]).sum(0),2))


if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser()
    p.add_argument('--board',type=Path,default=BOARD)
    p.add_argument('--out',type=Path,default=FOLDER)
    a=p.parse_args()
    run(a.board,a.out)
