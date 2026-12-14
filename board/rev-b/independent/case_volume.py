"""Matched local heat transfer test at the hottest B-U half bridge."""
from pathlib import Path
import math
import subprocess
import sys
from provenance import DESIGN,HERE,PCB,read,sha
from isolate import launch
from nix_runtime import PREFIX,runtime

METHOD=('Gerhard Malberg’s PCB Thermal Lab prepares the stack, meshes the actual via barrels '
        'and foil with Gmsh and audits the Elmer conversion. The adapter imprints the two '
        'drain footprints and underside contact, then applies matched surface heat fluxes '
        'in ElmerSolver. The local side walls are insulated. This isolates switch-to-mount '
        'temperature rise. It omits the rest of the board and package junctions. See VOLUME.md.')
LOCK=HERE/'volume-runtime.json'
RUNS=['slab,1,0.001,0,1','coarse,1,0.005,0.012,1','fine,0.60,0.002,0.006,2']
F=DESIGN/'fields'
ART=DESIGN/'out'/'fields'
KEYS=['Q401','Q402']
PADS={1500.:'Current interface',3000.:'Twice the contact conductance'}


def inputs():
    fields=('metal loads sheets loops division loop_basis winding_spice induction rail_result '
            'rail_budget device edge_deck edge_measure edge_sweep drive_cases heat_load mapping plate '
            'plate_solve').split()
    return [HERE/'volume_view.py',HERE/'volume_primary.py',HERE/'volume_lab.py',HERE/'nix_runtime.py',LOCK,ART/'metal.zip',
            ART/'loops'/'eddy'/'AU.json',*[F/(k+'.py') for k in fields],
            *[DESIGN/(k+'.py') for k in 'bridge design buck supply link module safety feedback network catalog'.split()]]


def analytical(d):
    first,=d['results']
    if (d['tag']!='slab' or d['gmsh_version']!='4.15.2' or
        not (abs(first['mean_K']['coupon']-60.)<.001 and abs(first['min_K']-20./3.)<.001
             and abs(first['peak_K']-60.)<.001 and abs(first['flux_W']-1.)<.0001)):
        raise ValueError('Analytical slab temperature or energy failed')
    return dict(name='1 W through a 10 × 10 × 1.6 mm homogeneous slab',status='pass',
                detail=f"Calculated rise 60 K. Elmer {first['peak_K']:.6f} K over {d['nodes']} nodes. "
                'Every node matches the analytical profile within 0.00001 K.',slab=d)


def compare(sha256,p,series):
    if len(p)!=3 or [row[0]['cell_mm'] for row in p]!=[1.,.5,.25]:
        raise ValueError('Missing primary mesh')
    a,b=series
    if ([a['tag'],b['tag']]!=['coarse','fine'] or not 0<a['nodes']<b['nodes']
        or any(len(u)!=2 for u in [*p,a['results'],b['results']])):
        raise ValueError('Missing refinement or cooling option')
    for study,opt in zip(series,RUNS[1:],strict=True):
        _,size,grid,chord,count=opt.split(',')
        s=study['spec']
        mesh=study['settings']['mesh']
        if (mesh['fine_mm']!=float(size) or mesh['coarse_mm']!=float(size) or
            mesh['overlay_grid_mm']!=float(grid) or s['split']!=int(count) or
            s['chord_mm']!=float(chord) or s['land']!=a['spec']['land'] or
            s['area_mm2']!=a['spec']['area_mm2'] or len(s['area_mm2'])!=6):
            raise ValueError('Changed mesh or foil')
        if (s['pcb']!=sha256 or s['region']!=[236,194,264,212] or s['contact_limit_mm']!=210.
            or (s['film'],s['air'],s['foil_k'],s['core_k'])!=(1500.,7.,390.,.30)
            or s['holes']<=0 or study['gmsh_version']!='4.15.2'
            or s['watts']!=a['spec']['watts'] or s['holes']!=a['spec']['holes']
            or set(s['watts'])!=set(KEYS) or min(s['watts'].values())<=0.
            or any(not 0.<=u['balance_fraction']<=.001 for u in study['results'])):
            raise ValueError('Unmatched heat, geometry or conservation')
    power=sum(a['spec']['watts'].values())
    cases=[]
    for i,(film,title) in enumerate(PADS.items()):
        coarse,fine=[u['results'][i] for u in series]
        y,z=p[1][i],p[2][i]
        for q in [coarse,fine,p[0][i],y,z]:
            if (q['film']!=film or set(q['mean_K'])!=set(KEYS) or q['air_W']<0. or
                   not 0.<=q['balance_fraction']<=.001 or
                   not abs((q['flux_W']+q['air_W'])/power-1.)<=.001 or
                   not (0.<q['flux_W']<=power*1.001 and
                        0.<min(q['mean_K'].values())<=max(q['mean_K'].values())<=q['peak_K']<1000.)):
                raise ValueError('Invalid measurement or heat not conserved')
        issues=[]
        errors={}
        for left,right,key,tol in [(z,fine,'cross',.10),(z,y,'primary_mesh',.05),
                                   (fine,coarse,'lab_mesh',.05)]:
            out={ref:abs(left['mean_K'][ref]-right['mean_K'][ref])/left['mean_K'][ref] for ref in KEYS}
            out['peak']=abs(left['peak_K']-right['peak_K'])/left['peak_K']
            errors[key]=out
            issues.extend(key+' '+k for k,v in out.items() if v>tol)
        detail=(f"{power:.3f} W on the two drain pads, {film:g} W/(m²·K). Primary and Elmer "
                f"Q401 rises {z['mean_K']['Q401']:.2f} and {fine['mean_K']['Q401']:.2f} K, "
                f"Q402 {z['mean_K']['Q402']:.2f} and {fine['mean_K']['Q402']:.2f} K, "
                f"peak {z['peak_K']:.2f} and {fine['peak_K']:.2f} K.")
        if issues:
            detail+=' Review '+', '.join(issues)+'.'
        cases.append(dict(name=title,status='disagreement' if issues else 'pass',detail=detail,
            errors_fraction=errors,issues=issues,criteria_fraction=dict(cross=.10,mesh=.05)))
    return cases


