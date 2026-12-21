"""Compare the fastest local corrections with the same measurements and winding."""
from concurrent.futures import ThreadPoolExecutor
from itertools import product
import argparse

from . import slots as s,regulation_check as rc,regulation as g,terminal as t
from . import couple as c,wire,coast_compare as cc,edge_check as ec,edge_search as es
from .records import check,EVIDENCE,receipt

NAME='slots'
INPUTS=[*s.INPUTS,__file__]
LOT='selection'
IDS=range(3420,3424)
BASE=['before1','rapid1']


def conventional(lib,x,h,d,slow,label,key,obs,method=ec.es.CHOICES['charge']):
    z,w,_=g.run(lib,x,h,slow,method,d,obs)
    r=t.emf.fs.run_task(x,key,t.oc.os.fs.POLICY,z,w)
    extra=dict.fromkeys('slot_rms slot_peak slot_change flips issued_error spread_turn'.split(),'')
    return dict(stage=h.stage,wait=-1,rate=slow.profile.regulator.hz,condition=label,**r,**extra)


def compare_full(cl,lib,x,h,d,methods,settings,obs,label,slow='rapid1'):
    rows=[]
    for code,choice in settings.items():
        rows.append(conventional(cl,x,h,d,choice,label,code,obs))
    for code,ctrl in methods.items():
        rows.append(s.trial(lib,x,h,d,ctrl,settings[slow],label,code,obs))
    return rows


def block(arg):
    fn,cl,lib,obs,methods,settings,i,k=arg
    j=list(c.DUTY).index(k)
    reader=c.s.USERS[(i+j)%4]
    fit=c.s.setup(fn,k,reader,LOT,i)
    rows=[]
    for index,label in enumerate(es.CASES):
        stage=es.STAGES[(i+j+index)%3]
        x=c.prepare(fn,LOT,i,ec.nominal(k,reader,label),fit)
        h=t.power(stage,LOT,i)
        sensor=t.capture(LOT,i)
        rows+=compare_full(cl,lib,x,h,sensor,methods,settings,obs,label)
    return rows


def score(rows,fields):
    data=es.fs.summary(rows,fields)
    for r,(_,z) in zip(data,cc.group(rows,fields),strict=True):
        live=[v for v in z if not v['fault'] and v['wait']!=-1]
        if not live:
            r.update(dict.fromkeys('slot_flip slot95 slot_max'.split(),''))
        else:
            r.update(slot_flip=sum(q['flips']>0 for q in live),
                slot95=cc.quantile(live,'slot_rms'),slot_max=cc.quantile(live,'slot_peak',1.))
    return data


def selection(modes,choices,lag):
    subset=[r for r in modes if r['mode'] in choices and choices[r['mode']].lag==lag
              and any(choices[r['mode']].taps)]
    check(subset,'no sampled fit')
    return min(subset,key=lambda r:(-r['eligible'],r['reversal'],r['wrong_any'],
                  -r['meets'],r['slot_flip'],r['torque95'],r['torque50'],r['mode']))


def environment():
    path,compiler=s.library()
    old,previous=g.library()
    inp,api=wire.library()
    return (wire.connect(inp),g.connect(old),s.connect(path),t.oc.guided()),dict(
             compiler=compiler,previous=previous,wire=api)


def run(record=False,workers=1):
    check(1<=workers<=4,'workers')
    live,info=environment()
    methods=s.fit.methods()
    settings={n:rc.code_to_set(n) for n in BASE}
    tasks=product(*([x] for x in live),[methods],[settings],IDS,c.DUTY)
    rows=[]
    with ThreadPoolExecutor(max_workers=workers) as pool:
        for group in pool.map(block,tasks):
            rows+=group
            print(rows[-1]['index'],rows[-1]['motor'],len(rows),flush=True)
    check(len(rows)==len(IDS)*len(c.DUTY)*len(es.CASES)*(len(methods)+len(settings)),'selection count')
    totals=score(rows,['mode'])
    winners=[selection(totals,methods,k) for k in (0,1)]
    print('best',[(k['mode'],k['meets']) for k in winners])
    files=cc.write(NAME,[('trials',rows,True),('methods',totals,False),
             ('motions',score(rows,['condition','mode']),False),
             ('motors',score(rows,['motor','mode']),False),
             ('stages',score(rows,['stage','mode']),False)],record)
    receipt(NAME,INPUTS,dict(lot=LOT,ids=list(IDS),**info,picked=winners),record,files)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--workers',type=int,default=1)
    ap.add_argument('--record',action='store_true')
    run(**vars(ap.parse_args()))
