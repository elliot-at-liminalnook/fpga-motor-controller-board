"""Assess passive transfer on a separate selection cohort and freeze one setting."""
from dataclasses import replace
from itertools import product
from multiprocessing import get_context
import argparse
import json
import numpy as np

from . import arrest as a
from .arrest import l,t,check,DT,EVIDENCE,cc,receipt,Stop

INPUTS=[*a.INPUTS,a.__file__,'docs/rev-e/TRANSFER-TEST.md',__file__]
CHOICE=EVIDENCE/'transfer.json'
PLANS=tuple(product((4000.,8000.,12000.,20000.,32000.),(120.,200.,300.,440.,640.)))
NO_ASSIST=Stop(wait=0,stiffness=0.,damping=0.)
IMPACT=4.*(8.+.35)*l.G
WORK=None


def plan(k,delay):
    stiffness,damping=PLANS[k]
    return Stop(wait=delay,stiffness=stiffness,damping=damping)


def score(tags,ep,cut,d,v):
    stop,w=v
    _,_,r,ctrl=ep.pack
    n=len(w['stroke'])
    pre=ep.wave
    final=slice(-800,None)
    anchor=w['anchor'][-1] if d.wait<n else np.nan
    static=anchor+(r.mass*l.G)/d.stiffness if d.stiffness and d.wait<n else None
    equilibrium=static is not None and -.005<=static<=.065
    bad=int(stop!=0 or not equilibrium)
    speed=max(abs(w['up'][final]))
    contact=bool(np.all(w['z'][final]>0.))
    settles=bool(n>=800 and contact and speed<.03 and not bad)
    local=float(max(w['force']))
    high=max(local,max(pre['peak_load'][:cut]))
    load=float(max(abs(w['load'])))
    # Work delivered to an independent spring and damper. Include
    # transient strain that is later returned.
    absorbed=float(max(w['body_loss']+w['spring']))
    change=pre['energy'][cut-1]-w['energy'][-1]+w['external'][-1]
    check(abs(change-(w['foot_loss'][-1]+w['drag'][-1]+w['spring'][-1]-
            w['rotor_J'][-1]-w['slip'][-1]))<1.e-7,'energy after vote')
    return dict(**tags,delay_ms=d.wait*DT*1000.,K=d.stiffness,C=d.damping,
        cut=cut,age_ms=cut*DT*1000.,frames=n,stroke=stop,fail=bad,static_ok=int(equilibrium),
        static_mm=1000.*static if static is not None else '',
        anchor_mm=1000.*anchor if d.wait<n else '',
        initial_mm=pre['compression'][cut-1]*1000.,compression_mm=max(w['stroke'])*1000.,
        end_mm=w['stroke'][-1]*1000.,travel_left=65.-max(w['stroke'])*1000.,
        captured=int(settles),end_contact=int(contact),end_mm_s=speed*1000.,
        high=int(local>IMPACT),wall=int(high>IMPACT),
        reaction_N=max(w['reaction']),ground_N=local,total_N=high,load_N=load,
        stored_J=max(w['spring']),used_J=w['body_loss'][-1],exchange_J=absorbed,rate_W=max(w['pad_power']),
        lead_A=max(w['current']),tail_us=max(w['tail'])*1.e6,
        high_V=max(w['high']),added_J=w['store'][-1],v_steady=w['applied'][-1],
        initial_mJ=w['tip'][0]*1.e3,heat_mJ=w['heat'][-1]*1.e3,damping_mJ=w['discrete'][-1]*1.e3,
        numerical=abs(w['discrete'][-1])/max(w['tip'][0],1.e-12),
        step_J=max(abs(w['slip'])),merr_J=max(abs(w['mechanical'])),eerr_J=max(abs(w['electric'])))


def summary(group):
    return dict(cases=len(group),fail=sum(z['fail'] for z in group),
          stroke=sum(bool(z['stroke']) for z in group),arrests=sum(z['captured'] for z in group),
          flags=sum(z['high'] for z in group),all_flags=sum(z['wall'] for z in group),
          worst_N=max(z['load_N'] for z in group),max_mm=max(z['compression_mm'] for z in group),
          assist_J=max(z['exchange_J'] for z in group),power=max(z['rate_W'] for z in group),
          ground_N=max(z['ground_N'] for z in group),voltage=max(z['high_V'] for z in group))


def task(job):
    device,m,g=job
    drive,off,watch,encoder=WORK
    ep=a.simulate(drive,a.bench(encoder,'selection',device,m,g,1.20,'stuck',True))
    trip,status,_=a.observe(watch,ep,a.packets(ep))
    check(300<=trip<ep.n and status==32,('unexpected outcome',job,ep.n,trip,status))
    cut=trip+1
    rows=[]
    for k,delay in product(range(len(PLANS)),(40,200)):
        d=plan(k,delay)
        header=dict(device=device,motor=m,gear=g,vote=trip,option=k)
        rows.append(score(header,ep,cut,d,a.withdraw(off,ep,cut,d)))
    return rows


def run(record=False,workers=1):
    global WORK
    check(1<=workers<=4,'workers')
    WORK,compiled=a.library()
    jobs=[(i,*pair) for i,pair in product((9600,9601),t.PAIRS)]
    data=[]
    with get_context('fork').Pool(workers) as pool:
        for k,rows in enumerate(pool.imap(task,jobs)):
            data.extend(rows)
            print(k,len(data),flush=True)
    board=[]
    for tag,group in cc.group(data,['option','K','C']):
        check(len(group)==48,'lost episodes')
        board.append(dict(**tag,**summary(group)))
    best=min(board,key=lambda v:(v['fail'],-v['arrests'],v['flags'],v['worst_N'],v['max_mm'],v['option']))
    files=cc.write('transfer',[('sweep',data,True),('groups',board,False)],record)
    receipt('transfer',INPUTS,dict(cases=len(data),choice=best,compiled=compiled),record,files)
    print(best)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--record',action='store_true')
    cli.add_argument('--workers',type=int,default=1)
    run(**vars(cli.parse_args()))
