"""Fresh 40-system intervention. Change how we react, never the task."""
from __future__ import annotations
import argparse
from . import panel as H,fixture as F,study as T,results as R

NORMAL=tuple(range(4))
NAMES=('reference','default','early')
CONFIG=F.Policy(delay_ms=1,samples=1,trigger=.94,max_request=6.55)
SLEW=440.


def seed(page):
    T.require(page in NORMAL+H.RARE,'unplanned rapid trial')
    return 376124873+49139*page


def accelerated(ps,i,draw,*,drop,delay):
    return F.grip(ps,i,draw,CONFIG,drop=drop,delay=delay,rate=SLEW)


def task(item):
    name,p,i=item
    T.require(name in NAMES,'unplanned design')
    return [H.case(name,H.recipe('reference' if name=='reference' else 'default'),
               i,seed(p),p,p in H.RARE,runner=accelerated if name=='early' else None)]


def series(name,pairs,extra,mode):
    path=('fast_rare_' if extra else 'fast_')+name
    if mode=='summary':rows=T.data(path)
    else:rows=T.collect(task,[(name,p,i) for p,i in pairs],every=120)
    T.require(H.keys(rows)==pairs and all(r['seed']==seed(r['page']) and
            r['design']==name and r['robot']==r['pair']//12 and
            [a['axis'] for a in r['axes']]==[2*r['pair'],2*r['pair']+1] for r in rows),
              'missing start or incorrect panel')
    for r in rows:
        for a in r['axes']:
            H.validate(a['jobs'],() if extra else H.AXIS,'refusal' in a['station'])
        H.validate(r['jobs'],(7,) if extra else H.JOINT,any('refusal' in a['station'] for a in r['axes']))
    H.notices(path,rows)
    if mode!='summary':T.evidence(path,rows,mode=='record')
    return rows


def contrast(a,b):
    T.require(H.keys(a)==H.keys(b),'unpaired motions')
    for x,y in zip(a,b):
        T.require(x['axes']==y['axes'] and x['mass_g']==y['mass_g'],'changed baseline')
    def pair(q):
        x,y=q
        return (x['jobs']['7'],y['jobs']['7'])
    jobs=[pair(z) for z in zip(a,b)]
    def stats(q):
        return dict(actual=sum(j.get('moved',0)*j['success'] for j in q),
                    high=sum(j.get('peak_N',0)>7.5 for j in q),
                    height=sum(j.get('held_min_mm',18)<18 for j in q),
                    slow=sum(j.get('recovered',1)==0 for j in q),
                    slide=sum(j.get('slide_mm',0)>2. for j in q),
                    false=sum(j.get('false',0) for j in q))
    return dict(gain=sum(v['success']>u['success'] for u,v in jobs),
        loss=sum(v['success']<u['success'] for u,v in jobs),
        before=stats([u for u,v in jobs]),after=stats([v for u,v in jobs]))


def run(mode):
    if mode!='summary':
        H.M.I.build()
        F.build()
    ref=series('reference',H.places(H.RARE),True,mode)
    sel=[x for x in ref if x['jobs']['7']['success']]
    supplement={'reference':sel}
    for name in NAMES[1:]:
        supplement[name]=series(name,H.keys(sel),True,mode)
    small=contrast(supplement['default'],supplement['early'])
    print('matched intervention',small,flush=True)
    rows={k:series(k,H.places(NORMAL),False,mode) for k in NAMES}
    ordinary=contrast(rows['default'],rows['early'])
    stats={}
    for name in NAMES:
        f,c=R.common(rows[name],rows['reference'])
        stats[name]=dict(tasks=f,ordinary=R.assess(c),stats=R.diagnostics(rows[name]),
                    extended=R.assess(c,R.supplement(supplement[name],ref)))
        print(name,stats[name]['extended']['mean'],stats[name]['extended']['lower'])
    T.check_or_save(T.EVIDENCE/'rapid.json',T.pack(dict(scores=stats,matched=small,
                   ordinary=ordinary)),mode=='record')


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    arg=cli.add_mutually_exclusive_group()
    for flag in ('summary','record'):
        arg.add_argument('--'+flag,dest='mode',action='store_const',const=flag)
    run(cli.parse_args().mode)
