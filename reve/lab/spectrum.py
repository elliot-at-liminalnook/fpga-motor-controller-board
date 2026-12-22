"""Assess capacitor current from the implemented pulses with frequency-specific ratings."""
import argparse
import csv
from dataclasses import replace
from itertools import product
import ctypes as ct
from . import weight as w
from .weight import a,r,d,p,t,f,np,DT,receipt,check,EVIDENCE,PART
from .records import ROOT,OUT,digest

OBSERVER='reve/lab/spectrum.hpp'
INPUTS=[*w.INPUTS,w.__file__,__file__,OBSERVER,'docs/rev-e/REPLACEMENT-TEST.md',
        'reve/reference/replacement.tsv',EVIDENCE/'replacement-sources.json',EVIDENCE/'reserve.json',
        EVIDENCE/'weight.json',EVIDENCE/'shock-sources.json']
LIMITS=np.array([0,100,200,300,500,1000,2000,3000,5000,10000,15000,20000,30000,40000,50000,100000,500000])
FACTORS=np.array([.15,.15,.25,.25,.30,.45,.50,.60,.65,.75,.8,.85,.85,.85,.9,1.,1.])
CASES=(('H',8,0.),('H',8,d.b.z.MOTION),('H',12,0.),('H',12,d.b.z.MOTION),
       ('M83',8,24.),('M83',8,-24.))
PRESETS=('old','ZL4','ZU2','ZU3','ZU4','ZU5','ZU6')
RAW=None
ROUTE=0.008


def library():
    orig=t.library()
    src=OUT/'feed'
    dst=OUT/'spectrum'
    dst.mkdir(exist_ok=True)
    outputs={}
    for name in ('terminal.hpp','terminal.cpp','carrier.h','trade.cpp','blend.hpp','bench.hpp'):
        file=dst/name
        text=(src/name).read_text()
        if name=='terminal.hpp':
            text=f.a.changed(text,('"../../lab/feed.hpp"','"observer.hpp"'))
        file.write_text(text)
        outputs[name]=digest(file)
    item=dst/'observer.hpp'
    anchor='double ripple=i-load-c.aux;'
    item.write_text('#include "../../lab/spectrum.hpp"\n'+f.a.changed((ROOT/f.HEADER).read_text(),
                  (anchor,anchor+'\n            spectrum::probe.collect(t,dt,ripple);')))
    outputs[item.name]=digest(item)
    _,program=r.build('spectrum',[dst/'trade.cpp'],shared=True)
    return dict(prior=orig,program=program,instrument=outputs)


def connect():
    global RAW
    r.connect()
    path=OUT/'bin/spectrum.so'
    lib=ct.CDLL(str(path))
    t.ENTER=lib.try_fraction
    t.ENTER.argtypes=[ct.c_float]
    t.ENTER.restype=None
    f.BRANCH=p.connect(path)
    for label,attr in [('feed_start','START'),('feed_end','END')]:
        call=getattr(lib,label)
        call.argtypes=getattr(f,attr).argtypes
        call.restype=ct.c_int
        setattr(f,attr,call)
    RAW=lib.sample_amp
    RAW.argtypes=[ct.c_void_p,ct.c_int,ct.c_int]
    RAW.restype=None


