"""Characterize disagreement before choosing alarm limits or counting protection."""
import argparse
import numpy as np

from . import disagree as d,coast_compare as cc
from .records import receipt

DEV=range(4500,4502)
INPUTS=[*d.INPUTS,d.__file__,__file__]


def maxima(trials):
    out=[]
    for trial in trials:
        levels=d.gate.checks(trial.signals)
        r=dict(trial.log)
        at=trial.at
        end=r['first_bad']+1 if r['first_bad']>=0 and trial.event!='-' else len(levels['flux'])
        for name,z in levels.items():
            r[name+'_ok']=int(z[:at if trial.event!='-' else None].max(initial=0))
            r[name+'_max']=int(z[at:end].max(initial=0))
            r[name+'_start']=int(z[:min(12,len(z))].max(initial=0))
        out.append(r)
    return out


def run(record=False,workers=1):
    out,info=d.experiments('development',DEV,maxima,workers,extra=True)
    files=cc.write('disagreement',[('development',out,True)],record)
    print('healthy maxima on ordinary trials')
    for key in out[0]:
        if key.endswith('_ok'):
            v=max((r[key],r['episode'],r['motor']) for r in out if r['episode'] in d.NORMAL)
            print(key,v)
    receipt('disagreement',INPUTS,info,record,files)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--workers',type=int,default=1)
    ap.add_argument('--record',action='store_true')
    run(**vars(ap.parse_args()))
