"""Force the assembled drive through E1 heavy electrical duty and pulse transients."""
from dataclasses import asdict,replace
from multiprocessing import get_context
from itertools import product
import argparse
import numpy as np
from . import push as p
from .push import Load,DT,check,j,cc,c,receipt
from ..controller import grants

INPUTS=[*p.INPUTS,p.__file__,__file__,grants.__file__]
DRIVE=None
ENCODE=None


def grid():
    # Locked C motor, true low inductance, and the long task. Unique
    # kinematics, one common winding sample per pulse for comparisons.
    for k,v in enumerate([0.,12.,24.]):
        for stage,L,period in product(['S','G','I'],[1.,.55],[.20,.24,2.]):
            yield 'confirmation',9250+k,'original',Load(velocity=v,stage=stage,factor_L=L,plateau=period)
    for k in range(4):
        for stage in ('S','G'):
            base=Load(velocity=24.,factor_L=.55,stage=stage)
            for kind,diff in [('unchanged',{}),('long',dict(bits=25)),('short',dict(bits=8)),
                    ('fast',dict(measured=.55)),('warm',dict(factor_R=1.3,factor_K=.9)),
                    ('cold',dict(factor_R=.88,factor_K=1.1)),('lag',dict(clock=.48)),
                    ('lead',dict(clock=-.40)),('slow',dict(response=1800.)),
                    ('ramp',dict(slew=10.)),('soft',dict(slew=4.)),
                    ('sag',dict(sag=8.4)),('loss',dict(sag=16.8)),
                    ('reduced',dict(call=50.)),('unsafe_grant',dict(shape=7)),
                    ('round',dict(shape=7,call=50.)),
                    ('negotiated',dict(shape=7,call=grants.room_mA(60000,7)*.001)),
                    ('fine',dict(time_scale=.5))]:
                yield 'challenge',9210+k,kind,replace(base,**diff)
    for k in range(4):
        for motor,v,driver in product(['M83','D50','D63'],[0.,12.,24.],['S','G']):
            base=Load(motor=motor,clean=False,velocity=v,stage=driver,span=100.)
            for kind,diff in [('nominal',{}),('thin',dict(factor_L=.55,factor_R=1.30,factor_K=.9)),
                    ('sag',dict(factor_L=1.2,factor_K=1.1,sag=8.4)),
                    ('shaped',dict(shape=7,call=grants.room_mA(60000,7)*.001))]:
                yield 'confirmation',9260+k,kind,replace(base,**diff)


def rms(x):return np.sqrt(np.mean(np.square(x)))


def observe(x,z,v,name,bounds,inputs):
    start,stop=bounds
    end=min(stop,len(v['q']))
    if end<=start:return
    here=slice(start,end);good=end==stop
    setting=c.learn.winding(z.motor)
    request=inputs[start:stop,3][-1]
    # Last 20 ms at steady demand or available tail, always mark partial data.
    tail=slice(max(start,end-400),end)
    demand=inputs[tail,3]
    q=v['q'][tail]
    ku=v['torque'][tail]
    gain=setting.K*z.gear*.90
    delivered=gain*request
    copper=v['rms_sum'][here]*setting.R*z.factor_R
    power=v['net_W'][here]
    position=np.mean(v['rms_sum'][tail])
    # Mean square error from the desired rotating fundamental. RMS per phase.
    ripple=max(0.,position/3.-np.mean(demand*q)+.5*np.mean(demand*demand))
    threshold=np.flatnonzero(v['peak'][here]>72.)
    measured=v['read_q'][tail]
    current=float(np.mean(q))
    torque=float(np.mean(ku))
    error=rms(ku-request*setting.K)
    record=dict(part=name,complete=int(good),samples=end-start,demand=request,start=start,
           remaining=(stop-end),across=int(len(threshold)),first=int(threshold[0]+start) if len(threshold) else -1,
           mean_A=current,reading_A=np.mean(measured),sample_bias_A=np.mean(measured)-current,
           error_A=rms(q-demand),motion_A=float(np.mean(v['u'][tail])),
           torque_Nm=torque,variation_Nm=np.std(ku),torque_error=error,requested_Nm=setting.K*request,
           expected_joint_Nm=delivered,equivalent_joint_Nm=torque*z.gear*.9,
           residual_phase_A=np.sqrt(ripple),peak_A=float(np.max(v['peak'][here])),
           stable_peak_A=float(np.max(v['peak'][tail])),instant_Nm=float(np.max(v['instant'][here])),
           peak_delta_A=float(np.max(abs(v['q'][here]-inputs[here,3]))),
           read_peak_A=float(np.max(abs(v['read_q'][here]))),
           clipped=int(np.sum(v['limited'][here])),rms2_A2=np.mean(v['rms_sum'][here]),
           stable_volts=np.mean(v['bus'][tail]),stable_W=np.mean(v['net_W'][tail]),
           hottest_W=np.max(copper),winding_W=np.mean(copper),winding_J=DT*np.sum(copper),
           path_J=DT*np.sum(v['rms_sum'][here])*z.contact,
           rail_J=DT*np.sum(power),regen_J=DT*np.sum(np.maximum(-power,0.)),
           supply_W=np.max(power),return_W=min(0.,np.min(power)),shaft_J=DT*np.sum(v['shaft_W'][here]),
           residual=abs(DT*np.sum(power-v['shaft_W'][here]-v['dissipated_W'][here])-
                       v['magnetic'][end-1]+(v['magnetic'][start-1] if start else 0.)))
    check(record['residual']<1.e-8 and not np.any(v['peak'][here]+1.e-7<np.max(
           np.abs(np.array([v[t][here] for t in ('ia','ib','ic')])),axis=0)),'physical consistency')
    return record


