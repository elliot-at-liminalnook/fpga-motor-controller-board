"""Use actual fed PWM to determine the interruption duty on both sides of a trip."""
import argparse
from dataclasses import replace
from multiprocessing import get_context
from itertools import product
from . import feed_bank as b,freewheel as fw
from .feed_bank import l,f,p,check,receipt,np,DT,EVIDENCE

INPUTS=[*b.INPUTS,b.__file__,fw.__file__,__file__,'docs/rev-e/CABLE-TEST.md',
        EVIDENCE/'feed_bank.json']
POWER=['low','nominal','late','large','quick','slow','volt','miss']
DELAYS=dict(low=(45.,2.),nominal=(50.,2.),late=(55.,2.),large=(66.,2.),
            quick=(50.,.5),slow=(50.,5.),volt=(50.,2.),miss=(50.,2.))
GAPS=['local','pilot','delay','blind']
LOTS=(10030,10031,10032,10033)
EXAM=('short','near','base','bus','remote','thick')


def config(wire,onset,scene,policy):
    check(scene in ('front','return','break','request'),'unknown event')
    if scene in ('front','return'):
        limit,delay=DELAYS[policy]
        active=policy!='miss'
        return replace(wire,start=onset,trip=limit,latency=delay*1.e-6,
              low=40. if active else 0.,high=47. if active else 100.,
              alarm=int(active and policy!='volt'))
    if scene=='request':
        return replace(wire,start=onset,after=42.,permit=2.e-6)
    check(policy in GAPS,'open condition')
    return replace(wire,start=onset,gap=1,high=47. if policy!='blind' else 100.,
                   permit=15.e-6 if policy=='pilot' else -1.,
                   latency=50.e-6 if policy=='delay' else 2.e-6)


def initial():
    # Starting time offset spans most of one pulse. The carrier offset on
    # a given device is common to paired policy changes.
    for i,motor,gear in product(LOTS,l.MOTORS,(8,12)):
        offset=[.03,.28,.56,.92][i-LOTS[0]]
        for line in EXAM:
            yield i,motor,gear,line,'front',offset,POWER,1
            if i in LOTS[:2]:
                yield i,motor,gear,line,'return',offset,['nominal','volt'],1
            yield i,motor,gear,line,'request',offset,['active'],1
        for line in ('near','base','remote'):
            yield i,motor,gear,line,'break',offset,GAPS,1
        if i==LOTS[0]:
            for line in ('short','near','base','remote'):
                yield i,motor,gear,line,'front',offset,['nominal','large','volt'],4
            yield i,motor,gear,'base','break',offset,['local','delay'],4


def assess(idx,policy,wire,x,z,cmd,grid,scene,show=False):
    trace=25000 if show else 0
    code,w,t,m,extra=f.evaluate(wire,x,z,cmd,trace)
    reason=int(m['reason'])
    n=len(w['q'])
    early=m['elapsed']+1.e-10<wire.start
    a=m['amp']
    line=m['current_at_event'] if wire.gap else a
    delay=m['elapsed']-wire.start
    fired=m['when']>=wire.start-1.e-10
    row=dict(index=idx,gate=policy,scene=scene,trip=wire.trip,use_oc=wire.alarm,
          code=code,n=n,early=int(early),detected_us=(m['when']-wire.start)*1.e6 if fired else '',
          elapsed_us=delay*1.e6,removed=int(reason in (1,2,3,4)),end_A=a,cut_A=line,**m)
    if row['removed'] and not early:
        passive=f.release(wire,x,z,cmd,w,m,dt=100.e-9/grid)
        peak=max(m['peak'],passive['phase_A'])
        bus=max(m['maximum'],passive['terminal_V'])
        row.update(phase_A=peak,violation=int(peak>72.),high_V=bus,excess=int(bus>55.),
                   last_A=passive['last_A'],tail_A=passive['phase_A'],tail_V=passive['terminal_V'],
                   cap_J=passive['cap_J'],numerical=passive['numerical_J'],balance=passive['residual_J'])
        # The break at the inlet is a separate contact. Do not credit the
        # on-board clamp across a conductor that has already opened.
        if wire.gap:
            check(m['amp']==0. and abs(.5*wire.L*line*line-m['breakage'])<1.e-10,'upstream lead')
        else:
            # 5 mOhm of the on-state budget leaves the circuit at the break.
            tail=fw.tail(a,wire.after,wire.R-.005,wire.L)
            check(abs(tail['initial']-m['coil'])<1.e-10,'inductor continuity')
            positive=fw.Limit.suppressor(125.,False)
            late=fw.tail(a,wire.after,wire.R-.005,wire.L,positive)
            # Compare a conservative upper TRIANGLE on the absolute Vds
            # by combining the clamp and observed bus endpoints.
            upper=max(abs(u-v)for u in (tail['before'],wire.after,late['before'])
                           for v in (m['cap'],passive['terminal_V']))
            row.update(clamp_V=tail['before'],alternate_V=late['before'],
                 tail_us=tail['duration']*1.e6,cable_J=tail['initial'],wire_J=tail['wire'],
                 dissipated_J=tail['sink'],to_source_J=-tail['source'],limit_V=upper,
                 test100=int(abs(line)<=100.),blocking100=int(upper<=100.))
    detail=[dict(index=idx,gate=policy,**{k:v[n] for k,v in extra.items()})
                         for n in range(len(extra['age']))]
    return row,detail


def simulate(job):
    idx,(i,motor,gear,line,scene,offset,actions,grid)=job
    x,z,cmd,parts=f.prepare('challenge',i,motor,gear,24.)
    wire=b.wire_for(line,'ZS',5)
    base=parts['brake' if scene in ('return','break') else 'push'][0]
    when=base*DT+.003+offset*f.T
    common=dict(device=i,motor=motor,gear=gear,line=line,offset=offset,mesh=grid,
                within=int(l.limit(x,z,40.)>=gear*24.))
    output=[];traces=[]
    for key in actions:
        cable=config(wire,when,scene,key)
        cable=replace(cable,refine=grid,resolution=cable.resolution/grid)
        save=(grid==1 and i==LOTS[0]and motor=='H' and gear==8 and
          ((line in ('short','near','base','remote')and key=='nominal') or
           (line=='base'and key in ('local','pilot','active','miss'))))
        row,detail=assess(idx,key,cable,x,z,cmd,grid,scene,save)
        output.append(dict(**common,**row))
        traces.extend(detail)
    return output,traces


def run(record=False,workers=1):
    check(1<=workers<=4,'workers')
    tool=f.library()
    f.connect()
    rows=[];scope=[]
    work=list(enumerate(initial()))
    with p.j.extended(),get_context('fork').Pool(workers)as pool:
        for k,(cases,detail)in enumerate(pool.imap(simulate,work),1):
            rows+=cases
            scope+=detail
            if k%20==0:print(k,len(work),len(rows),flush=True)
    files=p.cc.write('cable',[('shots',l.h.land.columns(rows),True),
                               ('scope',scope,True)],record)
    receipt('cable',INPUTS,dict(build=tool,count=len(rows),shots=len(work)),record,files)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--workers',type=int,default=1)
    cli.add_argument('--record',action='store_true')
    run(**vars(cli.parse_args()))
