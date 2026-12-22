"""A held bad vector after an actual push. Exact stator R-L and independent cutoff."""
from . import spectrum as s,crest as c
from .spectrum import np,f,t,r,p,check,EVIDENCE,product,receipt
from .crest import argparse
from functools import lru_cache

INPUTS=[*s.INPUTS,*c.INPUTS,s.__file__,c.__file__,__file__,EVIDENCE/'crest.json',
        'docs/rev-e/FORCED-TEST.md']
STAMP=c.slope(*c.CONFIG['M83all'])
PHASE=2.*np.pi/3.*np.arange(3)
FAULTS=('expected','lag','twice','common','thin')
JOBS=tuple(product(range(11540,11548),(-24.,24.),(1.,.55)))


@lru_cache(maxsize=2)
def balanced(need=55.51):
    winner=None
    for width in c.n.FILTERS:
        first,last=c.frontier(c.NORMAL,STAMP,width)
        score=np.minimum(first-need,72.-last)
        j=int(score.argmax())
        entry=(score[j],width,j)
        if winner is None or entry>winner:winner=entry
    check(winner[0]>0.,'no simultaneous margin')
    return c.row(c.NORMAL,STAMP,*winner[1:])


def windings(d,seconds,gates,resistance):
    """Vectorized exact solution per phase with constant speed and applied vector."""
    R=resistance
    L=d['Lq']
    check(R>0 and L>0 and d['Lu']==L and 0<gates<7,'isotropic motor')
    omega=d['omega'];angle=d['angle']-PHASE
    begin=d['q']*np.cos(angle)-d['u']*np.sin(angle)
    supply=d['bus']*((gates>>np.arange(3))&1)
    decay=np.exp(-R/L*seconds)[:,None]
    amps=begin*decay+(supply-supply.mean())/R*(1.-decay)
    e=np.zeros_like(amps)
    for order in (1,5,7,11,13):
        arg=order*angle+d.get('p'+str(order),0.)
        k=d['K']/1.5*omega*d.get('h'+str(order),float(order==1))
        skew=order*d['pole']*omega
        step=k*np.exp(1j*arg)
        emf=np.exp(1j*skew*seconds[:,None])*step
        amps-=((emf-decay*step)/(R+1j*skew*L)).real
        e+=emf.real
    return amps,(supply-supply.mean()-e-amps*R)/L


@lru_cache(maxsize=100)
def threshold(tag):
    chosen=balanced()
    v=c.CONDITIONS['expected' if tag=='thin' else tag]
    window=c.row(v,STAMP,chosen['filter_ns'],chosen['pair'])
    check(window['filter_ns']==0,'analytic lag is for direct comparator only')
    lag=window['delay_ns']*1.e-9
    return window['plus_L']-STAMP*lag*1e6,window['minus_L']-STAMP*lag*1e6,lag,window


def cutoff(d,step,mask,condition,extra):
    a,b,lag,screen=threshold(condition)
    R=d['R']+extra
    # The first sample beyond overdrive charges the full delay including
    # turn-off. Count the interval before detection against the comparator.
    for stop in (70.e-6,250.e-6):
        ticks=np.arange(0.,stop,step)
        current,slew=windings(d,ticks,mask,R)
        trigger=np.maximum(current.max(1)-a,-current.min(1)-b)
        j=int((trigger>=0.).argmax())
        if j and ticks[j]+lag<stop:break
    check(j and trigger[j]>=0. and ticks[j]+lag<stop,('overdrive',d,mask,condition,j))
    hit=ticks[j]
    remove=hit+lag
    amps=windings(d,np.array([remove]),mask,R)[0][0]
    k=np.searchsorted(ticks,remove)
    top=max(abs(amps).max(),abs(current[:k]).max())
    high=abs(slew[:k]).max()*1.e-6
    alpha=d['angle']+d['omega']*d['pole']*remove
    tail=(amps@np.exp(1j*(PHASE-alpha)))*2./3.
    check(abs(amps.sum())<1.e-8 and np.max(abs(amps-(tail*np.exp(1j*(alpha-PHASE))).real))<1.e-8,
          'rotation')
    return dict(d,q=tail.real,u=tail.imag,angle=alpha),dict(peak=top,trigger_us=hit*1.e6,
          removed_us=remove*1.e6,delay_ns=lag*1.e9,step_ns=step*1.e9,
          slope=high,pass_A=int(top<=72.),early=screen['first'],late=screen['last'],
          covered=int(high<=STAMP and condition!='thin' and screen['last']<=72.))


