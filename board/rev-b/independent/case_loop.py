"""A-U at 10 MHz. Compare the primary modal currents with an independent square mesh."""
import math
import subprocess
import sys
from arch_runtime import inputs as packages
from python_runtime import wheels,with_wheels
from isolate import launch
from provenance import DESIGN,HERE,PCB,read,save,sha

METHOD=('Thomas Guillod’s PyPEEC evaluates six-dimensional Green integrals for '
        'an independent finite-volume mesh of the filled six-layer PCB. Our adapter '
        'supplies the nonuniform layer stack, contacts, posts, matrix-free magnetic '
        'coupling, seven parallel returns and constrained circulating-current solve. '
        'This uses the upstream kernels and a dense reference example, not the upstream '
        'end-to-end circuit solver. See LOOP.md for scope, tolerances and limitations.')
LOCK=HERE/'peec-wheels.json'
ARCH=HERE/'peec-packages.txt'
ART=DESIGN/'out'/'fields'
TAGS=['eddy','eddy_medium','eddy_fine']
# Reject the failed .22 to .16 refinement recorded in LOOP.md. Check
# convergence from .16 to .13 and a fresh half-cell shift at .13.
GRIDS=[(.16,0.,0.),(.13,0.,0.),(.13,.5,.5)]
PORTS=['DC0','DC1','DC2','DC3','BK','BK2','DAMP']
COMMON=['pcb','height','radius','bulk_height','window']
CONTROL='Cube, two-layer dense solve and reversed return'
COMPARE='A-U commutation and reservoir return, 10 MHz at 50.4 V'
# Relative L, R and absolute current fraction gates. Apply to the fine-mesh
# comparison and to within-method refinement separately, before a board run.
LIMITS={'fixed':(.05,.10,.05),'induced':(.10,.20,.05)}
REFINE={'fixed':(.03,.08,.04),'induced':(.05,.15,.04)}


def inputs():
    drivers='peec_grid peec_field peec_primary python_runtime'.split()
    scripts=('magnetics mesh metal loops loop_basis link_caps sheets loads induction '
             'shield eddy_review division').split()
    design='buck bridge catalog design supply link safety feedback network module'.split()
    return [*packages(ARCH),LOCK,*wheels(LOCK),ART/'metal.zip',
            *[ART/'loops'/key/'AU.json' for key in TAGS],
            *[HERE/(name+'.py') for name in drivers],
            *[DESIGN/'fields'/(name+'.py') for name in scripts],
            *[DESIGN/(name+'.py') for name in design]]


def controls(d):
    if not (abs(d['cube_nH']-.1882312645)<1.e-7 and
            abs(d['cube_nH']-d['hand_nH'])<2.e-8 and
            0.<d['differential_nH']<.5*d['aiding_nH'] and
            abs(d['direct_nH']/d['differential_nH']-1.)<1.e-7 and
            0.<=d['far_error']<.002):
        raise ValueError('Reference or polarity control failed')
    return dict(name=CONTROL,status='pass',detail=(
        f"Self {d['cube_nH']:.6f} nH for a 1 mm cube. "
        f"Opposed currents {d['differential_nH']:.6f} nH, "
        f"aiding {d['aiding_nH']:.6f} nH."),results=d)


def check_matched(board,p,q):
    if [a['tag'] for a in p]!=TAGS or [(b['h'],*b['shift']) for b in q]!=GRIDS:
        raise ValueError('Missing or out-of-order meshes')
    for a in p:
        if (a['leg'],a['foil'],a['wall'],a['temp'],a['bus_V'])!=('AU',.035,.025,100.,50.4):
            raise ValueError('Physical conditions do not match')
    for a in p+q:
        if a['pcb']!=board or a['frequency_MHz']!=10. or any(a[k]!=p[0][k] for k in COMMON):
            raise ValueError('Unmatched PCB, excitation, window or component assumptions')
        for k in ['capacitors_nF','losses_mohm']:
            if len(a[k])!=7 or any(not math.isclose(x,y,rel_tol=1.e-8) or x<=0.
                                    for x,y in zip(a[k],p[0][k])):
                raise ValueError('Loaded network differs at '+k)
        for key in LIMITS:
            u=a[key]
            if (list(u['share'])!=PORTS or not all(math.isfinite(v) and v>0. for v in
                   [u['nH'],u['mohm'],*u['share'].values()])):
                raise ValueError('Nonphysical solution or missing reservoir')
    for b in q:
        s=b['solver']
        if not (b['closure_Amm']<1.e-6 and b['vertical_error_nH']<.005 and
                s['relative']<=2.02e-5 and s['max_div_A']<1.e-8 and s['circulation']>0):
            raise ValueError('Conservation or convergence failure')
        for k in LIMITS:
            u=b[k]
            if abs(u['mohm']-u['power_mohm'])>max(.003,.0005*u['mohm']):
                raise ValueError('Loss balance failure')


