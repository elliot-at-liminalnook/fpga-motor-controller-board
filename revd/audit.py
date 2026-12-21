"""Independent scoring against the saved trials, including zero-win systems.
Use no controller, structural evaluator or primary summarization code.
"""
from __future__ import annotations
import argparse
import json
import numpy as np
from . import study as T

JOBS=(1,2,3,4,5,6,7,8,9,10)
PAIRED=(6,7,9)
SAMPLES=5000


def index(row):
    return (row['page'],row['pair'])


def observations(rows,k):
    path=str(k)
    for r in rows:
        if k in PAIRED:
            yield [r['jobs'][path]]
        else:
            yield [a['jobs'][path] for a in r['axes']]


def flags(rows,k):
    return np.asarray([[item['success'] for item in v] for v in observations(rows,k)],int)


def complete(rows,total):
    T.require(len(rows)==total and total%120==0,'full page required')
    page0=rows[0]['page']
    for j,r in enumerate(rows):
        T.require(index(r)==(page0+j//120,j%120) and r['robot']==(j%120)//12,
                 'missing or out-of-order pair')


def compare(q,ref,candidate,radd,cadd,count=960):
    complete(ref,count)
    complete(candidate,count)
    complete(radd,5760)
    # Use the actual reference order, not positions within the selected list.
    good=[i for i,v in enumerate(flags(radd,7).ravel()) if v]
    lookup={index(v):v for v in cadd}
    T.require(len(lookup)==len(cadd),'duplicate supplementary pair')
    expected=[index(radd[i]) for i in good]
    T.require(set(lookup).issuperset(expected),'dropped supplementary success')
    stats=[]
    for k in JOBS:
        a,b=flags(ref,k),flags(candidate,k)
        n=int(a.sum())
        s=int(b.sum())
        hit=int((a*b).sum())
        record=q['tasks'][str(k)]
        T.require([record[p] for p in ('attempts','baseline','done','matched','lost','gained')]==
                  [a.size,n,s,hit,n-hit,s-hit],'wrong job counts')
        for row,trial in zip(candidate,observations(candidate,k)):
            denied=['refusal' in z['station'] for z in row['axes']]
            if k in PAIRED:denied=[any(denied)]
            for item,held in zip(trial,denied):
                T.require(bool(item.get('refused'))==held and not (held and item['success']),
                          'station refusal scored')
                if item['success']:
                    T.require(item.get('travel_mm',0)<=8. and not item['trip'],'limit bypass')
        stats.append(np.stack([a,a*b],axis=0).reshape(2,-1,12*a.shape[1]).sum(axis=2).T)
    regular=np.stack(stats,axis=1)
    full=np.zeros((len(radd),2),int)
    for i in good:
        q7=lookup[index(radd[i])]['jobs']['7']
        full[i]=1,q7['success']
        if q7['success']:
            T.require(q7['detected'] and q7['original'] and not q7['false'] and
                    q7['control_valid'] and q7['recovered'] and not q7['trip']
                    and q7['peak_N']<=7.5 and q7['slide_mm']<=2. and
                    q7['held_min_mm']>=18. and q7['travel_mm']<=8.,'invalid supplementary rescue')
    full=full.reshape(-1,12,2).sum(axis=1)
    # Explicitly sample and sum selected systems. The primary uses a
    # multiplication by the resampling frequencies instead.
    def draws(x,rng):return x[rng.integers(len(x),size=(SAMPLES,len(x)))].sum(axis=1)
    rng=np.random.default_rng(187325499)
    sample=draws(regular,rng)
    for mode in ('ordinary','extended'):
        target=q[mode]
        total=regular.sum(axis=0)
        if mode=='extended':
            sample[:,6]=draws(full,rng)
            total[6]=full.sum(axis=0)
        T.require(target['matches']==total[:,1].tolist() and
                  target['denominators']==total[:,0].tolist(),'matched count drift')
        mask=(sample[:,:,0]>0).all(axis=1)
        T.require(target['empty']==int(sum(~mask)),'empty denominator')
        support=bool(min(total[:,0])>=24)
        T.require(target['support']==support,'support condition')
        shares=total[:,1]/total[:,0]
        ratios=sample[mask,:,1]/sample[mask,:,0]
        lo,hi=np.quantile(ratios.mean(axis=1),[.025,.975])
        np.testing.assert_allclose([lo,hi,shares.mean()],
                    [target['lower'],target['upper'],target['mean']],rtol=0,atol=1.e-13)
        key='service_rule' if 'service_rule' in target else 'passes_statistical_rule'
        required=.95 if key=='service_rule' else .90
        passes=bool(support and mask.all() and shares.mean()>=required and lo>=required
                    and min(shares)>=.75)
        T.require(passes==target[key],'rule mismatch')


def read(file):
    return json.loads((T.EVIDENCE/(file+'.json')).read_text())


def check(panel):
    if panel=='first':
        pops=[('panel_','rare_',read('performance'),960)]
    elif panel=='second':
        pops=[('rematch_','supplement_',read('rematch')['scores'],960)]
    elif panel=='fast':
        pops=[('fast_','fast_rare_',read('rapid')['scores'],480)]
    elif panel=='service':
        pops=[('panel_','repeat_',read('service'),960)]
    elif panel=='refit':
        pops=[('rematch_','supplement_',{'refit':read('rematch')['service']},960)]
    else:raise ValueError('no such panel')
    for prefix,more,summaries,n in pops:
        leader={'service':'chosen','refit':'balanced'}.get(panel,'reference')
        ref=T.data(prefix+leader)
        supp=T.data(more+leader)
        for name,summary in summaries.items():
            compare(summary,ref,T.data(prefix+name),supp,T.data(more+name),n)
            print('independently counted',panel,name,flush=True)


if __name__=='__main__':
    args=argparse.ArgumentParser()
    args.add_argument('panels',nargs='*')
    for panel in args.parse_args().panels or ('first','second','service','refit','fast'):
        check(panel)
