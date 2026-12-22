"""Joint confirmation of the early retreat with modest common hand errors."""
import argparse
import csv
import json
from unittest.mock import patch
from . import thresholds as h
from .thresholds import r,t,c,check,EVIDENCE,manifest

DUTY='reve/lab/disturb_job.py'
INPUTS=[*h.INPUTS,DUTY,h.__file__,'docs/rev-e/APPROVAL-TEST.md',EVIDENCE/'thresholds.json',
        EVIDENCE/'retreat.json']


def choose():
    def trials(job):
        meta=json.loads((EVIDENCE/(job+'.json')).read_text())
        check(meta['outputs']==manifest(meta['outputs']),'changed studies')
        with (EVIDENCE/(job+'-cases.csv')).open() as fd:return list(csv.DictReader(fd))
    def preferred(items,key,larger):
        cases={}
        for x in items:
            if '_base' in x['variation']:cases.setdefault(float(x[key]),[]).append(x)
        def rank(k):
            g=cases[k]
            leading=(-sum(int(x['complete']) for x in g),max(float(x['peak_N']) for x in g))
            if larger:return (*leading,-k)
            return (*leading,max(float(x['event_H_A']) for x in g),k)
        return min(cases,key=rank)
    level=preferred(trials('thresholds'),'hand_N',True)
    retreat=preferred(trials('retreat'),'retreat_mm',False)
    check(retreat==2.,'withdrawal changed')
    return str(int(retreat)),str(level)


def cases():
    dist,level=choose()
    for i,(depth,wall) in enumerate([(11.7,55000),(18.6,8000),(29.1,100000),(36.1,25000)]):
        for speed in ['sweep','slow']:
            def offer(damping,mode='base',height=depth,original=False):
                action='3_'+mode+'_2' if original else dist+'_'+mode+'_'+level
                return speed,height,wall,2000,6,7684+i,damping,'approach'+str(i),action
            for drag in (0,5,12,20):
                yield offer(drag)
                if drag in (0,20):yield offer(drag,original=True)
            if i==1:
                for mode in ['loaded','late','missing','weak','slack','refine']:
                    yield offer(20,mode)
            if i in (0,2):
                for mode in ['blur','buzz','low','plus','gain','high']:yield offer(0,mode)
                for mode in ['blur','burst','bogus','stuck']:yield offer(12,mode,58)
                yield offer(12,'bogus',58,True)


def launch(group):
    files=r.src.invoke('disturb_job',[*r.EXTRA,c.JOB,t.JOB,h.JOB,DUTY],[json.dumps(group)])
    return json.loads(files['arm.json'])


def run(workers=1,record=False):
    with patch.object(c,'launch',launch):
        c.model('approval',cases(),INPUTS,workers,record)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--record',action='store_true')
    cli.add_argument('--workers',type=int,default=1)
    run(**vars(cli.parse_args()))
