"""Compare two thermal models with common motor and power inputs."""
from pathlib import Path
import subprocess
import sys
from provenance import DESIGN, HERE, PCB, sha, read
from isolate import launch

F = DESIGN / 'fields'
ART = DESIGN / 'out' / 'fields'
METHOD = ('PoeAlex’s KiCad Thermal Sim, unmodified Python API and native C++ core compiled '
          'locally. The adapter supplies the heat array and two insulated contact rectangles. '
          'The native board reader and thermal operator provide the independent values. '
          'The common-link check substitutes our conductances and heat capacities for diagnosis only. '
          'The 30 A study uses 45 °C air and 2 K/W frame or 1 K/W heatsink. See THERMAL.md.')
NATIVE = 'libthermalsim_core.so'
COOL = ('frame','sink')


def inputs():
    scripts = ('plate plate_solve heat_load tests_plate plate_plot figures sheets loads metal mesh mapping '
               'rail_budget edge_measure edge_deck edge_sweep device drive_cases loops division '
               'winding_spice induction loop_basis').split()
    design = ('buck bridge catalog design supply link safety feedback network module').split()
    return [HERE/'thermal_sim.py',ART/'loops'/'eddy'/'AU.json',ART/'metal.zip',
            *[F/(n+'.py') for n in scripts],*[DESIGN/(n+'.py') for n in design]]


def compare(job, base, independent):
    sha256=sha(PCB)
    primary={h:read(base/f'main_30_{h:g}.json') for h in (2.,1.,.5)}
    power=read(base/'loss.json')
    if power['pcb']!=sha256 or power['file_sha256']!=sha(base/'load.npz'):
        raise ValueError('Outdated heat inputs')
    watts=power['loads']['30']['total_W']
    if not all(r['board']==sha256 and abs(r['total_W']-watts)<1.e-8 for r in primary.values()):
        raise ValueError('Primary result and board disagree')
    grids={}
    controls={}
    for name in ('steady','response','common'):
        result=read(independent/(name+'.json'))
        if result['board']!=sha256 or result['heat']!=power['file_sha256']:
            raise ValueError(f'Mismatched independent input for {name}')
        controls[name]=result['control']
        for g in result['grid']:
            if abs(g['heat_W']-watts)>1.e-8 or g['contact_mm2']!=13952.:
                raise ValueError('Applied boundary conditions differ')
            for k,c in g['cases'].items():
                if abs(c['input_W']-watts)>1.e-6 or c['residual']>2.e-6:
                    raise ValueError('Independent heat or residual check failed')
            grids[(name,g['pitch_mm'])]=g
    def verdict(ok):
        return 'pass' if ok else 'disagreement'
    if any(abs(c['expected_C']-c['measured_C'])>=.001 or abs(c['body_C']-49.)>=.001
           for c in controls.values()):
        raise ValueError('Uniform thermal column control failed')
    job.case('Columns and common heat input','pass',
             f"Both models receive {watts:.3f} W. The uniform column gives 50.060 °C. "
             "The shared body reaches 49.000 °C.",controls=controls,heating=power)
    values={}
    same=[]
    time=[]
    for cooler in COOL:
        for sec in (0,1,10,60):
            p=primary[2.]['steady' if not sec else 'transient']
            if sec:
                p=p[str(float(sec))]
            q=grids['common',2.]['cases'][f'same_links_{cooler}_{sec}']
            same.append(dict(seconds=sec,cooling=cooler,
                       max_error_C=abs(q['peak_C']-p[cooler]['max_C']),
                       body_error_C=abs(q['sink_C']-p[cooler]['body_C'])))
    diff=max(max(r['max_error_C'],r['body_error_C']) for r in same)
    job.case('Numerical control on identical 2 mm thermal links',verdict(diff<.1),
             f"Largest difference {diff:.4f} °C at equilibrium or 1, 10 and 60 s. "
             "This checks the equation solvers only.",errors=same)
    for cooler in COOL:
        a=[primary[h]['steady'][cooler] for h in (2,1,.5)]
        b=[grids['steady',h]['cases'][f'native_{cooler}_0'] for h in (1.,.5,.25)]
        i,j=a[-1],b[-1]
        pair=lambda x,y:max(abs(v-w) for v,w in zip(x['banks_C'],y['banks_C'],strict=True))
        diff=pair(i,j)
        refinement=max(pair(a[-2],i),pair(b[-2],j))
        body=abs(i['body_C']-j['sink_C'])
        values[cooler]=dict(primary=a,independent=b,max_bank_error_C=diff,
                            refinement_C=refinement,body_error_C=body)
        job.case(cooler.title()+' cooling at equilibrium',verdict(diff<=5 and refinement<=5 and body<=2),
                 f"Primary and independent power-stage peaks {max(i['banks_C']):.1f} and "
                 f"{max(j['banks_C']):.1f} °C. Largest final mesh shift {refinement:.1f} °C. "
                 f"Mount temperatures {i['body_C']:.1f} and {j['sink_C']:.1f} °C. "
                 "Both power stages exceed the provisional 110 °C screen.",**values[cooler])
        for sec in (1,10,60):
            a=primary[1.]['transient'][str(float(sec))][cooler]
            b=grids['response',1.]['cases'][f'native_{cooler}_{sec}']
            fine=grids['response',.5]['cases'][f'native_{cooler}_{sec}']
            time.append(dict(seconds=sec,cooling=cooler,primary=a,independent=b,
                             independent_fine=fine,refinement_C=pair(b,fine),
                             max_bank_error_C=pair(a,b),body_error_C=abs(a['body_C']-b['sink_C'])))
    whole=max(abs(r['primary'][-1]['max_C']-r['independent'][-1]['peak_C']) for r in values.values())
    moved=max(abs(r['primary'][-1]['max_C']-r['primary'][-2]['max_C']) for r in values.values())
    job.case('Whole PCB including module interface',verdict(max(moved,whole)<=5.),
             f"Global peaks differ by up to {whole:.1f} °C. Refining the primary grid changes "
             f"the maximum by up to {moved:.1f} °C. Module heat enters through its connector pads. "
             "The module’s own heat paths need characterization.")
    diff=max(r['max_bank_error_C'] for r in time)
    traces=[r[field] for r in time for field in ('independent','independent_fine')]
    bal=max(r['balance']['eps_rel'] for r in traces)
    absolute=max(r['balance']['eps_abs'] for r in traces)
    job.case('Warm-up at 1, 10 and 60 seconds',verdict(diff<=5. and bal<=.005),
             f"Largest 1 mm grid power-stage difference {diff:.1f} °C. "
             f"Maximum reported energy imbalance {absolute:.2f} J ({100*bal:.3f}%). "
             "Retain the upstream absolute energy warnings. No boost time is verified.",response=time)
    job.data['hold']='Power-stage temperatures exceed the screen while a nearby sensor can remain below trip.'
    job.data['inputs_W']=watts


