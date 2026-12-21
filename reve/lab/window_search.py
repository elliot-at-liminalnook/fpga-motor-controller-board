"""Measure closed-loop motion before locking the central sample count."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import csv
from itertools import product

from . import window_grid as wg,sample_window as sw,slots as s,slot_search as ss
from . import slot_check as sc,couple as c,terminal as t,edge_search as es,coast_compare as cc
from .records import EVIDENCE,receipt,check

NAME='windows'
INPUTS=[*sc.INPUTS,sc.__file__,*wg.INPUTS,wg.__file__,EVIDENCE/'window.json',
        EVIDENCE/'window-profiles.csv']
LOT='selection'
IDS=range(3580,3584)
FULL='fast_full-25'


def choices():
    return {f'{name}-{n}':(name,n) for name,n in product(sw.SETTINGS,sw.MINIMUM)}


def block(args):
    fn,lib,obs,options,slow,i,k=args
    j=list(c.DUTY).index(k)
    reader=c.s.USERS[(i+j)%4]
    fit=c.s.setup(fn,k,reader,LOT,i)
    d=t.capture(LOT,i)
    rows=[]
    for pos,condition in enumerate(es.CASES):
        stage=es.STAGES[(i+j+pos)%3]
        h=t.power(stage,LOT,i)
        b=ss.ec.nominal(k,reader,condition)
        y=c.prepare(fn,LOT,i,b,fit)
        for key,(p,n) in choices().items():
            r=s.trial(lib,y,h,d,options[p],slow,condition,key,obs,samples=n)
            rows.append(dict(profile=p,width=n,**r))
    return rows


def evaluate(rows):
    with (EVIDENCE/'window-profiles.csv').open() as fd:
        margin={(x['profile'],int(x['width']),x['scope']):x for x in csv.DictReader(fd)}
    totals=ss.score(rows,['mode','profile','width'])
    stats=ss.score(rows,['mode','condition'])
    matched={(x['mode'],x['condition']):x['meets'] for x in stats}
    base=next(x for x in totals if x['mode']==FULL)
    for item in totals:
        k,n=item['profile'],item['width']
        key=item['mode']
        refs=[margin[k,n,part] for part in ('center','bias')]
        edge=margin[k,n,'edge']
        def misses(trials):
            return sum(int(z['attempts'])-int(z['passed']) for z in trials)
        good=(100*item['meets']>=95*base['meets'] and item['wrong_any']<=base['wrong_any']
              and item['reversal']==0 and item['eligible']==item['attempts']
              and all(10*matched[key,name]>=9*matched[FULL,name]
                       for name in ('collision','vibrate')))
        item.update(spare_us=sw.spare(n),margin=min(float(a['margin']) for a in refs),
                 bias_miss=misses(refs),edge_miss=misses([edge]),motion=int(good),
                 selected=int(good and not misses(refs)))
    return totals,stats


def select(totals):
    def rank(r):return (-r['spare_us'],r['torque95'],-r['meets'],r['mode'])
    def strongest(r):return (-r['meets'],r['wrong_any'],r['torque95'],-r['spare_us'])
    def key(v):return v['mode'] if v else None
    return dict(ready=key(min((r for r in totals if r['selected']),key=rank,default=None)),
          quick=key(min(totals,key=rank)),best=key(min(totals,key=strongest)),
          motion=key(min((r for r in totals if r['motion']),key=rank,default=None)))


def run(record=False,workers=1):
    check(1<=workers<=4,'workers')
    lib,compiler=s.library()
    inp,api=ss.wire.library()
    fn=ss.wire.connect(inp)
    slow=ss.rc.code_to_set('rapid1')
    tasks=product([fn],[s.connect(lib)],[t.oc.guided()],[s.fit.methods()],[slow],IDS,c.DUTY)
    rows=[]
    with ThreadPoolExecutor(max_workers=workers) as pool:
        for batch in pool.map(block,tasks):
            rows+=batch
            print(batch[0]['index'],batch[0]['motor'],len(rows),flush=True)
    check(len(rows)==len(choices())*len(c.DUTY)*len(es.CASES)*len(IDS),'coverage')
    totals,score=evaluate(rows)
    pick=select(totals)
    print(pick)
    files=cc.write(NAME,[('trials',rows,True),('modes',totals,False),('duties',score,False)],record)
    receipt(NAME,INPUTS,dict(ids=list(IDS),lot=LOT,selected=pick,compiler=compiler,api=api),
             record,files)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--workers',type=int,default=1)
    parser.add_argument('--record',action='store_true')
    run(**vars(parser.parse_args()))
