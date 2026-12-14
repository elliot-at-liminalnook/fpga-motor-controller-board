"""Check the isolated-rail transient in two independent circuit solvers."""
import argparse
import csv
from math import radians,tau
from . import coast,spice
from .held import HERE,EVIDENCE,need,canonical,digest
from .baseline import tab,rounded,save

PICKS=('H12_8_two0','H12_8_drive0','H12_8_regen0','H8_8_two0',
       'H12_8_680','H12_8_delay20','H12_8_extra','arm8_8_two0','P10_8_two0',
       'H12_10_two0','H12_12_two0','spin_4.0_33.6')
OUTPUT=['V(bus)','V(cap)','I(Vsense)','I(Lu)','I(Lv)','I(Lw)']


def circuit(t,kind,nF):
    a=t.a
    need(t.losses and a.esr>0. and kind in ('linear','exponential'),'Circuit case')
    # Current through Vsense is positive when the bus capacitor charges.
    lines=[f'Cdc cap 0 {a.c:.13g} IC={t.initial:.13g}',f'Rdc sense cap {a.esr:.13g}',
           'Vsense bus sense 0','Rref star 0 1e9']
    if kind=='exponential':
        lines.append('.model body D(IS=2e-10 N=1.25 RS=0.003)')
    for k,leg in enumerate('uvw'):
        phi=radians(t.angle)-tau*k/3
        volt=-2./3*a.K*a.gear*a.w
        lines.extend([f'Cp{leg} {leg} 0 {nF*1e-9:.13g} IC={t.initial*.5:.13g}',
                      f'L{leg} {leg} r{leg} {a.L:.13g} IC={t.phases[k]:.13g}',
            f'R{leg} r{leg} e{leg} {a.axis.R+.003:.13g}',
            f'Be{leg} e{leg} star V={{{volt:.13g}*sin(({phi:.13g})+{a.gear*a.axis.poles*a.w:.13g}*time)}}'])
        for q,(pos,neg) in enumerate([(leg,'bus'),('0',leg)]):
            if kind=='linear':
                lines.append(f'B{leg}{q} {pos} {neg} I={{max(V({pos},{neg})-0.7,0)/0.005}}')
            else:
                lines.append(f'D{leg}{q} {pos} {neg} body')
    return '\n'.join(lines)


def evaluate(t,kind,xyce,ns=100,nF=2.):
    horizon=t.horizon_us if t.start is not None else (180 if t.a.job=='H' else 400)
    rows,audit=spice.solve(t.name,circuit(t,kind,nF),OUTPUT,horizon*1.e-6,ns*1.e-9,xyce,
                          method='gear',reltol=2.e-5)
    rows=[r for r in rows if r[0]>0.]
    kcl=max(abs(sum(r[4:])) for r in rows)
    return dict(peak_terminal_V=max(x[1] for x in rows),final_cap_V=rows[-1][2],
                peak_dc_A=max(x[3] for x in rows),peak_phase_A=max(max(map(abs,x[4:])) for x in rows),
                kcl_A=kcl,last_A=rows[-1][3]),audit


def variants():
    for label in PICKS:
        yield label,'linear',100,2.
        yield label,'exponential',100,2.
    for label in ('H12_8_two0','P10_8_two0','spin_4.0_33.6'):
        yield label,'linear',50,2.
        yield label,'linear',25,2.
    for nF in (.5,5.,10.):
        yield 'H12_8_two0','linear',100,nF


def compare(name,kind,ns,nF,ref,ng,xy):
    ref=float(ref)
    diff=abs(ng['peak_terminal_V']-xy['peak_terminal_V'])
    model=max(abs(x['peak_terminal_V']-ref) for x in (ng,xy))
    amps=abs(ng['peak_dc_A']-xy['peak_dc_A'])
    status='agree on rail' if diff<=.02 else 'solver disagreement'
    if kind=='linear' and status=='agree on rail' and model>.05:
        status='model disagreement'
    check=max(ng['kcl_A'],xy['kcl_A'])<1.e-6
    need(check,'Unbalanced star '+name)
    return rounded(dict(case=name,kind=kind,max_step_ns=ns,phase_nF=nF,
          coast_V=ref,ng_V=ng['peak_terminal_V'],xy_V=xy['peak_terminal_V'],
          solver_mV=diff*1.e3,vs_reference_mV=model*1.e3,
          ng_cap_V=ng['final_cap_V'],xy_cap_V=xy['final_cap_V'],
          ng_dc_A=ng['peak_dc_A'],xy_dc_A=xy['peak_dc_A'],dc_delta_A=amps,
          worst_star_uA=max(ng['kcl_A'],xy['kcl_A'])*1.e6,voltage=status,
          current='peak disagreement' if amps>max(.1,.01*max(ng['peak_dc_A'],xy['peak_dc_A']))
                  else 'inside peak tolerance'))


def run():
    info,_=spice.validate()
    ref={r['name']:r['peak_terminal_V'] for r in csv.DictReader((EVIDENCE/'coast.csv').read_text().splitlines())}
    cases={c.name:c for c in coast.jobs()}
    rows=[]
    tests=[]
    for name,kind,ns,nF in variants():
        trial=cases[name]
        ng,a=evaluate(trial,kind,False,ns,nF)
        xy,b=evaluate(trial,kind,True,ns,nF)
        rows.append(compare(name,kind,ns,nF,ref[name],ng,xy))
        tests.append(dict(case=name,diode=kind,max_step_ns=ns,phase_nF=nF,runs=[a,b]))
    record=dict(scope='Circuit solver rail agreement in an isolated motor test. No interconnect spikes.',
            tests=tests,tools=info,inputs={p.name:digest(p) for p in [HERE/'coast_spice.py',
            HERE/'spice.py',HERE/'upstream.py',HERE/'coast.py',HERE/'island.py',EVIDENCE/'coast.csv']})
    return rows,record


def verify(record=False):
    rows,info=run()
    need(len(rows)==len(list(variants())),'Incomplete circuit comparisons')
    save(EVIDENCE/'coast-spice.csv',tab(rows),record)
    save(EVIDENCE/'coast-spice.json',canonical(info),record)
    print(len(rows),'paired diode and machine circuit runs,',
        sum(r['voltage']!='agree on rail' for r in rows),'rail disagreements,',
        sum(r['current']=='peak disagreement' for r in rows),'peak current disagreements')


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    verify(ap.parse_args().record)
