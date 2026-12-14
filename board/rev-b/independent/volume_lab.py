"""Run only inside the isolated PCB Thermal Lab runtime.

Mesh real copper and voids. No resistor-body proxies for the transistors.
Apply the losses as surface flux to the two exposed drain lands and tag
the separate underside contact after conversion with ElmerGrid.
"""
import json
import math
import os
from pathlib import Path
import resource
import shutil
import subprocess
import sys
from zipfile import ZipFile

import numpy as np
import shapely as s

sys.path[:0]=['/tool/src',os.environ['GMSH']+'/lib/python3.13/site-packages']
import gmsh
from pcb_thermal import geometry,worker,solver

OUT=Path('/work')
BIN=Path(os.environ['ELMER_HOME'])/'bin'
METAL=Path('/input/metal.zip')
LAYERS=['F.Cu','In1.Cu','In2.Cu','In3.Cu','In4.Cu','B.Cu']
FILM=1500.
AIR=7.
THICK=1.600
KFR=.30
KCU=390.


def save(path,value):
    path.write_text(json.dumps(value,indent=2,allow_nan=False)+'\n')


def polygons(g):
    return [dict(outer=list(p.exterior.coords),
                 holes=[list(r.coords) for r in p.interiors]) for p in geometry.parts(g)]


def make_stack(layers,split=1):
    result=[]
    top=0.
    for name,kind,d in layers:
        count=split if kind!='copper' else 1
        for i in range(count):
            t=float(d)/count
            result.append(dict(name=name,kind='copper' if kind=='copper' else 'dielectric',
                          thickness_mm=t,z_top_mm=round(top,9),z_bottom_mm=round(top-t,9)))
            top-=t
    if not math.isclose(-top,THICK):
        raise ValueError('Stack thickness changed')
    return result


def materials():
    return dict(fr4=dict(k=[KFR]*3,density=1850.,heat_capacity=1100.),
                copper=dict(k=[KCU]*3,density=8960.,heat_capacity=385.))


def case(box,step,grid):
    return dict(sources=dict(refs=[]),geometry=dict(mode='crop',crop_mm=box,plating_mm=.025,
            solder_mm=.1,resistor_body_mm=[1.,1.,.7]),materials=materials(),
            mesh=dict(fine_mm=step,coarse_mm=step,scale=1.,overlay_grid_mm=grid))


def slab():
    # Reference for the source sign, units, surface weighting and cooling contact.
    region=[0.,0.,10.,10.]
    rect=s.box(*region)
    # The tool requires a named copper level. No foil is flashed there,
    # so the unresolved area is the same FR4 as the core.
    m=dict(stackup=make_stack([('F.Cu','copper',.035),('sheet','core',THICK-.035)],2),
           copper=[],components=[],outline=polygons(s.box(-1.,-1.,11.,11.)),
           soldermask_openings={'F.Mask':[],'B.Mask':[]},holes=[])
    p=dict(region=region,land={'coupon':region},watts={'coupon':1.},air=0.,
           film=FILM,contact_limit_mm=10.,holes=0)
    return m,p


