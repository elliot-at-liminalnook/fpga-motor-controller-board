"""Retune actual plate damping and stroke on the selection lot, freeze for new systems."""
from . import toe as o
from .toe import ss,t,fl,l,p,m,s,ct,check,json,np,product,replace,receipt,argparse,EVIDENCE
INPUTS=[*o.INPUTS,o.__file__,__file__,EVIDENCE/'toe.json',EVIDENCE/'toe-scores.csv']
SPRING=(6,9,12,16,20,24,28,32,40,50)
DAMPING=(40,80,120,160,200,240,280,320,400,500)
RETURN=(0.,.25,1.)
FRESH=range(13040,13072)
FIELDS=t.FIELDS+['pad','leg','tension','peak_support']


def kernel():
    src=fl.OUT/'plate_search.cpp'
    src.write_text(s.f.a.changed((fl.ROOT/t.SOURCE).read_text(),
        ('"landing.hpp"','"../lab/toe.hpp"'),
        ('effort,complete,stop;', 'effort,complete,stop,stroke,leg,tension,load;'),
        ('double torque_per_A,zero,slope;', 'double torque_per_A,zero,slope,mass,k,load,rebound;'),
        ('Physical model(r);','shoe_parameters(axis.mass,axis.k,axis.load,axis.rebound);\n    Three model(r);'),
        ('-1.,-1.,-1.,0.,0.};','-1.,-1.,-1.,0.,0.,0.,0.,0.,0.};'),
        ('m.foot>0.', 'model.plate>0.'),
        ('return a;', 'a.stroke=pad.deepest;a.leg=pad.longest;a.tension=pad.tension;'
         'a.load=pad.compression;\n    return a;')))
    path,meta=s.r.build('shoe_rank',[src],shared=True)
    func=ct.CDLL(str(path)).sweep_landings
    n=ct.c_int
    ptr=ct.c_void_p
    func.argtypes=[n,ptr,n,n,ptr,n,ptr,n]
    func.restype=n
    return func,dict(source=fl.digest(src),tool=meta)


def quick(func):
    grid=list(product(SPRING,DAMPING,RETURN))
    raw={}
    with p.j.extended():
        for i in t.SELECTION:
            x,_,r,law=l.bench(s.f.ENC,'selection',i,'M83',12,1.2,scatter=True)
            raw[i]=[*t.astuple(t.start(r)),x.d.plant.machine.K,law.offset,law.scale]
    axes=[]
    for (k,b,q),i in product(grid,t.SELECTION):
        code=o.schedule(i,k,b,'selection',drag=q)
        axes.append(raw[i]+list(code.shoe()))
    data=np.array(axes,float)
    method=np.array(t.astuple(ss.GRID[229]),float)
    curve=np.zeros((len(data),len(FIELDS)))
    check(not func(len(axes),data.ctypes.data,data.shape[1],1,method.ctypes.data,
          len(method),curve.ctypes.data,curve.shape[1]) and np.isfinite(curve).all(),'rank')
    records=[]
    for j,((k,b,q),z)in enumerate(zip(grid,curve.reshape(len(grid),len(raw),-1),strict=True)):
        fields=dict(zip(FIELDS,z.T,strict=True))
        peak=fields['peak']
        bottom=fields['pad']*1000>ss.MAX_MM
        good=(fields['complete']>0.)&~bottom
        records.append(dict(id=j,spring=k,loading=b,returning=q,
              good=int(sum(good)),clear=int(sum(good&(peak<=t.LIMIT))),
              worst=max(peak),mean=np.mean(peak),fail=int(sum(bottom)),
              stroke_mm=max(fields['pad'])*1000.,tension=max(fields['tension']),
              extension_mm=max(fields['leg'])*1000.,drive=max(fields['peak_support'])))
    return sorted(records,key=t.ranking)


def trials(values):
    return [(y['spring'],y['loading'],y['returning'])for y in values]


def group(rows):
    scores=[]
    for k,w in p.cc.group(rows,['extension_ratio','shoe_mass']):
        for line in ss.stats(w):
            scores.append(dict(**line,returning=k['extension_ratio'],mass=k['shoe_mass']))
    return scores


def selection(record=False,workers=1):
    board=o.library()
    fn,meta=kernel()
    ranking=quick(fn)
    selected=trials(ranking[:5])
    for q in RETURN:
        best=next(y for y in trials(ranking) if y[2]==q)
        if best not in selected:selected.append(best)
    jobs=[(i,o.schedule(i,k,b,'selection',drag=q),1.2,0.)for i,(k,b,q) in product(t.SELECTION,selected)]
    records,_=s.a.collect(jobs,m.evaluate,workers)
    # Field id is fixed at the ordinary 2 kHz law. Break any exact tie
    # by first occurrence in the fixed choice sequence.
    table=sorted(group(records),key=t.ranking)
    files=p.cc.write('toe_search',[('quick',ranking,False),('selection',table,False),
                                  ('cases',records,True)],record)
    best=trials(table)[0]
    receipt('toe_search',INPUTS,dict(plant=board,estimated=meta,probes=selected,
            selected=best,n=len(records)),record,files)
    print('fast',ranking[0],'detailed',table[0])


def fresh(record=False,workers=1):
    board=o.library()
    sample=json.loads((EVIDENCE/'toe_search.json').read_text())['results']['selected']
    k,b,q=sample
    settings=list(dict.fromkeys([(k,b,q),(32,160,0.)]))
    jobs=[]
    for i in FRESH:
        for spring,damp,ext in settings:
            jobs.append((i,o.schedule(i,spring,damp,drag=ext,keep=i in (13040,13049,13057)),1.2,0.))
        for case,profile,frac in [('standard',340,0.),('standard',1226,0.),('standard',229,.55),('fine',229,0.),
                      ('heavy_plate',229,0.),('fast',229,0.),('late',229,0.),('slow',229,0.)]:
            event=o.schedule(i,k,b,case=case,drag=q,id=profile,mass=.150 if case=='heavy_plate' else .05,
                             keep=i in (13040,13049,13057) and not frac and case in ('standard','fast'))
            jobs.append((i,event,{'fast':1.5,'slow':.6}.get(case,1.2),frac))
    rows,signals=s.a.collect(jobs,m.evaluate,workers)
    table=group(rows)
    check(sum(y['n']for y in table)==len(rows)==len(jobs),'fresh cases')
    files=p.cc.write('toe_fresh',[('scores',table,False),('signals',signals,True),('cases',rows,True)],record)
    receipt('toe_fresh',[*INPUTS,EVIDENCE/'toe_search.json'],dict(plant=board,n=len(rows)),record,files)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--workers',type=int,default=1)
    cli.add_argument('--record',action='store_true')
    cli.add_argument('--fresh',action='store_true')
    kw=vars(cli.parse_args())
    (fresh if kw.pop('fresh') else selection)(**kw)
