"""Reproduce selected locked-rotor and current-response cases on motulator."""
import csv
import itertools
import math
from pathlib import Path
import shutil
import sys
from arch_runtime import mounts,environment,inputs as dep
from provenance import HERE,DESIGN,read,save
from isolate import launch

CTRL=DESIGN.parents[1]/'revb'
RTL=CTRL/'rtl'
FPGA=CTRL.parent/'fpga'
SINE=FPGA/'trial/rtl/sin1024.hex'
HDL=(RTL/'correction.sv',RTL/'pair.sv',FPGA/'dual/rtl/foc_core2.v',
     FPGA/'dual/rtl/mul_dsp.v',FPGA/'trial/rtl/pwm3.v')
LOCK=HERE/'motor-packages.txt'
METHOD=('Unmodified motulator synchronous machine and mechanical equations. '
        'Replay terminal voltages from a temporary, instrumented Verilator test fixture. '
        'Keep the floating-neutral and ideal diode solution of the primary locked-rotor test. '
        'Compare separate continuous magnetic states with the stored primary cycle averages. '
        'Check a second, averaged controller against the primary small-signal loop. '
        'Explore load, flux saturation, delay and resonance with that averaged model. '
        'These studies omit the actual board electronics, encoder and mechanical support.')

# Angles in 30 electrical degree units, exactly as in revb/rtl/plant.cpp.
TRACES=[('P',1.,0.),('P',1.,.5),('H',1.,0.),('H',1.,.25),('H',1.,.5),
        ('H',1.,1.),('H',.8,.5),('H',1.2,.5)]


def inputs():
    return [*HDL,SINE,RTL/'plant.cpp',HERE/'motor_observer.hpp',HERE/'motor_field.py',
            *dep(LOCK),*[CTRL/p for p in ['cases.py','profiles.json','projection.py','response.py',
                                       'tuning.py','evidence/intersample.csv','evidence/response-linear.csv']]]


def observe(source):
    for key,text in [('void tick(){','#include "motor_observer.hpp"\n'),
                     ('#ifdef INTERSAMPLE\n    if(capture)cycle_stats','    observer[i].record(i,u);\n'),
                     ('    int skip=40,stop=200;','    ++segment;\n')]:
        if source.count(key)!=1:
            raise ValueError('Test fixture changed, revisit the observation point')
        source=source.replace(key,text+key)
    return source


def setup():
    sys.path.insert(0,str(CTRL))
    import projection,response
    cfg=read(CTRL/'profiles.json')
    kp,ki=response.gains(1.,1.)
    if any((RTL/'pair.sv').read_text().count(tag)!=1 for tag in
           [f".kp(HEAVY ? 16'd{kp}",f".ki(HEAVY ? 16'd{ki}",".id_ref(16'd0)",'LIM=HEAVY ? 16\'sd12288']):
        raise ValueError('Reconcile current-controller gains')
    if not (cfg['H']['L']==16.e-6 and cfg['H']['R']==.039 and cfg['H']['span']==80 and
            cfg['control_hz']==20000 and projection.SCALE==519):
        raise ValueError('Reconcile the analytical motor model')
    linear=[]
    for r,v,d in itertools.product((.8,1.,1.2),(36.,48.,50.4),(1,2)):
        fc,bw,pm,over,res=response.linear(kp,ki,r,v,d)
        linear.append(dict(ratio=r,bus=v,delay=d,primary_fc_Hz=fc,primary_bw_Hz=bw,primary_pm_deg=pm,
                           primary_pct=over,primary_residual_A=res))
    with (CTRL/'evidence/response-linear.csv').open() as f:
        rows=[r for r in csv.DictReader(f) if (int(r['kp']),int(r['ki']))==(kp,ki)]
    if len(rows)!=12:
        raise ValueError('Revisit the primary linear design grid')
    for r in rows:
        expected,=[z for z in linear if z['ratio']==float(r['L_ratio']) and
                  z['bus']==float(r['bus']) and z['delay']==int(r['delay'])]
        for key,src in [('primary_fc_Hz','crossover_Hz'),('primary_bw_Hz','bandwidth_Hz'),
                     ('primary_pm_deg','phase_deg'),('primary_pct','overshoot_pct')]:
            if not math.isclose(expected[key],float(r[src]),rel_tol=1.e-7,abs_tol=1.e-8):
                raise ValueError('Primary response mismatch at '+src)
        if response_ok(expected,primary=True)!=bool(int(r['pass_model'])):
            raise ValueError('Primary response classification changed')
    cfg.update(linear=linear,kp=kp,ki=ki,scale=projection.SCALE,n_p=7)
    return cfg


