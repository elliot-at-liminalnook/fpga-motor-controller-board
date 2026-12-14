"""Repeat and audit a switching study on one saved PCB and component set."""
import argparse
import csv
from hashlib import sha256
import json
import shutil
import subprocess
from functools import lru_cache
from pathlib import Path
import time
from dataclasses import replace,asdict
import numpy as np

from edge_measure import Pulse,Transistor,WORK,run,winding,measure
from edge_deck import build,attempts,solve_deck


def records(p):
    fields=asdict(p)
    fields['PCB']=winding(p)['PCB']
    for key in ('power','idle'):
        d=fields.pop(key)
        if d:
            fields.update({key+'_'+k:v for k,v in d.items()})
    return fields


def write(path,rows):
    cols=list(dict.fromkeys(k for row in rows for k in row))
    new=path.with_suffix('.tmp')
    with new.open('w') as stream:
        w=csv.DictWriter(stream,fieldnames=cols,lineterminator='\n')
        w.writeheader()
        w.writerows(rows)
    new.replace(path)


def digest(path):
    import hashlib
    with Path(path).open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()


@lru_cache(maxsize=1)
def implementation():
    names=('edge_measure.py','edge_deck.py','winding_spice.py','edge_sweep.py','device.py')
    return dict(ngspice=digest(shutil.which('ngspice')),
                **{n:digest(Path(__file__).with_name(n)) for n in names})


def provenance(target,p,report):
    # Check the actual requested deck including the magnetic coefficients
    # and successful solver settings. The PCB hash alone misses model edits.
    step=report['step_ns']
    backend=report['backend']
    assert list(attempts(p)).index((backend,step))==report['retries']
    text=solve_deck(build(p)[0],p,backend,step)
    assert (target/'input.cir').read_text()==text
    payload={n:digest(target/n) for n in ('input.cir','run.log','wave.dat')}
    stats=json.dumps(report,allow_nan=False,sort_keys=True)
    return dict(code=implementation(),files=payload,stats=sha256(stats.encode()).hexdigest())


def reuse(target,p,prompt):
    try:
        record=json.loads((target/'result.json').read_text())
        if (record['prompt']==prompt and not (target/'error.txt').exists()
                and record['proof']==provenance(target,p,record['stats'])):
            return record['stats']
    except (OSError,AssertionError,ValueError,TypeError,KeyError):
        pass
    return None


def compute(target,p,prompt,resume):
    if resume:
        report=reuse(target,p,prompt)
        if report is not None:
            return report
    final=target/'result.json'
    if final.exists():
        final.replace(target/'earlier-result.json')
    w=run(p,target)
    report=measure(p,w)
    proof=provenance(target,p,report)
    temp=target/'pending.json'
    temp.write_text(json.dumps(dict(prompt=prompt,stats=report,proof=proof),indent=2,
                              sort_keys=True,allow_nan=False)+'\n')
    if (target/'error.txt').is_file():
        (target/'error.txt').replace(target/'earlier-failure.txt')
    temp.replace(final)
    return report


def execute(prefix,cases,*,resume=False):
    assert prefix.isidentifier()
    folder=WORK/prefix
    folder.mkdir(parents=True,exist_ok=True)
    batch=WORK/(prefix+'.csv')
    if batch.exists():
        batch.replace(folder/'earlier-batch.csv')
    stamp=time.monotonic()
    rows=[]
    for name,p in cases:
        assert '/' not in name and all(r['name']!=name for r in rows)
        prompt=records(p)
        row=dict(name=name,status='pending',**prompt)
        target=folder/name
        target.mkdir(parents=True,exist_ok=True)
        try:
            report=compute(target,p,prompt,resume)
            row.update(report)
            row['status']='computed'
            print(name,report['backend'],'V, idle V/A, reverse A, active µJ, on ns, max energy/charge %',
                  np.round([report['maxV'],report['idleGateV'],report['peakIdleA'],report['reverseA'],
                            report['stepExcess_uJ'],report['on10_ns'],
                            max(report['activeEnergyError_pct'],report['idleEnergyError_pct']),
                            report['capError_pct']],4),flush=True)
        except (RuntimeError,ArithmeticError,AssertionError,subprocess.TimeoutExpired) as exc:
            row['status']='failed'
            (target/'error.txt').write_text(repr(exc)+'\n')
            print(name,'FAILED',str(exc)[-230:],flush=True)
        rows.append(row)
        write(WORK/(prefix+'.csv'),rows)
    missed=[r['name'] for r in rows if r['status']!='computed']
    print('Total',len(rows),'seconds',round(time.monotonic()-stamp,2),'failed',missed,flush=True)
    if missed:
        raise RuntimeError(f'{prefix} incomplete. Inspect individual case folders.')


