"""CadQuery secondary checks. Runs inside the namespace set up by cad.py."""
from pathlib import Path
import json
import sys
sys.path[:0]=['/cq',*map(str,sorted(Path('/wheels').iterdir()))]
from cadquery.occ_impl.shapes import Solid
from cadquery.occ_impl.geom import Vector
import OCP
from vtkmodules.vtkCommonCore import vtkVersion


def box(p,size):
    return Solid.makeBox(*size,Vector(*p))


def cylinder(p,radius,length,axis):
    return Solid.makeCylinder(radius,length,Vector(*p),Vector(*axis))


def sanity():
    # Gap, interference, an offset cross bore and a clearance.
    from math import pi
    a=box([0.,0.,0.],[4.,5.,6.])
    b=box([4.7,1.,1.],[3.,3.,1.])
    c=cylinder([-1.,2.,2.],1.,6.,[1.,0.,0.])
    d=a.cut(c)
    check=[a.Volume()-120.,a.distance(b)-.7,d.Volume()-(120.-4.*pi),
           a.intersect(c).Volume()-4.*pi]
    if max(map(abs,check))>1.e-7: raise ValueError('solid check')
    return dict(residual=[round(e,9)+0. for e in check],vtk=vtkVersion.GetVTKVersion(),ocp=OCP.__version__)


def shape(s):
    obj=box(s['at'],s['size']) if 'size' in s else cylinder(s['at'],s['radius'],s['length'],s['axis'])
    for op in s.get('cuts',[]): obj=obj.cut(shape(op))
    return obj


def study(row):
    solid={k:shape(v) for k,v in row['pieces'].items()}
    pairs={}
    for a,b in row['inspect']:
        gap=solid[a].distance(solid[b])
        vol=solid[a].intersect(solid[b]).Volume() if gap<.00001 else 0.
        pairs[a+'+'+b]=[round(gap,7)+0.,round(vol,7)+0.]
    return dict(key=row['key'],measure=pairs,
            volume={k:round(v.Volume(),5) for k,v in solid.items()})


if __name__=='__main__':
    results=dict(meta=sanity(),rows=[study(x) for x in json.loads(Path('cases.json').read_text())])
    Path('results.json').write_text(json.dumps(results,allow_nan=False))