def fixture(work,tool,packages,env):
    for fp in [*HDL,SINE,HERE/'motor_observer.hpp']:
        shutil.copyfile(fp,work/fp.name)
    (work/'plant.cpp').write_text(observe((RTL/'plant.cpp').read_text()))
    def execute(cmd,name,timeout):
        with (work/name).open('w') as f:
            launch(tool,cmd,work,mounts=packages,env=env,directory='/work',
                   run_python=False,output=f,timeout=timeout)
    execute(['bash','-ec','verilator --version; g++ --version | head -1'], 'versions.txt',10)
    for p in ('H','P'):
        execute(['verilator','--cc','--exe','--build','-j','1','--top-module','pair','-Wno-WIDTH',
                 '-GCOMPENSATE=1','-GHEAVY='+str(int(p=='H')),'-CFLAGS','-DRTL_CHECK -DINTERSAMPLE',
                 '--Mdir','sim'+p,*[i.name for i in HDL],'plant.cpp'],'build'+p+'.log',125)
    field_names=(CTRL/'evidence/intersample.csv').read_text().splitlines()[0].split(',')
    with (CTRL/'evidence/intersample.csv').open() as f:
        baseline=list(csv.DictReader(f))
    output=[]
    for i,(profile,ratio,angle) in enumerate(TRACES):
        prefix=f'replay{i}'
        name=prefix+'.log'
        execute(['./sim'+profile+'/Vpair',str(int(profile=='H')),'2','-2',str(angle),str(ratio)],name,30)
        for axis in ('A','B'):
            (work/(axis+'.csv')).rename(work/(prefix+axis+'.csv'))
        with (work/name).open() as f:
            rows=list(csv.DictReader(f,fieldnames=field_names))
        ref=[t for t in baseline if (t['profile'],float(t['L_ratio']),float(t['angle']))==(profile,ratio,angle)]
        assert len(rows)==len(ref)==6
        for a,b in zip(rows,ref,strict=True):
            for k in field_names:
                if a[k]!=b[k] and (k=='profile' or not math.isclose(float(a[k]),float(b[k]),abs_tol=1.e-9)):
                    raise ValueError(f'Fixture changed {profile} {ratio} {angle} {k} {a[k]} {b[k]}')
        output.append(dict(prefix=prefix,profile=profile,ratio=ratio,angle=angle))
    return output


def verdict(condition):
    return 'pass' if condition else 'disagreement'


def run(job):
    work=job.work
    cfg=setup()
    with mounts(LOCK) as packages:
        env=environment()
        env['VERILATOR_ROOT']='/packages/usr/share/verilator'
        env['PYTHONPATH']='/tool:/adapter:'+env['PYTHONPATH']
        cfg['traces']=fixture(work,job.tool,packages,env)
        save(work/'setup.json',cfg)
        job.retain(work/'versions.txt',work/'setup.json',work/'plant.cpp',*work.glob('build*.log'),
                   *work.glob('replay*'))
        launch(job.tool,['python3','-B','-P','-u','/adapter/motor_field.py'],work,
               mounts=packages,env=env,directory='/work',run_python=False,timeout=750)
    job.retain(work/'motor.json',*work.glob('motor-*.csv'))
    result=read(work/'motor.json')
    job.data['backends']=(work/'versions.txt').read_text().splitlines()+result['versions']
    for case in assess(result):
        job.case(**case)

def response_ok(r,primary=False):
    prefix='primary' if primary else 'motulator'
    return (r['primary_bw_Hz']>=1000. and r['primary_pm_deg']>=45.
            and r[prefix+'_pct']<=15. and r[prefix+'_residual_A']<1.e-6)


def compare_replay(x):
    rows=x['replay']
    expected={(p,l,30.*t,ax,n) for p,l,t in TRACES for ax in 'AB' for n in range(3)}
    actual={(r['profile'],r['L_ratio'],r['angle_deg'],r['axis'],r['window']) for r in rows}
    if len(rows)!=48 or actual!=expected:
        raise ValueError('Incomplete motor replay')
    for r in rows:
        order=(1.,-1.,0.)[r['window']]
        request=(.05 if r['profile']=='H' else .005)*order*(1. if r['axis']=='A' else -1.)
        if (r['request_A']!=request or r['ticks']!=288000 or r['intervals']<=0 or
            r['intervals']>r['ticks'] or r['observed_peak_A']<0.):
            raise ValueError('Bad command, phase or capture interval')
        err=max(abs(r['primary_'+col+'_A']-r['observed_'+col+'_A']) for col in ('mean','rms','peak'))
        if err!=r['error_A']:
            raise ValueError('Stale waveform agreement')
    error=max(q['error_A'] for q in rows)
    phase=max(q['peak_phase_error_A'] for q in rows)
    torque=max(q['torque_identity_Nm'] for q in rows)
    refine=x['refine_A']
    # The primary CSV rounds six significant figures. 5 µA covers half a
    # last place below 10 A. Full precision endpoints must agree within 1 µA.
    return dict(error_A=error,phase_A=phase,identity_Nm=torque,step_A=refine,
                ok=error<=5.e-6 and phase<=1.e-6 and torque<1.e-9 and refine<1.e-6)


