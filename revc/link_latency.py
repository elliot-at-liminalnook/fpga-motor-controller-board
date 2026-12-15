"""Audit when a new event can change a scheduled torque reference.

The receiver executes. The saved arm cases supply event times and actual
current requests only. Never feed an invented torque conversion to a motor.
"""
import argparse
import math

from . import route
from .baseline import tab,save
from .held import HERE,EVIDENCE,need,canonical,digest,data_hash
from .reconcile import read,keyed,split,close


def on_grid(t):
    return ((t+999)//1000)*1000


def budget(fleet,intent,operating):
    # Pin both transfer models, including the traffic returning to the host.
    wire,=[x for x in fleet if
           tuple(x[k] for k in ('axes','topology','group','links','Mbps','backend','stream_div','stress'))
           ==(48,'switched',4,1,1000,'serial',1,'isolated')]
    watch,=[x for x in intent if
            tuple(x[k] for k in ('stress','group','rate','preempt_cost','slots','delay_us'))
            ==('retry',4,5,96,2,4)]
    need(wire['window']=='fits' and watch['valid']==watch['fits']==1,'Deadline model incompatible')
    need(0<wire['command_bound_ns']<=945000 and 0<wire['state_bound_ns']<=1000000 and
         0<wire['cycle_bound_ns']<=1000000 and 0<watch['finish_bound_ns']<=945000,'Wire deadline')
    need(watch['finish_bound_ns']+watch['service_margin_ns']==945000,'Monitor margin')
    ordinary=[x for x in operating if x['move']=='normal' and x['layout']=='region' and x['steps']==1]
    need(len(ordinary)==6 and all(x['completed']==1 for x in ordinary),'Missing operating points')
    return dict(command_us=math.ceil(wire['command_bound_ns']/1000),
                state_us=math.ceil(wire['state_bound_ns']/1000),
                complete_us=math.ceil(wire['cycle_bound_ns']/1000),
                monitor_us=math.ceil(watch['finish_bound_ns']/1000),
                min_shoulder_clocks=min(int(x['H_spare']) for x in ordinary),
                min_elbow_clocks=min(int(x['arm_spare']) for x in ordinary))


def send(r,t,target,step=False):
    need(target%1000==0 and target>=3000,'Test point grid')
    r.send(t,r.frame((target-3000)//1000,data=(0,0,-100000 if step else 0,0,0)))


def empty_run(label,target,b):
    r=route.Run(label,end=target)
    for t in range(3000,target,1000):send(r,t-2000+b['command_us'],t)
    return r


def scenarios(b):
    # Retime a zero-to-negative torque marker on a live, otherwise zero queue.
    # The hypothetical ideal arrival can use the last admissible empty slot.
    for phase in range(0,1000,50):
        event=10000+phase
        for mode in ('instant','host','state'):
            if mode=='instant':
                tx=rx=event
                due=on_grid(event+1050)
            else:
                tx=on_grid(event)
                if mode=='state':tx=on_grid(tx+b['state_us'])
                rx=tx+b['command_us']
                due=tx+2000
                need(tx+b['monitor_us']<=due-1050,'Late independent reference')
            r=empty_run(mode+'_'+str(phase),due,b)
            send(r,rx,due,True)
            yield r,dict(path=mode,phase_us=phase,send_delay_us=tx-event,
                         accepted_after_us=rx-event,endpoint_us=due-event)


def bad(b):
    # A newly numbered correction cannot amend a point already in the queue.
    r=empty_run('replace',12000,b)
    send(r,10000+b['command_us'],12000)
    r.send(10500,r.frame(10,time=route.BASE+12000,data=(0,0,-100000,0,0)))
    yield r,'order'
    r=empty_run('late',12000,b)
    send(r,10951,12000,True)
    yield r,'late'
    r=empty_run('half',12000,b)
    r.send(10000,r.frame(9,time=route.BASE+11500,data=(0,0,-100000,0,0)))
    yield r,'early'  # route.hpp also uses this status for an off-grid point.


def run_queues(b):
    planned=list(scenarios(b))
    invalid=list(bad(b))
    tracks,meta=route.run([r for r,_ in planned+invalid])
    rows=[]
    for r,d in planned:
        track=tracks[r.name]
        need(all(v=='ok' for x in track.values() for v in x.messages),'Rejected valid point')
        first=next(t for t,x in track.items() if x.tau!=0.)
        for t,x in track.items():
            need(x.enabled==(t>=3000),'Lost motion lease')
            close(x.tau,-.1*max(0,t-r.end+1000)/1000.,1.e-12,'Torque marker')
        delay=first-10000-d['phase_us']
        need(delay==d['endpoint_us']-950,'Ramp start')
        rows.append(dict(**d,first_change_us=delay,first_torque_Nm=track[first].tau))
    failures={}
    for r,reason in invalid:
        track=tracks[r.name]
        result=[v for x in track.values() for v in x.messages if v!='ok']
        need(result==[reason] and all(x.tau==0. for x in track.values()) and track[r.end].enabled,
             'Bad correction escaped '+r.name)
        failures[r.name]=reason
    return rows,dict(executed=meta,rejections=failures)


def frames(trace,n,at):
    need(n==int(n) and n>0 and at==int(at) and (at==-1 or 0<=at<n and at%10==0),'Frame range')
    by={}
    # Display time is the END of a 50 us frame. Requests and latches use its start.
    for x in trace:
        j=round(x['ms']*20)-1
        close(x['ms'],(j+1)/20.,1.e-8,'Timestamp')
        need(0<=j<n and j not in by and x['latch']==(-1 if j<at else at),'Missing or shifted event')
        by[j]=x
    need(int(n)-1 in by and all(k in by for k in range(0,int(n),5)),'Lost request sample')
    return by


def asks(by,axis):
    seq=[]
    ended=False
    for j in sorted(by):
        q=by[j]
        enabled=q[axis+'_active']
        need(enabled in (0,1) and not (ended and enabled),'Unexpected restart')
        if not enabled:
            ended=True
            continue
        value=q[axis+'_request_uA']
        need(value==int(value),'Current format')
        if j%10==0:seq.append(int(value))
        else:need(value==seq[-1],'Command changed between position updates')
    need(len(seq)>=3,'No complete command interval')
    return seq


def residuals(samples):
    # Preserve the exact request values in integer microamps. Midpoints can be
    # half a microamp. There is deliberately no torque or load estimate here.
    holds=[abs(y-x) for x,y in zip(samples[::2],samples[1::2])]
    twice=[abs(x+z-2*y) for x,y,z in zip(samples[::2],samples[1::2],samples[2::2])]
    return dict(updates=len(samples),midpoints=len(holds),changes=sum(int(z>0) for z in holds),
                max_hold_error_A=max(holds)/1e6,bracketed=len(twice),
                max_linear_error_A=max(twice)/2e6)


def audit(tag,results,traces,queue):
    references=keyed(results,'case')
    markers=keyed(queue,'path','phase_us')
    amounts=[]
    events=[]
    for name,trace in split(traces).items():
        d=references[name]
        at=int(d['latch'])
        by=frames(trace,d['frames'],d['latch'])
        for a in ('H','arm'):
            seq=asks(by,a)
            amounts.append(dict(study=tag,case=name,axis=a,**residuals(seq)))
        if at<0:continue
        need(at>=10 and all(by[t]['H_active']==1 for t in (at-10,at)),'Latch during shutdown')
        peak=max(by,key=lambda t:by[t]['force_N'])
        close(by[peak]['force_N'],d['force_N'],1e-7,'Missed force peak')
        if 'peak' in d:need(d['peak']==peak,'Peak frame')
        phase=at*50%1000
        delays={k+'_us':markers[k,phase]['first_change_us'] for k in ('instant','host','state')}
        events.append(dict(study=tag,case=name,trigger_us=at*50,phase_us=phase,
                           seen_N=by[at]['seen_N'],peak_N=d['force_N'],
                           peak_frame_end_us_after=(peak+1-at)*50,
                           previous_A=by[at-10]['H_request_uA']/1e6,
                           request_A=by[at]['H_request_uA']/1e6,**delays))
    return amounts,events


def verify(record=False):
    inputs={}
    def data(name):return read(name,inputs)
    b=budget(data('fleet-motion'),data('intent-budget'),data('operating-audit-results'))
    queue,meta=run_queues(b)
    amounts,events=[],[]
    for tag in ('routed-arm','approach','progress'):
        values,alarms=audit(tag,data(tag+'-results'),data(tag+'-traces'),queue)
        amounts.extend(values)
        events.extend(alarms)
    need((len(queue),len(amounts),len(events))==(60,82,23),'Trace coverage changed')
    example=keyed(events,'study','case')['routed-arm','region_touch']
    need((example['trigger_us'],example['previous_A'],example['request_A'])==
         (139500,3.728156,-22.522986),'Review the contact reversal')
    metadata=dict(inputs=inputs,budget=b,receiver=meta,
        source={name:digest(HERE/name) for name in
                ('link_latency.py','reconcile.py','m4/arm_trial.cpp','plant/hand_stop.hpp',
                 'flex_arm.py','contact_stop.py','progress.py','m0/intention.c')},tables={})
    for label,table in [('queue',queue),('events',events),('requests',amounts)]:
        body=tab(table)
        metadata['tables'][label]=dict(sha256=data_hash(body.encode()),rows=len(table))
        save(EVIDENCE/('link-latency-'+label+'.csv'),body,record)
    save(EVIDENCE/'link-latency.json',canonical(metadata),record)
    print(len(queue),'timing cases, 3 rejected corrections,',len(events),
          'withdrawal triggers across',len(amounts)//2,'arm recordings. Separate tests.')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--record',action='store_true')
    verify(**vars(p.parse_args()))
