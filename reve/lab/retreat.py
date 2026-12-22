"""Measure which previous permission was lost and vary only the requested retreat."""
import argparse
import json
from itertools import product
from unittest.mock import patch
from . import compliance as c
from .compliance import check,EVIDENCE,r
from .records import manifest

JOB='reve/lab/diagnose_job.py'
INPUTS=[*c.INPUTS,c.__file__,__file__,JOB,'docs/rev-e/RETREAT-TEST.md',
       EVIDENCE/'compliance.json','revc/m4/load_check.h','revc/m4/witness.hpp','revc/arm_witness.py']


def cases():
    # Historical collisions. Keep noise, mechanical motion and transcript unchanged.
    for v in c.cases():
        if v[1]==24 and v[3] in (0,2000):yield (*v[:-1],'3_replay')
    for wall,idx in [(25000,7411),(100000,7412)]:
        for drag,pad,dist in product((5,18,30),[c.PADS[0],c.PADS[-1]],[0,.5,1,2,3]):
            yield 'sweep',24,wall,*pad,idx,drag,'retreat'+str(idx),str(dist)+'_base'


def check_original(tests,group):
    ref=json.loads((EVIDENCE/'compliance.json').read_text())
    check(ref['outputs']==manifest(ref['outputs']),'compliance history changed')
    known={tuple(key[:-1]):cert for key,cert in zip(c.cases(),ref['results']['history'],strict=True)}
    for key,case in zip(tests,group,strict=True):
        if key[-1]!='3_replay':continue
        check(case['receipt']==known[tuple(key[:-1])],'historical discrepancy')
        case['trial']['replayed']=1
    for case in group:case['trial'].setdefault('replayed',0)


def launch(group):
    files=r.src.invoke('diagnose_job',[*r.EXTRA,c.JOB,JOB],[json.dumps(group)])
    result=json.loads(files['arm.json'])
    check_original(group,result['cases'])
    return result


def run(workers=1,record=False):
    with patch.object(c,'launch',launch):
        c.model('retreat',cases(),INPUTS,workers,record)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--record',action='store_true')
    cli.add_argument('--workers',type=int,default=1)
    run(**vars(cli.parse_args()))
