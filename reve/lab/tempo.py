"""Check the same winding, firmware and instrument set with and without pulse steering."""
import argparse
from dataclasses import replace
from multiprocessing import get_context
from . import slewed as s
from .slewed import p,np,Load,j,c,check,DT,cc,receipt
from . import slot_order as sr

INPUTS=[*s.INPUTS,s.__file__,__file__,*sr.INPUTS,sr.__file__,sr.EVIDENCE/'periodic.json',
        sr.EVIDENCE/'slip_clock-cases.csv']
DRIVE=None
TIMED=None
SET=None
ENC=None
SETTINGS=[('identical',0,0,0,0),('ceiling',0,0,1,0),('long',8,0,1,0),
          ('short',-8,0,1,0),('alternating',8,1,1,0),('opposite',-8,1,1,-100),
          ('compensate',-3,0,1,-100),('sustained',-6,0,1,-200)]
NAMES=['peak','torque','q','rms','active','clipping','winding']


def loads():
    for i in range(10300,10308):
        for key in ('H','M83','D50','D63'):
            standard=Load(motor=key,stage='G',clean=False,gear=8,velocity=24.,span=100.,
                  plateau=.025,early=.008,hold=.012,down=.012,end=.01,slew=0.)
            for j0 in ('return','thin','sag','stationary'):
                z=replace(standard,**dict(return_={},thin=dict(factor_L=.55,factor_K=.90,
                   factor_R=1.3),sag=dict(factor_K=1.1,sag=8.4,factor_L=1.2),stationary=dict(
                   factor_L=.55,velocity=0.))['return_' if j0=='return' else j0])
                yield i,j0,z


def rms(x):return np.sqrt(np.mean(x*x))


def one(group):
    index,case,z=group
    with j.extended():
        x=p.configuration(ENC,'confirmation',index,z)
        parts,inputs=p.command(z)
        start,finish=parts['push']
        n=len(inputs)
        check(n%20==0,'whole ms')
        fault,ref=p.evaluate(DRIVE,x,z,inputs)
        out=[]
        for mode,num,wave,guard,ppm in SETTINGS:
            check(not SET(num,wave,guard,ppm),'invalid comparison')
            ts=s.pattern(n,num,wave,ppm)
            frames=inputs if mode in ('identical','ceiling')else s.stretch(inputs,z,ts)
            code,v=s.evaluate(TIMED,x,z,frames,ts)
            nn=len(v['q'])
            k=min(len(ref['q']),nn)
            aliases=[name for name in c.TRACE if name.startswith('slot')]
            triggered=sum(int(np.count_nonzero(ref[a][:k]!=v[a][:k]))for a in aliases)
            torque=v['torque'][:k]-ref['torque'][:k]
            current=v['q'][:k]-ref['q'][:k]
            normal=nn==n
            tail=slice(start+100,finish)
            obs={name:''for name in NAMES}
            if normal:
                obs.update(peak=np.max(v['peak']),torque=np.mean(v['torque'][tail]),
                     q=np.mean(v['q'][tail]),rms=rms(v['q'][tail]-z.call),
                     active=np.max(abs(v['u'][tail])),clipping=np.sum(v['limited']),
                     winding=np.dot(ts,v['dissipated_W']))
            if mode=='identical':
                check(len(ref['q'])==nn and fault==code and triggered==0 and
                      max(abs(current))<1.e-7,('clock mirror',group,k,triggered))
            out.append(dict(index=index,motor=z.motor,case=case,mode=mode,slots=num,
                 alternating=wave,guard=guard,ppm=ppm,ticks=nn,code=code,common=k,different=triggered,
                 peak_change=max(v['peak'][:k])-max(ref['peak'][:k]),
                 matched_q=rms(current),max_q=max(abs(current)),
                 matched_Nm=rms(torque),max_Nm=max(abs(torque)),
                 within=int(normal and np.max(v['peak'])<=72.),
                 first72=next((q for q,w in enumerate(v['peak'])if w>72.),-1),
                 charge_J=np.max(abs(v['balance'])),**obs))
        return out


def schedule():
    # A shorter middle pulse can advance the current and all following
    # deadlines. Use it in *every* frame as an upper bound on time pressure.
    # The actual
    # minimum select is 2272. Use 2200 (180 clocks earlier than nominal).
    b=sr.c
    base=b.settings('table','report_clock')
    for slot in [0,1,2]:
        for extra in (0,8,16,24,32,48,64,96):
            link=b.PATHS[1]
            for factor in (1.,1.2):
                vary=((0,2),(0,1),(0,1))
                zero,_=b.step(b.CORE,*base,0,0,link,factor,vary=vary,floor=True)
                nominal,stable=b.step(b.CORE,*base,0,0,link,factor,vary=vary)
                check(stable and link.clocks==2380,'room')
                carry=0
                locked=False
                for repeat in range(10):
                    balance=carry
                    gate=[];send=[];total=0
                    for y in zero:
                        k=y['slot']
                        own=y['work']
                        busy=max(0,own+carry-(8000+2380-y['publish']))
                        budget=int(np.ceil(factor*extra))
                        advance=16*int(k==slot)
                        cost=busy+advance+budget
                        gate.append(y['control']-cost)
                        send.append(y['publish']-cost-180)
                        total+=own+budget
                        carry=max(0,2200-send[-1])
                    if balance==carry:locked=True;break
                if extra==0 and slot==1:
                    check(locked and min(gate)>=0 and min(send)>=0 and
                          min(gate)<=min(q['control']for q in nominal),'timer charge')
                yield dict(slot=slot,extra=extra,stretch=factor,locked=int(locked),
                       control=min(gate),earliest=min(send),work=total,
                       fits=int(locked and min(gate+send)>=0 and total<=23984*(.8 if factor==1 else 1)))


def run(workers=1,record=False,quick=False):
    global DRIVE,ENC,TIMED,SET
    check(1<=workers<=4,'workers')
    DRIVE,ENC,d0=p.library()
    TIMED,SET,d1=s.library()
    if quick:
        check(not record,'quick mode')
        print(list(schedule())[16:20])
        for test in list(loads())[:7]:print(one(test)[0],flush=True)
        return
    data=[]
    with get_context('fork').Pool(workers) as pool:
        for i,x in enumerate(pool.imap(one,loads())):
            data+=x
            if i%16==0:print(i,x[-1]['code'],x[-1]['max_q'],flush=True)
    files=cc.write('tempo',[('windings',data,False),('clocks',list(schedule()),False)],record)
    receipt('tempo',INPUTS,dict(original=d0,instrument=d1,settings=SETTINGS,trials=len(data)),
            record,files)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--record',action='store_true')
    cli.add_argument('--quick',action='store_true')
    cli.add_argument('--workers',type=int,default=1)
    run(**vars(cli.parse_args()))
