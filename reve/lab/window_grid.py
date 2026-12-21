"""Cross cropped center windows with pulse displacement, amplifier and winding error."""
import argparse
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from itertools import product

from . import sample_window as sw,carrier_fit as cf,coast_compare as cc,couple as c
from .records import receipt,check

INPUTS=[*cf.INPUTS,cf.PATH,cf.__file__,sw.__file__,'docs/rev-e/WINDOW-TEST.md',__file__]
NAME='window'
CELLS=(.35,.47,.5,.53,.65)
EXTRA=(.08,.21,.79,.92)


def cases():
    for motor,axis in product(c.DUTY,('q','u')):
        x=lambda *q:sw.b.rp.Cell(motor,*q,axis=axis)
        yield 'center',x(),sw.Meter()
        for inductance,resistance,read in product((.72,1.25),(.78,1.35),(.99,1.01)):
            bounds=x(inductance,resistance,read)
            for duty,ns,pole in product(CELLS,(30.,220.),(.9,1.50)):
                yield 'bias',bounds,sw.Meter(duty,ns,pole)
            for duty,ns,pole in product(EXTRA,(30.,220.),(.9,1.50)):
                yield 'edge',bounds,sw.Meter(duty,ns,pole)
        for l in (.52,1.40):
            for gain in (.78,1.35):
                yield 'outside',x(l,gain),sw.Meter()


def calculate(task):
    name,n,label,x,m,drive=task
    r=sw.evaluate(x,m,n,drive)
    return dict(profile=name,width=n,scope=label,motor=x.key,axis=x.axis,
              L=x.L,R=x.R,gain=x.read,duty=m.duty,delay_ns=m.latency,pole_us=m.first,**r)


def grid(task):
    title,n,drive=task
    rows=[]
    verify=[]
    for group,x,m in cases():
        a=calculate((title,n,group,x,m,drive))
        rows.append(a)
        if group=='center' or abs(a['margin']-45.)<.055 or abs(a['overshoot']-.15)<.0001:
            fine=sw.evaluate(x,m,n,drive,4)
            verify.append(dict(**a,margin_change=fine['margin']-a['margin'],
                    band_change=fine['band']-a['band'],verified=fine['passed']))
    return rows,verify


def overview(rows,fields):
    out=[]
    for tags,trials in cc.group(rows,fields):
        clip=Counter()
        lows={field:min(z[field] for z in trials) for field in ('margin','after','before','band')}
        high={field:max(z[field] for z in trials) for field in ('overshoot','pole','settle_ms')}
        for i in trials:
            if i['margin']<45.:clip['lag']+=1
            if i['band']<1000.:clip['narrow']+=1
            if i['overshoot']>.15:clip['peak']+=1
            if i['pole']>=1.:clip['unstable']+=1
        out.append(dict(**tags,spare_us=sw.spare(tags['width']),attempts=len(trials),
            passed=sum(i['passed'] for i in trials),**lows,**high,
            phase_fail=clip['lag'],band_fail=clip['narrow'],peak_fail=clip['peak'],unstable=clip['unstable']))
    return out


def run(record=False,workers=1):
    check(1<=workers<=4,'workers')
    choices=cf.methods()
    tasks=[(k,n,choices[k]) for k,n in product(sw.SETTINGS,sw.MINIMUM)]
    rows=[];mesh=[]
    with ProcessPoolExecutor(max_workers=workers) as pool:
        for a,v in pool.map(grid,tasks):
            rows+=a;mesh+=v
            print(a[0]['profile'],a[0]['width'],len(rows),flush=True)
    check(len(rows)==len(tasks)*len(list(cases())),'grid')
    summary=overview(rows,['profile','width','scope'])
    files=cc.write(NAME,[('grid',rows,True),('profiles',summary,False),('mesh',mesh,True)],record)
    receipt(NAME,INPUTS,dict(cells=len(rows),crosses=len(mesh),
            mismatches=sum(x['passed']!=x['verified'] for x in mesh),bias=list(CELLS),
            extra=list(EXTRA),maximum_shift=max(abs(x['margin_change']) for x in mesh)),record,files)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--workers',type=int,default=1)
    parser.add_argument('--record',action='store_true')
    run(**vars(parser.parse_args()))
