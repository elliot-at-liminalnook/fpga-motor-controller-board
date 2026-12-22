"""Preserve the frozen nominal choices and separate installation stress from selection."""
import argparse
import json
from . import quartet as q
from .quartet import jt,h,check,np,p,receipt,replace,EVIDENCE,Source,Aim,Group,lt

INPUTS=[*q.INPUTS,q.__file__,q.FIRST,EVIDENCE/'quartet-rank.csv',
        __file__,'docs/rev-e/QUARTET-FRESH.md']
UNSEEN=range(10160,10192,4)
CRITICAL=range(10200,10216,4)


def leaders():
    winners=json.loads(q.FIRST.read_text())['results']['choices']
    choices=[]
    for winner in winners.values():
        check(not winner['diagnostic'],'no successful selection')
        choices.append(Aim(*(winner[k]for k in ('speed','effort','ratio','mix'))))
    return choices


def jobs():
    choices=leaders()
    high,=[x for x in choices if x.speed==24. and x.effort==38.4]
    for i in UNSEEN:
        for config in choices:
            base=Group(i,'confirmation',config)
            yield base
            for label,R in [('typical',.005),('mid',.01),('soft',.015)]:
                yield replace(base,case=label,lead='base',supply=replace(base.supply,resistance=R))
            # Added terminal pair goes into the common path.
            yield replace(base,case='joint',lead='base',supply=replace(base.supply,resistance=.012))
            if i in (10160,10176) and config.speed==24.:
                yield replace(base,case='mid',lead='base',
                             supply=replace(base.supply,resistance=.010),slices=400)
        for R in (.005,.010):
            for name,config in [('fixed',replace(high,mix=-1.)),('smooth',replace(high,effort=31.5))]:
                yield Group(i,'confirmation',config,name,replace(q.SOURCE,resistance=R),lead='base')
    for i in CRITICAL:
        base=Group(i,'challenge',high,'center',q.SOURCE,lead='base')
        yield base
        for label,lead,corner in [('close','short','low'),('remote','remote','hot'),
                                  ('thick','thick','hot'),('weak','base','low')]:
            yield replace(base,case=label,lead=lead,drift=corner)
        for label,factor in [('nominal',1.25),('full',1.5)]:
            yield replace(base,case=label,factor=factor)
        for label,items in [('high_R',dict(brake=1.05)),('low_R',dict(brake=.95)),
                ('delayed',dict(on=2.5,off=.5,delay=1.e-5,brake=1.05)),
                ('slower',dict(on=2.5,off=.5,delay=5.e-5,brake=1.05)),
                ('hot_release',dict(disable=.059)),('broken',dict(brake=2.)),
                ('none',dict(brake=0.)),('low_C',dict(capacity=.0004)),('large_C',dict(capacity=.0032))]:
            yield replace(base,case=label,supply=replace(base.supply,**items))
        yield replace(base,slices=400)


def grids(items):
    rows=[]
    for r in items:
        if r['slices']==100:continue
        parent,=[w for w in items if w['slices']==100 and all(
             w[k]==r[k]for k in ('device','route','effort','speed'))]
        fields=('minimum','maximum','branch_amps','phase','source_max','dump_max')
        delta={k:abs(parent[k]-r[k])if r['fits']else '' for k in fields}
        good=all(d<(.1 if k in fields[:2]else 1.)for k,d in delta.items()) if r['fits'] else ''
        rows.append(dict(id=r['id'],parent=parent['id'],refused=int(not r['fits']),
                   stable=int(good)if good!=''else '',
                   same=int(all(parent[k]==r[k]for k in ('physical','service','passed','code'))),
                   **delta))
    return rows


def run(workers=1,record=False):
    check(1<=workers<=4,'processes')
    compiler=h.library()
    h.connect()
    data,details,_=jt.series(q.one,jobs(),workers)
    files=p.cc.write('quartet_fresh',[('groups',lt.columns(data),False),('drives',lt.columns(details),True),
                        ('grid',grids(data),False)],record)
    receipt('quartet_fresh',INPUTS,dict(compiler=compiler,groups=len(data)),record,files)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--record',action='store_true')
    cli.add_argument('--workers',type=int,default=1)
    run(**vars(cli.parse_args()))
