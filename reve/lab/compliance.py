"""Matched motion, wall and tip comparisons with the two compiled motor programs."""
import argparse
import json
from concurrent.futures import ThreadPoolExecutor
from . import reaction as r
from .reaction import OUT,EVIDENCE,digest,check,receipt,cc

JOB='reve/lab/compliance_job.py'
INPUTS=[*r.INPUTS,r.__file__,JOB,__file__,'docs/rev-e/APPROACH-TEST.md',EVIDENCE/'react_hold.json',
    'revc/plant/flex_arm.hpp','revc/plant/serial_arm.hpp','revc/plant/hand_stop.hpp',
    'revc/limb_budget.py','revc/arm_trial.py','revc/approach.py','revc/flex_arm.py']
SPEEDS=('fast','sweep','slow')
PADS=((0,0),(5000,1),(5000,3),(2000,6))


def cases():
    for speed in SPEEDS:
        for j,wall in enumerate((25000,100000)):
            for k,depth in enumerate((12,24,36)):
                for spring,mm in PADS:
                    yield speed,depth,wall,spring,mm,7200+3*j+k,18,'paired'+str(3*j+k),'base'


def launch(group):
    files=r.src.invoke('compliance_job',[*r.EXTRA,JOB],[json.dumps(group)])
    return json.loads(files['arm.json'])


def model(tag,tests,inputs,workers,record):
    tests=list(tests)
    count=len(tests)
    check(1<=workers<=4<=count,'workers')
    meta=json.loads(r.ORIGIN.read_text())['results']
    check(digest(OUT/'region_normal.npy')==meta['source'],'rerun paired_arm')
    with ThreadPoolExecutor(max_workers=workers) as pool:
        batches=list(pool.map(launch,[tests[j::workers] for j in range(workers)]))
    rows=[None]*count
    for j,data in enumerate(batches):
        check(data['meta']==batches[0]['meta'],'inconsistent build')
        rows[j::workers]=data['cases']
    trials=[x['trial'] for x in rows]
    for t,q in zip(trials,tests,strict=True):
        check((t['profile'],t['height_mm'],t['case'],t['stroke_mm'],t['sensor'])==
              (q[0],q[1],q[-2],q[4],q[5]),'unmatched result')
    summaries=[]
    for key,group in cc.group(trials,['profile','spring_Nmm','stroke_mm']):
        summaries.append(dict(**key,n=len(group),completed=sum(x['complete'] for x in group),
             bottom=sum(x['bottom'] for x in group),cuts=sum(x['trip']>=0 for x in group),
             missed=sum(x['reported']<0 for x in group),residual=sum(x['final_N']>1 for x in group),
             highest_N=max(x['peak_N'] for x in group),late_ms=max((x['time_ms'] for x in group
                       if x['time_ms']!=''),default=''),H_A=max(x['event_H_A'] for x in group)))
    files=cc.write(tag,[('cases',trials,False),('groups',summaries,False),
               ('signals',[line for x in rows for line in x['trace']],True)],record)
    receipt(tag,inputs,dict(build=batches[0]['meta'],history=[x['receipt'] for x in rows],
             cases=count,samples=sum(x['samples'] for x in trials)),record,files)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--record',action='store_true')
    cli.add_argument('--workers',type=int,default=1)
    model('compliance',cases(),INPUTS,**vars(cli.parse_args()))
