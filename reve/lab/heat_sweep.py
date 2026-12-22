"""Compare waveform-based bridge heating at real duty, fixed voltage and a held temperature."""
from dataclasses import replace
from itertools import product
from multiprocessing import get_context
import argparse
import csv
import gzip
import json
import numpy as np
import scipy

from . import flux_loss as f,land_trials as land,push_trials as push
from .flux_loss import m,T,DT,EVIDENCE,check,line

p=m.p
l=m.l
INPUTS=[*f.INPUTS,f.__file__,__file__,land.__file__,land.FIRST,push.__file__,
        EVIDENCE/'push.json',EVIDENCE/'push-segments.csv.gz','docs/rev-e/HOT-TEST.md']
HOT={'S':.007,'I':.0067425,'G':.0017}
RATES='SIG'
TOOLS=CURVES=MOVE=PRIOR=None
KEYS=('peak_A','clipped','mean_A','torque_Nm','rail_J','regen_J','winding_J','shaft_J')


def rated(z):
    return p.c.learn.winding(z.motor).R


def explicit(z):
    stage=z.stage
    switch=f.STAGE[stage]
    cold=switch.sw['R_mohm']*.001
    hot=HOT[stage]
    check(switch.part==p.c.learn.STAGES[stage].name and hot>=cold,'device')
    return replace(z,contact=f.WIRING+cold,factor_R=z.factor_R+(hot-cold)/rated(z))


def catalog():
    # Unchanged historical inputs, including 54 original cases.
    for k,(lot,i,title,z) in enumerate(push.grid()):
        if title=='original':yield lot,i,'replay',z,k
    for i in range(9750,9754):
        for stage,v,ratio in product(RATES,(0.,12.,24.),(8,12)):
            z=p.Load(velocity=v,stage=stage,gear=ratio,factor_L=.55,plateau=.24)
            yield 'confirmation',i,'paths',z,-1
            if v==0. and i==9750:yield 'confirmation',i,'long',replace(z,plateau=2.),-1
            if stage=='G' and v==0.:
                yield 'confirmation',i,'warm',replace(z,factor_R=1.3,factor_K=.9),-1
    for i in range(9770,9773):
        for stage,v,motor in product(RATES,(0.,24.),('M83','D50','D63')):
            z=p.Load(velocity=v,stage=stage,motor=motor,clean=False,span=100.)
            for name,r in [('rated',z),('weak',replace(z,factor_L=.55,factor_R=1.3,factor_K=.9))]:
                yield 'confirmation',i,name,r,-1
    for i in range(9780,9783):
        for stage,motor,gear in product(RATES,('M83','D63','D50'),(6,12,16)):
            yield 'confirmation',i,'foot',p.Load(motor=motor,stage=stage,gear=gear),-1


def coarse(z,goal,raw):
    # Constant sinusoidal amplitude and 50% duty. The same approximation
    # for stationary and moving trials deliberately omits rotor angle.
    reference=f.stage.losses(f.STAGE[z.stage],z.bus,f.RATE,abs(goal))
    out=dict(sine_W=reference['bridge_W'],sine_aux_W=reference['gate_W'])
    if z.stage=='G':
        phase=abs(goal)*np.cos(np.arange(1440)[:,None]*np.pi/720.-np.arange(3)*np.pi*2/3)
        # Prior calculation used one signed current at both changes.
        v=f.line.hm.Axis(raw).at(phase)
        box=sum(.5*(v['lo_'+k+'_W']+v['hi_'+k+'_W'])+v[k+'_uJ']*1.e-6/T for k in f.GROUP)
        out['angle_mean_W']=np.mean(np.sum(box+line.hm.IDLE,axis=1))
    return out


def typed():
    return [{k:float(v) if k in f.line.hm.FIELDS or k in ('rail','current') else v
            for k,v in a.items()} for a in f.grid()]


def capacity(q,z):
    duty=(q['down_at']-q['up_at'])/T
    off=q['up_at'][1:]+T-q['low_start'][:-1]
    sheet=dict(duty_hi=np.max(duty),duty_lo=np.min(duty))
    if z.stage=='S':
        sheet.update(pump_mA=f.stage.drive(f.STAGE['S'],z.bus,f.RATE)[1])
    else:
        # Charge before the next opportunity, associating the actual
        # high dwell with its subsequent fully-on low dwell.
        for key,heavy in [('typ',False),('high',True)]:
            sw=f.STAGE[z.stage]
            budget=f.stage.budget(sw,f.RATE,duty=.5,max_leak=heavy)
            bias=(9.85 if heavy else .67) if sw.drivers else (4.50 if heavy else .23)
            needed=budget['nC']+bias*1.e6*T*(duty[:-1]-.5)
            sheet[key+'_nF']=np.max(needed)/.7
            sheet[key+'_mA']=1.e-6*np.max(needed/off)
    return sheet


