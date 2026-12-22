"""Compare time left for a real support using an independently triggered cutoff."""
from . import rack_stop as k
from .rack_stop import r,s,g,product,check,patch,receipt,json,argparse,EVIDENCE
INPUTS=[*k.INPUTS,k.__file__,__file__,EVIDENCE/'rack_stop.json','docs/rev-e/RACK-BUDGET-TEST.md']
SELECT=range(13600,13608)
FINAL=range(13640,13672)
GRID=list(product((4500,5000,5500,6000,7000,8000),range(220,341,20)))
OTHER=(4000,300)


def options(choice):
    if not choice:
        return {f'k{a}_{b}_{t}':(20*t,a,b,1) for a,b in GRID for t in (2,10)}
    a,b=choice
    return {**{f'prior{t}':(20*t,*OTHER,1)for t in (2,10)},
            **{f'wait{t}':(20*t,a,b,1)for t in (2,5,10,15,20,30)},
            **{f'corner{p}_{q}_{t}':(20*t,a*p//100,b*q//100,1)
              for p,q,t in product((90,110),(80,120),(2,10))},'fine10':(200,a,b,4)}


def trial(job):
    i,f,choice=job
    lot='confirmation' if choice else 'selection'
    old=r.exposure
    with patch.object(r,'exposure',lambda i,f,_:old(i,f,lot)):
        x,warning=k.observation(i,f)
    check(not warning['false'] and warning['stamp']>=f,('untriggered motion',i,f))
    values=[]
    with patch.object(k,'CASES',options(choice)):
        for name in k.CASES:
            score,_=k.follow(x,warning,name)
            values.append(dict(**score,lot=lot,when=warning['stamp'],lead=warning['angle'],
                               timely=warning['covers']))
    return values,[]


def rank(v):
    return (-v['captured'],v['over'],-v['clear'],v['peak_N'],v['peak_support_N'],
            v['stiffness'],v['damping'])


def batch(workers,record,fresh,meta):
    inputs=list(INPUTS)
    if fresh:
        inputs+=[EVIDENCE/'rack_budget.json']
        selected=tuple(json.loads(inputs[-1].read_text())['results']['selected'])
    else:selected=None
    jobs=list(product(FINAL if fresh else SELECT,r.HOLD[2:],[selected]))
    rows,_=s.a.collect(jobs,trial,workers)
    if fresh:
        name='rack_budget_fresh'
        scores=k.totals(rows,['action','ms','stiffness','damping'])
        split=k.totals(rows,['action','freeze'])
    else:
        name='rack_budget'
        scores=sorted(k.totals(rows,['stiffness','damping']),key=rank)
        selected=(scores[0]['stiffness'],scores[0]['damping'])
        split=k.totals(rows,['stiffness','damping','ms'])
    tables=g.p.cc.write(name,[('cases',rows,True),('summary',scores,False),('times',split,False)],record)
    receipt(name,inputs,dict(build=meta,physical=len(jobs),trials=len(rows),selected=selected),record,tables)
    print(name,selected,scores[0])


def run(record=False,workers=1,fresh=False,both=False):
    check(not(fresh and both),'choose either --both or --fresh')
    meta=k.start()
    batch(workers,record,fresh,meta)
    if both:batch(workers,record,True,meta)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--workers',type=int,default=1)
    cli.add_argument('--record',action='store_true')
    cli.add_argument('--both',action='store_true')
    cli.add_argument('--fresh',action='store_true')
    run(**vars(cli.parse_args()))
