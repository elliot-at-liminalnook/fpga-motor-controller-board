"""Study motion history, flat samples and unexpected inter-sample current changes."""
from . import disagree as d,held_alarm as baseline,coast_compare as cc
from ..controller import adjacent as model
from .records import receipt,EVIDENCE
import argparse
import numpy as np

INPUTS=[*baseline.INPUTS,baseline.__file__,EVIDENCE/'alarm_held.json',model.__file__,__file__]
IDS=range(4960,4962)


def limit(k):
    w=d.c.learn.winding(k)
    bus,_,span,_=d.c.DUTY[k]
    # Codes per sample under a full-bus inductor voltage. Nominal reference
    # for choosing scales. Actual slope also depends on emf and saturation.
    return bus*d.sc.SLOT/25./min(w.Ld,w.Lq)*2048./span


def measure(trials):
    out=[]
    for tr in trials:
        signals=tr.signals
        v=model.indicators(signals,tr.row.inputs[:,:,:3])
        lead=tr.log.copy()
        end=(lead['first_bad']+1 if lead['first_bad']>=0 and tr.event!='-' else lead['inputs'])
        scale=limit(lead['motor'])
        score=baseline.effort(tr)(-1)
        rise=score['large']
        lead.update(amp_slope=scale,first_big=rise)
        for key,q in v.items():
            lead[key+'_ok']=int(q[:tr.at if tr.event!='-' else None].max(initial=0))
            lead[key+'_max']=int(q[tr.at:end].max(initial=0))
            lead[key+'_effort']=int(q[tr.at:rise+1 if rise!=-1 else end].max(initial=0))
        out.append(lead)
    return out


def run(workers=1,record=False):
    rows,info=d.experiments('development',IDS,measure,workers,extra=True)
    for name in ('jump','kink','motion_flat','frozen_voltage','travel12','travel48','travel144',
                  'rates12','rates48','rates144','coincidence'):
        print(name,*(max(r[name+'_ok'] for r in rows if r['episode'] in names)
                  for names in [d.NORMAL,[k[0] for k in d.EXTRA if k[2]=='-']]))
    paths=cc.write('adjacent',[('measures',rows,True)],record)
    receipt('adjacent',INPUTS,info,record,paths)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    ap.add_argument('--workers',type=int,default=1)
    run(**vars(ap.parse_args()))
