"""Can passive impedance make a fast external limiter redundant?"""
import argparse
from unittest.mock import patch
from dataclasses import replace
import json
import numpy as np

from . import interrupt as m
from .interrupt import b,t,group,r,check,EVIDENCE,digest,receipt,write,get_context,TIGHT,TEST

CHOICES=[(2,c) for c in TEST[2:5]]+[(3,TEST[3])]
SELECTION=EVIDENCE/'series_selection.json'
INPUTS=[*m.INPUTS,b.__file__,m.__file__,b.SELECTION,EVIDENCE/'interrupt_confirmation.json',
        'docs/rev-e/TIMING-TEST.md','docs/rev-e/SERIES-TEST.md']
TUNE=t.tune


def options(stage):
    if stage=='selection':return CHOICES
    picks=json.loads(SELECTION.read_text())['results']['selected']
    a,=[(n,c) for n,c in CHOICES if c.label+'_'+str(n)==picks]
    return [(1,TEST[4]),(1,TEST[5]),a]


def prepare(n,cfg,label,pair,i,seed,drive):
    def stack(program,setup):
        result=TUNE(program,setup)
        hot=setup.extreme=='hot';sparse=setup.extreme=='low_L'
        part=t.b.FILTERS[setup.part]
        resistance=part.hot()[1] if hot else part.nominal
        delta=part.hot()[0] if hot or sparse else part.uH
        extra=dict(feed=result.world['feed']+(n-1)*resistance,
                 l=result.world['l']+(n-1)*delta*1.e-6)
        if label=='weak':extra['bus']=5.
        return result.modify(world=extra)
    with patch.object(t,'tune',stack):
        z,x,y,left=b.evaluate(pair,i,seed,cfg,drive)
        p=[stack(d,drive) for d in pair]
        # The trace exposes combined winding heat. Bound filter loss
        # for either split with actual individual resistances.
        filt=t.b.FILTERS[drive.part]
        dc=n*(filt.hot()[1] if drive.extreme=='hot' else filt.nominal)
        ratio=[dc/a.world['r'] for a in p]
        return dict(**z,**x,loss_low=z['winding_J']*min(ratio),loss_high=z['winding_J']*max(ratio),
                    rms_sum_A2=z['winding_J']/2.8/min(d.world['r'] for d in p),R=dc)


def job(item):
    stage,(lot,page,i)=item
    seed,pair,_=r.devices(lot,page,i)
    tag=dict(lot=lot,page=page,pair=i)
    roster=dict(**tag,ready=int(bool(pair)),seed=seed)
    rows=[]
    if not pair:return roster,rows
    for n,a in options(stage):
        series=list(m.modes(a))
        if stage!='selection':series.append((*series[-1][:2],'weak'))
        for cfg,drive,label in series:
            z=prepare(n,cfg,label,pair,i,seed,drive)
            invalid=bool(not z['control_valid'] or z['over_force'] or z['gated'] or z['over'] or
                         z['trip'] or z['false'])
            rows.append(dict(**tag,device=a.label+'_'+str(n),mode=a.method,count=n,stress=label,**z,
                         threshold=cfg.threshold,invalid=int(invalid),passed=int(not invalid and z['usable'])))
    print(stage,page,i,len(rows),sum(v['invalid'] for v in rows),flush=True)
    return roster,rows


def winner(records):
    def rank(item):
        n,a=item
        data=[s for s in records if s['device']==a.label+'_'+str(n)]
        by_condition=[sum(y['passed'] for y in z) for k,z in group(data,('stress',))]
        check(len(by_condition)==5,'corner coverage')
        return (sum(v['invalid'] for v in data),-min(by_condition),-sum(by_condition),
              -sum(v['min_mm']>=18. for v in data),n,max(v['physical_A'] for v in data))
    n,a=min(CHOICES,key=rank)
    return a.label+'_'+str(n)


def run(stage,workers=1,record=False):
    check(1<=workers<=4,'workers')
    inputs=INPUTS.copy()
    if stage=='selection':cases=list(t.grid_jobs())
    else:
        inputs.append(SELECTION)
        cases=[z for p in range(14,18) for z in t.targeted('challenge',p,6,4.55,6.4,6.7)]
    with b.linked():
        binary=digest(b.bench.directory()/'brush.so')
        check(binary==json.loads(b.SELECTION.read_text())['results']['binary'],'rebuild chop')
        with get_context('fork').Pool(workers) as pool:
            roster,sub=zip(*pool.imap(job,[(stage,c) for c in cases]),strict=True)
    data=sum(sub,[])
    totals=list(b.analyze(data))
    for item in totals:
        a=[v for v in data if (item['device'],item['stress'])==(v['device'],v['stress'])]
        item.update(invalid=sum(v['invalid'] for v in a),passed=sum(v['passed'] for v in a),
                  loss=np.median([v['loss_high'] for v in a]),heat=np.median([v['winding_J'] for v in a]))
        item['eligible']=int(not item['invalid'])
    picks=winner(data) if stage=='selection' else ''
    key='series_'+stage
    files=write(key,[('roster',list(roster),False),('grips',data,True),('summary',totals,False)],record)
    receipt(key,inputs,dict(selected=picks,source=binary,attempts=len(roster)),record,files)
    print(stage,picks,flush=True)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('stage',choices=('selection','confirmation'))
    p.add_argument('--workers',type=int,default=1)
    p.add_argument('--record',action='store_true')
    run(**vars(p.parse_args()))