def compile_core(job,work):
    launch(job.tool,['g++','-O3','-fno-fast-math','-fopenmp','-shared','-fPIC','-std=c++17',
                     'native/thermalsim_core.cpp','-o','/work/'+NATIVE],work,
                     run_python=False,timeout=180,output=job.log)
    job.retain(work/NATIVE)


def run(job):
    base=job.work/'primary'
    aux=job.work/'independent'
    base.mkdir()
    def local(script,*params):
        print('Thermal',script,*params,flush=True)
        subprocess.run([sys.executable,'-B','-u',str(F/script),*params],
                       cwd=DESIGN,check=True,timeout=1200,stdout=job.log,stderr=subprocess.STDOUT)
    local('tests_plate.py','-v')
    local('heat_load.py','--out',base)
    local('plate.py','--out',base)
    local('plate_solve.py','--out',base,'--h','2','1','--transient')
    local('plate_solve.py','--out',base,'--h','.5')
    compile_core(job,aux)
    for tag,args in [('steady',['--h','1','.5','.25']),('response',['--h','1','.5','--transient']),
                     ('common',['--mode','same_links','--h','2','--transient'])]:
        print('KiCad Thermal Sim',tag,flush=True)
        launch(job.tool,['/adapter/thermal_sim.py','--out',tag,*args],aux,
               board=PCB,env={'THERMALSIM_HEADLESS':'1','THERMALSIM_NATIVE_CORE':'/work/'+NATIVE},
               mounts={'/loads':base},output=job.log,timeout=1200)
    compare(job,base,aux)
    local('plate_plot.py',base,aux)
    job.retain(*base.glob('*.json'),*base.glob('*.csv'),*aux.glob('*.json'),*base.glob('*.png'),
               *[base/f'main_30_0.5_{k}.npz' for k in COOL],base/'load.npz',
               *[aux/f'30_0.25_native_{k}_0.npz' for k in COOL])
