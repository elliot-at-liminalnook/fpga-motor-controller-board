"""Estimate how an imperfectly connected local capacitor changes the interruption."""
import argparse
from itertools import product
from unittest.mock import patch
from . import interrupt_branch as b
from .interrupt_branch import m,k,cc,receipt,check,replace,columns,EVIDENCE

INPUTS=[*b.INPUTS,b.__file__,__file__,'docs/rev-e/BYPASS-TEST.md',
        EVIDENCE/'interrupt_branch.json']


def cases():
    for c,nH in product((100.,220.,470.,1000.),(.25,1.,3.)):
        for loop in (2.,5.,20.):
            tag=f'minus_{loop:g}_{c:g}_{nH:g}'
            p=m.Open(tag=tag,storage='internal',nH=loop,nF=c,limit=1000.)
            yield p,nH,2 if loop==20. and nH==1. else 1
    for c in (220.,470.,1000.):
        for reverse in (False,True):
            base=m.Open(tag='extended'+str(c),storage='internal',nH=20.,nF=c,
                   limit=2000.,step=.5,amps=-96. if reverse else 38.,volts=0. if reverse else 42.)
            yield base,1.,2
            yield replace(base,temp=125.,aux=False,li=8.,slow=True,tag='hot'+str(c)),3.,2
            if reverse:
                yield replace(base,tag='slow'+str(c),rg=5.6),1.,1
                yield replace(base,tag='quick'+str(c),rg=1.),1.,1


def evaluate(case,inductance,xyce):
    original=m.deck
    def inductive(p,flag):
        base=original(p,flag)
        key='Rfast a snub .04'
        check(base.count(key)==1,'connection')
        return base.replace(key,f'Lfast a sv {inductance:g}n\nRfast sv snub .04')
    with patch.object(m,'deck',inductive):
        result,_,log=b.test(case,.5,xyce)
    result.update(connection_nH=inductance)
    if result['completed']:
        branch=(result['block_check'] and result['sink_check'] and result['veto_pin']
              and result['gate_check'] and result['b_rate_10']<=60.
              and result['b_source_min']>=-60. and result['b_source_max']<=100.)
        result['comparisons']=int(branch)
    return result,log


def run(record=False):
    data=[];logs=[]
    with k.solvers()as programs:
        for case,lead,reps in cases():
            for flag in (False,True)[:reps]:
                row,log=evaluate(case,lead,flag)
                logs.append(log);data.append(row)
                print(len(data),case.tag,case.amps,row.get('block'),
                     row.get('x_min'),row.get('pin_min'),flush=True)
    summary=b.evaluate(data)
    outputs=cc.write('bypass',[('cases',columns(data),False),
                              ('pairs',columns(summary),False)],record)
    receipt('bypass',INPUTS,dict(tools=programs,runs=logs,completed=sum(r['completed']for r in data)),
             record,outputs)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--record',action='store_true')
    run(**vars(cli.parse_args()))
