"""Reconstruct force headroom on development cases only."""
from __future__ import annotations
import argparse
import json
import numpy as np
from . import search as S,panel as H,study as T

P=S.P


def room(o,i):
    mass=o['m'][i]
    pair=.55*o['mu'][i].sum()
    static=mass*9.80665/pair
    sliding=static/o['kin'][i]
    threshold='free' if static<=4.5 else ('static' if static>7.5 else
                   ('kinetic' if sliding>=7.5 else 'window'))
    # Once fully sliding with no other support or adhesion, assume
    # both sides deliver exactly 4.5 N per side for t seconds, then
    # instantly jump to 7.5 N. Ignore the acceleration of the palm.
    a=9.80665*max(0.,1.-4.5/sliding)
    b=9.80665*(7.5/sliding-1.)
    ms=1000.*np.sqrt(.004/(a+a*a/b)) if a>0. and b>0. else None
    return dict(pair=i,static_N=static,kinetic_N=sliding,class_id=threshold,delay_ms=ms)


def replay(s,c,n,seed,i):
    z,w,m=S.chassis(seed,n,s)
    ps=[]
    for j in (2*i,2*i+1):
        q=S.C.instrument(S.M.J.sample(seed,j),s,w,z,m,j,c)
        p,r=S.C.calibrate(q,s,c,jig_error=z['jig'][j])
        ps.append(p)
    t=H.paired(ps,i,seed,True)['7']
    t['pair']=i
    return H.serialize(t)


def run(stage,record=False,summary=False):
    table=json.loads((T.EVIDENCE/f'round{stage}.json').read_text())
    k=max(table,key=lambda x:table[x]['objective'])
    z=table[k]
    n=z['n']
    seed=S.SEEDS[stage]
    s,c=S.decode(z['group'],z['point'])
    rows=sorted((x for x in T.data(f'round{stage}') if x['key']==k),key=lambda x:x['pair'])
    T.require([x['pair'] for x in rows]==list(range(n)),'selection archive')
    items=[H.serialize(room(P.bank(seed),i)) for i in range(n)]
    # Replay every moving case or one that requires more than 4.5 N.
    needed=[x['pair'] for x,y in zip(items,rows) if x['static_N']>4.5 or y['moved']]
    path=T.EVIDENCE/f'room{stage}.json'
    trials=(json.loads(path.read_text())['trials'] if summary else
            [replay(s,c,n,seed,i) for i in needed])
    T.require([x['pair'] for x in trials]==needed,'omitted cases')
    T.require(all(r['moved']==rows[r['pair']]['moved'] and abs(r['peak_N']-
                   rows[r['pair']]['peak_N'])<=5.1e-7 for r in trials),'replay drift')
    T.check_or_save(path,T.pack(dict(items=items,trials=trials,key=k)),record)
    print(k,{k:sum(x['class_id']==k for x in items) for k in ['free','static','kinetic','window']})
    for row in trials:
        i=row['pair']
        a=items[i]
        print(i,round(a['static_N'],3),round(a['kinetic_N'],3),
              round(a['delay_ms'] or 0.,2),row['moved'],row['detected'],row['control_valid'],
              row['recovered'],round(row['slide_mm'],3),round(row['peak_N'],3),
              row['trip'],row['success'])


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('stage',type=int,choices=(0,1,2))
    p.add_argument('--record',action='store_true')
    p.add_argument('--summary',action='store_true')
    args=p.parse_args()
    run(args.stage,args.record,args.summary)
