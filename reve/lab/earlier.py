"""Compare two physical dividers at matched high speed, including unseen pickup timing."""
from . import confinement as d
from .confinement import b,a,s,p,c,f,check,replace,np,product,receipt,EVIDENCE,argparse
from functools import lru_cache
from unittest.mock import patch
from . import crossing as roots
INPUTS=[*d.INPUTS,d.__file__,__file__,EVIDENCE/'confinement.json',
        EVIDENCE/'confinement-cases.csv.gz','docs/rev-e/EARLIER-TEST.md']
EARLY=d.PAIR
OLD=240
CHALLENGE=('expected','common','lag','twice','thin')


@lru_cache(None)
def level(pair,ns,tag):
    base=replace(b.SIGNAL,veto=ns)
    settings={'expected':replace(c.NORMAL,veto=ns),'common':base,
        'lag':replace(base,sensor=500.),'twice':replace(base,noise=2.),
        'thin':base}
    bound=.25 if tag=='thin'else .55
    rate=c.slope('M83',12,32.,bound)
    x=c.row(settings[tag],rate,0.,pair)
    dt=x['delay_ns']*1.e-9
    plus=x['plus_L']-x['slope']*dt*1.e6
    minus=x['minus_L']-x['slope']*dt*1.e6
    return plus,minus,dt,x


def inject(job):
    _,i,gear,speed,fraction,goal=job
    row,x,z,cmd,w,log,parts,wire=b.section(job,True)
    n=parts['push'][0]+102+17*(i-d.PROBES[0])
    check(row['complete'] and n<parts['push'][1],'no push')
    info=s.f.a.params(x,z,cmd,w,n)
    extra=s.f.h.HOT[z.stage]
    magnet=(1.+sum(info['h'+str(k)]for k in (5,7,11,13)))*info['K']
    values=dict(device=i,speed=speed,fraction=fraction,angle=info['angle'],omega=info['omega'],
                q=info['q'],u=info['u'],magnet=magnet)
    cases=[]
    for supply,mask in product(('actual','raised'),range(1,7)):
        V=log['cap'][n-1] if supply=='actual' else 55.
        for pair,ns in product((OLD,EARLY),(196,246)):
            def threshold(test):return level(pair,ns,test)
            with patch.object(f,'threshold',threshold):
                for tag in CHALLENGE if (ns==246 and pair==EARLY) else CHALLENGE[:2]:
                    data=dict(info,bus=V)
                    if tag=='thin':data.update(Lq=.25*9.9e-6,Lu=.25*9.9e-6)
                    meta=dict(device=i,speed=speed,fraction=fraction,goal=goal,supply=supply,
                              bus=V,mask=mask,case=tag,uH=data['Lq']*1.e6)
                    cut,report=f.cutoff(data,10.e-9,mask,tag,extra)
                    exact=roots.trial(0,values,dict(**meta,**report,eligible=1))
                    plus,minus,dt,bound=threshold(tag)
                    # Compare both independent continuous solutions at the actual
                    # root plus the complete observation and removal delay.
                    t=exact['trigger_us']*1.e-6+dt
                    current=f.windings(data,np.array([t]),mask,data['R']+extra)[0][0]
                    discrepancy=abs(max(abs(current))-exact['crest'])
                    check(discrepancy<.001 and abs(exact['rounded']-report['peak'])<.001,
                            'three winding solution')
                    summary=dict(**meta,pair=pair,ns=ns,peak=row['peak'],early=bound['first'],
                        nuisance=int(row['peak']>=bound['first']),bound=bound['last'],
                        signed=plus,negative=minus,cutoff=exact['trigger_us'],crest=exact['crest'],
                        over=exact['over'],sampled=exact['rounded'],delta=discrepancy,flip=exact['changed'],
                        pulse_A=exact.get('late_A',''),entry_A=exact.get('edge_A',''),
                        worst_slope=report['slope'],supported=int(report['slope']<=bound['slope']
                           and bound['last']<=72. and data['K']*(1+sum(data['h'+str(k)]
                            for k in (5,7,11,13)))<=.0996 and data['R']+extra<=.07))
                    if tag=='common'and pair==EARLY and ns==246:
                        # Use actual continuous removal state in the original passive circuit.
                        ang=data['angle']+data['omega']*data['pole']*t
                        q=(current@np.exp(1j*(f.PHASE-ang)))*2/3
                        off=dict(data,angle=ang,q=q.real,u=q.imag)
                        for detail,start,interval in [('normal',V,200.e-9),('tight',V,50.e-9),
                                                      ('collapsed',8.,200.e-9)]:
                            result=f.passive(dict(off,bus=start),wire,interval)
                            for k,v in result.items():summary[detail+'_'+k]=v
                    cases.append(summary)
    return cases,[]


def run(record=False,workers=1):
    path,meta=a.compile_sim()
    a.connect(path)
    jobs=[('confirmation',i,12,speed,.55,goal)for i,speed,goal in product(
          d.PROBES,(-24.,24.),(b.GOALS[0],b.GOALS[0]*.95))]
    rows,_=s.a.collect(jobs,inject,workers)
    source={(int(r['device']),float(r['speed']),float(r['goal'])):float(r['peak'])
            for r in c.tables('confinement-cases')if r['gear']=='12'and r['fraction']=='0.55'}
    for r in rows:check(r['peak']==source[r['device'],r['speed'],r['goal']],'replay')
    summary=[]
    for k,group in p.cc.group(rows,['goal','pair','ns','case']):
        def high(field):return max((v[field]for v in group if v.get(field,'')!=''),default='')
        def affected(field):return sum(v.get(field,'')!=''and v[field]>72. for v in group)
        check(len(group)==288,'fault coverage')
        summary.append(dict(**k,n=len(group),early=group[0]['early'],bound=group[0]['bound'],
            nuisance=sum(v['nuisance']for v in group)//12,peak=high('peak'),
            worst=high('crest'),over=affected('crest'),pulse=affected('pulse_A')if k['case']=='expected'else '',
            changed=sum(v['flip']for v in group),error=high('delta'),scope=sum(v['supported']for v in group),
            passive=high('normal_passive_A'),voltage=high('normal_passive_V'),tail=high('normal_passive_last_A'),
            collapse=high('collapsed_passive_A'),loss=affected('collapsed_passive_A')if 'normal_passive_A'in group[0]else ''))
    files=p.cc.write('earlier',[('faults',s.d.l.h.land.columns(rows),True),('summary',summary,False)],record)
    receipt('earlier',INPUTS,dict(tool=meta,phases=len(rows)),record,files)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--workers',type=int,default=1)
    cli.add_argument('--record',action='store_true')
    run(**vars(cli.parse_args()))
