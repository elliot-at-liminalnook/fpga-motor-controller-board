"""Deferred, unexecuted proposal to test alternate forms of the floating detector.

One solution uses a change of voltage reference at the high-side detector.
The other moves diode bulk resistance outside the device. No added parasitic
values, changes to the I-V expression, charge, lead or gate network. Separate
results must preserve the original solver failures. Equivalence is unverified.
"""
from dataclasses import replace
import argparse
import csv
import json
from pathlib import Path
import re
import subprocess
import time

import numpy as np

import detect_joint as coupled
from joint_stability import digest
from wiring_ports import recenter,externalize

WORK=coupled.ROOT/'references'


def keys():
    for name in ('p','n'):
        for tag,corner in [('normal','study'),('normal_full','study'),('loose','cold'),
                          ('loose','late'),('weak','leak'),('sharp','coupling')]:
            for lead in ((0.,) if tag.endswith('_full') else (0.,4.,12.)):
                yield name+'_'+tag,corner,lead


def run_one(key,p,config,method,step,scale=8.):
    name,corner,lead=key
    tag=f'{name}_{corner}_{int(lead)}_{method}_{step}'
    stage=WORK/tag
    raw,cols,cap=coupled.deck(p,config,lead,False)
    original=coupled.ROOT/'joint'/name/corner/str(lead)/'00-gear-sparse/input.cir'
    if raw.replace('abstol=1e-9 vntol=1e-7','abstol=1e-09 vntol=1e-07')!=original.read_text():
        raise ValueError('Changed baseline '+tag)
    deck=raw
    if 'bulk' in method:
        deck=externalize(deck)
    if 'local' in method:
        deck=recenter(deck)
    if 'klu' in method:
        deck=deck.replace('.options method=', '.options klu method=')
    card=f'.tran 0.5n {p.stop}n 0 0.5n'
    if deck.count(card)!=1:
        raise ValueError('Transient syntax')
    deck=deck.replace(card,f'.tran {step}p {p.stop}n 0 {step}p')
    result=dict(tag=tag,key=key,method=method,step_ps=step,pcb=coupled.digest(),
                original=digest(original.read_text()),test=digest(deck),status='failed execution')
    start=time.monotonic()
    try:
        x=coupled.run_spice(deck,stage,timeout=50)
        if np.max(np.diff(x[:,0]))*1.e12>step*1.00001:
            raise ValueError('Transient resolution')
        if 'local' in method:
            # Check that the local ports see exactly the two external
            # voltages. Verify both current directions and reflected power.
            n=len(cols)+1
            if x.shape[1]!=n+4:
                raise ValueError('Port output count')
            w=dict(zip(['t',*cols],x.T[:n],strict=True))
            u,v,i,j=x.T[n:]
            ex,ey=w['Hv'],w['Houth']
            ex_i=w['Hdetector']
            ey_i=(ey-w['Hanode'])/config.assist
            voltage=max(abs(ex-u).max(),abs(ey-v).max())
            current=max(abs(ex_i+i).max(),abs(ey_i+j).max())
            power=abs(ex*ex_i+ey*ey_i+u*i+v*j).max()
            if voltage>1.e-6 or current>1.e-7 or power>1.e-5:
                raise ValueError('Ports do not conserve energy '+str((voltage,current,power)))
            result.update(voltage_V=voltage,current_A=current,power_W=power)
            x=x[:,:n]
        values=coupled.evaluate(p,config,cols,cap,x.T)
        result.update(status='solved',samples=len(x),values=values)
    except subprocess.TimeoutExpired as ex:
        (stage/'run.log').write_text(str(ex)+'\n')
        result['failure']='timeout'
    except (ValueError,RuntimeError) as ex:
        text=str(ex)
        m=re.search(r'(?i)timestep too small[^\n]*',text)
        if m:
            result['failure']=m[0]
        elif text.startswith('KCL '):
            result['failure']=text
        else:
            raise
    result['duration_s']=time.monotonic()-start
    print(tag,result['status'],result.get('failure',str([round(result.get('values',{}).get(t,0.),6)
            for t in ('peak_V','KCL_mA','Hterminal_mA','Hback_nC','Lterminal_mA','Lback_nC')])),
            round(result['duration_s'],3),flush=True)
    return result


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--all',action='store_true')
    parser.add_argument('--methods',nargs='+',choices=['local','local_klu','bulk','bulk_klu','bulk_local','bulk_local_klu'],
                        default=['local','bulk','bulk_local'])
    parser.add_argument('--steps',nargs='+',default=[500],type=int,choices=(500,250,100,50,25))
    a=parser.parse_args()
    board=coupled.digest()
    with (coupled.ROOT/'joint/coupled.csv').open() as f:
        success={(r['pulse'],r['case'],float(r['lead_nH'])) for r in csv.DictReader(f) if r['pcb']==board}
    if not success or not success<=set(keys()):
        raise ValueError('Fresh primary study required')
    controls={('p_normal','study',0.),('n_normal','study',0.),('p_normal','study',4.),('p_sharp','coupling',12.)}
    cases=[k for k in keys() if a.all or k not in success or k in controls]
    pulses=dict(coupled.first())
    parts=coupled.check_parts()
    record=dict(board_sha256=board,ngspice=subprocess.check_output(['ngspice','--version'],text=True).splitlines()[1],
          inputs={file.name:digest(file.read_text()) for name in ('joint_ports','wiring_ports','detect_joint','joint_stability',
                    'winding_spice','edge_deck','detect_fitted') for file in [Path(__file__).with_name(name+'.py')]},
          scope='Supplementary electrical identity checks. Original failures preserved.',rows=[])
    target=WORK/(('all' if a.all else 'probe')+'-'+'-'.join(a.methods)+'-'+'-'.join(map(str,a.steps))+'.json')
    WORK.mkdir(parents=True,exist_ok=True)
    target.unlink(missing_ok=True)
    for key in cases:
        name,corner,_=key
        p=replace(pulses[name],pin_pf=5.,step=.5,scale=8.,reltol=1.e-5,method='gear',backend='sparse')
        config=coupled.actual(corner,parts)
        for method in a.methods:
            for step in a.steps:
                r=run_one(key,p,config,method,step)
                r['primary_solved']=key in success
                record['rows'].append(r)
                if coupled.digest()!=board:
                    raise ValueError('Changed layout')
                target.write_text(json.dumps(record,indent=1,allow_nan=False)+'\n')
    fails=sum(q['status']!='solved' for q in record['rows'])
    print('Alternate port forms',len(record['rows']),'unsolved',fails,flush=True)
    return int(bool(fails))


if __name__=='__main__':
    raise SystemExit(main())
