"""Trade winding current for speed with a lower fixed, independent phase threshold."""
from . import area_stop as stop
from .area_stop import a,c,f,p,s,np,product,check,EVIDENCE,receipt,patch,replace,argparse

INPUTS=[*stop.INPUTS,stop.__file__,a.__file__,__file__,EVIDENCE/'area_stop.json',
        EVIDENCE/'area_trim.json','docs/rev-e/LEVER-TEST.md']
RATIOS=(8,*range(10,17))
GOALS=(49.9*.083*8*.9,34.56)
SPEEDS=(-24.,-12.,12.,24.)
LOADED=(.55,1.)
SELECT=range(12700,12704)
CONFIRM=range(12720,12736)
BASE=f.balanced()['nominal_A']
SIGNAL=replace(c.CONDITIONS['common'],veto=246.)


def section(job,keep=False):
    lot,i,gear,speed,L,goal=job
    # prepare divides every request by gear/8 to preserve output torque.
    target=goal/(.9*.083*8.)
    out=np.zeros(8)
    heat=np.zeros(10000)
    block=a.MODELS['small']
    a.START(len(a.GRID),a.GRID.ctypes.data,block.ctypes.data,heat.ctypes.data,len(heat))
    with patch.dict(p.c.learn.STAGES,{'G':a.profile('small')}):
        x,z,cmd,parts=s.f.prepare(lot,i,'M83',gear,speed,call=target,factor_L=L)
        z=s.t.program(25,z)
        matrix=s.r.apply(cmd,8)
        wire=s.equipment('ZU4','short','low',gear)
        code,w,log,m,_=s.f.evaluate(wire,x,z,matrix)
    a.END(out.ctypes.data)
    count=len(w['peak'])
    done=not code and count==len(cmd)
    if done:check(out[0]==18*count and abs(heat.sum()-out[1])<1.e-5,'transition coverage')
    item=dict(lot=lot,device=i,gear=gear,speed=speed,fraction=L,goal=goal,
        call=goal/(.9*.083*gear),rpm=gear*abs(speed)*30./np.pi,
        code=code,count=count,complete=int(done),peak=m['peak'],low=m['minimum'],high=m['maximum'],
        feed=max(m['draw'],-m['reverse']),top_edge=out[4],edge_low=out[2],edge_high=out[3])
    lo,hi=parts['push']
    span=slice(lo+100,hi)
    if done:
        req=matrix[span,3]
        torque=np.mean(w['torque'][span])*.9*gear
        check(max(abs(req-item['call']))<.000501,'request mismatch')
        error=abs(w['q'][span].mean()-item['call'])/item['call']
        rms=np.sqrt(log['line2'][span].mean()/s.DT)
        item.update(mean=torque,relative=torque/goal,current_error=error,rms_feed=rms,
                    toggle=heat[span].mean()*.02,copper=np.mean(w['dissipated_W'][span]),
                    source=np.mean(log['source'][span])/s.DT)
        item.update(service=int(item['low']>=40.4 and item['high']<=47. and item['feed']<36.
                     and item['peak']<72. and rms<=30.),
                    response=int(abs(torque/goal-1.)<=.10 and error<.10))
    else:
        fields='mean relative current_error rms_feed toggle copper source'.split()
        item.update(**dict.fromkeys(fields,''),service=0,response=0)
    if keep:return item,x,z,matrix,w,log,parts,wire
    return [item],[]


def divider(gear,peak):
    rate=c.slope('M83',gear,32.,.55)
    early,late=c.frontier(SIGNAL,rate,0.)
    top,bottom=c.levels(SIGNAL)[:2]
    space=np.minimum(early-peak,72.-late)
    space=np.where(100*(top-bottom)/(top+bottom)<BASE,space,-np.inf)
    j=int(np.argmax(space))
    use=c.row(SIGNAL,rate,0.,j)
    check(use['nominal_A']<BASE and abs(space[j]-min(use['first']-peak,72-use['last']))<1.e-9,
            'threshold equivalence')
    return dict(**use,margin=space[j])


def assess(steps,limit):
    passing=0
    for u in steps:
        inside=int(u['peak']<limit['first'] and limit['last']<=72.)
        valid=int(inside and u['service'] and u['response'])
        u.update(inside=inside,won=valid)
        passing+=valid
    active=[v for v in steps if v['complete']]
    def high(key):return max((v[key]for v in active),default='')
    def low(key):return min((v[key]for v in active),default='')
    return dict(n=len(steps),passed=passing,finished=len(active),
         supply=sum(x['service'] for x in steps),tracked=sum(x['response']for x in steps),
         earlier=sum(x['peak']>=limit['first']for x in steps),late=int(limit['last']>72.),
         highest=max(x['peak'] for x in steps),lowest=low('low'),worst_ratio=low('relative'),
         highest_ratio=high('relative'),error=high('current_error'),line=high('feed'),
         switched=high('toggle'),loss=high('copper'))


def pack(cases):
    sets=[]
    for goal,gear in product(GOALS,RATIOS):
        group=[x for x in cases if x['goal']==goal and x['gear']==gear]
        check(len(group)==len(SELECT)*len(SPEEDS)*len(LOADED),'selection coverage')
        choice=divider(gear,max(r['peak']for r in group))
        base=dict(goal=goal,gear=gear)
        sets.append(dict(**base,**choice,**assess(group,choice)))
    return sets


def pick(options,goal):
    same=[r for r in options if r['goal']==goal]
    def preference(r):
        return (r['passed']/r['n'], -r['gear'] if r['passed']==r['n'] else r['margin'],-r['gear'])
    return max(same,key=preference)


def run(record=False,workers=1):
    path,tool=a.compile_sim()
    a.connect(path)
    batch=list(product(('selection',),SELECT,RATIOS,SPEEDS,LOADED,GOALS))
    runs,_=s.a.collect(batch,section,workers)
    records=pack(runs)
    fresh=[]
    for goal in GOALS:
        frozen=pick(records,goal)
        brief=('goal','gear','passed','margin','first','last','pair','large_k','small_k')
        print({k:frozen[k]for k in brief},flush=True)
        group=list(product(('confirmation',),CONFIRM,[frozen['gear']],SPEEDS,LOADED,[goal]))
        data,_=s.a.collect(group,section,workers)
        fresh.append(dict(**{k:frozen[k]for k in brief if k!='passed'},**assess(data,frozen)))
        runs+=data
    files=p.cc.write('leverage',[('cases',runs,True),('select',records,False),
                  ('fresh',fresh,False)],record)
    receipt('leverage',INPUTS,dict(tool=tool,jobs=len(runs)),record,files)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--record',action='store_true')
    cli.add_argument('--workers',type=int,default=1)
    run(**vars(cli.parse_args()))
