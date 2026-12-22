"""Build and replay the two-motor authority comparison under the signed tool overlay."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json

from . import paired_arm as src, coast_compare as cc
from .records import OUT, EVIDENCE, digest, check, receipt

EXTRA=['reve/lab/arm_job.py','reve/lab/reflex.hpp','reve/controller/reflex.h',
       'reve/out/region_normal.npy']
ORIGIN=EVIDENCE/'arm_origin.json'
INPUTS=[*src.INPUTS,src.__file__,ORIGIN,*EXTRA[:-1],__file__,'revc/force/elbow_grid.py',
        'revc/force/policy_fault.py','revc/force/elbow_guard.py','revc/force/elbow_cut.py']
MATCH=[
    ('air_shared_fake_2790_1',2,'test',4000),
    ('wall_both_blind_2790_1',2,'test',4000),
    ('wall_ok_2790_1',1,'test',0),
    ('region_touch',0,'test',0),
    ('slow_36',0,'test',0),
    ('sweep_missing',3,'test',4000),
    ('fast_24',0,'test',0),
    ('sweep_rigid',4,'test',0),
    ('slow_loaded',5,'test',0)]
MODES=['full','hold','zero','half','taper']


def menu():
    controls=[('region_normal',0,0,'test',0),('air_ok_2790_1',0,2,'test',0),
              ('region_fast',0,2,'test',0),('air_retreat_2790_1',0,3,'test',2000),
              ('air_fake_2790_1',2,4,'test',2000),('wall_blind_2790_1',4,5,'test',2000)]
    return [*controls,*[(label,m,i,change,extra) for label,i,change,extra in MATCH for m in range(5)]]


def launch(trials):
    meta=json.loads(ORIGIN.read_text())['results']
    check(digest(OUT/'region_normal.npy')==meta['source'],'rerun paired_arm')
    files=src.invoke('arm_job',EXTRA,[json.dumps(trials)])
    check(set(files)=={'arm.json'},'missing simulation')
    return json.loads(files['arm.json'])


def index(k):
    name,m,i,change,_=k
    return (name,MODES[m],i,change)


def batches(trials,workers):
    check(1<=workers<=4,'use 1–4 workers in a single study')
    with ThreadPoolExecutor(max_workers=workers) as pool:
        pieces=list(pool.map(launch,[trials[j::workers] for j in range(workers)]))
    ref=pieces[0]['meta']
    all_out={}
    for piece in pieces:
        check(piece['meta']==ref,'changed application')
        for case in piece['cases']:
            v=case['trial']
            key=v['case'],v['mode'],v['sensor'],v['change']
            check(key not in all_out,'duplicate run')
            all_out[key]=case
    names=list(map(index,trials))
    check(len(names)==len(all_out) and set(names)==set(all_out),'missing cases')
    return ref,[all_out[key] for key in names]


def study(label,trials,inputs,workers=1,record=False):
    meta,sim=batches(trials,workers)
    rows=[t['trial'] for t in sim]
    raw=[r for s in sim for r in s['trace']]
    cert=[t['receipt'] for t in sim]
    path=cc.write(label,[('cases',rows,False),('signals',raw,True)],record)
    totals=dict(packets=sum(r['samples'] for r in rows),frames=sum(r['frames'] for r in rows),
                original=sum(r['original'] for r in cert),count=len(cert))
    receipt(label,inputs,dict(**meta,**totals,history=cert),record,path)
    print(totals)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--record',action='store_true')
    cli.add_argument('--workers',type=int,default=1)
    study('reaction',menu(),INPUTS,**vars(cli.parse_args()))
