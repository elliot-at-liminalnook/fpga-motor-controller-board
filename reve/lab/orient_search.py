"""Find a bounded phase correction on shared, fresh motion trials."""
from concurrent.futures import ThreadPoolExecutor
from itertools import product
from dataclasses import replace,asdict
import argparse

from . import orient as o,forecast_search as fs,couple as c,wire,coast_compare as cc
from .records import receipt,check

IDS=range(2910,2918)
LOT='selection'
INPUTS=[*o.INPUTS,__file__,'docs/rev-e/ORIENT-TEST.md']
EXTRA=('saturate','g60','mixed','light_load','faint')


def options():
    old=o.prior()
    defaults=replace(old,phase=.997,arc=.2,voltage=.75)
    return {'focus':old,'wide':replace(old,arc=.2),'follow':replace(defaults,align=.16),
             'agile':replace(defaults,align=.3),'soft':replace(defaults,align=.06),
             'early':replace(defaults,align=.3,voltage=.25),
             'structural':replace(defaults,align=.3,voltage=2.5),
             'narrow':replace(defaults,align=.3,arc=.08),
             'accurate':replace(defaults,align=.25,phase=.9996,voltage=.45),
             'tracked':replace(defaults,align=.25,phase=.984),
             'slower':replace(defaults,align=.25,options=1,alpha=.29,beta=.08),
             'off':replace(defaults,align=0.)}


def block(arg):
    fn,lib,opts,i,k=arg
    cases=[('plain',c.Spec(motor=k,case=h)) for h in fs.f.CASES]
    key=list(c.DUTY).index(k)
    for j,name in enumerate(EXTRA):
        h=fs.f.CASES[(i+key+j)%len(fs.f.CASES)]
        b=c.Spec(motor=k,case=h)
        if name=='faint':b=replace(b,command=.1*b.amp,case='negative' if i%2 else 'positive')
        else:b=fs.mc.config(b,name)
        cases.append((name,b))
    reader=c.s.USERS[(i+key)%4]
    fit=c.s.setup(fn,k,reader,LOT,i)
    rows=[]
    for code,spec in cases:
        x=c.prepare(fn,LOT,i,replace(spec,reader=reader),fit)
        for name,obs in opts.items():
            rows.append(dict(variation=code,**o.measure(lib,x,name,obs)))
    return rows


def summary(rows,fields):
    data=fs.summary(rows,fields)
    for total,(_,sub) in zip(data,cc.group(rows,fields),strict=True):
        done=[r for r in sub if not r['fault']]
        total.update(early_min=min(r['early_q_min'] for r in done),
              early_max=max(r['early_q_max'] for r in done),
              reverse_2ms=sum(r['late_wrong'] for r in done),
              phase95=cc.quantile(done,'spread_deg',.95))
    return data


def run(record=False,workers=1):
    check(1<=workers<=4,'workers')
    opts=options()
    path,compute=o.library()
    data,decode=wire.library()
    fn=wire.connect(data)
    lib=o.connect(path)
    tasks=product([fn],[lib],[opts],IDS,c.DUTY)
    rows=[]
    with ThreadPoolExecutor(max_workers=workers) as pool:
        for group in pool.map(block,tasks):
            rows+=group
            print(group[0]['index'],group[0]['motor'],len(rows),flush=True)
    check(len(rows)==len(IDS)*len(c.DUTY)*len(opts)*(len(fs.f.CASES)+len(EXTRA)),'selection coverage')
    stats=summary(rows,['mode'])
    picked=min(stats,key=lambda r:(-r['eligible'],r['reversal'],-r['meets'],r['torque95']))
    print('selected',picked)
    files=cc.write('direction',[('trials',rows,True),('modes',stats,False),
                  ('stress',summary(rows,['variation','mode']),False)],record)
    receipt('direction',INPUTS,dict(lot=LOT,ids=list(IDS),compiler=compute,wire=decode,
                  winner=picked,methods={n:asdict(v) for n,v in opts.items()}),record,files)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--workers',type=int,default=1)
    ap.add_argument('--record',action='store_true')
    run(**vars(ap.parse_args()))
