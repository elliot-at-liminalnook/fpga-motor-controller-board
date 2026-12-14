"""Explore detector time-step failures without moving a single circuit element.

Read the original external-capacitance deck, change only numerical
integration and record every failure. Do not replace primary results here.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import time
import numpy as np
import detect_joint as coupled

WORK=coupled.ROOT/'integration'
# One baseline success, three distinct step failures on the current PCB.
TRIALS=(('p_normal','study',4.),('p_loose','late',4.),
        ('n_normal','study',4.),('p_sharp','coupling',4.))
# According to sections 11.1.4 of the ngspice manual, maxord=1 with the
# trapezoidal method is backward Euler. It can suppress physical oscillation.
METHODS={'gear':'method=gear maxord=2',
         'limit':'method=gear maxord=2 trtol=1',
         'trap':'method=trap maxord=2 xmu=.495',
         'euler':'method=trap maxord=1'}
PRIMARY='.options method=gear maxord=2 itl4=250 reltol=1e-05 abstol=1e-9 vntol=1e-7'


def digest(s):
    return hashlib.sha256(s.encode()).hexdigest()


def code(raw,p,mode,ps):
    if mode not in METHODS or not 10<=ps<=500:
        raise ValueError('Unreviewed transient settings')
    if raw.count(PRIMARY)!=1:
        raise ValueError('Baseline options')
    new=PRIMARY.replace('method=gear maxord=2',METHODS[mode])
    card=f'.tran 0.5n {p.stop}n 0 0.5n'
    if raw.count(card)!=1:
        raise ValueError('Changed transient syntax')
    revised=raw.replace(PRIMARY,new).replace(card,f'.tran {ps}p {p.stop}n 0 {ps}p')
    if raw.split('.options')[0]!=revised.split('.options')[0]:
        raise ValueError('Electrical deck changed')
    return revised


def exercise(key,p,c,mode,ps):
    name,corner,lead=key
    tag=f'{name}_{corner}_{int(lead)}_{mode}_{ps}'
    folder=WORK/tag
    raw,cols,cap=coupled.deck(p,c,lead,False)
    baseline=coupled.ROOT/'joint'/name/corner/str(lead)/'00-gear-sparse/input.cir'
    if raw.replace('abstol=1e-9 vntol=1e-7','abstol=1e-09 vntol=1e-07')!=baseline.read_text():
        raise ValueError('Different primary input '+str(baseline))
    circuit=code(raw,p,mode,ps)
    row=dict(key=tag,pulse=name,corner=corner,nH=lead,method=mode,ps=ps,status='failed execution',
             original=digest(baseline.read_text()),test=digest(circuit))
    start=time.monotonic()
    try:
        data=coupled.run_spice(circuit,folder,timeout=60)
        values=coupled.evaluate(p,c,cols,cap,data.T)
        largest=1e12*max(np.diff(data[:,0]))
        if largest>ps*1.0001:
            raise ValueError('Transient bound exceeded')
        row.update(status='solved',largest_ps=largest,samples=len(data),results=values)
    except subprocess.TimeoutExpired as e:
        (folder/'run.log').write_text(str(e)+'\n')
        row['failure']='timeout'
    except (ValueError,RuntimeError) as e:
        text=str(e)
        m=re.search(r'(?i)timestep too small[^\n]*',text)
        if m:
            row['failure']=m[0]
        elif text.startswith('KCL '):
            row['failure']=text
        else:
            raise
    row['duration_s']=round(time.monotonic()-start,2)
    print(tag,row['status'],row.get('failure',str([round(row.get('results',{}).get(k,0.),6)
         for k in ('peak_V','KCL_mA','Hterminal_mA','Hback_nC','Lterminal_mA','Lback_nC')])),row['duration_s'],flush=True)
    return row


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--methods',nargs='+',choices=list(METHODS),default=list(METHODS))
    parser.add_argument('--ps',nargs='+',type=int,default=[100])
    parser.add_argument('--all',action='store_true')
    a=parser.parse_args()
    parts=coupled.check_parts()
    base=dict(coupled.first())
    matrix=TRIALS
    if a.all:
        matrix=[(s+'_'+suffix,key,lead) for s in ('p','n')
                for suffix,key in [('normal','study'),('loose','cold'),('loose','late'),('weak','leak'),('sharp','coupling')]
                for lead in (4.,12.)]
    pcb=coupled.digest()
    record=dict(pcb=pcb,solver=subprocess.check_output(['ngspice','--version'],text=True).splitlines()[1],
          source=digest(Path(__file__).read_text()),scope='Non-acceptance numerical diagnostics only.',rows=[])
    tag=('all' if a.all else 'probe')+'-'+'-'.join(a.methods)+'-'+'-'.join(map(str,a.ps))
    for key in matrix:
        name,corner,_=key
        p=coupled.replace(base[name],pin_pf=5.,step=.5,scale=8.,reltol=1.e-5,method='gear',backend='sparse')
        c=coupled.actual(corner,parts)
        for method in a.methods:
            for step in a.ps:
                record['rows'].append(exercise(key,p,c,method,step))
                if pcb!=coupled.digest():
                    raise ValueError('Changed circuit')
                (WORK/(tag+'.json')).write_text(json.dumps(record,indent=1,allow_nan=False)+'\n')
    bad=sum(r['status']!='solved' for r in record['rows'])
    print('Diagnostic attempts',len(record['rows']),'failed',bad)
    return int(bool(bad))


if __name__=='__main__':
    raise SystemExit(main())
