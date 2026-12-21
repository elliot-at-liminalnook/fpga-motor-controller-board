"""Retest ranked regulation on independent moving devices and capture quality errors."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from itertools import product
import json

from . import regulation_search as rs,regulation as g,terminal as t,couple as c,coast_compare as cc
from . import edge_search as es,edge_check as ec,wire
from .records import EVIDENCE,check,receipt

DECISION=EVIDENCE/'regulation.json'
INPUTS=[*rs.INPUTS,rs.__file__,DECISION,__file__]
IDS=range(3350,3356)
LOT='challenge'
OTHER=('hot','both','L52','four','slow','change','stale','quiet','rough','frozen')


def chosen():
    rows=json.loads(DECISION.read_text())['results']
    return rows['picked']['mode']


def code_to_set(name,profiles=None):
    if profiles is None:profiles=g.lc.locked()
    return g.Settings(profiles[name[:-1]],int(name[-1]))


def options():
    k=chosen()
    family=['before0','before1','pi1','mixed1','main1',k[:-1]+'0',k]
    profiles=g.lc.locked()
    return {n:code_to_set(n,profiles) for n in family}


def tasks(k,i,u,j):
    for label in es.CASES:yield label,ec.nominal(k,u,label),None
    for l,name in enumerate(OTHER):
        motion=es.CASES[(i+l+j)%6]
        b=c.Spec(motor=k,reader=u,case=motion)
        if name=='hot':yield name,replace(b,Rgain=1.32,power=.94),None
        if name=='L52':yield name,replace(b,Lgain=.52),None
        if name=='both':yield name,replace(b,Lgain=.72,Rgain=1.35,gain=(.01,)*3),None
        if name=='four':yield name,replace(b,command=.04*b.amp),None
        if name=='slow':yield name,replace(b,case='creep',command=.04*b.amp),None
        if name=='change':yield name,replace(b,case='reverse',v=4.,command=.25*b.amp),None
        if name=='quiet':yield name,replace(b,case='rest',command=.04*b.amp),None
        if name=='rough':yield name,replace(b,case='rest',gain=(.004,-.003,.001),bias=(.07,.07,-.14)),None
        if name=='stale':yield name,replace(b,case='positive'), 'angle'
        if name=='frozen':yield name,replace(b,case='positive',sensor='frozen'),'current'


def block(arg):
    fn,lib,obs,settings,i,k,stage=arg
    j=list(c.DUTY).index(k)
    u=c.s.USERS[(i*3+j)%4]
    fit=c.s.setup(fn,k,u,LOT,i)
    h=t.power(stage,LOT,i)
    d=t.capture(LOT,i)
    rows=[]
    for l,(name,b,issue) in enumerate(tasks(k,i,u,j)):
        # Full cross on nominal duties. Latin coverage of stress cases.
        if name in OTHER and stage!=es.STAGES[(i+j+l)%3]:continue
        x=c.prepare(fn,LOT,i,b,fit)
        if issue=='angle':
            x.stream['data'][b.warm+b.n//2:]=x.stream['data'][b.warm+b.n//2-1]
        choices=dict(settings)
        if name in OTHER:
            choices={key:settings[key] for key in ('before0','pi1',chosen())}
        for n,p in choices.items():
            r=rs.trial(lib,x,h,d,n,p,obs,name)
            rows.append(dict(L=b.Lgain,R=b.Rgain,K=b.power,injected=issue or '-',**r))
    return rows


def run(record=False,workers=1):
    check(1<=workers<=4,'workers')
    path,compiler=g.library()
    inp,api=wire.library()
    fn=wire.connect(inp)
    lib=g.connect(path)
    obs=t.oc.guided()
    settings=options()
    jobs=product([fn],[lib],[obs],[settings],IDS,c.DUTY,es.STAGES)
    rows=[]
    with ThreadPoolExecutor(max_workers=workers) as pool:
        for i,z in enumerate(pool.map(block,jobs)):
            rows+=z
            if i%6==0:print(z[0]['index'],z[0]['motor'],len(rows),flush=True)
    basic=[r for r in rows if r['condition'] in es.CASES]
    check(len(basic)==len(IDS)*len(c.DUTY)*len(settings)*len(es.CASES)*len(es.STAGES),'nominal')
    check(len(rows)-len(basic)==len(IDS)*len(c.DUTY)*len(set(('before0','pi1',chosen())))*len(OTHER),
          'stress')
    results=rs.score(basic,['mode'])
    name='regulation_check'
    files=cc.write(name,[('trials',rows,True),('profiles',results,False),
                   ('duties',rs.score(rows,['condition','mode']),False),
                   ('stages',rs.score(basic,['stage','mode']),False),
                   ('motors',rs.score(basic,['motor','mode']),False)],record)
    receipt(name,INPUTS,dict(lot=LOT,ids=list(IDS),compiler=compiler,wire=api,profiles=list(settings),
             selected=chosen()),record,files)
    print('challenge',[(v['mode'],v['meets']) for v in results])


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--workers',type=int,default=1)
    ap.add_argument('--record',action='store_true')
    run(**vars(ap.parse_args()))
