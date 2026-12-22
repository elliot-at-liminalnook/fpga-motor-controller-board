"""Preserve both proofs of contact and the timer while testing an earlier hand reaction."""
import argparse
import json
from unittest.mock import patch
from . import retreat as t, pad_check as b
from .retreat import check,EVIDENCE,r,c,manifest

JOB='reve/lab/early_job.py'
INPUTS=[*t.INPUTS,t.__file__,__file__,JOB,'docs/rev-e/THRESHOLDS-TEST.md',
        EVIDENCE/'pad.json',b.__file__]


def cases():
    for row in b.cases():
        if row[-1]=='base' and row[3]==2000 and row[6] in (0,18):
            yield (*row[:-1],'3_replay_2')
    for i,height in enumerate((12.3,24.,35.6)):
        for drag in (0,5,12,18):
            for level in (2,1.1,1):
                yield 'slow',height,25000,2000,6,7511+i,drag,'rate'+str(i),'3_base_'+str(level)


def launch(group):
    files=r.src.invoke('early_job',[*r.EXTRA,c.JOB,t.JOB,JOB],[json.dumps(group)])
    result=json.loads(files['arm.json'])
    ref=json.loads((EVIDENCE/'pad.json').read_text())
    check(ref['outputs']==manifest(ref['outputs']),'changed input')
    pairs=list(zip(b.cases(),ref['results']['history'],strict=True))
    known={tuple(k[:-1]):v for k,v in pairs if k[-1]=='base'}
    check(len(known)==sum(k[-1]=='base' for k,_ in pairs),'ambiguous replay control')
    for key,case in zip(group,result['cases'],strict=True):
        if key[-1]=='3_replay_2':
            original=known[tuple(key[:-1])]
            check(case['receipt']==original,('2 N replay mismatch',key,
                  [k for k,v in original.items() if v!=case['receipt'][k]]))
    return result


def run(workers=1,record=False):
    with patch.object(c,'launch',launch):
        c.model('thresholds',cases(),INPUTS,workers,record)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--record',action='store_true')
    cli.add_argument('--workers',type=int,default=1)
    run(**vars(cli.parse_args()))
