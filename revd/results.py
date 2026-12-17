"""Cluster analysis of matched jobs. No fitting or trajectory replay."""
from __future__ import annotations
import argparse
import numpy as np
from . import study as T,panel as H

SAMPLES=5000
SEED=187325499


def system(x,origin=0):
    return (x['page']-origin)*10+x['robot']


def entries(x,k):
    return [a['jobs'][str(k)] for a in x['axes']] if k in H.AXIS else [x['jobs'][str(k)]]


def array(rows,k,field='success'):
    return np.array([[z.get(field,0) for z in entries(r,k)] for r in rows],int)


def counts(r,v):
    # Columns = reference, candidate, intersection. Never commute
    # reference and candidate in retention.
    x=np.asarray(r,dtype=int)
    y=np.asarray(v,dtype=int)
    T.require(x.shape==y.shape and x.ndim==2 and len(x)%H.PAIRS==0 and
              all(np.isin(a,[0,1]).all() for a in (x,y)),'paired binary arrays')
    return np.stack([z.reshape(len(x)//H.PAIRS,-1).sum(1) for z in (x,y,x*y)],axis=1)


def common(rows,reference):
    T.require(H.keys(rows)==H.keys(reference),'pair order')
    byfamily={}
    clusters=[]
    for k in H.NUM:
        r=array(reference,k)
        v=array(rows,k)
        group=counts(r,v)
        clusters.append(group[:,[0,2]])
        a,b,c=group.sum(0).tolist()
        q=[z for row in rows for z in entries(row,k)]
        t=dict(attempts=len(q),baseline=a,done=b,matched=c,lost=a-c,gained=b-c,
               retention=c/a if a else None,refused=sum(d.get('refused',0) for d in q),
               trips=sum(int(bool(d['trip'])) for d in q),
               excursion=sum(d.get('travel_mm',0.)>8. for d in q))
        if k==7:
            t.update(moved=sum(d.get('moved',0) for d in q),
                     actual=sum(d.get('moved',0)*d['success'] for d in q),
                     passive=sum(d.get('original',0)-d['success'] for d in q),
                     false=sum(d.get('false',0) for d in q),
                     infeasible=sum(d.get('feasible',1)==0 for d in q))
        byfamily[str(k)]=t
    return byfamily,np.stack(clusters,axis=1)


def supplement(rare,reference,origin=min(H.RARE)):
    T.require(len(reference)>0 and len(reference)%H.PAIRS==0 and
              all(system(x,origin)==i//H.PAIRS and x['pair']%H.PAIRS==i%H.PAIRS
                  for i,x in enumerate(reference)), 'incomplete system population')
    T.require(H.keys(rare)==H.keys([x for x in reference if x['jobs']['7']['success']]),
               'conditioned membership')
    out=np.zeros((len(reference)//H.PAIRS,2),int)
    for x in rare:
        i=system(x,origin)
        T.require(0<=i<len(out),'wrong population')
        out[i]+=[1,x['jobs']['7']['success']]
    return out


def divide(b):
    n=b[...,0]
    return np.divide(b[...,1],n,out=np.full(n.shape,np.nan),where=n>0)


def boot(counts,draws,rng):
    # Weighted sums equal explicit replacement of the whole 24-axis system.
    n=len(counts)
    indices=rng.integers(n,size=(draws,n))
    w=np.zeros((draws,n),np.float64)
    np.add.at(w,(np.arange(draws)[:,None],indices),1.)
    return np.tensordot(w,counts,axes=(1,0))


def interval(x):
    valid=np.isfinite(x)
    y=np.percentile(x[valid],[2.5,97.5]).tolist() if valid.any() else [None,None]
    return dict(lower=y[0],upper=y[1],empty=int((~valid).sum()))


def assess(counts,supp=None,draws=SAMPLES):
    q=counts.sum(0)
    rng=np.random.default_rng(SEED)
    samples=boot(counts,draws,rng)
    if supp is not None:
        q[6]=supp.sum(0)
        samples[:,6,:]=boot(supp,draws,rng)
    fraction=divide(q)
    aggregate=divide(samples)
    point=float(fraction.mean()) if np.isfinite(fraction).all() else None
    individual=[interval(y) for y in aggregate.T]
    ci=interval(aggregate.mean(1))
    support=bool(q[:,0].min()>=24)
    eligible=bool(support and point is not None and point>=.90 and fraction.min()>=.75
                  and not ci['empty'] and ci['lower']>=.90)
    return dict(denominators=q[:,0].tolist(),matches=q[:,1].tolist(),mean=point,**ci,
                support=support,passes_statistical_rule=eligible,intervals=individual)


def diagnostics(rows):
    stations=[a['station'] for x in rows for a in x['axes']]
    tuning=[x for x in stations if 'tuning_s' in x]
    times=[x['tuning_s']+x['station_s'] for x in tuning]
    def percentile(field,k):
        a=[d[field] for x in rows for d in entries(x,k) if field in d]
        return np.percentile(a,[50,95,100]).tolist() if a else None
    return dict(axes=len(stations),refused=sum('refusal' in x for x in stations),
        miss=sum(x.get('miss',0) for x in stations),unsafe=sum(x.get('unsafe',0) for x in stations),
        veto=sum(x.get('refusal') in ('veto','historical_veto') for x in stations),
        commissioning_s=np.percentile(times,[50,95,99,100]).tolist() if times else None,
        fine_gf=percentile('relative_gf',3),absolute_N=percentile('absolute_N',3),
        tail_gf=percentile('tail_worst_gf',5),max_squeeze=percentile('peak_N',5),
        carry_mm=percentile('slide_mm',6),slip_mm=percentile('slide_mm',7),
        collision_N=percentile('peak_N',8),alarm_ms=percentile('detect_ms',8),
        early=int(array(rows,9,'early').sum()),diagnostic_hits=int(array(rows,71).sum()),
        free_path_alarms=int(array(rows,8,'false').sum()))


def checked(label,rare=False):
    rows=H.read(label,rare)
    H.check(rows,label,rare)
    return rows


def summarize(labels,with_rare=True):
    reference=checked('reference')
    add=checked('reference',True) if with_rare else None
    if with_rare:
        sub=[x for x in add if x['jobs']['7']['success']]
        print('supplementary reference wins',len(sub),'of',len(add))
    results={}
    for label in ('reference',*labels):
        rows=reference if label=='reference' else checked(label)
        metrics,pop=common(rows,reference)
        out=dict(tasks=metrics,ordinary=assess(pop),stats=diagnostics(rows))
        if with_rare:
            sel=sub if label=='reference' else checked(label,True)
            out.update(extended=assess(pop,supplement(sel,add)),
                       extra_moving=sum(x['jobs']['7'].get('moved',0)*x['jobs']['7']['success'] for x in sel))
        results[label]=out
        print(label,'wins',*[x['done'] for x in metrics.values()],'mean',
              out.get('extended',out['ordinary'])['mean'],'held',out['stats']['refused'])
    return results


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('labels',nargs='+')
    cli.add_argument('--ordinary',action='store_true')
    cli.add_argument('--record',action='store_true')
    a=cli.parse_args()
    result=summarize(a.labels,not a.ordinary)
    if not a.ordinary:T.check_or_save(T.EVIDENCE/'performance.json',T.pack(result),a.record)
