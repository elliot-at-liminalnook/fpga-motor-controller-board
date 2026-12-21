"""One independently drawn 10-robot comparison. No score with inadequate support."""
from functools import lru_cache
import argparse,json
from dataclasses import replace
from .. import panel as H, rapid, results as R, study as T
from .optimize import TEST,select,recipe

ARMS=('reference','ideal','catalog','robust','alternate','middle','kit')
NAME='market_pairs'


@lru_cache
def plans():
    search=select()
    arms={k:recipe(k,search) for k in ARMS}
    s=arms['robust']
    arms['middle']=replace(s,label='middle',layout=replace(s.layout,drive='drum75'))
    return arms


def trial(item):
    k,i=item
    return [H.case(k,plans()[k],i,TEST,0,runner=None if k=='reference' else rapid.accelerated)]


def analyze(rows):
    T.require([(x['design'],x['pair']) for x in rows]==[(k,i) for k in ARMS for i in range(H.BATCH)]
              and all(x['seed']==TEST and x['robot']==x['pair']//12 for x in rows),'panel changed')
    groups={k:[x for x in rows if x['design']==k] for k in ARMS}
    out={}
    for k,group in groups.items():
        by,c=R.common(group,groups['reference'])
        axes=[a['station'] for x in group for a in x['axes']]
        out[k]=dict(families=by,gate=R.assess(c),
                    station={p:sum(int(a.get(p,0)) for a in axes) for p in ('good','miss','unsafe','usable')},
                    refused=sum('refusal' in a for a in axes))
        print(k, [v['done'] for v in by.values()],by['7']['actual'],by['7']['moved'],out[k]['refused'])
    return out


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--summary',action='store_true')
    parser.add_argument('--record',action='store_true')
    args=parser.parse_args()
    T.require(not(args.record and args.summary),'archive cannot be refreshed by summary')
    plans()
    if args.summary:
        rows=T.data(NAME)
    else:
        H.M.I.build()
        rapid.F.build()
        rows=T.collect(trial,[(k,i) for k in ARMS for i in range(H.BATCH)],every=40)
        T.evidence(NAME,rows,args.record)
    T.check_or_save(T.EVIDENCE/'market_tasks.json',T.pack(analyze(rows)),args.record)
