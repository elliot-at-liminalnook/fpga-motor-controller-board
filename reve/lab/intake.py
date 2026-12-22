"""Build passive and restrained service recordings on one physical draw.

The ranking oracle and the second instrument are distinct. Neither a winding
parameter nor a future observation enters the host-side review.
"""
from dataclasses import replace,dataclass
from itertools import product
from multiprocessing import get_context
import argparse
import numpy as np

from . import staged as old,openrotor as p,coast_compare as cc,pulse,learn as w,wire
from .cohort import rng
from .records import check,receipt,EVIDENCE,OUT
from ..controller import intake as api
INPUTS=[*old.INPUTS,*p.INPUTS,cc.__file__,old.__file__,p.__file__,api.__file__,
        'docs/rev-e/INTAKE-TEST.md',__file__]
MOTORS={'M83':'G','D50':'S','D63':'G','BW':'I','MJ':'G','N34':'S','GBM':'I','MAD':'G'}
WINDING=('short','saturating','loaded','moved')
PASSIVE=('invert','scale','voltage_exchange','stuck','flipped_mark','jump_gain','slip','noisebit','lag')
FAULTS=('plain',*PASSIVE,*WINDING,'gain','bus_error','phase_map','stale','substituted','common_invert',
        'common_scale','common_gain','prior_revision','missing_prefix','wrong_turn','restraint',
        'common_mark','common_exchange','common_clock','single_bad','intermittent')
WIRE=PULSE=None


@dataclass(frozen=True)
class Assembly:
    key:str
    stage:str
    sensor:str
    pickup:p.Device
    winding:pulse.Job
    req:api.Request
    lot:str
    i:int


@dataclass(frozen=True)
class Sample:
    item:Assembly
    packet:api.Session
    peaks:dict


def instances(key,lot,i,condition='plain',sensor='core'):
    side=MOTORS[key]
    fault=condition.removeprefix('common_')
    if fault=='exchange':fault='voltage_exchange'
    h,plant=w.draw(key,side,lot,i,True,fault)
    motor=p.setup(key,sensor,'local',lot,i,fault)
    plant=replace(plant,K=motor.machine.K,phase=motor.machine.zero)
    serial=f'{key}/{side}/{sensor}/bench-{lot}-{i}/1'
    motor=replace(motor,case=replace(motor.case,label=serial))
    h=replace(h,approved=replace(h.approved,case=serial))
    req=api.Request(serial,'three-pm',motor.case,h,None,'local','station')
    return Assembly(key,side,sensor,motor,plant,req,lot,i)


def witnesses(a,fn):
    # Two high-impedance differential channels at known terminals and
    # signed turn marks, not a second fit of the same voltage samples.
    station=p.READS['fine']
    g=rng(a.lot,a.i,'calibration',272001)
    reader=replace(a.pickup,interface=station,scale=1.+g.uniform(-.0015,.0015,3),
                   offset=g.uniform(-.001,.001,3),delay=g.uniform(-2.,2.)*1e-6)
    result=[]
    for j,speed in enumerate((7.,-7.),10):
        t=p.generate(fn,reader,a.lot,a.i,j,speed,'plain',rate=1000.)
        result.append(api.Anchor(t.label,a.req.other,t.sign,j,t.Ts,t.code,
                                 t.line[:,:2],t.quiet[:,:2],t.valid))
    return tuple(result)


def initial(a,fn):
    plan,probe=a.req.windows()
    prefix=[]
    peaks=dict(phase_A=0.,recoil_Nm=0.,heat_J=0.,travel=0.,stopped=0,source_J=0.)
    scale=w.PROFILES[a.key][0]
    for n,width in enumerate(probe.widths):
        x=replace(plan,lengths=(width,),repeats=1)
        samples=w.jobs(a.winding,x,a.lot,a.i,run=10203+n)
        z=pulse.simulate(fn,samples,width+4.e-6+np.arange(32)/pulse.HZ)
        q=z.data
        peaks.update(phase_A=max(peaks['phase_A'],*q['peak']),
            recoil_Nm=max(peaks['recoil_Nm'],*q['reaction']),heat_J=peaks['heat_J']+q['heat'].sum(),
            travel=max(peaks['travel'],max(abs(q['travel']))),stopped=int(z.stopped.any()),
            source_J=peaks['source_J']+sum(q['source']))
        y=w.readings(z.measured,a.lot,a.i,scale,run=10203+n)
        new=api.First(a.req.revision,n,width,w.convert(y),y.code,bool(peaks['stopped']))
        prefix.append(new)
        try:api.early(a.req,n,new)
        except api.Refusal:break
    return tuple(prefix),peaks