def assess(x):
    cases=[]
    def add(name,condition,detail,**metrics):
        cases.append(dict(name=name,status=verdict(condition),detail=detail,**metrics))
    m=compare_replay(x)
    add('Locked rotor replay',m['ok'],f"48 windows with opposed axes and a return to zero. "
         f"Largest mean, RMS or peak error {1.e6*m['error_A']:.3g} µA vs 5 µA limit. "
         f"Phase endpoint error {1.e6*m['phase_A']:.3g} µA and step change {1.e6*m['step_A']:.3g} µA "
         "vs 1 µA each. The same terminal voltage history drives both models.",**m)
    swap=x['swap_A']
    add('Swapped phase fixture',m['ok'] and swap>.04,
        f"Interchanging V and W changes a q-axis result by {1000.*swap:.3f} mA. "
        "Require more than 40 mA for a 50 mA command.",delta_A=swap)
    delay=x['delay']
    if len(delay)!=18 or {(t['ratio'],t['bus'],t['delay']) for t in delay}!=set(
            itertools.product((.8,1.,1.2),(36.,48.,50.4),(1,2))):
        raise ValueError('Incomplete delay coverage')
    error=max(abs(t['motulator_pct']-t['primary_pct']) for t in delay)
    refine=max(t['refine_pp'] for t in delay)
    matches=all(t['delay']==t['first_active'] and response_ok(t)==response_ok(t,True) for t in delay)
    add('Current step comparison',matches and max(error,refine)<.001,
        f"18 steps at 1 A. Maximum overshoot difference {error:.3g} percentage points, "
        f"step refinement {refine:.3g}. Allow 0.001 percentage points. "
        "The primary calculation supplies frequency and phase margins.",delta_pp=error,refine_pp=refine)
    for d in [1,2]:
        rows=[q for q in delay if q['delay']==d]
        fails=[q for q in rows if not response_ok(q)]
        top=max(rows,key=lambda q:q['motulator_pct'])
        add(f"H response at {d*50} µs",not fails,
            f"{len(fails)} of 9 cases miss the primary response targets. "
            f"Largest overshoot {top['motulator_pct']:.3f}% at {top['bus']:g} V and "
            f"{16.*top['ratio']:.1f} µH. Require at most 15%, at least 45° and 1 kHz, "
            "then less than 1 µA residual. Delay is an assumption.",failed=fails)
    spring=x['spring']
    add('Free shaft check',spring['momentum_error_Nms']<1.e-10 and
          spring['angle_error_rad']<1.e-7 and abs(spring['damped_Hz']-89.95949)<.00001,
          f"90 Hz shaft with 3% damping. Maximum angle error {spring['angle_error_rad']:.3g} rad "
          "vs the analytic response. Limits 0.1 µrad and 1e-10 N m s angular momentum.",**spring)
    rows=x['motion']
    if len(rows)!=8 or {q['name'] for q in rows}!={'reverse','reverse-flex','reverse-sat',
               'reverse-hot','reverse-delay','hold','hold-flex','hold-hot'}:
        raise ValueError('Missing motion experiment')
    peak=max(q['refine_peak_A'] for q in rows)
    pos=max(q['refine_travel_mrad'] for q in rows)
    ene=max(q['work_error_J'] for q in rows)
    ang=max(q['angle_error'] for q in rows)
    add('Motion numerical checks',peak<.01 and pos<.01 and ene<1.e-4 and ang<1.e-7,
          f"Refining from one to two integration steps changes peaks by {peak:.4g} A and "
          f"{pos:.4g} mrad. Energy imbalance {ene:.3g} J. Limits 0.01 A, 0.01 mrad, "
          "0.1 mJ and 1e-7 phasor mismatch.",refine_A=peak,refine_mrad=pos,error_J=ene,angle_error=ang)
    reverse=[r for r in rows if r['mode']=='reverse']
    hold=[r for r in rows if r['mode']=='hold']
    assert len(hold)==3 and len(reverse)==5
    positive=all(t['speed_before_reversal_rad_s']>0. and t['reversal_ms'] is not None and
                 0.<t['reversal_ms']<80. and t['final_speed_rad_s']<0. and t['returned_J']>0.
                 for t in reverse)
    recovered=all(t['peak_deflection_mrad']>.01 and abs(t['end_mrad'])<.01*t['peak_deflection_mrad']
                  for t in hold)
    add('Synthetic movement',positive and recovered,
         f"Five ±30 A reversals, peak q current {max(t['peak_iq_A'] for t in reverse):.2f} A. "
         f"Three powered holds, peak output offset {max(t['peak_deflection_mrad'] for t in hold):.3f} mrad. "
         "Check load reversal within the pulse, returned terminal energy and recovery below 1% "
         "of peak displacement after load removal. Averaged voltage and ideal feedback only.",
         reverse_ok=positive,recovered=recovered)
    return cases


def validate(record):
    names={Path(p).name for p in record['files']}
    need={'motor.json','setup.json','motor-replay.csv','motor-swapped.csv','motor-delay.csv',
          'motor-motion.csv','motor-refined.csv','buildH.log','buildP.log','plant.cpp','versions.txt'}
    need|={f'replay{i}'+suffix for i in range(len(TRACES)) for suffix in ('.log','A.csv','B.csv')}
    if not need<=names:
        raise ValueError('Incomplete trace files')
    path,=[p for p in record['files'] if Path(p).name=='motor.json']
    result=read(CTRL.parent/path)
    if record['cases']!=assess(result):
        raise ValueError('Inconsistent motor status')
