"""Check whether the powered electric model can deliver a requested push before admitting it."""
from . import leverage as b
from .leverage import a,s,p,c,f,product,check,replace,np,receipt,EVIDENCE,argparse,GOALS
from ..controller import rotor_room as plan

INPUTS=[*b.INPUTS,b.__file__,plan.__file__,__file__,'docs/rev-e/LINE-TEST.md',
        EVIDENCE/'leverage.json',EVIDENCE/'leverage-cases.csv.gz',EVIDENCE/'leverage-fresh.csv']
OPTIONS=((12,GOALS[0]),(12,.95*GOALS[0]),(13,GOALS[0]),(14,GOALS[1]))
PROBES=range(12740,12752)
REFERENCE=range(12720,12736)
FILTERS=('sine','mapped','floor','zero')
ANGLE_SPEED=384.
PAIR=250


def screen(x,z):
    case=s.f.a.boundaries(x,z)
    case['floor']=s.d.l.limit(x,z,40.4)
    ref=p.c.learn.winding('M83')
    case['zero']=.84*42./(np.sqrt(3.)*x.d.m.K/1.5)
    # Independent zero-current sinusoid reconstructed from three terminals.
    phi=np.arange(360)*np.pi/180.
    back=x.d.m.K*(2./3.)*np.sin(phi[:,None]+np.arange(3)[None,:]*2*np.pi/3.)
    check(abs(np.max(np.ptp(back,axis=1))*case['zero']-.84*42.)<1.e-8,'phase to line check')
    check(ref.pairs==20,'winding')
    return {k:case[k]for k in FILTERS}


def bounds():
    window=c.row(b.SIGNAL,c.slope('M83',12,32.,.55),0.,PAIR)
    check(window['large_k']==10.2 and window['small_k']==3.09 and window['last']<72.,
                  'detector changed')
    return window


def sample(job):
    lot,i,gear,speed,L,target=job
    row,x,z,cmd,series,trace,parts,_=b.section(job,True)
    limits=screen(x,z)
    cut=bounds()
    speed_motor=abs(speed)*gear
    denied={k:int(speed_motor>v) for k,v in limits.items()}
    sec=slice(parts['push'][0]+100,parts['push'][1])
    check(row['complete'],'unexpected stop')
    scratch={k:float(np.mean(series[k][sec]))for k in ('read_q','q','act_vq','truth_emf_q','reported_speed')}
    duration=parts['push'][1]-parts['push'][0]-100
    clipped=np.count_nonzero(series['limited'][sec])
    rate=int(speed_motor>ANGLE_SPEED)
    won=bool(row['service']and row['response'] and row['peak']<cut['first']and not rate)
    result=dict(**row,shaft=speed_motor,K=x.d.m.K,clipped=clipped,samples=duration,**scratch,
            inverted=int(row['mean']<0.),invalid=rate,raw_ok=int(won),full=int(won and not denied['floor']),
            **{k+'_rad_s':v for k,v in limits.items()},**denied)
    data=[]
    if lot=='confirmation' and i<12740 and (row['mean']<0. or i==12720) and L in (.55,1.):
        for j in range(0,row['count'],5):
            data.append(dict(device=i,gear=gear,speed=speed,fraction=L,tick=j,
               set_A=cmd[j,3],angle_rate=cmd[j,1],measure_A=series['read_q'][j],
               physical_A=series['q'][j],peak_A=series['peak'][j],Nm=series['torque'][j]*gear*.90,
               volts=trace['cap'][j],clipped=series['limited'][j]))
    return [result],data


def summarize(records):
    result=[]
    for k,rows in p.cc.group(records,['design','gear','goal','at']):
        maxq=lambda field:max(r[field]for r in rows)
        minq=lambda field:min(r[field]for r in rows)
        result.append(dict(**k,n=len(rows),reversed=sum(r['inverted']for r in rows),
           attempted=sum(r['raw_ok'] for r in rows),service=sum(r['service']for r in rows),
           tracked=sum(r['response']for r in rows),over=sum(r['peak']>=bounds()['first']for r in rows),
           peak=maxq('peak'),minimum=minq('relative'),maximum=maxq('relative'),clips=maxq('clipped'),
           rpm=maxq('rpm'),**{f'{label}_{mode}':sum((1-r[mode])*
             {'allowed':1,'good':r['raw_ok'],'wrong':r['inverted'],'lost':1-r['response']}[label]
                for r in rows)for mode in FILTERS for label in ('allowed','good','wrong','lost')}))
    return result


def run(record=False,workers=1):
    machine,setup=a.compile_sim()
    a.connect(machine)
    old=[r for r in c.tables('leverage-cases')if r['lot']=='confirmation']
    jobs=[('confirmation',int(r['device']),int(r['gear']),float(r['speed']),float(r['fraction']),
             float(r['goal']))for r in old]
    jobs+=[('confirmation',i,g,v,z,k) for i,(g,k),v,z in product(PROBES,OPTIONS,
                  (-24.,-18.,-12.,12.,18.,24.),b.LOADED)]
    rows,waves=s.a.collect(jobs,sample,workers)
    for j,t in enumerate(rows):
        if j<len(old):
            r=old[j]
            check(all(t[k]==float(r[k]) for k in ('peak','mean','toggle','source')),'replay changed')
        t.update(design='holdout' if j>=len(old) else 'previous',at=abs(t['speed']))
    files=p.cc.write('confinement',[('cases',rows,True),('signals',waves,True),
                        ('summary',summarize(rows),False)],record)
    receipt('confinement',INPUTS,dict(tool=setup,compared=len(old),total=len(rows),
                                     detector=bounds()),record,files)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--record',action='store_true')
    cli.add_argument('--workers',type=int,default=1)
    run(**vars(cli.parse_args()))