def history(z,v,start,end,width=10):
    keys='stamp command bus reported_speed read_q last_q q u peak torque instant net_W dissipated_W shaft_W ia ib ic rms_sum limited'.split()
    for i in range(start,min(len(v['q']),end),width):
        yield dict(sample=i,**{k:float(v[k][i]) for k in keys})


def run_case(arg):
    index,(lot,i,label,z)=arg
    x=p.configuration(ENCODE,lot,i,z)
    tag=dict(trial=index,lot=lot,device=i,scenario=label)
    layout,source=p.command(z)
    if x.d.accepted:
        reason,v=p.evaluate(DRIVE,x,z,source)
    else:reason=-1;v={}
    n=len(v.get('q',[]))
    fraction=sum(abs(source[:n,3])>float(grants.room_mA(round(1000*z.ceiling),z.shape))/1000.+1.e-9)
    check(not fraction,'accepted demand too large')
    parts=[]
    for name,pair in layout.items():
        if not n:break
        section=observe(x,z,v,name,pair,source)
        if section is not None:parts.append(dict(**tag,**section))
    rows=[]
    if n and (i in (9250,9251,9252) and z.plateau==.20 or
       i==9210 and label in ('sag','unchanged','ramp','negotiated','lead','lag','fine') or
       i==9260 and z.velocity==24.):
        a,b=layout['push']
        for start,end,delta in ((0,a-25,10),(a-25,a+100,1),(a+100,b-25,10),
                          (b-25,b+150,1),(b+150,n,10)):
            rows.extend(dict(trial=index,**v) for v in history(z,v,start,end,delta))
    peak=max((u['peak_A'] for u in parts),default=0.)
    result=dict(**tag,**asdict(z),current_room=grants.room_mA(round(1000*z.ceiling),z.shape),
              calibrated=int(x.d.accepted),reason=reason,attempted=len(source),applied=n,
              correct=int(reason==0 and peak<=72.),peak_A=peak,
              clips=sum(f['clipped'] for f in parts),
              warming_J=sum(f['winding_J'] for f in parts),regen_J=sum(f['regen_J'] for f in parts),
              mass_unknown=int(c.learn.winding(z.motor).J is None),Kt=x.d.plant.machine.K*z.factor_K)
    return result,parts,rows


def summarize(roster):
    fields=['motor','scenario','stage']
    for tag,values in cc.group(roster,fields):
        yield dict(**tag,cases=len(values),complete=sum(q['reason']==0 for q in values),
              within=sum(q['correct'] for q in values),over=sum(q['peak_A']>72. for q in values),
              peak=max(q['peak_A'] for q in values),clips=sum(bool(q['clips']) for q in values))


def run(record=False,workers=1):
    global DRIVE,ENCODE
    check(1<=workers<=4,'worker count')
    DRIVE,ENCODE,hardware=p.library()
    tasks=list(enumerate(grid()))
    with j.extended(),get_context('fork').Pool(workers) as pool:
        team=[]
        for k,output in enumerate(pool.imap(run_case,tasks),1):
            if k%10==1:print(k,'/',len(tasks),str(output[0]['reason']),output[0]['peak_A'],flush=True)
            team.append(output)
    cases,parts,waves=zip(*team,strict=True)
    summary=list(summarize(cases))
    files=cc.write('push',[('fixtures',list(cases),False),('segments',sum(parts,[]),True),
                   ('groups',summary,False),('waves',sum(waves,[]),True)],record)
    receipt('push',INPUTS,dict(trials=len(cases),hardware=hardware),record,files)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--workers',type=int,default=1)
    cli.add_argument('--record',action='store_true')
    run(**vars(cli.parse_args()))
