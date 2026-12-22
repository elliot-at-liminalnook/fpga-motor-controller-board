"""Compare two feedback gains in the original firmware on a separate compliant contact plate."""
from . import toe_search as r
from .toe_search import o,ss,t,fl,l,p,m,s,check,json,np,product,replace,receipt,argparse,EVIDENCE
INPUTS=[*r.INPUTS,r.__file__,__file__,'docs/rev-e/RESPONSE-TEST.md',EVIDENCE/'toe_fresh.json',
         EVIDENCE/'toe_search.json',EVIDENCE/'toe_fresh-scores.csv']
SELECT=range(13080,13104)
FINAL=range(13160,13224)
GRID={10000+i:t.Candidate(rate=float(rate),zeta=z/100)
       for i,(rate,z) in enumerate(product(range(18,67,2),range(35,136,5)))}
GRID[229]=ss.GRID[229]
PAD=(28,240,1.)
PRIOR=(32,160,0.)


def rank(y):return (-y['clear'],-y['good'],y['last_mm_s'],y['worst'],y['id'])


def approximate(func):
    mechanisms=[]
    with p.j.extended():
        for i in SELECT:
            x,_,gear,law=l.bench(s.f.ENC,'selection',i,'M83',12,1.2,scatter=True)
            pad=o.schedule(i,*PAD[:2],'selection',drag=PAD[2])
            mechanisms.append([*t.astuple(t.start(gear)),x.d.plant.machine.K,law.offset,law.scale,*pad.shoe()])
    A=np.array(mechanisms,float)
    B=np.array([t.astuple(u)for u in GRID.values()],float)
    traces=np.zeros((len(A),len(B),len(r.FIELDS)))
    check(not func(len(A),A.ctypes.data,A.shape[1],len(B),B.ctypes.data,B.shape[1],
        traces.ctypes.data,len(r.FIELDS)) and np.isfinite(traces).all(),'gain grid')
    table=[]
    for j,(key,u)in enumerate(GRID.items()):
        q=dict(zip(r.FIELDS,traces[:,j,:].T,strict=True))
        good=(q['complete']>0.)&(q['pad']*1000.<=ss.MAX_MM)
        table.append(dict(id=key,rate=u.rate,zeta=u.zeta,good=int(sum(good)),
            clear=int(sum(good&(q['peak']<=t.LIMIT))),worst=max(q['peak']),
            last_mm_s=max(q['speed']*1000.),stroke=max(q['travel']*1000.)))
    options=[]
    for item in sorted(table,key=rank):
        if len(options)==6:break
        if all(abs(item['rate']-v['rate'])>=4. or abs(item['zeta']-v['zeta'])>.099999
            for v in options):options.append(item)
    return table,list(dict.fromkeys([229,*[y['id']for y in options]]))


def trial(i,key,lot='selection',pad=PAD,case='standard',save=False):
    k,b,q=pad
    base=o.schedule(i,k,b,lot,case,keep=save,drag=q)
    return replace(base,id=key,choice=GRID[key])


def scores(rows):
    groups=[]
    for k,values in p.cc.group(rows,['case','id','L','spring']):
        x=r.group(values)
        check(len(x)==1,'associated gain')
        c=GRID[k['id']]
        groups.append(dict(**x[0],last_mm_s=max(y['end_max_mm_s']for y in values),
                   rate=c.rate,zeta=c.zeta))
    return groups


def selection(record=False,workers=1):
    check(tuple(json.loads((EVIDENCE/'toe_search.json').read_text())['results']['selected'])==PAD,
         'changed shoe')
    board=o.library()
    func,meta=r.kernel()
    grid,finalists=approximate(func)
    jobs=[(i,trial(i,k),1.2,0.)for i,k in product(SELECT,finalists)]
    rows,_=s.a.collect(jobs,m.evaluate,workers)
    summary=sorted(scores(rows),key=rank)
    files=p.cc.write('leg_gain',[('grid',grid,False),('selection',summary,False),
               ('cases',rows,True)],record)
    receipt('leg_gain',INPUTS,dict(board=board,approximation=meta,ids=finalists,n=len(jobs),
            selected=summary[0]['id']),record,files)
    print(summary[0])


def fresh(record=False,workers=1):
    board=o.library()
    chosen=json.loads((EVIDENCE/'leg_gain.json').read_text())['results']['selected']
    profiles=list(dict.fromkeys([(229,PAD,'standard',0.),(chosen,PAD,'standard',0.),
          (chosen,PAD,'standard',.55),(chosen,PRIOR,'standard',0.),
          (chosen,PAD,'fast',0.),(chosen,PAD,'lying',0.)]))
    jobs=[]
    for i,(key,pad,case,fraction)in product(FINAL,profiles):
        save=i in (13160,13180,13200,13223) and fraction==0. and pad==PAD
        jobs.append((i,trial(i,key,'confirmation',pad,case,save),1.5 if case=='fast'else 1.2,fraction))
    rows,signals=s.a.collect(jobs,m.evaluate,workers)
    summary=scores(rows)
    files=p.cc.write('leg_gain_fresh',[('scores',summary,False),('cases',rows,True),
                      ('signals',signals,True)],record)
    receipt('leg_gain_fresh',[*INPUTS,EVIDENCE/'leg_gain.json'],
         dict(board=board,selected=chosen,n=len(jobs)),record,files)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--workers',type=int,default=1)
    cli.add_argument('--record',action='store_true')
    cli.add_argument('--fresh',action='store_true')
    kw=vars(cli.parse_args())
    (fresh if kw.pop('fresh') else selection)(**kw)
