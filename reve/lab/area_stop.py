"""Repeat the independent detector after a different plant and longer withdrawal."""
from . import area_drive as a
from .area_drive import (s,f,c,p,independent,check,replace,patch,product,np,
              receipt,EVIDENCE,argparse,FRESH,ct)
from contextlib import contextmanager

INPUTS=[*a.INPUTS,a.__file__,__file__,EVIDENCE/'area_drive.json',EVIDENCE/'area_drive-cases.csv.gz']
LIMIT=196
BUDGET=(LIMIT,LIMIT+50)
KEYS='device speed fraction'.split()


@contextmanager
def setup(ns):
    # The historical memoization keyed on the case string because the
    # original study had one fixed delay. Never reuse it across drivers.
    with patch.dict(c.CONDITIONS,{k:replace(v,veto=ns)for k,v in c.CONDITIONS.items()}), \
         patch.object(f,'threshold',f.threshold.__wrapped__):
        yield


def run_fault(job):
    n,i,v,scale=job
    volume=a.MODELS['small']
    power=np.zeros(10000)
    stats=np.zeros(8)
    a.START(len(a.GRID),a.GRID.ctypes.data,volume.ctypes.data,power.ctypes.data,len(power))
    with setup(n),patch.dict(p.c.learn.STAGES,{'G':a.profile('small')}),patch.object(f,'JOBS',[(FRESH[0],)]):
        signals,cuts=f.experiment((i,v,scale))
    a.END(stats.ctypes.data)
    check(stats[0]>0 and stats[1]>0 and stats[2]>=38. and stats[3]<=46.,'missing edge records')
    trace,=signals
    trace.update(veto=n)
    for z in cuts:
        expected=n+55+(500 if z['case']=='lag'else 150)
        check(abs(z['delay_ns']-expected)<.00001,'stale driver delay')
        z.update(veto=n)
    return signals,cuts


def run(record=False,workers=1):
    path,tool=a.compile_sim()
    a.connect(path)
    jobs=list(product(BUDGET,FRESH,(-24.,24.),(1.,.55)))
    results,cuts=s.a.collect(jobs,run_fault,workers)
    past=c.tables('area_drive-cases')
    for r in results:
        one,=[v for v in past if v['mode']=='small' and v['mesh']=='1'and all(
               float(v[k])==r[k]for k in KEYS)]
        check(float(one['peak'])==r['peak']and float(one['minimum'])==r['low'],'replay')
    index={(r['veto'],*(r[k]for k in KEYS)):r for r in results}
    checks=[]
    for j,r in enumerate(cuts):
        use=(r['veto'],*(r[k]for k in KEYS))
        with setup(r['veto']):
            row=independent.trial(j,index[use],r)
        checks.append(dict(veto=r['veto'],**row))
    bounds=[]
    for ns in (120,*BUDGET):
        with setup(ns):
            for label in f.FAULTS:
                if label=='thin':continue
                a1,b,lag,x=f.threshold(label)
                bounds.append(dict(veto=ns,condition=label,plus=a1,minus=b,**x))
    series=[q for q in bounds if q['condition']=='expected']
    check([q['delay_ns']for q in series]==[325.,401.,451.]and
          max(abs(q['last']-series[0]['last']-.001*(q['veto']-120)*f.STAMP)for q in series)<1.e-8,
          'post-comparator delay not applied')
    blocks=[('jobs',results,True),('cuts',cuts,True),('exact',checks,True),('bounds',bounds,False)]
    files=p.cc.write('area_stop',[(k,s.d.l.h.land.columns(v),z)for k,v,z in blocks],record)
    receipt('area_stop',INPUTS,dict(simulator=tool,settings=f.balanced(),stops=len(checks)),record,files)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--workers',type=int,default=1)
    ap.add_argument('--record',action='store_true')
    run(**vars(ap.parse_args()))