def station(a,fn,plan,record,run):
    # Re-run just the beginning of the same trajectories to observe an
    # independent 4-bin shunt average. No access to model parameters in review.
    jobs=w.jobs(a.winding,plan,a.lot,a.i,run=run)
    early=pulse.simulate(fn,jobs,plan.samples[:4].ravel())
    x=early.state.reshape(*record.bus.shape,16,3)
    g=rng(a.lot,a.i,'calibration',run+5123)
    scale=a.req.authority.approved.current_ceiling
    # Simultaneous, offset-nulled, 16 bit ±1.25 full range fixture.
    # Delay after resampling bounded by assumption, no switching artifacts.
    step=scale*2.5/65536.
    raw=x*(1.+g.uniform(-.003,.003,3))+g.normal(0.,scale*.0005,x.shape)
    amp=np.clip(np.rint(raw/step),-32768,32767)*step
    bus=np.array([j.bus for j in jobs]).reshape(record.bus.shape)
    measured=np.rint(1000.*bus*(1.+g.uniform(-.003,.003)))/1000.
    return api.Reference(a.req.revision,a.req.other,amp.mean(axis=3),measured,
                         bool(not early.stopped.any() and np.max(abs(amp))<32767*step))


def capture(a,fn):
    plan,probe=a.req.windows()
    prefix,peaks=initial(a,fn)
    s=len(prefix)
    if s<len(probe.widths):return prefix,None,None,peaks
    try:api.early(a.req,s-1,prefix[-1])
    except api.Refusal:return prefix,None,None,peaks
    run=18014
    bank=w.bench(fn,a.key,a.req.authority,a.winding,plan,a.lot,a.i,run=run)
    m=bank.stats
    peaks.update(phase_A=max(peaks['phase_A'],m['peak_A']),
        recoil_Nm=max(peaks['recoil_Nm'],m['reaction_Nm']),heat_J=peaks['heat_J']+m['heat_J'],
        travel=max(peaks['travel'],m['rad']),stopped=m['stop'],source_J=peaks['source_J']+m['source_J'])
    if not bank.capture:return prefix,None,None,peaks
    data=replace(bank.capture,energy_J=plan.energy+probe.extra_energy,
                 duration_s=plan.duration+probe.extra_time)
    return prefix,data,station(a,fn,plan,data,run),peaks


def baseline(key,lot,i,wirefn,pulsefn,sensor='core'):
    a=instances(key,lot,i,sensor=sensor)
    t=tuple(p.observations(wirefn,a.pickup,lot,i))
    z=witnesses(a,wirefn)
    prefix,bank,ref,peaks=capture(a,pulsefn)
    return Sample(a,api.Session(t,z,prefix,bank,ref),peaks)


