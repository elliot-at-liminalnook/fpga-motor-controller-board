"""Cross-check the local EPC2361 electrical model at published bias points."""
import argparse
import math
import numpy as np
from scipy.optimize import root
from scipy.integrate import quad
from . import spice,device_model
from .held import HERE,WORK,ROOT,EVIDENCE,need,digest,data_hash,canonical
from .baseline import tab,rounded,save


def dc(m,current,gate):
    # Solve the internal device currents independently from the deck.
    r=m.passives
    def kcl(x):
        g,d,s=x
        y=m.values(g,d,s)
        through=y['gswitch']+(d-s)/r['rcsdconv']
        a=y['ggsdiode']+(g-s)/r['rcgsconv']
        b=y['ggddiode']+(g-d)/r['rcgdconv']
        external=d+current*r['rd'] if gate is None else gate
        return [through-b-current,g+(a+b)*r['rg']-external,s-(through+a)*r['rs']]
    seed=[1.25,1.25,0.] if gate is None else [gate,-1.6 if current<0. else .025,current*r['rs']]
    ans=root(kcl,seed,tol=1.e-11)
    need(ans.success and max(map(abs,kcl(ans.x)))<1.e-7,'DC balance')
    g,d,s=ans.x
    return float(d+current*r['rd']),float(g-s)


def data(m):
    r=m.passives
    def components(g,d):
        y=m.values(g,d)
        # Sum the signed charge on drain and gate respectively.
        gd=r['cgd']*(g-d)+y['gcgd']
        gs=r['cgs']*g+y['gcgs']
        sd=-r['csd']*d+y['gcsd']
        return -sd-gd,gs+gd
    def q(d):return components(0.,d)[0]
    e=1.e-4
    charge=1.e9*(q(50.)-q(0.))
    energy=1.e6*(50.*q(50.)-quad(q,0.,50.,epsabs=1.e-17)[0])
    c=1.e12*(q(50.+e)-q(50.-e))/(2.*e)
    reverse=-1.e12*(components(0.,50.+e)[1]-components(0.,50.-e)[1])/(2.*e)
    inp=1.e12*(components(e,50.)[1]-components(-e,50.)[1])/(2.*e)
    v,internal=dc(m,50.,5.)
    return rounded(dict(temperature_C=m.temp,on_mohm=1000.*v/50.,gate_internal_V=internal,
          threshold_V=dc(m,.018,None)[0],reverse_V=-dc(m,-.5,0.)[0],
          input_pF=inp,transfer_pF=reverse,output_pF=c,charge_nC=charge,
          energy_uJ=energy,gate_ohm=r['rg']))


def ramp(temp,xyce,step_ns,guess=True):
    m=device_model.Model(temp)
    # Compare two devices under separate drives. Sweep drain bias over
    # 1 us at 0 V gate input. In the second trial hold the gate high and
    # ramp the channel current to 50 A. Wait another 200 ns to settle.
    # Smooth ramp corners through a 10 ns source response. A perfectly
    # sharp change in derivative made the finer ngspice deck fail at 50 ns.
    body=m.deck(xyce)+"""
Vcommand set 0 PWL(0 0 50n 0 1050n 50 1250n 50)
Rcommand set level 1k
Ccommand level 0 10p
Edrain sweep 0 level 0 1
Vsense sweep pin 0
Xcharged 0 pin 0 studied
Vgate drive 0 5
Gtest 0 load level 0 1
Xon drive load 0 studied"""
    # Supply the known initial biases as a Newton starting guess only.
    # The unconstrained DC solution still has to satisfy the circuit.
    if guess:body+='\n.nodeset V(load)=0 V(drive)=5 V(pin)=0'
    rows,audit=spice.solve('load and charge',body,['V(load)','I(Vsense)','V(pin)'],
             1.25e-6,step_ns*1.e-9,xyce,initial=False,method='gear',reltol=1.e-6)
    t,v,i,b=np.array(rows).T
    need(abs(b[-1]-50.)<1.e-5 and abs(b[0])<1.e-8,'Charge sweep did not settle')
    q=float(np.trapezoid(i,t)*1.e9)
    e=float(np.trapezoid(i*b,t)*1.e6)
    milliohms=float(v[-1]*20.)
    return rounded(dict(temperature_C=temp,solver=audit['solver'],step_ns=step_ns,
                        on_mohm=milliohms,charge_nC=q,energy_uJ=e)),audit


def source():
    return dict(owner='Efficient Power Conversion Corporation, all rights reserved',
         model='EPC2361 TSPICE 1.00 (03/07/2024)',url=device_model.LINK,
         origin='Public model text via EPC product page. Normalized lines, not publisher binary.',
         lines_SHA256=device_model.LINES,operators=digest(HERE/'device_model.py'),
         changes='Parameter evaluation and behavioral charge translation. No deck distribution.')


def verify(record=False,local=False):
    if not device_model.MODEL.is_file():
        need(not record and not local,'EPC device input is missing')
        print('SKIP EPC device simulation. Supply the verified local model and rerun with --local.')
        return
    reference=[data(device_model.Model(t)) for t in (25.,100.,125.)]
    print(tab(reference),flush=True)
    tools=spice.validate()[0]
    rows=[]
    audits=[]
    # Retain the rejected initial attempt to make the warning explicit.
    rejected,failed=ramp(25.,True,1.,False)
    need(failed['warnings'],'Review change to initial convergence')
    for analytic in reference:
        for solver in (False,True):
            for step in (1.,.25):
                y,a=ramp(analytic['temperature_C'],solver,step)
                audits.append(a)
                need(not a['warnings'],'Simulator warnings in corrected ramp')
                for key in ('on_mohm','charge_nC','energy_uJ'):
                    y['diff_pct_'+key]=float(f'{100.*(y[key]/analytic[key]-1.):.7g}')
                rows.append(y)
                print(*y.values(),flush=True)
    (WORK/'transistor.csv').write_text(tab(rows))
    need(max(abs(v) for r in rows for k,v in r.items() if k.startswith('diff_pct_'))<.5,
         'Check simulator agreement')
    information=dict(program=digest(HERE/'transistor.py'),attribution=source(),solvers=tools,
             engine=digest(HERE/'spice.py'),decks=audits,device=reference,
             excluded=dict(trial=rejected,audit=failed,reason='Initial solve warnings, no voltage or loss credit'),
             report=data_hash(tab(rows).encode()))
    save(EVIDENCE/'transistor.csv',tab(rows),record)
    save(EVIDENCE/'transistor.json',canonical(information),record)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    ap.add_argument('--local',action='store_true')
    args=ap.parse_args()
    verify(args.record,args.local)
