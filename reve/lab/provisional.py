"""Two alternative retreats. Compare control authority before contact is confirmed."""
import argparse
import json
from unittest.mock import patch

from . import approval as a
from .approval import r,h,t,c,check,EVIDENCE,manifest

DUTY='reve/lab/provisional_job.py'
INPUTS=[*a.INPUTS,DUTY,a.__file__,'docs/rev-e/PROVISIONAL-TEST.md',EVIDENCE/'approval.json']


def past():
    for x in a.cases():
        if x[5]!=7684:continue
        if (x[6] in (5,12) and x[-1]=='2_base_1.1') or x[-1]=='2_bogus_1.1':yield x


def cases():
    for row in past():
        for mode in ['full','taper']:yield (*row[:-1],row[-1]+'_'+mode)
    for i,(height,wall) in enumerate([(14.02,28000),(17.1,80000),(27.35,7200),(34.9,46000)]):
        for speed in ['sweep','slow']:
            for error,drag in [('base',0),('base',5),('base',15),('base',21),
                               ('blur',0),('bogus',15),('loaded',21),
                               (['late','slack','missing','weak'][i],21)]:
                for dist,mode in [('2','taper'),('0.5','taper'),('2','full')]:
                    yield speed,58 if error=='bogus' else height,wall,2000,6,7840+i,drag,(
                           'pairedresponse'+str(i)),f'{dist}_{error}_1.1_{mode}'


def launch(group):
    files=r.src.invoke('provisional_job',[*r.EXTRA,c.JOB,t.JOB,h.JOB,a.DUTY,DUTY],[json.dumps(group)])
    result=json.loads(files['arm.json'])
    meta=json.loads((EVIDENCE/'approval.json').read_text())
    check(meta['outputs']==manifest(meta['outputs']),'changed comparison')
    known={tuple(k):v for k,v in zip(a.cases(),meta['results']['history'],strict=True)}
    for key,y in zip(group,result['cases'],strict=True):
        action,mode=key[-1].rsplit('_',1)
        base=(*key[:-1],action)
        check(y['trial']['mode']==mode,('wrong policy',key,y['trial']['mode']))
        if mode=='full' and key[5]==7684:check(known[base]==y['receipt'],'prior scenario changed')
    return result


def run(workers=1,record=False):
    with patch.object(c,'launch',launch):c.model('provisional',cases(),INPUTS,workers,record)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--record',action='store_true')
    cli.add_argument('--workers',type=int,default=1)
    run(**vars(cli.parse_args()))
