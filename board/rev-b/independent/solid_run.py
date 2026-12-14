"""Run CadQuery on explicit numerical mechanical inputs, in isolate.launch."""
import math
from pathlib import Path
import json
import sys

sys.path[:0]=['/adapter','/cq',*map(str,sorted(Path('/wheels').iterdir()))]
from cadquery.occ_impl.shapes import Solid
from cadquery.occ_impl.geom import Vector
import OCP
from vtkmodules.vtkCommonCore import vtkVersion


def self_check():
    a=Solid.makeBox(2.,4.,5.)
    b=Solid.makeBox(2.,4.,5.,Vector(2.25,0.,0.))
    c=Solid.makeBox(2.,4.,5.,Vector(1.75,0.,0.))
    d=Solid.makeCylinder(.25,3.,Vector(2.5,1.,0.))
    result=dict(volume_mm3=a.Volume(),gap_mm=a.distance(b),
                cylinder_gap_mm=a.distance(d),overlap_mm3=a.intersect(c).Volume())
    expected=dict(volume_mm3=40.,gap_mm=.25,cylinder_gap_mm=.25,overlap_mm3=5.)
    if any(abs(result[k]-v)>1e-7 for k,v in expected.items()):
        raise ValueError(str(result))
    return dict(check=result,ocp=OCP.__version__,vtk=vtkVersion.GetVTKVersion())


def make(r):
    x,y,z,w,h,t=(r[k] for k in ('x','y','z','w','h','dz'))
    # KiCad top view uses +Y down. Export right-handed CAD with a +Z top.
    if r['cylinder']:
        return Solid.makeCylinder(w*.5,t,Vector(x,-y,z))
    return Solid.makeBox(w,h,t,Vector(x-w/2,-y-h/2,z))


def panel(solid,board,lateral=0.,height=0.):
    # At nominal length the lip is 12.70 mm from the package center.
    # The trial opening is the minimum limit in the manufacturer's drawing.
    # Put a section of the lower panel across the board thickness to
    # capture interference on this side, without a guessed outer case.
    bounds=solid.BoundingBox()
    x=bounds.center.x+12.7-2.03
    y=bounds.center.y
    slab=Solid.makeBox(1.,34.,20.,Vector(x,y-17.,-3.))
    window=Solid.makeBox(2.,16.5,13.95,Vector(x-.5,y-8.25+lateral,height))
    body=slab.cut(window)
    return dict(signed_gap_mm=x-board.BoundingBox().xmax,
                panel_distance_mm=body.distance(board),
                board_collision_mm3=body.intersect(board).Volume(),
                jack_collision_mm3=body.intersect(solid).Volume())


def scenarios(solids,board):
    jack=solids['J2401']
    old=jack.translate((280.89-jack.BoundingBox().center.x,0,0))
    # Only use the copper locations from the loaded variant. The earlier
    # jack variant still occupied a continuous board at the panel section.
    original=panel(old,board)
    trial=panel(jack,board)
    # Give the original arrangement the intended 4 mm correction.
    candidate=panel(old.translate((4.,0,0)),board)
    return dict(jack=trial,previous=original,candidate=candidate,
                side_trial=panel(jack,board,lateral=.10),height_trial=panel(jack,board,height=-.2))


def fit(a,b):
    return a.intersect(b).Volume()


def check_input(g):
    solids={r['id']:make(r) for r in g['models']}
    if len(solids)!=len(g['models']) or not all(s.isValid() for s in solids.values()):
        raise ValueError('Missing, duplicate or invalid solid')
    w,h,t=g['size_mm']
    laminate=Solid.makeBox(w,h,t,Vector(0.,-h,-t))
    drills=[Solid.makeCylinder(p['d']/2,t+2,Vector(p['x'],-p['y'],-t-1)) for p in g['holes']]
    board=laminate.cut(*drills)
    expected=t*(w*h-sum(math.pi*(p['d']*.5)**2 for p in g['holes']))
    if not board.isValid() or abs(expected-board.Volume())>1.e-5:
        raise ValueError('Overlapping, omitted or off-board drills')
    report=dict(self_test=self_check(),board_sha256=g['board_sha256'],count=len(solids),
                laminate_volume_mm3=board.Volume(),**scenarios(solids,board))
    report['separations']=[[a,b,solids[a].distance(solids[b])] for a,b in g['pairs']]
    # Check the housing interference at every mating half, including cable
    # insertion, plus the gap between rear cooling and actual terminals.
    typed={r['id']:r['kind'] for r in g['models']}
    rear=[i for i,k in typed.items() if k in ('spacer','rear lead')]
    report['thermal_strip_mm']={name:min((solids[name].distance(solids[i]),i) for i in rear)
                for name in ('PadA','PadB','BarA','BarB')}
    report['module_mm']=min((solids['SOM'].distance(a),key) for key,a in solids.items()
                           if typed[key] in ('component','wire','mount') and key not in ('J2501','J2502'))
    # Access for each JST mating housing, same cross-section, 15 mm above.
    access={}
    for r in g['models']:
        if not r['mpn'].startswith('BM'):
            continue
        tool=make(dict(r,z=r['dz'],dz=15.))
        obstacles=[(key,a) for key,a in solids.items() if a.BoundingBox().zmax>r['dz']+1e-6]
        access[r['id']]=min((tool.distance(a),key) for key,a in obstacles)
    report['vertical_entry_mm']=access
    # Deliberate mistakes, confined to duplicate solids.
    offset=solids['R1333'].BoundingBox().center-solids['U1301'].BoundingBox().center
    offset.z=0.
    target=solids['R1333'].translate(-offset)
    tip=solids['J101-rear0'].BoundingBox().center
    shifted=solids['BarA'].translate((0,tip.y-solids['BarA'].BoundingBox().center.y,0))
    post=solids['H1'].BoundingBox().center
    wide=Solid.makeCylinder(2.5,1.5,Vector(post.x,post.y,0.))
    report['mutations_mm3']={'body':fit(target,solids['U1301']),
        'rear lead':fit(shifted,solids['J101-rear0']),'post':fit(wide,solids['J2501']),
        'module':fit(solids['SOM'].translate((0.,0.,-.65)),board),
        'panel':report['previous']['board_collision_mm3']}
    return report,board,solids


def main():
    if '--check' in sys.argv:
        print(self_check())
        return
    geometry=json.loads(Path('/input/geometry.json').read_text())
    report,board,solids=check_input(geometry)
    out=Path('/work')
    (out/'fit.json').write_text(json.dumps(report,indent=1,allow_nan=False)+'\n')
    print({k:v for k,v in report.items() if k!='separations'},flush=True)
    if '--step' in sys.argv:
        from step_out import send
        send(geometry,board,solids,out)


if __name__=='__main__':
    main()
