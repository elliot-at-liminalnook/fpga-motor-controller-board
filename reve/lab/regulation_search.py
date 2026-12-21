"""Compare encoder trust and gain scheduling on motors excluded from the fit."""
from concurrent.futures import ThreadPoolExecutor
from dataclasses import asdict
from itertools import product
import argparse
import json
import numpy as np

from . import regulation as g,edge_search as es,edge_check as ec,terminal as t
from . import couple as c,wire,coast_compare as cc
from .records import check,receipt,EVIDENCE

IDS=range(3310,3314)
LOT='selection'
INPUTS=[*g.INPUTS,es.__file__,ec.__file__,'docs/rev-e/MOVING-GAIN-TEST.md',__file__]
STAGES=es.STAGES


def options():
    info=json.loads((EVIDENCE/'returns.json').read_text())['results']
    results=g.lc.locked()
    options={k:results[k] for k in ['before',*info['selected']]}
    selected=set()
    for n,v in options.items():
        if n=='before':continue
        z=np.roots(np.r_[1.,-np.convolve(v.weights,g.lc.rp.weight())])
        if max(abs(z))<=1.00001:selected.add(n)
    settings={n+str(a):g.Settings(v,a) for n,v in options.items() for a in range(3)}
    return settings,selected


def trial(lib,x,h,d,code,gain,obs,category,correction=es.CHOICES['charge']):
    result=g.run(lib,x,h,gain,correction,d,observer=obs)
    r=t.stats(x,result,code)
    return dict(stage=h.stage,condition=category,method=code[:-1],strategy=gain.shift,
             crossover=gain.profile.regulator.hz,**r)


def block(arg):
    fn,lib,guide,settings,i,k=arg
    j=list(c.DUTY).index(k)
    reader=c.s.USERS[(i+j)%4]
    fit=c.s.setup(fn,k,reader,LOT,i)
    rows=[]
    for index,label in enumerate(es.CASES):
        stage=STAGES[(i+j+index)%3]
        x=c.prepare(fn,LOT,i,ec.nominal(k,reader,label),fit)
        h=t.power(stage,LOT,i)
        d=t.capture(LOT,i)
        for n,p in settings.items():
            rows.append(trial(lib,x,h,d,n,p,guide,label))
    return rows


def score(rows,keys):
    stats=es.stats(rows,keys)
    for r,(_,z) in zip(stats,cc.group(rows,keys),strict=True):
        r['raw_angle95']=cc.quantile([h for h in z if not h['fault']],'error_deg')
    return stats


def choose(summary,allowed,settings):
    possible=[r for r in summary if r['mode'][:-1] in allowed and r['eligible']]
    check(bool(possible),'no eligible candidate')
    return min(possible,key=lambda r:(r['attempts']-r['eligible'],r['reversal'],r['wrong_any'],
              -r['meets'],r['torque95'],len(settings[r['mode']].profile.weights),r['mode']))


def run(record=False,workers=1):
    check(1<=workers<=4,'workers')
    # Do not select from stale loop tests. Regenerate them as a unit only
    # when deliberately refitting the selection, never from a check run.
    if record:g.lc.run(record=True)
    path,compiler=g.library()
    inp,api=wire.library()
    fn=wire.connect(inp)
    lib=g.connect(path)
    obs=t.oc.guided()
    settings,allowed=options()
    jobs=product([fn],[lib],[obs],[settings],IDS,c.DUTY)
    rows=[]
    with ThreadPoolExecutor(max_workers=workers) as pool:
        for batch in pool.map(block,jobs):
            rows+=batch
            print(rows[-1]['index'],rows[-1]['motor'],len(rows),flush=True)
    check(len(rows)==len(IDS)*len(c.DUTY)*len(settings)*len(es.CASES),'incomplete')
    summary=score(rows,['mode'])
    best=choose(summary,allowed,settings)
    print('best',best['mode'],best['meets'])
    name='regulation'
    files=cc.write(name,[('trials',rows,True),('profiles',summary,False),
                   ('duties',score(rows,['condition','mode']),False),
                   ('rotors',score(rows,['motor','mode']),False)],record)
    receipt(name,INPUTS,dict(lot=LOT,ids=list(IDS),wire=api,compiler=compiler,
           settings={k:asdict(v) for k,v in settings.items()},screened=sorted(allowed),
           picked=best),record,files)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    ap.add_argument('--workers',type=int,default=1)
    run(**vars(ap.parse_args()))