def compare(board,p,q):
    check_matched(board,p,q)
    errors={}
    issues=[]
    for a,b,label,limits in [
            (p[-1],q[1],'cross',LIMITS),(p[-1],p[-2],'primary_refinement',REFINE),
            (q[1],q[0],'independent_refinement',REFINE),(q[1],q[2],'grid_shift',REFINE)]:
        for mode,lim in limits.items():
            left,right=a[mode],b[mode]
            d=[abs(right[k]/left[k]-1.) for k in ('nH','mohm')]
            d.append(max(abs(right['share'][k]-left['share'][k]) for k in PORTS))
            field=label+'_'+mode
            names=['L_fraction','R_fraction','max_share_A_per_A']
            errors[field]=dict(zip(names,d))
            issues.extend(field+' '+k for k,x,y in zip(names,d,lim) if x>y)
    if any(b['notes'] for b in q):
        issues.append('incomplete contacts')
    a,b=p[-1],q[1]
    detail=(f"Primary and PyPEEC adapter, fixed {a['fixed']['nH']:.3f} and {b['fixed']['nH']:.3f} nH. "
            f"With induced currents {a['induced']['nH']:.3f} and {b['induced']['nH']:.3f} nH, "
            f"{a['induced']['mohm']:.3f} and {b['induced']['mohm']:.3f} mΩ.")
    if issues:
        detail+=' Review '+', '.join(issues)+'.'
    return dict(name=COMPARE,status='disagreement' if issues else 'pass',detail=detail,primary=p,
                independent=q,errors=errors,issues=issues,tolerances=dict(cross=LIMITS,mesh=REFINE))


def validate(record):
    control,match=record['cases']
    import json
    same=lambda x,y:json.dumps(x,sort_keys=True,allow_nan=False)==json.dumps(y,sort_keys=True,allow_nan=False)
    if not (same(control,controls(control['results'])) and
            same(match,compare(record['board_sha256'],match['primary'],match['independent']))):
        raise ValueError('Coverage or comparison changed')


def run(job):
    summary=job.work/'primary.json'
    subprocess.run([sys.executable,'-B',HERE/'peec_primary.py',summary,*TAGS],cwd=DESIGN,
                   check=True,timeout=90,stdout=job.log,stderr=subprocess.STDOUT)
    primary=read(summary)
    if primary[0]['pcb']!=sha(PCB):
        raise ValueError('Stale source')
    spec=job.work/'spec.json'
    save(spec,{k:primary[0][k] for k in COMMON})
    job.retain(summary,spec)
    results=[]
    with with_wheels(LOCK,ARCH) as (mount,env):
        mount.update({'/input/metal.zip':ART/'metal.zip','/input/spec.json':spec})
        for j,(h,x,y) in enumerate(GRIDS):
            print('PyPEEC mesh mm and shift in cells',h,x,y,flush=True)
            folder=job.work/f'grid{j}'
            launch(job.tool,['python3','-B','-u','/adapter/peec_field.py','/input/spec.json',
                             '--mesh',h,'--offset',x,y],folder,run_python=False,
                   mounts=mount,env=env,output=job.log,directory='/work',timeout=720)
            test=folder/'controls.json'
            outcome=folder/f'peec-{h:g}.json'
            job.retain(test,outcome)
            check=controls(read(test))
            if j==0:
                job.case(**check)
            results.append(read(outcome))
    job.case(**compare(sha(PCB),primary,results))