def observe(q,z,x,curve):
    h=p.sc.t.power(z.stage,x.lot,x.index)
    # S and I use only the charge screen. G has the additional fixed
    # timing edge study, with a current domain constraint.
    use=z.stage=='G' and (np.max(q['max_A'])<=72.)
    bridge=curve[0].calc(q) if use else f.simple(q,z.stage,z.bus,h.ramp)
    return bridge,curve if use else None,h


def compact(id,z,x,r,w,q,parts,old=False):
    n=len(w['q'])
    bridge,enable,profile=observe(q,z,x,CURVES)
    t=bridge.high+bridge.low+bridge.drive
    check(np.min(t)>0.,'negative bridge loss')
    group=np.mean(t.sum(axis=1).reshape(n,3),axis=1)
    square=w['rms_sum']
    heat=square*r*rated(z)
    # Remove the series term wholly for historical pulses. For fresh
    # estimates remove switch on-resistance only. Add switch heat once.
    proxy=z.contact if old else HOT[z.stage]
    net=w['net_W']-square*proxy+group
    if old:net=net+square*f.WIRING
    drive=(f.SENSE+f.TRACE)*square+group
    residual=net-w['shaft_W']-w['field_W']-heat-drive-f.LEAD*square
    check(np.max(abs(residual))<1.e-5,'inverter + winding conservation')
    sections=[]
    for part,(a,b,goal) in parts.items():
        if a>=b:continue
        sample=f.cut(q,a,b)
        result=f.summary(sample,z,profile,enable)
        summary=result['circuit_W' if enable else 'base_W']
        check(abs(np.mean(group[a:b])-summary)<1.e-9,'segment loss')
        avg=lambda y:np.mean(y[a:b])
        row=dict(id=id,part=part,tick=a,count=b-a,request=goal,
              q_A=avg(w['q']),peak_A=np.max(w['peak'][a:b]),torque_Nm=avg(w['torque']),
              output_Nm=avg(w['torque'])*z.gear*.9 if part!='landing' else '',
              demand_A=avg(w['command']),saturation=int(np.sum(w['limited'][a:b])),
              sine_winding_W=1.5*goal**2*r*rated(z) if part!='landing' else '',
              winding_W=avg(heat),drive_W=avg(drive),shaft_W=avg(w['shaft_W']),
              bridge_W=avg(group),bus_W=avg(net),bus_min_W=np.min(net[a:b]),
              bus_max_W=np.max(net[a:b]),returned_J=DT*np.sum(np.maximum(-net[a:b],0.)),
              max_phase_RMS=np.sqrt(np.max(np.mean(sample['mid_A2'],axis=0))/T),
              **result,**capacity(sample,z))
        if part!='landing':row.update(coarse(z,goal,MOVE))
        sections.append(row)
    waves=[]
    # Preserve high-rate samples for representative commercial landings,
    # heavy trajectories and the 2 s standing drive. Keep the rest in
    # summary tables. Average heat over blocks, recording extrema separately.
    save=(x.index==9750 and (r==1. or z.stage=='G')) or (
            x.index==9780 and z.stage=='G') or (
            x.index==9770 and z.stage=='G' and z.velocity==24. and r>1.)
    if save:
        signals=dict(winding=heat,board=(f.SENSE+f.TRACE)*square,leads=f.LEAD*square,
            shaft=w['shaft_W'],net=net,stored=w['field_W'],bridge=group,request=w['command'],
            amps=w['q'],torque=w['torque'],returned=np.maximum(-net,0.))
        for kind,cost in [('hi',bridge.high),('lo',bridge.low),('drv',bridge.drive),
                          ('a2',q['mid_A2']/T)]:
            for i in range(3):signals[kind+str(i)]=cost[:,i].reshape(n,3).mean(axis=1)
        keys=list(signals)
        array=np.column_stack(list(signals.values()))
        stride=10  # 500 us. Durations sum exactly, even if truncated.
        for a in range(0,n,stride):
            b=min(n,a+stride)
            values=np.mean(array[a:b],axis=0)
            waves.append(dict(id=id,step=a,count=b-a,peak=np.max(w['peak'][a:b]),
                      minimum=np.min(net[a:b]),maximum=np.max(net[a:b]),
                      **dict(zip(keys,values,strict=True))))
    energy=dict(ticks=n,edge_count=n*18,method='line' if enable else 'charge',
                outside=int(z.stage=='G' and not enable),incoming_J=DT*sum(net),
                returned_J=DT*sum(np.maximum(-net,0.)),inverter_J=DT*sum(group),
                on_card_J=DT*sum(drive),motor_J=DT*sum(heat),peak=max(w['peak']),
                balance=max(abs(residual)))
    return energy,sections,waves