def validate(record):
    if record.get('runtime')!=read(LOCK)['packages']:
        raise ValueError('Missing solver pins')
    runtime(LOCK)
    item,*rest=record['cases']
    if (item!=analytical(item['slab']) or
        rest!=compare(record['board_sha256'],record['primary'],record['volume'])):
        raise ValueError('Inconsistent 3D evidence')


def run(job):
    mount=runtime(LOCK)
    job.data['runtime']=read(LOCK)['packages']
    base=job.work/'primary'
    base.mkdir()
    aux=job.work/'lab'
    print('Solving primary 28 × 18 mm B-U crop',flush=True)
    subprocess.run([sys.executable,'-B','-u',HERE/'volume_primary.py',base],cwd=DESIGN,
                   check=True,timeout=240,stdout=job.log,stderr=subprocess.STDOUT)
    mount.update({'/input/metal.zip':ART/'metal.zip','/input/spec.json':base/'spec.json'})
    job.retain(*base.glob('*.npy'),*base.glob('*.json'),*base.glob('spice_*/*.json'))
    elmer,gmsh=[PREFIX+item for item in read(LOCK)['top']]
    env=dict(ELMER_HOME=elmer,ELMER_LIB=elmer+'/share/elmersolver/lib',
             ELMER_SOLVER_HOME=elmer+'/share/elmersolver',GMSH=gmsh,OMPI_MCA_btl='self',
             OMPI_MCA_pml='ob1',OMP_NUM_THREADS='1')
    for opt in RUNS:
        tag=opt.split(',')[0]
        print('PCB Thermal Lab',tag,flush=True)
        launch(job.tool,['python3','-B','-u','/adapter/volume_lab.py',opt],aux,
               env=env,mounts=mount,output=job.log,run_python=False,directory='/work',timeout=1400)
        folder=aux/tag
        job.retain(*folder.glob('*.npz'),*folder.glob('*.json'),*folder.glob('*.log'),*folder.glob('*.sif'),
                   *folder.glob('*.result'),folder/'board.msh',*sorted((folder/'mesh').glob('mesh.*')),
                   folder/'mesh/conversion-audit.json')
        if tag=='slab':
            job.case(**analytical(read(folder/'result.json')))
    subprocess.run([sys.executable,'-B',HERE/'volume_view.py',job.work],check=True,
                   timeout=60,stdout=job.log,stderr=subprocess.STDOUT)
    job.retain(job.work/'BU-local.png')
    job.data['primary']=read(base/'primary.json')
    job.data['volume']=[read(aux/t/'result.json') for t in ['coarse','fine']]
    for row in compare(sha(PCB),job.data['primary'],job.data['volume']):
        job.case(**row)