def pilot():
    for m in ('diffuse','sharp'):
        for factor in (1.,2.):
            for amp in (60.,-60.):
                for on in (15.,22.,33.,47.,68.):
                    yield (f'{m}_{factor}_{amp}_{on}',
                           Pulse(power=Transistor.case(m,factor=factor),freeze=10.,step=1.,
                                 reltol=5.e-5,on=on,bus=60.3,amp=amp,tail=850.))


def screening():
    ref=Pulse(step=1.,reltol=5.e-5,tail=850.,freeze=10.)
    for amp in (60.,-60.):
        for on in (15.,33.,39.,47.,56.):
            base=replace(ref,amp=amp,on=on)
            for label,p in [
                    ('normal',replace(base,power=Transistor.case('diffuse',temp=100.))),
                    ('single',replace(base,power=Transistor.case('sharp',factor=2.))),
                    ('hot',replace(base,power=Transistor.case('sharp',factor=2.,temp=125.,shift=-.7))),
                    ('light',replace(base,power=Transistor.case('sharp',factor=2.),amp=amp/6)),
                    ('middle',replace(base,power=Transistor.case('sharp',factor=2.),amp=amp/2)),
                    ('low',replace(base,bus=24.,power=Transistor.case('sharp',factor=2.))),
                    ('high',replace(base,bus=60.3,power=Transistor.case('sharp',factor=2.))),
                    ('thin',replace(base,bus=60.3,board='eddy_low',power=Transistor.case('sharp',factor=2.))),
                    ('tall',replace(base,bus=60.3,board='eddy_tall',power=Transistor.case('sharp',factor=2.))),
                    ('fixed',replace(base,bus=60.3,board='g_nominal',freeze=0.,power=Transistor.case('sharp',factor=2.))),
                    ('worstQ',replace(base,bus=60.3,power=Transistor.case('sharp',factor=2.,gs=1.30,gd=1.75,ds=1.30))),
                    ('fast',replace(base,bus=60.3,power=Transistor.case('sharp',factor=2.,shift=-.7,gain=1.15,
                                    rg=1.8,gs=.8,gd=.8,ds=.8),bias=1.04,drive=.6)),
                    ('cold',replace(base,bus=60.3,power=Transistor.case('sharp',factor=2.,temp=-25.))),
                    ('extended',replace(base,bus=60.3,power=Transistor.case('sharp',slope=.1,factor=2.)))]:
                yield f'{label}_{int(on)}_{int(amp)}',p


def strong(base):
    # Deliberately combine low capacitance, low threshold, high charge
    # storage, strong driver and high rail. No production distribution.
    return replace(base,power=Transistor.case('sharp',factor=2.,shift=-.7,gain=1.15,
                   rg=1.8,gs=.8,gd=.8,ds=.8),bias=1.04,drive=.6)


def dampers():
    base=Pulse(amp=60.,step=1.2,reltol=5.e-5,tail=750.,freeze=10.,bus=60.3)
    for on in (33.,47.,56.,68.):
        for label,p in [('fast',strong(base)),('fixed',replace(base,power=Transistor.case('sharp',factor=2.),
                                                            board='g_nominal',freeze=0.))]:
            for rs,cs in [(2.,2.2),(1.,2.2),(.5,2.2),(4.7,2.2),(2.,1.),(1.,4.7),(2.,4.7),(1.e7,2.2)]:
                yield f'{label}_{int(on)}_{rs}_{cs}',replace(p,on=on,snubber=rs,sncap=cs)
    for on in (47.,56.,68.):
        for off in (4.7,6.8,8.2,10.,12.,15.,18.):
            for label,p in [('fast',strong(base)),('fixed',replace(base,power=Transistor.case('sharp',factor=2.),
                                                                    board='g_nominal',freeze=0.)),
                            ('normal',replace(base,bus=50.4,amp=30.,power=Transistor.case('diffuse',temp=100.)))]:
                yield f'off_{label}_{int(on)}_{off}',replace(p,on=on,off=off)


def worst_driver(p):
    return replace(p,power=Transistor.case('diffuse',factor=2.,temp=125.,shift=.8,gain=.60,rg=4.5,
                  gs=1.30,gd=1.75,ds=1.30),bias=.90,drive=1.6,width=1900.)


