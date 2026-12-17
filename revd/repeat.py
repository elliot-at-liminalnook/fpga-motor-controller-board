"""The service question has its own denominator. Keep it out of the reference panel."""
from __future__ import annotations
import argparse
from dataclasses import replace
from . import study as T,panel as H,results as R

PAGES=tuple(range(56,104))
INIT='chosen'
NEXT=('service','worn','stale')


def ensure(label):
    r,s=H.recipe(label),H.recipe(INIT)
    T.require(label in (INIT,*NEXT) and s.state=='guided' and
         replace(r,state='guided',label=INIT)==s,'different actuator or controller')
    T.require(label==INIT or r.state==label,'wrong state')


def seed(page):
    T.require(page in PAGES,'not a service panel')
    return H.BASE+page*61813


def trial(item):
    label,page,i=item
    return [H.case(label,H.recipe(label),i,seed(page),page,only=True)]


def ids(rows):
    return H.keys([x for x in rows if x['jobs']['7']['success']])


def validate(rows,label,expected):
    T.require(H.keys(rows)==expected,'incomplete service panel')
    for r in rows:
        p,i=r['page'],r['pair']
        T.require(r['design']==label and r['seed']==seed(p) and r['robot']==i//H.PAIRS,
                  'unmatched service order')
        T.require([a['axis'] for a in r['axes']]==[2*i,2*i+1],'serial')
        H.validate(r['jobs'],(7,),any('refusal' in a['station'] for a in r['axes']))


def panel(label,expected,mode):
    name='repeat_'+label
    ensure(label)
    if mode=='summary': rows=T.data(name)
    else:
        H.M.I.build()
        rows=T.collect(trial,[(label,p,i) for p,i in expected],every=120)
    validate(rows,label,expected)
    if mode!='summary':T.evidence(name,rows,mode=='record')
    H.notices(label,rows)
    return rows


def repeated(counts,b=None):
    z=R.assess(counts,b)
    z['service_rule']=bool(z.pop('passes_statistical_rule') and
             z['mean']>=.95 and z['lower']>=.95)
    return z


def compare(label,original,extra,matched):
    rows=R.checked(label)
    tasks,block=R.common(rows,original)
    # Pair indices are preserved when remapping the origin of the
    # service experiment to the first supplemental row for resampling.
    extension=R.supplement(matched,extra,origin=min(PAGES))
    full=repeated(block,extension)
    print(label,full['mean'],full['lower'],full['denominators'],flush=True)
    return dict(tasks=tasks,ordinary=repeated(block),extended=full)


def run(mode):
    regular=R.checked(INIT)
    orig=panel(INIT,H.places(PAGES),mode)
    selected=ids(orig)
    stats={label:compare(label,regular,orig,panel(label,selected,mode)) for label in NEXT}
    T.check_or_save(T.EVIDENCE/'service.json',T.pack(stats),mode=='record')


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    arg=cli.add_mutually_exclusive_group()
    for name in ('record','summary'):
        arg.add_argument('--'+name,dest='mode',action='store_const',const=name)
    run(cli.parse_args().mode)