def capture(wire,x,z,matrix,rate):
    check(rate%20000==0 and rate>=200000,'sample rate')
    bins=np.zeros((len(matrix),rate//20000),dtype='f8')
    RAW(bins.ctypes.data,bins.size,rate)
    try:code,s,log,m,_=f.evaluate(wire,x,z,matrix)
    finally:RAW(None,0,0)
    complete=len(log['cap'])
    charge=np.diff(np.r_[wire.volts,log['cap']])*wire.cap*rate
    err=np.max(abs(bins[:complete].sum(1)-charge))/rate if complete else 0.
    check(err<5.e-11,('charge discrepancy',err))
    return code,s,log,m,bins[:complete],err


def bands(data,moment,rate):
    """Discrete Fourier series over complete duty. Attribute remaining variance at unity."""
    x=data.reshape(-1)
    F=np.fft.rfft(x)/len(x)
    power=(F.real**2+F.imag**2)*2
    power[0]*=.5
    if len(x)%2==0:power[-1]*=.5
    bin_power=np.mean(x*x)
    remainder=moment-bin_power
    check(abs(power.sum()-bin_power)<1.e-8 and remainder>=-1.e-7,'energy bins')
    remainder=max(0.,remainder)
    ends=np.ceil(LIMITS*len(x)/rate).astype(int)
    pieces=np.array([power[k:h].sum() for k,h in zip(ends,[*ends[1:],len(power)],strict=True)])
    check(abs(pieces.sum()+remainder-moment)<1.e-6,'frequency groups')
    equivalent=np.sum(pieces/FACTORS**2)+remainder
    return dict(ripple=np.sqrt(moment),flat=np.sqrt(moment)/.9,corrected=np.sqrt(equivalent),
            extra_A=np.sqrt(remainder),slow_A=np.sqrt(pieces[0]),DC_A=F[0].real,
            mid_A=np.sqrt(pieces[1:14].sum()),carrier_A=np.sqrt(pieces[14]),
            fast_A=np.sqrt(pieces[15:].sum()+remainder)),pieces


def equipment(name,line,corner,gear,degree=1.,factor=1.,over=0.):
    count=int(name[-1]) if name!='old' else 4
    wire=PART.profile(line,corner,gear,count)
    new=name.startswith('ZU')
    cap=150.e-6*.8*count if new else wire.cap
    esr=.001+.010/count if new else wire.esr
    return replace(wire,cap=cap*degree,R=wire.R+(ROUTE if name!='old' else 0.)+over,
                   esr=.001+(esr-.001)*factor,alarm=0,low=12.,high=64.)


def amplitude(samples,velocity,gear,pairs,multiplier=1.):
    """Rotor velocity is angular, in rad/s. No further 2π."""
    phase=np.arange(len(samples))*(DT*velocity*gear*pairs*6.*multiplier)
    if not velocity:return 0.
    basis=np.column_stack((np.ones(len(phase)),np.cos(phase),np.sin(phase)))
    return 100.*np.linalg.norm(np.linalg.lstsq(basis,samples,rcond=None)[0][1:])/abs(samples.mean())


def duty(device,j,label,stage,rate=600000,variation='low',corner='typ',refine=1):
    motor,gear,velocity=CASES[j]
    mode=25 if motor=='M83' else -2
    lot='selection' if stage=='choose' else 'confirmation'
    line='short' if mode==25 else 'base'
    x,z,matrix,steps=f.prepare(lot,device,motor,gear,velocity,hold=.54,
             plateau=.24,down=.03,end=1.23,call=49.9 if mode==25 else 60.)
    start,end=steps['push']
    matrix[steps['release'][0]:,3]=240./gear
    program=t.program(mode,z)
    target=r.apply(matrix,8)
    degree,factor,over={'low':(1.,1.,0.),'high':(1.5,1.,0.),'aged':(.7,2.,0.),
                       'interface':(1.,1.,.004),'cold':(.7,30.,0.)}[variation]
    wire=replace(equipment(label,line,corner,gear,degree,factor,over),refine=refine)
    code,s,h,m,raw,err=capture(wire,x,program,target,rate)
    begin=start-10000
    stop=len(matrix)
    check(stop-begin==40000,'2s')
    row=dict(stage=stage,device=device,case=j,motor=motor,gear=gear,speed=velocity,mode=mode,
          bank=label,count=4 if label=='old' else int(label[-1]),corner=corner,
          variation=variation,rate=rate,refine=refine,cap=wire.cap,L=wire.L,R=wire.R,esr=wire.esr,
          code=code,seconds=m['elapsed'],charge_C=err,energy_W=m['error'],peak=m['peak'],low=m['minimum'],
          high=m['maximum'],line=max(m['draw'],-m['reverse']),age_scope=int(variation=='cold'),
          speed_ok=int(x.d.accepted and abs(velocity)<=d.l.limit(x,z,40.)/gear),normal=0)
    if code:return row,[]
    tag={k:row[k]for k in ('stage','device','case','bank','variation','rate','refine')}
    bed=slice(begin,stop)
    boost=slice(start+100,end)
    part=h['ripple2']
    moment=np.mean(part[bed])/DT
    result,groups=bands(raw[bed],moment,rate)
    quarter=np.mean(part[boost])/DT
    count=row['count']
    limit=5.2 if label.startswith('ZU') else 5.
    score=result['corrected'] if label.startswith('ZU') else result['flat']
    # H is the synthetic matched-effort test. Check actual torque variation
    # separately for M83 and do not give its dither a constant-q error.
    tload=s['torque'][boost]
    mean=tload.mean()
    percent=amplitude(tload,z.velocity,z.gear,x.d.plant.machine.pairs)
    wrong=amplitude(tload,z.velocity,z.gear,x.d.plant.machine.pairs,2*np.pi)
    track=np.sqrt(np.mean((s['q'][boost]-target[boost,3])**2))
    accepted=abs(mean/(x.d.m.K*target[start+100,3])-1.)<.1 and percent<7.5
    row.update(**result,boost_A=np.sqrt(quarter),max_part=1.25*score/count,
              use=1.25*score/count/limit,simple_use=1.25*result['flat']/count/limit,
              hot_use=1.25*score/count/3.6 if label.startswith('ZU') else '',
              line_rms=np.sqrt(h['line2'][bed].sum()*.5),
              peak_line_rms=np.sqrt(h['line2'][boost].mean()/DT),
              rms_q=track,tq_Nm=mean,motor_variation=percent,rejected_hz_fit=wrong,push_ok=int(accepted),
              inlet_W=np.mean(h['line2'][bed])/DT*wire.R,
              inlet_pair_W=np.mean(h['line2'][bed])/DT*(wire.R-PART.profile(line,corner,gear).R),
              bank_W=wire.esr*moment,base_V=h['cap'][begin-1],end_V=h['cap'][-1],
              energy_cap_J=.5*wire.cap*h['cap'][-1]**2)
    row['normal']=int(accepted and row['low']>=40.4 and row['high']<=47. and row['peak']<=72.
                      and row['line']<35.48 and row['peak_line_rms']<=30.)
    return row,[dict(tag,hz=f,rms2_A2=u,correction=v)for f,u,v in zip(LIMITS,groups,FACTORS,strict=True)]


def options():
    for j,label,device in product(range(len(CASES)),PRESETS,range(11400,11403)):
        yield device,j,label,'choose'
    for case in (1,4):
        for rate in (600000,1200000,2400000):
            yield 11403,case,'ZU5','numerics',rate
        yield 11403,case,'ZU5','numerics',600000,'low','typ',4


def job(args):
    row,spectral=duty(*args)
    return [row],spectral


def run(record=False,workers=1):
    tool=library()
    connect()
    result,curves=a.collect(list(options()),job,workers)
    counts={}
    for j in range(len(CASES)):
        found=[]
        for bank in PRESETS[2:]:
            rows=[r0 for r0 in result if r0['stage']=='choose' and r0['bank']==bank and r0['case']==j]
            check(len(rows)==3,'assemblies')
            if all(not z['code'] and z['use']<=1 for z in rows):found.append(int(bank[-1]))
        counts[str(j)]=min(found)if found else None
    files=p.cc.write('spectrum',[('duty',d.l.h.land.columns(result),False),('bands',curves,True)],record)
    receipt('spectrum',INPUTS,dict(build=tool,cases=len(result),counts=counts),record,files)
    print(counts)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--record',action='store_true')
    cli.add_argument('--workers',type=int,default=1)
    run(**vars(cli.parse_args()))
