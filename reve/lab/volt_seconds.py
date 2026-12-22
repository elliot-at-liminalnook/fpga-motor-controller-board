"""Make a plant input from independent event-integrated terminal voltage and energy."""
from . import both_off as b
from .both_off import st,replace,patch,product,check,cc,argparse,np,get_context,circuit,gate_grid,receipt,EVIDENCE
from . import load_line as ll
INPUTS=[*b.INPUTS,b.__file__,__file__,EVIDENCE/'both_off.json','docs/rev-e/SECONDS-TEST.md']
MODES=('original','small','full')
RAILS=(38.,42.,46.)
AMPS=st.em.symmetric((0.,.25,.5,.75,1.,1.25,1.5,2.,2.5,3.,4.,5.,6.,7.,8.,9.,10.,
                        12.,14.,16.,18.,20.,24.,28.,32.,36.,40.,44.,48.,52.,56.,60.,64.,68.,72.))
VERIFY=tuple(zip((38.5,39.,40.,44.,45.,45.5,40.,44.,42.,42.,44.,40.),
              (-71.,-57.,-31.,-17.,-3.5,-1.125,-.375,.625,1.375,4.5,30.,55.),strict=True))
COLS=('up_ns','down_ns','rise_bridge_uJ','fall_bridge_uJ')


def mode(k,rail):
    prior=st.pe.mode(rail)
    if k=='original':return prior
    full=k=='full'
    return replace(prior,r=11.0,name=k,corner=replace(prior.corner,driver='projected',
        boost=5.25 if full else 4.13,lower=5.25,common=.11,pf=25.,loop=.8,
        delta=46./.48-b.d.q.BASE_NS+(8. if full else 0.)))


def tasks():
    for k in MODES:
        for v,a in product(RAILS,AMPS):yield (k,v,a,50.,'ngspice','build')
        for v,a in VERIFY:
            for step,solver in [(50.,'ngspice'),(25.,'ngspice'),(25.,'xyce')]:
                yield k,v,a,step,solver,'check'


def trial(task):
    k,v,a,dt,engine,purpose=task
    row=dict(mode=k,V=v,A=a,step=dt,engine=engine,purpose=purpose)
    try:
        m=mode(k,v)
        part=replace(m.task(a),step_ps=dt,solver=engine,after=395.)
        paths=st.ev.d.paths
        def profile(kind):return st.curves('split')if kind=='projected'else paths(kind)
        with patch.object(st.ev.d,'paths',profile):
            q,w=st.em.capture(m,a,ps=dt,solver=engine,tail=395.,keep=True)
        split=ll.split(part,w)
        check(abs(split['rise_bridge_uJ']+split['fall_bridge_uJ']-q['bridge_uJ'])<1e-5,'energy check')
        z={t:q[t]for t in ('gap','up_ns','down_ns','net_ns','up_edge_ns','down_edge_ns',
               'pin_min_V','pin_above_V','drain_V','gmin_V','gmax_V','min_phase_V','phase_max_V',
               'shared_peak_A','quality','warnings','up_hash','down_hash','bridge_uJ')}
        return dict(**row,solved=1,error=''),dict(**row,**z,**split)
    except (RuntimeError,ValueError)as exc:return dict(**row,solved=0,error=type(exc).__name__),None


def block(records,name):
    rows=[r for r in records if r['mode']==name and r['purpose']=='build']
    db={(float(r['V']),float(r['A'])):r for r in rows}
    check(len(db)==len(rows)==len(RAILS)*len(AMPS),'incomplete table')
    return np.array([[[float(db[v,a][k])for k in COLS]for a in AMPS]for v in RAILS])


def bilinear(data,v,a):
    check(RAILS[0]<=v<=RAILS[-1]and AMPS[0]<=a<=AMPS[-1],'outside interpolation')
    return np.array([np.interp(v,RAILS,[np.interp(a,AMPS,r[:,k])for r in data])for k in range(4)])


def compare(records):
    checks=[]
    for k in MODES:
        try:db=block(records,k)
        except (ValueError,RuntimeError):db=None
        for v,a in VERIFY:
            subset=[i for i in records if (i['mode'],i['V'],i['A'],i['purpose'])==(k,v,a,'check')]
            matrix=[np.array([item[f]for f in COLS])for item in subset]
            for j,method in enumerate(('solver','refine','interpolate')):
                tag=dict(mode=k,V=v,A=a,comparison=method)
                if len(matrix)!=3 or db is None:
                    checks.append(dict(**tag,**dict.fromkeys(COLS,''),issue='missing'));continue
                x=matrix[1]
                y=(matrix[2],matrix[0],bilinear(db,v,a))[j]
                errors=dict(zip(COLS,abs(x-y),strict=True))
                limits=(3.,2.) if j==2 else (.2,.1)
                bad=[c for c,f in errors.items()if f>limits[int(c.endswith('uJ'))]]
                checks.append(dict(**tag,**errors,issue=' '.join(bad)))
    return checks


def run(record=False,workers=1):
    check(1<=workers<=4,'workers')
    jobs=list(tasks())
    rows=[];attempts=[]
    with circuit.solvers():
        meta=gate_grid.info()
        check(meta['device']==ll.SETUP['device'],'device')
        with get_context('fork').Pool(workers)as pool:
            for i,(why,x)in enumerate(pool.imap(trial,jobs)):
                attempts.append(why)
                if x:rows.append(x)
                if i%40==39:print(i+1,len(jobs),len(rows),flush=True)
    pairs=compare(rows)
    outputs=cc.write('volt_seconds',[('attempts',attempts,True),('edges',rows,True),
               ('comparisons',pairs,False)],record)
    receipt('volt_seconds',INPUTS,dict(tool=meta,solved=len(rows),attempts=len(jobs)),record,outputs)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    ap.add_argument('--workers',type=int,default=1)
    run(**vars(ap.parse_args()))
