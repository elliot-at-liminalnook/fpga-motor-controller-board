# SPDX-License-Identifier: GPL-3.0-or-later
"""Offline KiPI direct current solve. Run only inside isolate.launch."""
import gc
import json
from pathlib import Path
import math
import sys
import time
import hashlib
import numpy as np
import scipy
import shapely
sys.path.insert(0, '/adapter')
from cgal_mesh import mesher, triangulate
from kipi import __version__ as kipi_version
from kipi.sources.kicad_pcb.reader import read_board
from kipi.core.model import board as model
from kipi.core.progress import ProgressReporter
from kipi.core.solver import direct
from kipi.dc.solver import fem, post, setup, via_barrel

RHO = 1.72e-5 * (1 + .0039*(100-20))  # ohm mm, 100 C
Z = [0.,.135,.570,.995,1.430,1.565]   # distances from top foil center
LAYERS = ['F.Cu','In1.Cu','In2.Cu','In3.Cu','In4.Cu','B.Cu']
TERMS = dict(branch='R1001.2', AU='Q101.9', AV='Q201.9', AW='Q301.9',
             BU='Q401.9', BV='Q501.9', BW='Q601.9')
OUT = Path('/work')


class Log(ProgressReporter):
    def __init__(self):
        super().__init__()
        self.notes = []

    def message(self, text, level=20):
        if level >= 20:
            print(text, flush=True)
        if level >= 30:
            self.notes.append(str(text))


def write(name, obj):
    (OUT / name).write_text(json.dumps(obj, indent=2, allow_nan=False)+'\n')


def floating(board, solution, area):
    """Locate disconnected patches and identify any pads they touch."""
    mesh = solution.mesh
    free = np.isnan(solution.node_v)
    assert not any(free[nodes].any() for l in mesh.pad_nodes.values() for nodes in l.values())
    dead = free[mesh.tris].all(axis=1)
    assert np.array_equal(dead, free[mesh.tris].any(axis=1))
    result = []
    for layer in mesh.layers:
        mask = (mesh.tri_layer==layer) & dead
        if not mask.any():
            continue
        polys = shapely.polygons(mesh.points[mesh.tris[mask]])
        for shape in shapely.get_parts(shapely.union_all(polys)):
            pads = []
            for pad in board.pads:
                if pad.net==mesh.net and layer in pad.shapes:
                    g = mesher._pad_geom(pad, layer)
                    if g is not None and g.intersection(shape).area>1.e-7:
                        pads.append(pad.footprint+'.'+pad.number)
            data = dict(layer=board.stackup.layer(layer).name, bounds_mm=shape.bounds,
                        area_mm2=shape.area, lands=pads)
            print('ISLAND', data)
            result.append(data)
    assert abs(sum(i['area_mm2'] for i in result)-area[dead].sum()) < 1.e-7
    return result


