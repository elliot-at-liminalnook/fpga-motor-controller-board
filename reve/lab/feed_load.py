"""Supply current, available voltage and capacitor ripple at commanded loads."""
import argparse
import csv
from itertools import product
from multiprocessing import get_context
from . import feed as f
from .feed import a,h,p,Wire,EVIDENCE,ROOT,check,receipt,replace,DT,np
from ..controller import rotor_room as plan

CATALOG='revc/reference/capacitors.csv'
INPUTS=[*f.INPUTS,f.__file__,CATALOG,__file__]
LINES={'near':(.1,8.),'base':(.5,20.),'remote':(2.,40.),'thick':(2.,12.),
            'short':(.03,5.),'bus':(.5,7.)}
MOTORS=('H','M83')
BANKS=(3,5,8)
NUMBERS=range(10010,10014)
SPEEDS=(0.,12.,24.)


def circuit(line,count=5,**kw):
    with (ROOT/CATALOG).open() as csvfile:
        spec=next(r for r in csv.DictReader(csvfile) if r['code']=='ZS')
    check(spec['part']=='EEH-ZS1J151V' and count>=1 and float(spec['ripple_A'])==3.5
          and float(spec['rate_factor_at_60k'])==.9,'reference bank')
    L,R=LINES[line]
    uF=float(spec['uF'])*float(spec['min_fraction'])*count
    resistance=float(spec['spec_mohm'])/count+1. # common mounting resistance, mOhm
    return replace(Wire(L=L*1.e-6,R=R*.001,cap=uF*1.e-6,esr=resistance*.001),**kw)


def limit(x,z,low):
    w=p.c.learn.winding(z.motor)
    opts=plan.Rating(low,60.*8./z.gear,1.30*w.R+h.f.WIRING+h.HOT[z.stage],
                w.Lq*1.15,.50,.05)
    return plan.cap(x.d.m,opts,'mapped')


def sweeps():
    for i,motor,gear,speed,line,count in product(NUMBERS,MOTORS,(8,12),SPEEDS,LINES,BANKS):
        if i>=10012 and line not in ('base','remote'):continue
        if i>=10012 and count!=5:continue
        yield i,motor,gear,speed,line,count,1
    for motor,speed,line in product(MOTORS,(0.,24.),('near','remote','base')):
        yield NUMBERS[0],motor,8,speed,line,5,4


def examine(job):
    index,(i,motor,gear,speed,line,count,refine)=job
    settings=(motor,gear,speed)
    x,z,matrix,parts=f.prepare('selection',i,*settings)
    wire=circuit(line,count,low=15.,high=60.,alarm=0,refine=refine)
    # Run the normal waveform first. A protective policy must be compared
    # with the whole trajectory it would have refused.
    code,w,t,m,_=f.evaluate(wire,x,z,matrix)
    reference=int(line=='base'and count==5 and refine==1)
    if reference:
        prior,old=p.evaluate(f.BASE,x,z,matrix)
        new,off,*_=f.evaluate(Wire(L=0.),x,z,matrix)
        check(prior==new and all(np.array_equal(old[k],off[k])for k in old),'fixture changed')
    supported=not code and m['peak']<=72.
    n=len(w['q'])
    items=[]
    for section,(u,v) in parts.items():
        if v>n:continue
        sel=slice(u+40,v)
        goal=matrix[sel,3][0]
        value=w['q'][sel]
        err=np.sqrt(np.mean((value-goal)**2))
        supported=supported and err<=max(1.,.1*abs(goal))
        bank=np.sqrt(np.mean(t['ripple2'][sel])/DT)
        def rms(k):return np.sqrt(np.mean(t[k][sel])/DT)
        def mean(k):return np.mean(t[k][sel])/DT
        wirepower=wire.R*mean('line2')
        ripplepower=wire.esr*mean('ripple2')
        items.append(dict(id=index,part=section,ticks=v-u-40,goal=goal,actual=np.mean(value),
             phase_peak=max(w['peak'][sel]),tracking=err,clip=sum(w['limited'][sel]),
             supply_W=mean('source'),load_W=np.mean(w['net_W'][sel]),
             feed_W=wirepower,bank_W=ripplepower,terminal=np.mean(t['terminal'][sel]),
             supply_A=mean('source')/wire.volts,line_rms=rms('line2'),cap_rms=bank,
             bridge_rms=rms('bridge2'),forward=max(t['forward'][sel]),reverse=min(t['reverse'][sel]),
             low=min(t['low'][sel]),high=max(t['high'][sel]),split_A=bank/count,
             bench_count=int(np.ceil(bank/3.15)),heavy_count=int(np.ceil(1.25*bank/3.15))))
    peak=max(m['draw'],-m['reverse'])
    within=limit(x,z,40.)>=abs(speed*gear)
    summary=dict(id=index,device=i,motor=motor,gear=gear,speed=speed,line=line,count=count,
          refine=refine,matched=reference,ok=int(supported),within=int(within),ticks=n,stop=code,
          uv40=int(m['minimum']<40.),trip45=int(peak>=45.),util=peak,**m)
    if items:
        summary.update(busiest=max(r['cap_rms'] for r in items),largest=max(r['tracking']for r in items))
    return summary,items


def run(record=False,workers=1):
    check(1<=workers<=4,'workers')
    built=f.library()
    f.connect()
    work=list(enumerate(sweeps()))
    main=[];parts=[]
    with p.j.extended(),get_context('fork').Pool(workers)as pool:
        for j,(unit,snapshot)in enumerate(pool.imap(examine,work),1):
            main.append(unit);parts.extend(snapshot)
            if j%60==0:print(j,len(work),flush=True)
    files=p.cc.write('feed',[('test',h.land.columns(main),True),
                              ('sections',parts,True)],record)
    receipt('feed',INPUTS,dict(compiler=built,units=len(main),sections=len(parts),
             comparisons=sum(r['matched']for r in main)),record,files)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--workers',type=int,default=1)
    cli.add_argument('--record',action='store_true')
    run(**vars(cli.parse_args()))
