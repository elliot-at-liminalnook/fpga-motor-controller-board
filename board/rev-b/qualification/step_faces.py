"""Read the supplier's pinned STEP in the same isolated CadQuery as clearance."""
import json
from pathlib import Path
import sys

sys.path[:0]=['/adapter','/cq',*map(str,sorted(Path('/wheels').iterdir()))]
from cadquery.occ_impl.shapes import Shape
from OCP.IFSelect import IFSelect_RetDone
from OCP.STEPControl import STEPControl_Reader
from solid_run import self_check


def box(obj):
    b=obj.BoundingBox()
    return [round(v,8) for v in (b.xmin,b.ymin,b.zmin,b.xmax,b.ymax,b.zmax)]


def scan(solid,i):
    """All planes parallel to the mounting surface, facing the board."""
    valid=solid.isValid()
    bounds=box(solid)
    surfaces=[]
    for j,face in enumerate(solid.Faces()):
        if face.geomType()!='PLANE' or face.normalAt().z>-.99999999:
            continue
        lo=box(face)
        if lo[-1]-lo[2]>2e-5:
            raise ValueError('Inclined face')
        points,cells=face.tessellate(.00005,.025)
        points=[[round(v.x,8),round(v.y,8)] for v in points]
        surfaces.append(dict(j=j,box=lo,area=face.Area(),xy=points,cells=cells))
    return dict(i=i,box=bounds,valid=valid,volume=solid.Volume(),planes=surfaces)


def main():
    result=self_check()
    reader=STEPControl_Reader()
    if reader.ReadFile('/input/part.stp')!=IFSelect_RetDone or reader.TransferRoots()!=1:
        raise ValueError('STEP read failed')
    shape=Shape.cast(reader.OneShape())
    result.update(box=box(shape),solids=[scan(s,i) for i,s in enumerate(shape.Solids())])
    Path('/work/planes.json').write_text(json.dumps(result,allow_nan=False))


if __name__=='__main__':
    main()