def shortlist():
    base=Pulse(step=1.,reltol=5.e-5,tail=850.,freeze=10.,bus=60.3)
    for amp in (60.,-60.):
        for on,off in [(56.,6.8),(62.,6.8),(68.,6.8),(62.,10.),(68.,10.)]:
            p=replace(base,amp=amp,on=on,off=off)
            stress=replace(p,power=Transistor.case('sharp',factor=2.))
            normal=replace(p,bus=50.4,power=Transistor.case('diffuse',temp=100.))
            fast=strong(p)
            hot=replace(fast,power=replace(fast.power,temp=125.))
            weak=worst_driver(p)
            for key,s in [('run',normal),('half',replace(normal,amp=amp/2)),('max',stress),('fast',fast),
                    ('fastHot',hot),('slow',weak),('slowCold',replace(weak,power=replace(weak.power,temp=-25.))),
                    ('slowColdLow',replace(weak,power=replace(weak.power,temp=-25.),bus=24.)),
                    ('fixed',replace(stress,board='g_nominal',freeze=0.)),
                    ('tallFast',replace(fast,board='eddy_tall')),
                    ('fixTall',replace(stress,board='g_tall',freeze=0.)),
                    ('tallHot',replace(hot,board='eddy_tall')),
                    ('slope',replace(stress,power=Transistor.case('sharp',slope=.1,factor=2.))),
                    ('highI',replace(stress,amp=1.20*amp)),
                    ('recover',replace(fast,power=replace(fast.power,transit=fast.power.transit,exchange=10.))),
                    ('highGate',replace(stress,idle=Transistor.case('sharp',factor=2.,gs=.8,gd=1.75,
                                       shift=-.7,temp=125.),clamp=1.2))]:
                yield f'{key}_{int(on)}_{off}_{int(amp)}',s


def capacitors():
    # Only the first phase has the trial geometry. Keep the three reference
    # paths at the original resistor locations to avoid introducing new
    # artwork before learning whether this actually helps.
    for board,shape in [('gate_trial','fixed'),('gate_eddy','normal'),('gate_tall','tall')]:
        for c,on in [(0.,62.),(0.,68.),(1.,56.),(1.,62.),(2.2,47.),(2.2,56.),
                     (2.2,62.),(3.3,39.),(3.3,47.),(3.3,56.),(4.7,33.),(4.7,39.),(4.7,47.)]:
            p=Pulse(board=board,extra_nf=c,on=on,off=6.8,amp=60.,bus=60.3,step=1.,reltol=5.e-5,tail=750.,
                    freeze=0. if shape=='fixed' else 10.)
            stress=replace(p,power=Transistor.case('sharp',factor=2.))
            fast=strong(p)
            run=replace(p,power=Transistor.case('diffuse',temp=100.),amp=30.,bus=50.4)
            slow=worst_driver(p)
            for test,case in [('stress',stress),('fast',fast),('half',run),('slow',slow)]:
                if test in ['half','slow'] and shape!='normal':
                    continue
                yield f'{shape}_{test}_{int(on)}_{c}',case


def resistors():
    for on in (68.,75.,82.,91.,100.):
        for off in (6.8,10.,15.):
            p=Pulse(amp=60.,bus=60.3,on=on,off=off,step=1.,reltol=5.e-5,tail=800.,freeze=10.)
            fast=strong(p)
            tall=replace(fast,board='eddy_tall')
            strong_fixed=replace(fast,board='g_nominal',freeze=0.)
            run=replace(p,bus=50.4,power=Transistor.case('diffuse',temp=100.),amp=30.)
            weak=worst_driver(p)
            for key,test in [('tall',tall),('fixed',strong_fixed),
                             ('run',run),('slow',weak),('cold',replace(weak,power=replace(weak.power,temp=-25.))),
                             ('weakClamp',replace(tall,clamp=1.2)),
                             ('noClamp',replace(tall,clamp=0.)),('high',replace(tall,amp=72.))]:
                yield f'{key}_{int(on)}_{off}',test


def options():
    for c,on in ((0.,91.),(2.2,56.),(2.2,62.),(3.3,47.),(3.3,51.),(3.3,56.),
                 (4.7,39.),(4.7,43.),(4.7,47.)):
        for off in (3.3,4.7,6.8):
            base=Pulse(board='gate_eddy',extra_nf=c,on=on,off=off,amp=60.,bus=60.3,step=1.,reltol=5.e-5,
                       tail=800.,freeze=10.)
            fast=strong(replace(base,board='gate_tall',extra_nf=.95*c,on=.99*on,off=.99*off))
            run=replace(base,bus=50.4,power=Transistor.case('diffuse',temp=100.),amp=30.)
            weak=worst_driver(replace(base,extra_nf=c*1.05,on=1.01*on,off=1.01*off))
            for key,test in [('stress',fast),('minus',replace(fast,amp=-60.)),('run',run),('slow',weak),
                         ('warm',replace(fast,power=replace(fast.power,temp=125.))),
                         ('loose',replace(fast,amp=72.,clamp=.36)),('cut',replace(fast,clamp=0.))]:
                yield f'{key}_{int(on)}_{off}_{c}',test


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('batch',choices=('pilot','screening','dampers','shortlist','capacitors','resistors','options'))
    parser.add_argument('--resume',action='store_true')
    args=parser.parse_args()
    execute(args.batch,globals()[args.batch](),resume=args.resume)


if __name__=='__main__':
    main()