def actual(detail,split):
    spec=json.loads(Path('/input/spec.json').read_text())
    if (spec['air'],spec['film'],spec['foil_k'],spec['core_k'])!=(AIR,FILM,KCU,KFR):
        raise ValueError('Mismatched film or conductivities')
    rect=s.box(*spec['region'])
    holes=[]
    pads={}
    layers=[[] for _ in LAYERS]
    flash=[]
    with ZipFile(METAL) as archive:
        meta=json.loads(archive.read('manifest.json'))
        if meta['format']!=2 or meta['sha256']!=spec['pcb'] or meta['layers']!=LAYERS:
            raise ValueError('Stale or incomplete metal')
        for net in meta['nets']:
            def item(key):
                return s.from_wkb(archive.read(f"{net['id']}/{key}.wkb"))
            for k,layer in enumerate(layers):
                geom=item(k)
                if geom.intersects(rect):
                    # A tangency to the cropping boundary is a line or
                    # point and carries no sheet conductance. Retain areas.
                    layer.extend(geometry.parts(s.intersection(geom,rect)))
            for name in spec['watts']:
                if name+'.9' in net['pads']:
                    g=item(name+'.9')
                    if not g.equals(s.box(*spec['land'][name])) or not rect.covers(g):
                        raise ValueError('Changed drain pad '+name)
                    pads[name]=g
            for x,y,d,_,present in net['barrels']:
                point=s.Point(x,y)
                if point.distance(rect)>d/2:
                    continue
                if (not rect.contains(point) or point.distance(rect.boundary)<=d/2 or
                       present!=[0,1,2,3,4,5] or d<=.05):
                    raise ValueError('Partial hole in crop')
                # Input metal already cuts the outside of every drilled via.
                # Fill just that void before the lab removes the finished bore
                # and adds 25 um of plated wall out to the drilled diameter.
                flash.append(point.buffer(d/2+.002,quad_segs=12))
                holes.append(dict(center=[x,y],drill=[d-.05]*2,plated=True,layers=LAYERS))
        if len(holes)!=spec['holes'] or len(pads)!=2:
            raise ValueError('Changes to via count or land inventory')
    copper=[]
    before=[]
    after=[]
    plug=s.union_all(flash)
    for name,regions,target in zip(LAYERS,layers,spec['area_mm2'],strict=True):
        foil=s.union_all(regions,grid_size=.000001)
        if abs(foil.area-target)>.001 or plug.difference(foil).area>len(holes)*.073:
            raise ValueError('Foil or plated hole mismatch')
        filled=s.union(foil,plug,grid_size=.000001)
        # Do not remove thin lands in a coarse solve. Quantify the area change.
        subset=s.simplify(filled,detail,preserve_topology=True)
        if abs(subset.area-filled.area)>filled.area*.0025:
            raise ValueError(f'Copper changed by more than 0.25% on {name}')
        before.append(foil.area)
        after.append(subset.area-filled.area)
        copper.append(dict(kind='foil',layer=name,polygons=polygons(subset)))
    # No separate mask layer in either heat model. The effective film includes
    # the sheet and mounting interface. Use the lab's two contour slots only
    # to imprint the precise thermal load and underside contact boundaries.
    left,top,right,bottom=spec['region']
    mount=s.box(left,top,right,spec['contact_limit_mm'])
    mesh_lines={'F.Mask':polygons(s.union_all(list(pads.values()))),'B.Mask':polygons(mount)}
    board=dict(components=[],copper=copper,outline=polygons(rect.buffer(2.,join_style=2)),
         holes=holes,stackup=make_stack(meta['stack'],split),soldermask_openings=mesh_lines)
    spec.update(foil_area_mm2=before,area_change_mm2=after,split=split,chord_mm=detail)
    return board,spec


def command(where,name,cmd):
    log=where/(name+'.log')
    with log.open('w') as f:
        r=subprocess.run(cmd,cwd=where,stdout=f,stderr=subprocess.STDOUT,timeout=600)
    if r.returncode:
        print(log.read_text(errors='replace')[-1400:])
        raise ValueError(f'{name} failed with status {r.returncode}')
    return log