def previous():
    with gzip.open(EVIDENCE/'push-segments.csv.gz','rt') as src:
        return {(int(a['trial']),a['part']):a for a in csv.DictReader(src) if int(a['trial'])<54}


def task(request):
    id,(lot,i,setting,spec,original)=request
    enc=TOOLS[-1]
    foot=setting=='foot'
    tag=dict(id=id,lot=lot,device=i,title=setting,stage=spec.stage,motor=spec.motor,gear=spec.gear,
             velocity=1.2 if foot else spec.velocity,reference=original)
    if foot:
        choice=json.loads(land.FIRST.read_text())['results']['winners'][spec.motor][str(spec.gear)]
        rate,damping=land.LAWS[choice]
        law=l.Loop(rate=rate,damping=damping)
        old,native,body,rule=l.bench(enc,lot,i,spec.motor,spec.gear,1.2,law,scatter=True)
        spec=replace(native,stage=spec.stage)
    r=spec.factor_R
    z=spec if original>=0 else explicit(spec)
    x=p.configuration(enc,lot,i,z)
    tag.update(start=x.b.initial,wire=z.contact,R_scale=r,K_scale=z.factor_K,L_scale=z.factor_L,
               push_s=z.plateau if not foot else '',hot=HOT[z.stage])
    if not x.d.accepted:return dict(tag,status='calibration',ticks=0),[],[]
    if foot:
        pack=x,z,body,rule
        out,q,audit=m.move(TOOLS,pack)
        y=l.report({},*pack,out)
        raw=out[3]
        tag.update(status=y['status'],good=y['good'],impact=y['impact'],ground=y.get('ground',''),
                  prior_J=y.get('source_J',''))
        if not y['n']:return dict(tag,ticks=0),[],[]
        w=dict(raw,net_W=raw['link'],q=raw['current'],shaft_W=raw['shaft'],
               rms_sum=raw['square'],field_W=raw['magnetic'],limited=raw['limit'],
               command=raw['issued'])
        parts={'landing':(0,y['n'],0.)}
    else:
        times,inputs=p.command(z)
        inputs[:,3]*=8./z.gear
        parts={key:(a,b,inputs[b-1,3])for key,(a,b) in times.items()}
        w,q,audit=m.measure(TOOLS,x,z,inputs)
        tag.update(status='ok')
        if original>=0:
            errors=[]
            for key,limits in times.items():
                fresh=push.observe(x,z,w,key,limits,inputs)
                errors.extend(abs(fresh[k]-float(PRIOR[original,key][k]))for k in KEYS)
            check(max(errors)==0.,('replay changed',original,max(errors)))
            tag.update(replayed=len(errors),difference=max(errors))
    energy,traces,waves=compact(id,z,x,r,w,q,parts,original>=0)
    return dict(**tag,**energy,**audit),traces,waves


def prepare(binaries):
    global CURVES,TOOLS,MOVE,PRIOR
    CURVES=(f.Map(),f.Map(linear=True))
    TOOLS=binaries
    MOVE=typed()
    PRIOR=previous()


def run(record=False,workers=1):
    check(1<=workers<=4,'worker count')
    jobs=list(enumerate(catalog()))
    binaries,compile=m.library()
    prepare(binaries)
    records=[];sections=[];samples=[]
    with p.j.extended(),get_context('fork').Pool(workers) as pool:
        for n,(item,periods,blocks) in enumerate(pool.imap(task,jobs),1):
            records.append(item);sections.extend(periods);samples.extend(blocks)
            if n%5==1 or n==len(jobs):print(n,len(jobs),item['title'],item['status'],flush=True)
    paths=p.cc.write('hot',[('cases',land.columns(records),False),
                        ('parts',land.columns(sections),True),('waves',samples,True)],record)
    m.receipt('hot',INPUTS,dict(hardware=compile,numpy=np.__version__,scipy=scipy.__version__,
          trials=len(records),ticks=sum(t['ticks'] for t in records),
          outside=sum(r.get('outside',0) for r in records),
          comparisons=sum(x.get('replayed',0) for x in records),history=len(samples),
          stages={k:f.STAGE[k].part for k in RATES}),record,paths)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--workers',type=int,default=1)
    cli.add_argument('--record',action='store_true')
    run(**vars(cli.parse_args()))
