"""Fresh lifecycle comparison of the manufacturing-aware revision. Never pool panels."""
from __future__ import annotations
import argparse
from dataclasses import replace,asdict
import numpy as np
from . import panel as H,results as R,repeat as V,study as T,depth as D,assembly as A

NAMES=('reference','chosen','rounded','balanced','refit')
BASE=715011367
JUMP=84673


def seed(page):
    T.require(page in H.NORMAL+H.RARE,'unplanned page')
    return BASE+JUMP*page


def proposal(label):
    T.require(label in NAMES,'unplanned architecture')
    if label in ('reference','chosen','rounded'):return H.recipe(label)
    r=H.recipe('rounded')
    return replace(r,label=label,state='service' if label=='refit' else 'guided',
                layout=replace(r.layout,normal_scale=1.3))


def trial(item):
    label,page,i=item
    return [H.case(label,proposal(label),i,seed(page),page,only=page in H.RARE)]


def verify(label,rows,locations,extra):
    T.require(H.keys(rows)==locations,'rematch membership')
    for r in rows:
        p,i=r['page'],r['pair']
        T.require(r['design']==label and r['seed']==seed(p) and r['robot']==i//12,'wrong match')
        T.require([v['axis'] for v in r['axes']]==[2*i,2*i+1],'axis label')
        T.require((p in H.RARE)==extra,'wrong set')
        for a in r['axes']:
            H.validate(a['jobs'],() if extra else H.AXIS,'refusal' in a['station'])
        H.validate(r['jobs'],(7,) if extra else H.JOINT,any('refusal' in a['station'] for a in r['axes']))


def experiment(label,extra,mode,locations):
    path=('supplement_' if extra else 'rematch_')+label
    if mode=='summary':
        rows=T.data(path)
    else:
        rows=T.collect(trial,[(label,p,i) for p,i in locations],every=120)
    verify(label,rows,locations,extra)
    if mode!='summary': T.evidence(path,rows,mode=='record')
    H.notices(path,rows)
    return rows


def population():
    # A different population checks the design, including likely economic
    # load from the clinic. Paired scores have their own draws.
    b=A.shop.Batch(49632017,1000)
    q={}
    for arm in ('chosen','rounded','balanced'):
        s=proposal(arm).layout
        for lot,w in [('typical',A.World()),('adverse',A.World(errors=3.,wear=.8,variability=1.3)),
                      ('substitution',A.World(span_band=.125))]:
            q[arm+'_'+lot]=D.check(b,s,w,'physics')
    return q


def comparison(rows,extra,reference):
    out={}
    for name in NAMES:
        family,c=R.common(rows[name],rows['reference'])
        # The zero-win robots must also be in the bootstrap population.
        sub=R.supplement(extra[name],reference)
        out[name]=dict(tasks=family,ordinary=R.assess(c),extended=R.assess(c,sub),
                       stats=R.diagnostics(rows[name]))
        print(name,'mean',out[name]['extended']['mean'],'lower',out[name]['extended']['lower'])
    return out


def run(mode):
    targets={name:asdict(proposal(name)) for name in NAMES[1:]}
    T.check_or_save(T.HERE/'balanced.json',T.pack(targets),False)
    if mode!='summary': H.M.I.build()
    rows={k:experiment(k,False,mode,H.places(H.NORMAL)) for k in NAMES}
    r=experiment('reference',True,mode,H.places(H.RARE))
    b=experiment('balanced',True,mode,H.places(H.RARE))
    reference=set(V.ids(r))
    success=set(V.ids(b))
    supp={}
    for name in ('chosen','rounded','refit'):
        loc=sorted(reference|success if name=='refit' else reference)
        supp[name]=experiment(name,True,mode,loc)
    def on(keys,x): return [v for v in x if (v['page'],v['pair']) in keys]
    by_reference={k:on(reference,v) for k,v in (supp|{'reference':r,'balanced':b}).items()}
    f,c=R.common(rows['refit'],rows['balanced'])
    repeat=V.repeated(c,R.supplement(on(success,supp['refit']),b))
    data=dict(scores=comparison(rows,by_reference,r),service=dict(tasks=f,ordinary=V.repeated(c),
                  extended=repeat),population=population())
    print('service',repeat['mean'],repeat['lower'])
    T.check_or_save(T.EVIDENCE/'rematch.json',T.pack(data),mode=='record')


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--record',action='store_true')
    cli.add_argument('--summary',action='store_true')
    cli.add_argument('--lock',action='store_true')
    args=cli.parse_args()
    if args.lock:
        T.check_or_save(T.HERE/'balanced.json',T.pack(
            {name:asdict(proposal(name)) for name in NAMES[1:]}),True)
    else:
        run('summary' if args.summary else 'record' if args.record else 'verify')