def calculate(board, label, ports, draws, h, seg, simplify, debug):
    settings = setup.SolveSettings(rho_ohm_mm=RHO, via_rules=[via_barrel.ViaRule('any', .025)],
                                   circle_quad_segs=seg, max_edge_mm=h, simplify_mm=simplify)
    problem = setup.NetProblem(label, [setup.VoltageSource('branch', [ports['branch']], 0.)],
                   [setup.CurrentLoad(key, [ports[key]], amps) for key, amps in draws.items()], settings)
    mesh = mesher.mesh_net(board, label, list(ports.values()), max_edge_mm=h, simplify_mm=simplify,
                           min_edge_mm=h/8, circle_quad_segs=seg, grading=.35, progress=debug)
    assert direct.backend() == 'superlu'
    assert set(mesh.pad_nodes) == set(ports.values())
    _,_,a2 = fem.triangle_geometry(mesh.points,mesh.tris)
    if a2.min() < 1e-9:
        for i in np.argsort(a2)[:4]:
            print('sliver',mesh.tri_layer[i],mesh.points[mesh.tris[i]].tolist(),a2[i])
        print('area under 1e-9, nonpositive', int((a2<1e-9).sum()), int((a2<=0).sum()))
    del a2
    solution = fem.solve(board, mesh, problem, progress=debug)
    power = post.compute_fields(solution)
    stats = power.summary
    assert stats['kcl_error'] < 1.e-6 and stats['energy_balance_error'] < 1.e-6, stats
    drops = {item.name:-1.e3*item.v_mean for item in power.terminals if item.kind == 'load'}
    vias = [[*v.position, v.drill_mm, v.current] for v in power.vias
            if v.kind == 'via' and v.drill_mm < 1.]
    peak = max(vias, key=lambda v:v[3], default=[None, None, None, 0.])
    sheet = [float(power.tri_area[mesh.tri_layer==layer].sum()) for layer in mesh.layers]
    islands = floating(board, solution, power.tri_area)
    info = dict(islands=islands, h_mm=h, circle_segments=4*seg, simplify_mm=simplify, nodes=mesh.n_nodes, faces=mesh.n_tris,
        active_mesh_mm2=sheet, W=stats['power_loss'], barrel_W=stats['power_barrels'],
        terminal_mV=drops, drop_mV=sum(drops[key]*i for key,i in draws.items())/sum(draws.values()),
        via_xy_mm=peak[:2], via_A=peak[3], kcl_fraction=stats['kcl_error'],
        energy_fraction=stats['energy_balance_error'], source_A=stats['source_current_total'])
    print('RESULT', info)
    return info, vias


def controls():
    # Regression for a collinear F.Cu midpoint that produced a spurious face.
    midpoints = np.array([[84.4305,200.292756],[84.425,198.975],
                          [84.42775,199.633878],[85.,199.633878]])
    xy, tri = triangulate(midpoints, np.array([[0,2],[2,1],[1,3],[3,0]]))
    assert len(tri)==2 and min(fem.triangle_geometry(xy, tri)[2]) > .35
    # Full-width electrodes bound a 10 mm run, 2 mm wide. The second case sends
    # the entire current between two parallel plated holes under ideal flat plates.
    def rectangle(x0, x1):
        return model.Poly([(x0,0.),(x1,0.),(x1,2.),(x0,2.)], [])
    def contact(ident, layer, start, stop):
        return model.Pad(ident, 'bar', ident, '1', ((start+stop)/2,1.), 'smd',
                         shapes={layer:[rectangle(start,stop)]})
    stack = model.Stackup([model.CopperLayer(0,'F.Cu',0,.035,1.565),
                           model.CopperLayer(2,'B.Cu',1,.035,0.)],
                          [model.DielectricLayer(1.53,'FR4',4.3,0,2)], 1.6)
    pads = [contact('a',0,0,1),contact('b',0,11,12)]
    source = model.BoardSnapshot('test','',stack,[model.Net(1,'bar')],[],[],pads,[],
                                 [model.Zone('foil','bar','',0,{0:[rectangle(0,12)]})],[])
    ports = dict(branch='a', load='b')
    test, _ = calculate(source,'bar',ports,dict(load=10.),.25,8,0.,Log())
    expected = 10*1.e3*RHO*10/(.035*2)
    assert abs(test['drop_mV']/expected-1) < .001
    vias = [model.Via(str(x),'bar',(x,1.),.4,.8,[0,2]) for x in (1.,3.)]
    pair = model.BoardSnapshot('test','',stack,[model.Net(1,'bar')],[],vias,
                               [contact('a',0,0,4),contact('b',2,0,4)],[],[],[])
    via, currents = calculate(pair,'bar',ports,dict(load=10.),.25,8,0.,Log())
    via_drop = 1.e3*5*1.565*RHO/(math.pi*.025*(.4-.025))
    assert abs(via['drop_mV']/via_drop-1) < 1.e-7
    assert len(currents)==2 and max(abs(x[3]-5) for x in currents) < 1.e-7
    broken = model.BoardSnapshot('test','',stack,[model.Net(1,'bar')],[],[],pads,[],
                         [model.Zone('cut','bar','',0,{0:[rectangle(0,5),rectangle(6,12)]})],[])
    try:
        calculate(broken,'bar',ports,dict(load=10.),.25,8,0.,Log())
    except fem.SolveError as exc:
        failure = str(exc)
        print('OPEN', failure)
        assert any(word in failure.lower() for word in ('path', 'connect', 'reach','isolat'))
    else:
        raise AssertionError('A severed foil must fail')
    write('controls.json', dict(strip_mV=[expected, test['drop_mV']], parallel_mV=[via_drop,via['drop_mV']],
                                parallel_A=[c[3] for c in currents], opened=failure))