def passive(d,wire,dt):
    pack=f.post.Circuit(Cdc=wire.cap,esr=wire.esr)
    data,_=f.post.study(f.STOP,d,dt,.002,pack)
    check(abs(data['initial_J']-.75*d['Lq']*(d['q']**2+d['u']**2))<1.e-9,'field continuity')
    return dict(passive_A=data['phase_A'],passive_V=data['cap_V'],
            passive_last_A=data['last_A'],passive_step_ns=dt*1.e9,decay_us=data['tail_s']*1.e6)


def experiment(case):
    i,speed,scale=case
    x,z,cmd,parts=f.prepare('confirmation',i,'M83',8,speed,call=49.9,factor_L=scale)
    z=t.program(25,z)
    matrix=r.apply(cmd,8)
    wire=s.equipment('ZU4','short','low',8)
    code,w,log,m,_=f.evaluate(wire,x,z,matrix)
    key=dict(device=i,speed=speed,fraction=scale)
    n=parts['push'][0]+102+17*(i-JOBS[0][0])
    cont=len(w['peak'])>=n
    index=dict(key,n=n,code=code,available=int(cont),peak=m['peak'],cable=max(m['draw'],-m['reverse']),
               low=m['minimum'],high=m['maximum'],margin=balanced()['first']-m['peak'])
    if not cont:return [index],[]
    desc=f.a.params(x,z,matrix,w,n)
    extra=f.h.HOT[z.stage]
    magnet=(1.+sum(desc['h'+str(j)] for j in (5,7,11,13)))*desc['K']
    index.update(angle=desc['angle'],omega=desc['omega'],q=desc['q'],u=desc['u'],magnet=magnet,
             terminal=log['terminal'][n-1],inlet=log['line'][n-1])
    records=[]
    choose={}
    for mode,tag,mask in product(('actual','raised'),FAULTS,range(1,7)):
        bus=55. if mode=='raised' else log['cap'][n-1]
        params=dict(desc,bus=bus)
        if tag=='thin':params.update(Lq=.25*9.9e-6,Lu=.25*9.9e-6)
        cut,g=cutoff(params,5.e-9,mask,tag,extra)
        rec=dict(key,supply=mode,bus=bus,mask=mask,case=tag,uH=params['Lq']*1.e6,
                 before=m['peak'],eligible=int(m['peak']<g['early'] and not code),
                 crest_allowed=int(magnet<=.0996 and desc['R']+extra<=.07),**g)
        # Isolate the supply at the instant of gate removal. No credit for a
        # live source or magnetic-energy accuracy following a changed tangent.
        if tag!='thin':rec.update(passive(cut,wire,200.e-9))
        records.append(rec)
        by=(mode,tag)
        if by not in choose or rec['peak']>choose[by][0]['peak']:
            choose[by]=(rec,params)
    for (mode,tag),(rec,params) in choose.items():
        cut,g=cutoff(params,1.e-9,rec['mask'],tag,extra)
        rec.update(fine_peak=g['peak'],fine_off=g['removed_us'],fine_step=g['step_ns'])
        if tag!='thin':
            rec.update({'fine_'+k:v for k,v in passive(cut,wire,50.e-9).items()})
    return [index],records


def run(record=False,workers=1):
    tool=s.library()
    s.connect()
    rows,trials=s.a.collect(list(JOBS),experiment,workers)
    panels=[(name,s.d.l.h.land.columns(data),True)for name,data in [('jobs',rows),('cuts',trials)]]
    files=p.cc.write('forced',panels,record)
    receipt('forced',INPUTS,dict(build=tool,settings=balanced(),n=len(rows),trials=len(trials)),
            record,files)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--record',action='store_true')
    cli.add_argument('--workers',type=int,default=1)
    run(**vars(cli.parse_args()))