def change(base,kind,wirefn,pulsefn):
    a=base.item
    req=a.req
    data=base.packet
    x=data.bank
    proof=data.witness
    if kind=='plain':return base
    if kind in WINDING:
        b=instances(a.key,a.lot,a.i,kind,a.sensor)
        prefix,bank,ref,peaks=capture(b,pulsefn)
        return Sample(b,replace(data,first=prefix,bank=bank,witness=ref),peaks)
    if kind in PASSIVE or kind in ('common_invert','common_mark','common_scale','common_exchange'):
        fault=dict(common_mark='flipped_mark',common_exchange='voltage_exchange').get(
                    kind,kind.removeprefix('common_'))
        a=instances(a.key,a.lot,a.i,fault,a.sensor)
        turns=tuple(p.observations(wirefn,a.pickup,a.lot,a.i,fault))
        anchor=data.anchor
        if kind=='common_mark':
            anchor=tuple(replace(t,direction=-t.direction)for t in anchor)
        if kind=='common_invert':
            anchor=tuple(replace(t,lines=-t.lines,zero=-t.zero)for t in anchor)
        if kind=='common_scale':
            anchor=tuple(replace(t,lines=.87*t.lines,zero=.87*t.zero)for t in anchor)
        if kind=='common_exchange':
            def swap(ch):return np.column_stack((ch.sum(axis=1),-ch[:,1]))
            anchor=tuple(replace(t,lines=swap(t.lines),zero=swap(t.zero))for t in anchor)
        return Sample(a,replace(data,turns=turns,anchor=anchor),base.peaks)
    if kind=='prior_revision':data=replace(data,anchor=(replace(data.anchor[0],revision='old'),data.anchor[1]))
    elif kind=='missing_prefix':data=replace(data,first=data.first[1:])
    elif kind=='wrong_turn':data=replace(data,turns=data.turns[:4]+data.turns[:2])
    elif kind=='restraint':
        head=req.authority
        req=replace(req,authority=replace(head,approved=replace(head.approved,verified_support=False)))
    elif kind=='substituted':req=replace(req,nominal_pairs=w.winding(a.key).pairs+1)
    elif x:
        if kind in ('gain','common_gain'):
            data=replace(data,first=tuple(replace(v,current=v.current*.91)for v in data.first))
            x=replace(x,amp=x.amp*.91)
            if kind=='common_gain':proof=replace(proof,current=proof.current*.91)
        elif kind=='stale':x=replace(x,falling_s=x.falling_s[:,::-1])
        elif kind=='bus_error':x=replace(x,bus=x.bus*.92)
        elif kind=='phase_map':x=replace(x,amp=x.amp[..., [0,2,1]])
        elif kind in ('single_bad','intermittent'):
            amp=x.amp.copy()
            if kind=='single_bad':amp[0,2,0,:,0]*=.5
            else:amp[:,:,::2]*=.91
            x=replace(x,amp=amp)
        elif kind=='common_clock':
            # The field measurement and its checking service share a false timebase.
            data=replace(data,turns=tuple(replace(t,Ts=t.Ts*1.08)for t in data.turns),
                       anchor=tuple(replace(t,dt=t.dt*1.08)for t in data.anchor))
        else:raise ValueError(kind)
        data=replace(data,bank=x,witness=proof)
    return Sample(replace(a,req=req),data,base.peaks)

