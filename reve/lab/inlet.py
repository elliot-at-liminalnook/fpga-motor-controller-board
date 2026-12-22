"""Exercise the selected step size and branch in live carrier and withdrawal replays."""
import argparse
import json
from . import rush as r
from .rush import np,check,d,b,f,p,DT,receipt,replace,get_context,product,EVIDENCE

INPUTS=[*r.INPUTS,r.__file__,'docs/rev-e/INLET-TEST.md',EVIDENCE/'rush.json']
PART=d.COILS['ser']
DEVICES=range(10060,10066)
LEADS=('short','base','remote')
COUNTS=(0,3,5,10,19,60)
PHASE=(.045,.34,.76,.96,.21,.58)
MOTORS=(('H',8),('M83',12),('M83',8),('H',12))


def runs():
    for i,(motor,gear),line in product(DEVICES,MOTORS,LEADS):
        for corner in ('low','typ','hot'):
            yield i,motor,gear,line,corner,'normal','push','early',1
        for phase in ('push','brake'):
            yield i,motor,gear,line,'low','fault',phase,'late',1
            yield i,motor,gear,line,'typ','request',phase,'ordered',1
            if i==DEVICES[0] and line!='remote':
                yield i,motor,gear,line,'low','fault',phase,'late',4
        for key in ('local','pilot'):
            yield i,motor,gear,line,'typ','break','brake',key,1
        if line=='short':
            for phase in ('push','brake'):
                for key in ('voltage','slow','none','fast','uv_late'):
                    yield i,motor,gear,line,'low','fault',phase,key,1
                for corner in ('bypass','thin'):
                    yield i,motor,gear,line,corner,'fault',phase,'late',1


def case(idx,job):
    i,motor,gear,line,corner,mode,phase,key,mesh=job
    x,z,cmd,parts=f.prepare('confirmation',i,motor,gear,24.)
    target=r.apply(cmd,8)
    cable=PART.profile(line,corner,gear)
    j=i-DEVICES[0]
    start=(parts[phase][0]+COUNTS[j])*DT+PHASE[j]*f.T
    wire=replace(cable,start=start,after=0.,trip=52.8,refine=mesh,
                 resolution=cable.resolution/mesh)
    row=dict(id=idx,motor=motor,gear=gear,device=i,line=line,corner=corner,mode=mode,
        phase=phase,policy=key,mesh=mesh,main=int((motor,gear) in r.MOTORS),
        admitted=int(d.l.limit(x,z,40.)>=gear*24.),L=wire.L,R=wire.R,link=wire.cap,
        at=start,advance=COUNTS[j],fraction=PHASE[j])
    if mode=='normal':
        code,w,t,m,_=f.evaluate(replace(cable,low=15.,high=60.,alarm=0),x,z,target)
        check(not code,'unexpected fault in normal measurement')
        outcome=r.response(cmd,parts,w)
        lo=m['minimum']
        hi=m['maximum']
        line=max(m['draw'],-m['reverse'])
        a,e=parts['push']
        RMS=np.sqrt(np.mean(t['line2'][a:e])/DT)
        power=RMS*RMS*(wire.R-d.l.LINES[row['line']][1]*.001)
        def passed(uv):
            return int(m['peak']<=72. and lo>=uv and hi<=47. and line<36.
                         and outcome['track'] and RMS<=PART.heat)
        row.update(code=code,peak=m['peak'],lo=lo,hi=hi,largest=line,amp_RMS=RMS,
                   watts=power,ok=passed(40.),early_uv=passed(40.4),**outcome)
        return row
    if mode=='fault':
        if key=='slow':wire=replace(wire,latency=3.e-6)
        if key=='fast':wire=replace(wire,latency=1.6e-6)
        if key=='uv_late':wire=replace(wire,low=39.6)
        if key in ('none','voltage'):wire=replace(wire,alarm=0)
        if key=='none':wire=replace(wire,low=0.,high=100.)
    else:
        wire=d.c.config(wire,start,mode,key)
    extra,_=d.c.assess(idx,key,wire,x,z,target,mesh,mode)
    row.update(extra)
    # A broken cable has no local clamp claim. Report only the local isolation test.
    ok=int(extra['removed'] and not extra['early'] and not extra['violation']
           and not extra['excess'] and abs(extra['cut_A'])<=100.)
    row.update(ok=ok,detector=wire.alarm,uv=wire.low,delay=wire.latency*1.e6)
    return row


def one(args):
    return case(*args)


def run(record=False,workers=1):
    check(1<=workers<=4,'workers')
    with (EVIDENCE/'rush.json').open() as fp:
        best=json.load(fp)['results']['winner']
    check(best==dict(name='ser',speed=8,setting=40.),'selection changed')
    tool=r.library()
    r.connect()
    work=list(enumerate(runs()))
    with p.j.extended(),get_context('fork').Pool(workers) as pool:
        result=[]
        for k,u in enumerate(pool.imap(one,work),1):
            result.append(u)
            if k%50==0:print(k,len(work),flush=True)
    normal=[u for u in result if u['mode']=='normal']
    events=[u for u in result if u['mode']!='normal']
    files=p.cc.write('inlet',[('motion',normal,True),
                ('events',d.l.h.land.columns(events),True)],record)
    receipt('inlet',INPUTS,dict(build=tool,cases=len(work)),record,files)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--record',action='store_true')
    cli.add_argument('--workers',type=int,default=1)
    run(**vars(cli.parse_args()))