def surfaces(directory,p,meta):
    # Verify original physical tags first. Then subdivide 101 for the flux
    # patches and underside contact. Vertical crop and bore walls insulated.
    grid=directory/'mesh'
    log=command(directory,'grid',[BIN/'.ElmerGrid-wrapped','14','2','board.msh','-out','mesh'])
    worker.audit_conversion(directory/'physical-groups.json',grid,log)
    nodes=np.loadtxt(grid/'mesh.nodes',ndmin=2)
    assert np.array_equal(nodes[:,0],np.arange(len(nodes))+1)
    xyz=nodes[:,2:]
    table=grid/'mesh.boundary'
    text=table.read_text().splitlines()
    shutil.copyfile(table,directory/'unmodified.boundary')
    ids=[]
    faces=[]
    for j,line in enumerate(text):
        record=list(map(int,line.split()))
        if record[4]==303:
            ids.append(j)
            faces.append(np.array(record[5:])-1)
        elif record[4]==404:
            record[1]=102
            text[j]=' '.join(map(str,record))
        else:
            raise ValueError('Unexpected boundary element')
    faces=np.array(faces)
    pts=xyz[faces]
    mid=pts.mean(axis=1)*1.e3
    areas=np.linalg.norm(np.cross(pts[:,1]-pts[:,0],pts[:,2]-pts[:,0]),axis=1)*.5
    if min(areas)<=3.e-16 or np.ptp(pts[:,:,2],axis=1).max()>1.e-12:
        raise ValueError('Degenerate or non-horizontal facet')
    front=abs(mid[:,2])<1.e-7
    assert np.all(front|(abs(mid[:,2]+THICK)<1.e-7))
    groups=np.where((~front)&(mid[:,1]<p['contact_limit_mm']),103,101)
    boundary={}
    for j,(ref,box) in enumerate(p['land'].items(),start=104):
        l,t,r,b=box
        covered=front&(mid[:,0]>=l)&(mid[:,0]<=r)&(mid[:,1]>=t)&(mid[:,1]<=b)
        projected=areas[covered].sum()
        if abs(projected*1.e6-(r-l)*(b-t))>.001:
            raise ValueError('Changed power footprint '+ref)
        groups[covered]=j
        boundary[ref]=dict(id=j,area_m2=projected)
    if not np.any(groups==103):
        raise ValueError('Missing underside contact')
    for i,k in zip(ids,groups):
        line=text[i].split()
        line[1]=str(k)
        text[i]=' '.join(line)
    table.write_text('\n'.join(text)+'\n')
    save(directory/'interfaces.json',dict(heater=boundary,underside_m2=areas[groups==103].sum(),
           other_m2=areas[groups==101].sum(),nodes=len(nodes)))
    return boundary,(xyz,faces,areas,groups)

def deck(meta,p,boundary,film):
    lines=['Check Keywords Warn','Header','  Mesh DB "." "mesh"','End',
           'Simulation','  Max Output Level = 5','  Coordinate System = Cartesian 3D',
           '  Simulation Type = Steady State','  Steady State Max Iterations = 1',
           '  Output File = "heat.result"','  Output File Final Only = Logical True',
           'End','Constants','End','Equation 1','  Active Solvers(1) = 1','End',
           'Solver 1','  Equation = Heat Equation','  Procedure = "HeatSolve" "HeatSolver"',
           '  Variable = Temperature','  Variable Dofs = 1',
           '  Linear System Solver = Iterative','  Linear System Iterative Method = CG',
           '  Linear System Symmetric = Logical True','  Linear System Preconditioning = ILU1',
           '  Linear System Abort Not Converged = Logical True',
           '  Linear System Convergence Tolerance = 1.e-10',
           '  Linear System Max Iterations = 8000','  Linear System Residual Output = 100',
           '  Nonlinear System Max Iterations = 1','  Stabilize = Logical False','End']
    for j,(identifier,body) in enumerate(meta['bodies'].items(),start=1):
        m=materials()[body['material']]
        lines.extend([f'Body {j}',f'  Target Bodies(1) = {identifier}',
                      '  Equation = 1',f'  Material = {j}','End',f'Material {j}',
                      f'  Heat Conductivity = {m["k"][0]}',f'  Density = {m["density"]}',
                      f'  Heat Capacity = {m["heat_capacity"]}','End'])
    groups=[(102,0.,0.),(103,film,0.)]
    if len(boundary)>1:
        groups.append((101,p['air'],0.))
    for ref,item in boundary.items():
        groups.append((item['id'],p['air'],p['watts'][ref]/item['area_m2']))
    for j,(tag,h,q) in enumerate(groups,1):
        lines.extend([f'Boundary Condition {j}',f'  Target Boundaries(1) = {tag}',
                      '  Heat Flux BC = Logical True',f'  Heat Flux = {q:.15g}',
                      f'  Heat Transfer Coefficient = {h}','  External Temperature = 0.','End'])
    return '\n'.join(lines)+'\n'


