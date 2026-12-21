"""Build the self-contained Revision D notebook from recorded simulation outputs."""
from __future__ import annotations
import argparse
import gzip
import json
import numpy as np
from . import study as T,story as S,depth as D

DEST=T.HERE.parent/'docs/rev-d/index.html'
OFFERS=dict(base='Eight on 24 axes',stock99='More spare parts',separate='One shear sensor per axis',
    assembly_risk='First-time assembly',parts_short='Substitute sensor lot',support='More support hardware',
    fixture_only8='Station used eight times',larger='80 in a run',mature='Optimistic 480',
    diy1='DIY · one with spare',diy4='DIY · four axes',diy8='DIY · eight axes',
    diy24='DIY · 24 axes',diy48='DIY · 48 axes')
CATEGORIES=dict(motion='Drive and cables',sensors='Force sensing',mechanism='Mechanism and support',
    printed='Printing and casting',electronics='Electronics',fabrication='Board assembly',
    power='Power, host and stops',fixtures='Station share',correction='Rework parts',
    freight='Shipping',labor='Paid time')


def histograms():
    b=D.A.shop.Batch(D.SEED,250)
    s=D.H.recipe('rounded').layout
    w=D.A.World()
    z=D.A.variables(b,w)
    out={}
    for value in D.GRID:
        cfg=D.replace(s,normal_scale=value)
        m,f=D.A.construct(z,cfg,w)
        o=D.C.witness(b,z,m,f,cfg,'physics')
        r=D.C.decide(o,cfg,'physics')
        values=o['compress']*r.scale
        # Include outliers in the last bin. Negative readings from reversed
        # polarity are excluded from this distribution, counted in scores.
        q=np.histogram(np.minimum(30000.,values),bins=np.arange(0,30001,500))[0]
        T.require(q.sum()==(values>=0.).sum(),'stiffness distribution')
        out[f'{value:.2f}']=q.tolist()
    return out


def read(name):
    return json.loads((T.EVIDENCE/(name+'.json')).read_text())


def keep(scores,order):
    return {k:scores[k] for k in order}


def payload():
    x=read('rematch')
    primary=read('performance')
    prices=read('installed')['comparisons']
    traces=json.loads(gzip.decompress((T.EVIDENCE/'story.json.gz').read_bytes()))
    by={k:[t for t in traces if t['design']==k] for k in S.DESIGNS}
    T.require(all([(z['page'],z['pair']) for z in v]==list(S.SCENES) for v in by.values()),
                'missing example')
    grid=histograms()
    panels=dict(fast=keep(read('rapid')['scores'],['early','default','reference']),fresh=keep(x['scores'],['balanced','rounded','chosen','refit','reference']),
          primary=keep(primary,['chosen','default','pivot','rack','remote','rounded','initial','C','reference']),
          service={'newfit':x['service']}|keep(read('service'),['service','worn','stale']))
    for group in panels.values():
        for score in group.values():
            T.require(len(score['tasks'])==10 and len(score['extended']['matches'])==10,
                      'all jobs are required')
    intro=('A less rigid fingertip backing let more simulated fingers pass commissioning. '
           'The harder question is whether they can stop a falling object and repeat the same jobs after a repair.')
    return dict(hist=grid,panels=panels,production=x['population'],intro=intro,grid=list(grid),
                registration=read('indexed'),repairs=read('refurbish'),camera=read('optics')['results'],
                gravity=read('gravity')['scenarios'],depth=read('depth'),offers=OFFERS,
                prices=keep(prices,OFFERS),categories=CATEGORIES,traces=by,designs=S.DESIGNS)


def render():
    html=(T.HERE/'report.html').read_text()
    js=(T.HERE/'report.js').read_text()
    data=json.dumps(payload(),separators=(',',':'),allow_nan=False).replace('<',r'\u003c')
    T.require('</script' not in js.lower() and html.count('__CODE__')==html.count('__PAYLOAD__')==1,
               'template substitution')
    return html.replace('__CODE__',js).replace('__PAYLOAD__',data)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--record',action='store_true')
    args=cli.parse_args()
    T.check_or_save(DEST,render(),args.record)
