"""Select a bounded, static power and torque correction for one moving load."""
import argparse
import ctypes as ct
from . import beat as a
from .beat import r,d,p,f,np,replace,product,DT,receipt,check,EVIDENCE,PART
from .records import ROOT,OUT,digest

HEADER='reve/controller/tame.h'
DRIVER='reve/lab/prepared_driver.hpp'
INPUTS=[*a.INPUTS,a.__file__,__file__,HEADER,DRIVER,'docs/rev-e/TRADE-TEST.md',EVIDENCE/'beat.json']
ENTER=None
CUSTOM="""
#include "../../controller/tame.h"
static thread_local float share;
extern "C" void try_fraction(float request) {
    share=request;
}
"""
BIND="""
        if(share>=0.f) {
            float turn=192.f*50.e-6f*plan.p.cycle.tracker.pairs;
            EPlan original=plan;
            need(et_blend(&plan,turn,45.f,share),"blend profile");
            for(int i=0;i<=EP_LUT;++i) {
                auto &a=original.shape[i];
                auto &b=plan.shape[i];
                if(share==0.f)need(a.goal==b.goal,"inverse changed");
                a.goal=b.goal;
            }
            need(!std::memcmp(&original,&plan,sizeof(plan)),"out of scope");
        }
"""
SHARE=(-2,-1,0,25,50,75,100)
SPEEDS=(20.,23.,24.,25.,27.)
AMPS=(40.,49.9)
SELECTION=tuple(product(a.DEVICES[1:],SPEEDS,AMPS))


def library():
    tool=r.library()
    folder=OUT/'feed'
    file=folder/'trade.cpp'
    path=ROOT/DRIVER
    anchor='need(ep_plan(&plan,policy,mix),"invalid profile");'
    modified=f.a.changed(path.read_text(),
             ('#include "short_case.h"','#include "../../lab/short_case.h"\n'+CUSTOM),
             (anchor,anchor+BIND))
    dest=folder/'blend.hpp'
    dest.write_text(modified)
    file.write_text(f.a.changed((folder/'slots.cpp').read_text(),
               ('"../../lab/prepared_driver.hpp"','"blend.hpp"')))
    _,meta=r.build('trade',[file],shared=True)
    return dict(parent=tool,binary=meta,generated=digest(file),prepared=digest(dest))


def connect():
    global ENTER
    r.connect()
    path=OUT/'bin/trade.so'
    fn=ct.CDLL(str(path))
    ENTER=fn.try_fraction
    ENTER.argtypes=[ct.c_float]
    ENTER.restype=None
    f.BRANCH=p.connect(path)
    start,end=fn.feed_start,fn.feed_end
    start.argtypes=f.START.argtypes
    end.argtypes=f.END.argtypes
    start.restype=end.restype=ct.c_int
    f.START,f.END=start,end


def program(mode,z):
    check(mode in SHARE,'policy')
    ENTER(mode*.01)
    return replace(z,shape=1 if mode==-2 else 7)


def motion(i,lot,speed,amps,line,corner,slope,modes,scale=1.,count=4):
    x,z,cmd,parts=f.prepare(lot,i,'M83',8,speed,call=amps)
    cable=PART.profile(line,corner,z.gear,count)
    cable=replace(cable,cap=cable.cap*scale,alarm=0,low=12.,high=64.)
    base=d.l.limit(x,z,40.)/z.gear
    frequency=z.velocity*z.gear*x.d.plant.machine.pairs*6./(2.*np.pi)
    target=r.apply(cmd,slope)
    data=[]
    for mode in modes:
        law=program(mode,z)
        code,w,t,m,_=f.evaluate(cable,x,law,target)
        row=dict(device=i,lot=lot,speed=speed,amps=amps,mode=mode,line=line,corner=corner,
                 count=count,cap=cable.cap,scale=scale,slope=slope,K=x.d.m.K,permitted=int(
                   x.d.accepted and abs(speed)<=base),limit_speed=base,code=code,peak=m['peak'],
                 low=m['minimum'],high=m['maximum'],cable=max(m['draw'],-m['reverse']),
                 cut=m['elapsed'],error=m['error'],line_J=m['wire'],bank_J=m['resist'])
        if not code:
            for k,unit in [('push','drive'),('brake','return')]:
                a0,stop=parts[k]
                start=a0+100
                window=slice(start,stop)
                xq=w['q'][window]
                tq=w['torque'][window]
                mean=np.mean(tq)
                phase=(np.arange(len(tq))*DT*2*np.pi)*frequency
                design=np.column_stack((np.ones(len(tq)),np.cos(phase),np.sin(phase)))
                amps6=np.linalg.lstsq(design,np.column_stack((
                    tq,t['line'][window],xq)),rcond=None)[0][1:]
                ripple,lead,rotor=np.linalg.norm(amps6,axis=0)
                vals=dict(torque=mean,torque6=ripple,percent=100.*ripple/abs(mean),
                   variation=np.std(tq),test=max(abs(tq-mean)),q=np.mean(xq),
                   q6=rotor,line6=lead,rms=np.sqrt(np.mean(t['line2'][window])/DT),
                   load=np.mean(t['source'][window])/DT,
                   losses=np.mean(w['dissipated_W'][window]),
                   cap_rms=np.sqrt(np.mean(t['ripple2'][window])/DT),
                   limited=sum(w['limited'][window]),crest=max(max(t['forward'][window]),
                                                              -min(t['reverse'][window])))
                row.update({unit+'_'+k:v for k,v in vals.items()})
        data.append(row)
    # Assess against the actual torque with no modulation, not K times current.
    check(data[0]['mode']==-2,'baseline required')
    for y in data:
        y.update(power_ok=0,combined=0)
        if y['code'] or data[0]['code']:continue
        diff=100.*(y['drive_torque']/data[0]['drive_torque']-1.)
        inside=(max(y['drive_rms'],y['return_rms'])<=30. and y['low']>=40.4
            and y['high']<=47. and y['cable']<36. and y['peak']<=72.)
        ok=inside and abs(diff)<=2. and y['drive_percent']<7.5
        y.update(mean_change=diff,power_ok=int(inside),combined=int(ok))
    return data


def selection(job):
    return motion(job[0],'selection',job[1],job[2],'short','hot',8,SHARE),[]


def judge(data):
    cards=[]
    for tag,g in p.cc.group(data,['mode']):
        good=[v for v in g if not v['code']]
        cards.append(dict(**tag,trials=len(g),measured=len(good),allowed=sum(v['permitted']for v in g),
                   ordinary=sum(v['power_ok']for v in g),both=sum(v['combined']for v in g),
                   **{k:max(v[k]for v in good)for k in ('cable','peak','drive_percent','return_percent',
                         'drive_crest','return_crest','drive_variation','return_variation')}))
    best=min((v['mode']for v in cards if v['mode']>=0 and v['trials']==v['both']),default=None)
    return cards,best


def run(record=False,workers=1):
    tool=library()
    connect()
    data,_=a.collect(SELECTION,selection,workers)
    cards,choice=judge(data)
    print(cards,choice)
    files=p.cc.write('trade',[('runs',d.l.h.land.columns(data),True),('cards',cards,False)],record)
    receipt('trade',INPUTS,dict(build=tool,runs=len(data),eligible=choice),record,files)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--record',action='store_true')
    cli.add_argument('--workers',type=int,default=1)
    run(**vars(cli.parse_args()))