def field(path,n):
    lines=path.read_text().splitlines()
    start=next(i for i,line in enumerate(lines) if line.strip().startswith('Perm:'))
    if 'NULL' in lines[start]:
        t=np.array([float(a) for a in lines[start+1:start+n+1]])
    else:
        pairs=np.array([list(map(int,l.split())) for l in lines[start+1:start+n+1]])
        for key in pairs.T:
            assert np.array_equal(np.sort(key),np.arange(n)+1)
        # Elmer ASCII 3 writes full-field scalar samples in node order.
        # The permutation is internal to its solve. Check the table and
        # verify every node of an analytical slab before accepting a run.
        assert np.array_equal(pairs[:,0],np.arange(n)+1)
        t=np.array([float(a) for a in lines[start+n+1:start+2*n+1]])
    if t.shape!=(n,) or np.any(~np.isfinite(t)):
        raise ValueError('Invalid heat output')
    return t


def solve(folder,meta,p,bc,mesh,film):
    name=f'case-{film:g}'
    (folder/(name+'.sif')).write_text(deck(meta,p,bc,film))
    log=command(folder,name,[BIN/'.ElmerSolver_mpi-wrapped',name+'.sif'])
    solver.verify_log(log)
    result=folder/'mesh'/'heat.result'
    xyz,faces,areas,groups=mesh
    values=field(result,len(xyz))
    result.rename(folder/(name+'.result'))
    if 'coupon' in p['watts']:
        np.testing.assert_allclose(values,60.+xyz[:,2]*10000./KFR,atol=1.e-5,rtol=0.)
    elif folder.name=='fine':
        front=faces[np.abs(xyz[faces[:,0],2])<1.e-10]
        ids,order=np.unique(front.ravel(),return_inverse=True)
        np.savez(folder/f'front-{film:g}.npz',xy_mm=xyz[ids,:2]*1.e3,
                 K=values[ids],tri=order.reshape(-1,3))
    t=values[faces].mean(axis=1)
    h=np.where(groups==103,film,p['air'])
    flow=t*areas*h
    power=sum(p['watts'].values())
    error=abs(flow.sum()/power-1.)
    if error>.001 or min(values)<-1.e-7:
        raise ValueError(f'Check power {error}, temperatures {min(values)},{max(values)}')
    mean={}
    for key,data in bc.items():
        choose=groups==data['id']
        mean[key]=np.average(t[choose],weights=areas[choose])
    return dict(film=film,mean_K=mean,peak_K=float(values.max()),min_K=float(values.min()),
                flux_W=flow[groups==103].sum(),air_W=flow[groups!=103].sum(),balance_fraction=error,
                peak_mm=list(xyz[values.argmax()]*1.e3))


def study(tag,step,grid,chord,split):
    control=tag=='slab'
    folder=OUT/tag
    folder.mkdir()
    board,p=slab() if control else actual(chord,split)
    cfg=case(p['region'],step,grid)
    save(folder/'conditions.json',p)
    save(folder/'parameters.json',cfg)
    meta=geometry.mesh(board,cfg,dict(resistors={}),folder)
    boundary,mesh=surfaces(folder,p,meta)
    if len(mesh[0])>440000:
        raise ValueError('Exceeds local allocation for 3D solve')
    print('Solving',tag,len(mesh[0]),'nodes',flush=True)
    results=[solve(folder,meta,p,boundary,mesh,h)
             for h in ([FILM] if control else [FILM,2*FILM])]
    if control and abs(results[0]['peak_K']-60.)>.001:
        raise ValueError('1D slab regression failed')
    data=dict(tag=tag,spec=p,gmsh_version=gmsh.__version__,settings=cfg,
              nodes=len(mesh[0]),results=results,
              peak_solver_MiB=resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss/1024.)
    print('Result',tag,results,flush=True)
    save(folder/'result.json',data)


if __name__=='__main__':
    limit=5200*1024**2
    resource.setrlimit(resource.RLIMIT_AS,(limit,limit))
    for mode in sys.argv[1:]:
        key,step,grid,chord,split=mode.split(',')
        study(key,float(step),float(grid),float(chord),int(split))
