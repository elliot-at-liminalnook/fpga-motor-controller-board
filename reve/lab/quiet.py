"""The observer must act before the first pulse. Reproduce the low-current refusal."""
from . import intake as z
from .intake import (np,p,w,api,rng,cc,check,EVIDENCE,product,
    pulse,wire,replace,argparse,receipt,get_context)
from ..controller import quiet as q
from unittest.mock import patch

INPUTS=[*z.INPUTS,z.__file__,__file__,q.__file__,'docs/rev-e/QUIET-TEST.md',
        EVIDENCE/'intake.json',EVIDENCE/'intake-trials.csv.gz']
CASES={'rest':0.,'slow':.05,'creep':.20,'roll':12.,'reverse':-12.,
       'last':12.,'after':12.,'turn':12.,'dead':12.,'shorted':12.,'lost':12.,
       'offset':0.,'pickup':0.,'late':0.,'restraint':0.}
LOTS=(('confirmation',range(11820,11832)),('challenge',range(12200,12216)))
GAINS=((1,0.),(4,0.),(16,0.),(16,.0008),(16,.003))


def record(a,fn,case):
    k=CASES[case]
    h=a.pickup
    g=rng(a.lot,a.i,'noise',26200)
    t=np.arange(-100.,1.)*.00025
    dt=.00012
    start=g.uniform(-np.pi,np.pi)
    def path(u):
        if case=='last':return np.maximum(0.,u+.00018)*k+start
        if case=='after':return np.maximum(0.,u-.00003)*k+start
        if case=='turn':return start+k*np.abs(u+.0125)
        return u*k+start
    angle=h.sensor.angle(path(t-dt))
    raw=h.sensor.raw(angle+g.normal(0.,h.sensor.sigma,len(t)))
    observation=wire.receive(fn,'AS',wire.encode('AS',raw))
    check(not np.any(observation.status),'encoding')
    counts=observation.turn.copy()
    if case in ('dead','lost'):counts.fill(counts[0])
    theta=path(t)
    velocity=(path(t+.0000001)-path(t-.0000001))/.0000002
    phase=h.machine.coefficient(theta)*velocity[:,None]
    if case in ('shorted','lost'):phase[:]=0.
    values=p.digitize(phase-np.roll(phase,-1,axis=1),h.interface,h.scale,h.offset,g)
    if case=='pickup':values[-1,1]+=.024
    if case=='offset':values+=.008
    zero=p.digitize(np.zeros((100,3)),h.interface,h.scale,h.offset,g).mean(axis=0)
    key=a.req.revision
    return q.Prior(key,key,.00025,.002 if case=='late'else dt,
              counts,values,zero,True,case!='restraint',True)


def survey(a):
    window,probe=a.req.windows()
    horizon=window.samples[-1,-1]
    rows=[]
    for name,speed in CASES.items():
        packet=record(a,z.WIRE,name)
        try:reason=q.alarm(packet)
        except api.Refusal as exc:reason=str(exc)
        live=max(0.,horizon-(.00003 if name=='after' else 0.))
        movement=abs(speed)*live
        rows.append(dict(lot=a.lot,index=a.i,motor=a.key,case=name,speed=speed,
                 horizon=horizon,first_s=probe.widths[0],projected=movement,blocked=int(bool(reason)),
                 travel_risk=int(movement>a.req.authority.approved.travel_rad),
                 danger_unseen=int(not reason and movement>a.req.authority.approved.travel_rad),
                 reason=reason))
    return rows


def measured(index,lot,run,physical,noise,signal,gain):
    g=rng(lot,index,'noise',41000+run)
    y=physical(gain*(signal+g.normal(0.,noise,signal.shape)),lot,index,'P',run)
    return replace(y,code=y.code/gain)


def probe(key):
    lot,i=key
    observations=[];comparison=[]
    for m in z.MOTORS:
        h=z.instances(m,lot,i)
        observations.extend(survey(h))
        if m!='GBM':continue
        t=tuple(p.observations(z.WIRE,h.pickup,lot,i))
        a=z.witnesses(h,z.WIRE)
        for gain,noise in GAINS:
            source=w.readings
            def rescale(signal,where,num,family,run=0):
                check((where,num,family)==(lot,i,'P'),'wrong fixture')
                return measured(i,lot,run,source,noise,signal,gain)
            with patch.object(w,'readings',rescale):
                first,main,station,peaks=z.capture(h,z.PULSE)
            sample=z.Sample(h,api.Session(t,a,first,main,station),peaks)
            for name in ('plain','gain'):
                plan=z.change(sample,name,z.WIRE,z.PULSE)
                comparison.append(dict(gain=gain,front_noise=noise,**z.evaluate(plan,name)))
    return observations,comparison


def run(record=False,workers=1):
    check(1<=workers<=4,'workers')
    flags=z.build()
    entries=[];results=[]
    jobs=[(lot,i) for lot,ids in LOTS for i in ids]
    with get_context('fork').Pool(workers)as pool:
        for n,(o,g)in enumerate(pool.imap(probe,jobs)):
            entries.extend(o);results.extend(g)
            if n%4==3:print(n+1,len(entries),flush=True)
    import csv,gzip
    with gzip.open(EVIDENCE/'intake-trials.csv.gz','rt')as f:
        original={(r['index'],r['case']):r for r in csv.DictReader(f)
                  if r['lot']=='confirmation'and r['motor']=='GBM'}
    matches=0
    for r in results:
        if r['lot']!='confirmation'or r['gain']!=1:continue
        was=original[(str(r['index']),r['case'])]
        check(all(was[k]==str(r[k])for k in was),'gimbal reference drift')
        matches+=1
    selected=[r for r in entries if r['lot']=='confirmation' and r['case']=='roll']
    files=cc.write('quiet',[('preceding',entries,True),('gimbal',results,True)],record)
    receipt('quiet',INPUTS,dict(compilers=flags,matched=matches,replay=len(selected),
             blocked=sum(r['blocked']for r in selected)),record,files)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--record',action='store_true')
    cli.add_argument('--workers',type=int,default=1)
    run(**vars(cli.parse_args()))
