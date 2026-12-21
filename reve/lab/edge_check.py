"""Check the selected drives on new cases and repeat close calls with finer timing."""
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from itertools import product
import argparse
import csv
import gzip
import json

from . import edge_search as es,terminal as t,couple as c,coast_compare as cc,wire
from .records import EVIDENCE,check,receipt

FROZEN=EVIDENCE/'edge.json'
ORIGINAL=EVIDENCE/'edge-trials.csv.gz'
INPUTS=[*es.INPUTS,es.__file__,__file__,FROZEN,ORIGINAL]
IDS=range(3250,3258)
LOT='challenge'
EXTRA=('fast','noisy','slow','hot','charge_bias','weak','faint','cable','both','lost','stuck')


def picked():
    report=json.loads(FROZEN.read_text())['results']
    return {n:t.Method(**report['choices'][n]) for n in [r['mode'] for r in report['overall']]}


def nominal(k,reader,condition):
    b=c.Spec(motor=k,reader=reader,case=condition)
    if condition=='light':b=replace(b,case='positive',command=.1*b.amp)
    return b


def experiments(i,k,h,d,reader):
    for label in es.CASES:yield label,nominal(k,reader,label),h,d
    coarse=t.capture(LOT,i,32.,6.,2.)
    s=1.-(i%2)*2.
    drive=replace(h,curve=.78,ref=(.42,.56,.45),cap=h.cap*1.65,skew=16.e-9*s)
    for j,label in enumerate(EXTRA):
        u=es.CASES[(i+list(c.DUTY).index(k)+j)%6]
        b=nominal(k,reader,u)
        if label=='fast':yield label,b,h,t.capture(LOT,i,1.,.4,.2)
        if label=='noisy':yield label,b,h,replace(d,noise=4.,offset=10.*s)
        if label=='slow':yield label,b,h,coarse
        if label=='hot':yield label,replace(b,Rgain=1.32,power=.94),replace(h,diode=h.diode*1.18),d
        if label=='charge_bias':yield label,b,drive,d
        if label=='weak':yield label,replace(b,Lgain=.52),h,d
        if label=='faint':yield label,replace(b,command=.04*b.amp),h,d
        if label=='cable':yield label,replace(b,Lgain=1.20,Rgain=1.25),drive,coarse
        if label=='both':
            yield label,replace(b,Rgain=1.24,Lgain=.67,command=.25*b.amp,
                     gain=(.003,.001,-.005),bias=(.04,-.07,.09)),drive,coarse
        if label in ('lost','stuck'):
            yield label,b,h,replace(d,**{label:9*1200+i%9})


def block(arg):
    fn,lib,guide,choices,i,k,stage=arg
    reader=c.s.USERS[(i+list(c.DUTY).index(k))%4]
    fit=c.s.setup(fn,k,reader,LOT,i)
    rows=[]
    for label,b,h,d in experiments(i,k,t.power(stage,LOT,i),t.capture(LOT,i),reader):
        x=c.prepare(fn,LOT,i,b,fit)
        for n,m in choices.items():
            r=es.bench(lib,x,h,d,n,m,guide,label)
            rows.append(dict(actual_L=b.Lgain,actual_R=b.Rgain,magnet=b.power,
                      detector_a=h.ref[0],detector_b=h.ref[1],detector_c=h.ref[2],
                      gain_a=b.gain[0],gain_b=b.gain[1],gain_c=b.gain[2],**r))
    return rows


def near():
    with gzip.open(ORIGINAL,'rt') as f:
        for row in csv.DictReader(f):
            if int(row['valid']) and (abs(float(row['torque_rms'])-2.)<.04 or
                                     abs(float(row['torque_peak'])-5.)<.12):
                yield row


def fine(arg):
    fn,lib,guide,old=arg
    i=int(old['index'])
    h=replace(t.power(old['stage'],es.LOT,i),interval=2.e-9,refinement=2)
    d=t.capture(es.LOT,i)
    n=old['mode']
    k=old['condition']
    x=c.prepare(fn,es.LOT,i,nominal(old['motor'],old['reader'],k))
    new=es.bench(lib,x,h,d,n,es.CHOICES[n],guide,k)
    return dict(index=i,mode=n,motor=x.b.motor,stage=h.stage,condition=k,
                rms_old=old['torque_rms'],rms_new=new['torque_rms'],peak_old=old['torque_peak'],
                peak_new=new['torque_peak'],good_old=old['good'],good_new=new['good'],
                fault=new['fault'],flip=int(new['good']!=int(old['good'])))


def run(record=False,workers=1):
    check(1<=workers<=4,'workers')
    path,compiler=t.library()
    inp,api=wire.library()
    fn=wire.connect(inp)
    lib=t.connect(path)
    guide=t.oc.guided()
    choice=picked()
    jobs=product([fn],[lib],[guide],[choice],IDS,c.DUTY,es.STAGES)
    rows=[]
    with ThreadPoolExecutor(max_workers=workers) as pool:
        tests=list(pool.map(fine,product([fn],[lib],[guide],near())))
        flips=sum(r['flip'] for r in tests)
        print('changed',flips,'of',len(tests),flush=True)
        for j,group in enumerate(pool.map(block,jobs)):
            rows+=group
            if not j%6:print(group[0]['index'],group[0]['motor'],len(rows),flush=True)
    check(len(rows)==len(IDS)*len(c.DUTY)*len(es.STAGES)*len(choice)*(len(es.CASES)+len(EXTRA)),
            'challenge coverage')
    basic=[r for r in rows if r['condition'] in es.CASES]
    print('ordinary',[(r['mode'],r['meets'],r['attempts']) for r in es.stats(basic,['mode'])])
    name='edge_check'
    outputs=cc.write(name,[('trials',rows,True),('refine',tests,False),
           ('duty',es.stats(basic,['mode']),False),('stages',es.stats(basic,['stage','mode']),False),
           ('conditions',es.stats(rows,['condition','mode']),False),
           ('motors',es.stats(basic,['motor','mode']),False)],record)
    receipt(name,INPUTS,dict(lot=LOT,ids=list(IDS),wire=api,compiler=compiler,methods=list(choice),
           refined=len(tests),changed=flips),record,outputs)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--workers',type=int,default=1)
    parser.add_argument('--record',action='store_true')
    run(**vars(parser.parse_args()))
