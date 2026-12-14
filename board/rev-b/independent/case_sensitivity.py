"""Global uncertainty ranking on the protection, current control and heat models."""
import sys
from arch_runtime import PYTHON,mounts,environment,inputs as dep
from provenance import HERE,DESIGN,PCB,sha,read,save
from isolate import launch

FIELDS=DESIGN/'fields'
ART=DESIGN/'out'/'fields'
HEAT=ART/'heat'
CTRL=DESIGN.parents[1]/'revb'
METHOD=('SALib by Takuya Iwanaga, Will Usher, Jon Herman and contributors. Unmodified seeded '
        'Sobol sampling and analysis, no second-order estimates. First and total indices for '
        'independent uniform study ranges. 8192 base samples against 2048, 100 bootstrap draws. '
        'The adapter solves the split detector charge, H current-loop response and a thermal '
        'projection checked against full 30 A per motor steady solutions. These results rank '
        'model variation and do not predict rates of failure.')


def inputs():
    files='desat boost_screen detect_fitted plate plate_solve heat_load mapping metal loads sheets rail_budget edge_deck edge_sweep drive_cases'
    return [HERE/'sensitivity_models.py',HERE/'sensitivity_basis.py',*dep(PYTHON),
            *[FIELDS/(n+'.py') for n in files.split()],
            *[DESIGN/(n+'.py') for n in 'design bridge catalog'.split()],
            *[CTRL/n for n in ('profiles.json','rtl/pair.sv','projection.py','response.py','cases.py','tuning.py','motor.py')],
            ART/'metal.zip',HEAT/'primary_2.npz',HEAT/'loss.json',HEAT/'load.npz',
            HEAT/'main_30_2.json',HEAT/'main_30_1.json',
            *[HEAT/f'spice_{i}'/'switch.json' for i in (30,-15)]]


def detector_check():
    import numpy as np
    from dataclasses import replace
    from desat import check_parts,corners
    from sensitivity_models import detect,assisted
    from detect_fitted import actual, estimate
    values=check_parts()
    result=[]
    for name,case in corners().items():
        if name=='only':
            continue
        for far in ('','NZ'):
            d=replace(case,remote=far)
            vector=np.array([[d.zener,d.bat,d.wiring,d.sense,d.external,d.current,
                              d.extra,d.threshold-d.initial,d.series]])
            got=float(1000.*detect(vector,bool(far))[0])
            check=d.split()
            result.append(dict(name=name,placement=far or 'local',primary_ns=check,
                         study_ns=got,error_ns=abs(got-check)))
        if name!='start':
            d=actual(name,values)
            vector=np.array([[d.zener,d.bat,d.wiring,d.sense,d.external,d.current,
                              d.extra,d.threshold,d.series,d.assist,d.high,d.discharge]])
            got=float(1000.*assisted(vector)[0])
            check=estimate(d)
            result.append(dict(name=name,placement='fitted',primary_ns=check,
                         study_ns=got,error_ns=abs(got-check)))
    return result


def motor_check():
    import numpy as np
    import projection,response
    from sensitivity_models import loop
    profile=read(CTRL/'profiles.json')
    motor=profile['H']
    kp,ki=response.gains(1,1)
    if not (motor['L']==16.e-6 and motor['R']==.039 and motor['span']==80 and profile['control_hz']==20000):
        raise ValueError('Revisit motor range after profile change')
    logic=(CTRL/'rtl/pair.sv').read_text()
    for token in [f".kp(HEAVY ? 16'd{kp}",f".ki(HEAVY ? 16'd{ki}"]:
        if logic.count(token)!=1:
            raise ValueError('Control gains changed')
    cfg=dict(kp=kp,ki=ki,hz=profile['control_hz'],scale=projection.SCALE,span=motor['span'])
    result=[]
    for ratio in (.8,1.,1.2):
        for bus in [36.,48.,50.4]:
            for delay in (1,2):
                fc,bw,pm,peak,res=response.linear(kp,ki,ratio,bus,delay)
                vals=loop(np.array([[ratio*16.,39.,bus,1.]]),cfg,delay)
                expected=dict(crossover_Hz=fc,margin_deg=pm,overshoot_pct=peak,residual=res)
                observed={k:float(v[0]) for k,v in vals.items()}
                result.append(dict(ratio=ratio,volts=bus,delay=delay,primary=expected,model=observed,
                                   error=max(abs(observed[k]-v) for k,v in expected.items())))
    return cfg,result


def verdict(ok):
    return 'pass' if ok else 'disagreement'


def quantiles(values):
    return ' / '.join(f'{v:.3g}' for v in values)


def run(job):
    import numpy as np
    for directory in (DESIGN,FIELDS,CTRL):
        sys.path.insert(0,str(directory))
    from sensitivity_basis import generate
    detector=detector_check()
    drive,linear=motor_check()
    job.case('Analytic controls',verdict(max(d['error_ns'] for d in detector)<1.e-4 and
                                max(v['error'] for v in linear)<1.e-6),
             f'Compare {len(detector)} threshold delays to 0.0001 ns and {len(linear)} '
             'closed-form crossovers, phase margins and step responses to absolute 0.000001 in '
             'each reported unit. Numerical checks only.',detector=detector,controller=linear)
    thermal=generate(HEAT)
    diff=max(v['error_C'] for v in thermal['controls'])
    fine=read(HEAT/'main_30_1.json')
    coarse=read(HEAT/'main_30_2.json')
    if fine['board']!=sha(PCB) or fine['phase_A']!=30 or fine['pitch_mm']!=1.:
        raise ValueError('Stale thermal refinement')
    change=max(abs(r['probes_C'][k]-coarse['steady'][path]['probes_C'][k])
        for path,r in fine['steady'].items() for k in thermal['probes'])
    job.case('Thermal projection',verdict(diff<.1 and change<5.),
             f'Current board, Q401 and TH401 mean, 30 A both axes. Maximum error {diff:.4f} °C '
             f'in five comparisons. 2 to 1 mm mesh change {change:.2f} °C. '
             'Allow 0.1 °C interpolation and 5 °C grid difference for ranking only.',controls=thermal['controls'])
    model=job.work/'models.json'
    results=job.work/'sobol.json'
    save(model,dict(motor=drive,thermal=thermal))
    job.retain(model)
    with mounts(PYTHON) as packages:
        launch(job.tool,['python3','-B','-u','/adapter/sensitivity_models.py'],
               job.work,env=environment(),run_python=False,mounts=packages,output=job.log,timeout=300)
    job.retain(results)
    out=read(results)
    if len(out)!=12 or len(set(k.split('_')[0] for k in out))!=6 or 'assisted_fitted_us' not in out:
        raise ValueError('Missing sensitivity output')
    for name,v in out.items():
        okay=v['N']==8192 and v['change']<.04 and v['half']<.06
        units=name.split('_')[-1]
        if units.endswith('clock'):
            units=name.split('_')[-2]
        text=(f"{v['leader']} total index {v['peak_total']:.3f}. "
              f"Max index change {v['change']:.3f}, 95% half interval {v['half']:.3f}. "
              f"5th, 50th and 95th percentiles {quantiles(v['quantiles'])} {units}.")
        if name=='ishigami_control':
            expected=np.array([[.3139,.4424,0.],[.5576,.4424,.2437]])
            error=float(abs(np.array(v['full'])-expected).max())
            okay=okay and error<.02
            text=f'Analytic benchmark. Largest error {error:.4f} across six indices. Allow 0.02.'
        job.case(name,verdict(okay),text,**v)