def run(steps):
    debug = Log()
    pcb = Path('/input/RevB-H.kicad_pcb')
    board = read_board(pcb, debug)
    copper = board.stackup.copper
    centers = [copper[0].z_mid_mm-c.z_mid_mm for c in copper]
    print('Stack', [(c.name,c.thickness_mm) for c in copper], centers, board.assumed)
    assert board.stackup.from_board and [c.name for c in copper]==LAYERS
    assert np.allclose(centers, Z, atol=1.e-10, rtol=0.)
    assert all(abs(c.thickness_mm-.035)<1.e-10 for c in copper)
    refs = {p.footprint+'.'+p.number:p for p in board.pads if p.net=='LINK'}
    print('Contacts', {p:(refs[p].pad_type,refs[p].position) for p in [*TERMS.values(),'J1101.1','J1201.1']})
    assert all(refs[p].pad_type=='smd' for p in TERMS.values())
    assert all(refs[p].pad_type=='pth' for p in ('J1101.1','J1201.1'))
    ports = {key:refs[p].id for key,p in TERMS.items()}
    report = dict(sha256=hashlib.sha256(pcb.read_bytes()).hexdigest(), version=kipi_version,
        environment=dict(python=sys.version.split()[0], numpy=np.__version__, scipy=scipy.__version__,
            shapely=shapely.__version__, geos=shapely.geos_version_string, linear=direct.backend()),
        ports=TERMS, z_mm=centers, copper_mm=.035, wall_mm=.025, rho_ohm_mm=RHO, celsius=100,
        assumptions=board.assumed, warnings=debug.notes, layers=LAYERS, runs=[])
    original = mesher.net_layer_copper
    def signed_grid(*args, **opts):
        # Repeat on the PCB integer nanometre grid to test false splits at
        # perfectly shared oblique boundaries. Retain the native result too.
        raw = original(*args, **opts)
        parts = shapely.get_parts(raw)
        united = shapely.union_all(parts, grid_size=1.e-6)
        count = len(parts)-len(shapely.get_parts(united))
        if count:
            print('GRID',args[2],count, raw.area, united.area)
            if args[2] == copper[-1].id:
                for item in report['runs'][-1]['islands']:
                    if item['layer'] != 'B.Cu':
                        continue
                    center = shapely.box(*item['bounds_mm']).centroid
                    subset = [p for p in parts if p.distance(center)<.001]
                    if len(subset)==2:
                        item['native_min_gap_mm'] = subset[0].distance(subset[1])
                        item['joined_at_1nm'] = len(shapely.get_parts(
                            shapely.union_all(subset,grid_size=1.e-6)))==1
        return united
    for step in steps:
        mesher.net_layer_copper = signed_grid if step=='grid' else original
        h, seg, simplify = {'coarse':(1.,4,.003), 'medium':(.65,6,.0015),
                            'fine':(.45,8,.0008), 'grid':(.45,8,.0008)}[step]
        start = time.monotonic()
        row, vias = calculate(board,'LINK',ports,{'AW':30.,'BU':30.},h,seg,simplify,debug)
        row['step'] = step
        report['runs'].append(row)
        write(f'{step}_vias.json', vias)
        print('Finished', step, round(time.monotonic()-start,2), 's')
        gc.collect()
    write('feed.json', report)


if __name__ == '__main__':
    if sys.argv[1:] == ['controls']:
        controls()
    else:
        run(sys.argv[1:])