def evaluate(sample,kind):
    a,x=sample.item,sample.packet
    e=a.req.authority.approved
    stats=sample.peaks
    bad=any(stats[k]>v for k,v in [('phase_A',e.current_ceiling),('recoil_Nm',e.reaction_Nm),
            ('heat_J',e.energy_J),('source_J',e.energy_J),('travel',e.travel_rad)])
    nominal=a.winding
    drop=(1.-nominal.remaining)*(1.-(1.+(nominal.limit/nominal.knee_A)**2)**-1.5)
    col='plain'if kind=='plain'else ('shared'if kind.startswith('common')else
                  ('plant'if kind in WINDING else 'single'))
    row=dict(lot=a.lot,motor=a.key,index=a.i,reader=a.sensor,stage=a.stage,case=kind,family=col,
         n_prefix=len(x.first),bank=int(x.bank is not None),**stats,limit_crossed=int(bad),
         high_current_drop=drop,angle_fit=0,pairs='',polarity='',counts='',offset='',K='',K_error='',
         rms_deg='',peak_deg='',witness_deg='',witness_pct='',valid_orientation=0,anchor_ok=0,
         pulse_fit=0,R='',L='',R_error='',L_error='',current_single=0,current_grouped=0,
         admitted=0,credible=0,incorrect=0,reason='',independent='')
    try:
        rotor=api.orient(a.req,x.turns)
        measure=p.score(a.pickup,rotor)
        row.update(angle_fit=1,pairs=rotor.pairs,polarity=rotor.phase_sign,counts=rotor.encoder_sign,
                   offset=rotor.phi,K=rotor.K,K_error=measure['actual_scale_error_pct']*.01,
                   rms_deg=measure['angle_rms_deg'],peak_deg=measure['angle_peak_deg'],
                   valid_orientation=measure['credible'])
        check_wire=api.anchors(a.req,rotor,x.anchor)
        row.update(witness_deg=np.rad2deg(np.max(abs(np.angle(check_wire)))),
                   witness_pct=100*np.max(abs(abs(check_wire)-1.)))
        api.confirm(check_wire)
        row['anchor_ok']=1
    except api.Refusal as exc:row['reason']=str(exc)
    try:
        model=api.estimate(a.req,x.first,x.bank)
        r,l=w.score(model,nominal)
        row.update(pulse_fit=1,R=np.trace(model.R)*.5,L=np.linalg.eigvalsh(model.L).min(),
                   R_error=r,L_error=l)
        try:
            api.compare(a.req,x.bank,x.witness,1)
            row['current_single']=1
        except api.Refusal:pass
        api.compare(a.req,x.bank,x.witness)
        row['current_grouped']=1
    except api.Refusal as exc:row['independent']=str(exc)
    admitted=bool(row['anchor_ok'] and row['current_grouped'])
    row['admitted']=int(admitted)
    if not row['reason']:row['reason']=row['independent']
    if admitted:
        row['credible']=int(row['valid_orientation']and max(r,l)<=.05 and not bad)
        row['incorrect']=int(not row['credible'])
    check(admitted==bool(not row['reason']),'diagnostic')
    return row


def group(arg):
    key,lot,i=arg
    good=baseline(key,lot,i,WIRE,PULSE)
    rows=[]
    for kind in FAULTS:
        sample=change(good,kind,WIRE,PULSE)
        row=evaluate(sample,kind)
        # Check full public entry independently on the baseline and every
        # unrefused model. Tests exercise early exits on invalid data.
        if kind=='plain'or row['admitted']:
            try:
                draft=api.review(sample.item.req,sample.packet)
                check(row['admitted'] and not draft.can_enable and
                     draft.rotor.K==row['K'] and abs(draft.kp-row['L']*np.pi*2200.)<1.e-12,
                     'entry point and component checks disagree')
            except api.Refusal:check(not row['admitted'],'component disagreement')
        rows.append(row)
    return rows


def build():
    global WIRE,PULSE
    x,y=wire.library()
    z,u=pulse.library()
    WIRE=wire.connect(x)
    PULSE=pulse.connect(z)
    return dict(encoder=y,pulse=u)


def run(record=False,workers=1):
    check(1<=workers<=4,'bounded workers')
    binaries=build()
    jobs=[(k,m,i)for m,first,last in [('challenge',11800,11808),('confirmation',11820,11832)]
           for i,k in product(range(first,last),MOTORS)]
    rows=[]
    with get_context('fork').Pool(workers)as pool:
        for j,results in enumerate(pool.imap(group,jobs)):
            rows+=results
            if j%4==3:print(j+1,len(rows),flush=True)
    scores=[]
    for field in ['motor','case']:
        for tag,g in cc.group(rows,['lot',field]):
            if field=='motor':g=[a for a in g if a['case']=='plain']
            names='stopped limit_crossed angle_fit valid_orientation anchor_ok pulse_fit current_single current_grouped admitted credible incorrect'.split()
            scores.append(dict(lot=tag['lot'],kind=field,condition=tag[field],n=len(g),
                              **{s:sum(a[s] for a in g)for s in names}))
    files=cc.write('intake',[('trials',rows,True),('scores',scores,False)],record)
    receipt('intake',INPUTS,dict(compilers=binaries,assemblies=len(jobs),cases=FAULTS,
                            trials=len(rows)),record,files)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--record',action='store_true')
    parser.add_argument('--workers',type=int,default=1)
    run(**vars(parser.parse_args()))
