"""Run the motion queue and a separately encoded monitor command on a moving drive."""
import argparse
import dataclasses as dc
from statistics import fmean
import math
import struct
from . import messages as msg,intention as io,referee as rf,exchange as ex
from . import sentry,earlier,acquired,m4run,ranges
from .held import HERE,WORK,EVIDENCE,need,digest,data_hash,canonical
from .baseline import rounded,save,tab

BASE=4294962000
MOTION=0x1000080000000003
LEN=840
SCALE={'P':.140,'arm':.320,'H':.576}
SPACING={'P':.00067138671875,'arm':.0030517578125,'H':.006103515625}
SLOT={'P':0,'arm':2,'H6':1,'H7':3}
FIELDS=('epoch accepted denied code state cause published declined missing inhibited closed '
        'desired_u8 request_uA sent_uA angle speed supply a b c').split()
EXTRA=(*sentry.EXTRA,'m4/sentry.cpp','m0/intention.c','m0/intent_cpu.hpp',
       'network/route.hpp','network/message.hpp','network/permit.hpp')
PAIR=struct.Struct('<III48s48s')


def shape(index):
    if index<=2:return 0.
    if index<=8:return (index-2)/6.
    if index<=14:return 1.
    if index<=26:return (20-index)/6.
    if index<=32:return -1.
    if index<=38:return (index-38)/6.
    return 0.


def alter(p,at):
    return p[:at]+bytes([p[at]^1])+p[at+1:]


def traffic(trial,fault):
    cfg=dc.replace(io.Bound(),slot=SLOT[trial.path])
    axis,profile=cfg.keys[cfg.slot]
    scale=SCALE[trial.run.motor]
    step=SPACING[trial.run.motor]
    stream=bytearray(cfg.native())
    for j in range(LEN//20+2):
        amps=trial.run.request*shape(j)
        torque=round(amps*scale*1.e6)
        q=round(amps/step)
        if fault in ('main_sign','common_sign'):torque=-torque
        if fault in ('second_sign','common_sign'):q=-q
        if fault=='gain':torque=round(torque*1.2)
        due=BASE+j*1000
        seq=j+1
        m=msg.Packet(1,axis,1,profile,MOTION,seq,due,(0,0,torque,0,0))
        incoming=300
        check=900
        indication=0
        positions=[0]*4
        positions[cfg.slot]=q
        selected=cfg
        if j==15:
            if fault=='other_motor':
                selected=dc.replace(cfg,keys=tuple(k if x==cfg.slot else (50+x,1)
                                                     for x,k in enumerate(cfg.keys)))
            if fault=='previous':seq-=1
            if fault=='edge_permit':check=950
            if fault=='edge_motion':incoming=950
            if fault=='late':check=1000
            if fault=='late_motion':incoming=1000
            if fault=='miss_motion':incoming=0xffffffff
            if fault=='miss_permit':check=0xffffffff
            if fault=='status':indication=1
        if j>=15 and fault=='motion_stops':incoming=0xffffffff
        grant=io.encode(selected,seq,due,positions)
        if j==15 and fault=='crc':grant=alter(grant,34)
        stream.extend(PAIR.pack(incoming,check,indication,m.encode(),grant))
    return bytes(stream)


def case(p='H6',fault='ok',kind='work',speed=.25,angle=38.,seed=1):
    # The fixture imposes a speed ramp. The power-stage current responds
    # to the executed pulses. It cannot tell us the actual joint torque.
    enabled=fault if fault in ('wrong','zero','common','angle') else 'ok'
    t=rf.setup(p,f'authority_{fault}_{kind}_{speed}',kind if isinstance(kind,str) else 'work',speed,angle,enabled,seed,
               LEN,240,enabled=7,midpoint=1)
    if not isinstance(kind,str):
        t=dc.replace(t,drive=dc.replace(t.drive,analog=dc.replace(t.drive.analog,
                          run=dc.replace(t.run,request=kind))))
    if speed:t=dc.replace(t,drive=dc.replace(t.drive,acceleration=ranges.PROF[t.run.motor]['accel']))
    return t,fault


def trial_text(t,fault):
    return t.line().rstrip()+f' {SCALE[t.run.motor]} {fault} 240\n'


def consume(t,lines):
    data=[]
    n=len(rf.FIELDS)
    for k in range(LEN):
        words=next(lines).split()
        a=rf.read(t.name,k,' '.join(words[:n]))
        numbers=words[n:]
        controls=dict(zip(sentry.BITS+FIELDS,numbers,strict=True))
        a.update({key:float(value) if key in ('angle','speed','supply') else int(value)
                  for key,value in controls.items()})
        data.append(a)
    return data


def execute(items,mutation=False):
    with m4run.test_program('paired_input.cpp',EXTRA) as (wd,tool,info):
        if mutation:
            tool(*m4run.CXX,'-DOMIT_QUEUE_INHIBIT','m4/paired_input.cpp','-l:libunicorn.so.2','-o','simulation')
        info['reader']=acquired.compile_collector(wd,tool,'m4/assemble.c')
        for name in ('step','collect'):
            costs=earlier.table(tool('objdump','-d',name+'.o'))
            (wd/(name+'.cost')).write_text(costs)
        info['watch']=sentry.compile_code(tool,wd,'paired')
        info['permit']=ex.single(wd,tool,'permit','m0/intention.c','intention',sentry.M0)
        info['inputs']=[]
        for i in range(0,len(items),10):
            rows=items[i:i+10]
            body=''.join(trial_text(t,err) for t,err in rows)
            wire=b''.join(traffic(t,err) for t,err in rows)
            (wd/'jobs').write_text(body)
            (wd/'traffic').write_bytes(wire)
            result=tool('bash','-ec','exec ./simulation <jobs')
            info['inputs'].append(dict(stimulus=data_hash(body.encode()),frames=data_hash(wire),
                                          response=data_hash(result.encode())))
            lines=iter(result.splitlines())
            for t,f in rows:yield t,f,consume(t,lines),info
            need(next(lines,None) is None,'Trailing records')

def experiments():
    for p in rf.CONFIGS:
        motor='H' if p.startswith('H') else p
        small=ranges.TINY[motor]
        for speed in (0.,-.25,.25):
            for level in ('zero',small,'work','peak'):
                yield case(p,'ok',level,speed)
        for issue in ('wrong','zero','angle','common','main_sign','second_sign','common_sign','gain',
                      'crc','other_motor','previous','late','edge_permit','status','late_motion',
                      'edge_motion','miss_motion','motion_stops','miss_permit','stop','clock','supply'):
            yield case(p,issue)
        for amount in (small,*[ranges.PROF[motor]['span']*v for v in (.005,.01,.0125,.015,.02,.025)]):
            yield case(p,'main_sign',amount)
        yield case(p,'wrong',small)
    for seed in range(2,33):
        yield case('H6','main_sign',1.,seed=seed)


def audit(t,f,rows):
    def first(key,positive=True):
        return next((r['frame'] for r in rows if bool(r[key])==positive),-1)
    monitor=first('off')
    off=first('active',False)
    closed=first('closed')
    last=rows[-1]
    # The count may not change after the common inhibition boundary.
    if closed>=0:
        for r in rows[closed:]:
            need(r['closed'] and not r['sent_uA'] and not r['active'] and
                 r['accepted']==last['accepted'] and r['published']==last['published'],
                 'Post-inhibit packet activated')
    if off>=0:need(off==closed,'Stop not propagated to both queues')
    history=[0.]*5
    prior=latched=0
    diff=[]
    disagreed=0
    for i,r in enumerate(rows):
        need(math.isfinite(r['speed']) and math.isfinite(r['angle']),'Motion state')
        soft,hard=rf.reference(r,history,ranges.PROF[t.run.motor]['span'])
        latched|=hard|(soft&prior)
        prior=soft
        need((soft,hard,latched)==(r['warning'],r['immediate'],r['latched']),'Reference mismatch')
        if not r['active']:continue
        disagreed+=int(r['off']!=latched)
        at=i//20
        start=t.run.request*shape(at)
        end=t.run.request*shape(at+1)
        want=start+(end-start)*(i%20)/20
        q=-want if f in ('second_sign','common_sign') else want
        need(abs(r['grant']-q)<=SPACING[t.run.motor]+1.e-8,'Unbound grant '+t.name)
        if f not in ('miss_motion','motion_stops','late_motion'):
            a=-want if f in ('main_sign','common_sign') else want
            if f=='gain':a*=1.2
            need(abs(r['request_uA']-a*1.e6)<=1.+.6/SCALE[t.run.motor],'Queue interpolation')
        diff.append(abs(r['sent_uA']*1.e-6-r['grant']))
    if f in ('stop','clock','supply'):need(off==240,'Independent fault response')
    if f in ('crc','other_motor','previous','late','status','miss_permit'):
        need(off==280 and first('missing')==280,'Expired permission table')
    if f=='late_motion':need(first('denied')==280,'Late motion admission')
    if f in ('edge_permit','edge_motion'):need(not last['denied'] and not last['declined'],'Boundary loss')
    intervals=[]
    for j in (180,550):
        sample=[r['winding'] for r in rows[j:j+70] if r['active']]
        intervals.append(fmean(sample) if len(sample)==70 else '')
    origin=240 if f in ('stop','supply','clock','wrong','zero','angle','common') else (
               280 if f in ('miss_permit','late','crc','other_motor','status','previous','motion_stops',
                       'miss_motion','late_motion') else 40)
    exact=first('latched')
    j=next((r['frame'] for r in rows if r['active'] and r['off']!=r['latched']),-1)
    boundary={}
    if j>=0:
        boundary=rows[j]
    return rounded(dict(name=t.name,motor=t.path,request_A=t.run.request,issue=f,seed=t.seed,
        speed_rad_s=t.run.speed,frame_count=len(rows),origin=origin,full_pos_A=intervals[0],
        full_neg_A=intervals[1],diff_A=max(diff,default=0.),
        monitor=monitor,off=off,latency_us=(off-origin)*50 if off>=origin else '',closed=closed,
        refused=first('denied'),permit_failed=first('declined'),expired=first('missing'),
        commands=last['accepted'],intents=last['published'],rounding=disagreed,
        reference=exact if exact>=0 and rows[exact]['active'] else -1,first_difference=j,
        floating_q=boundary.get('q',''),
        fixed_q=boundary['q8']*SPACING[t.run.motor] if boundary else '',
        target=boundary.get('grant',''),
        peak_A=max(r['peak'] for r in rows),q_after_A=max(abs(r['winding']) for r in rows[origin:]),
        maximum_speed=max(abs(r['speed']) for r in rows),angle_rad=last['angle']-rows[0]['angle']))


def display(t,f,stream,profile='observer'):
    for r in stream:
        yield rounded(dict(label=profile,motor=t.path,case=f,amplitude=t.run.request,
                      **{k:r[k] for k in ('frame','active','winding','peak','estimate','grant',
                        'desired_u8','sent_uA','speed','angle','supply','a','b','c',
                        'soft','off','closed','cause','epoch','published')}))


def run(items):
    output=[]
    points=[]
    need(len({t.name for t,f in items})==len(items),'Colliding jobs')
    for t,f,records,info in execute(items):
        row=audit(t,f,records)
        output.append(row)
        if t.path=='H6' and t.run.speed>0 and (
              t.run.request==30. and f in ('ok','wrong','common_sign','miss_motion','miss_permit','clock')
              or t.run.request==.05 and f in ('ok','main_sign')):
            points.extend(display(t,f,records))
        if len(output)%20==0:print('Matched',len(output),'drive jobs',flush=True)
    return output,points,info


def verify(record=False):
    items=list(experiments())
    rows,points,info=run(items)
    mutation=[]
    for t,f,records,mutant in execute([case(p,'wrong') for p in rf.CONFIGS],True):
        first=next(i for i,x in enumerate(records) if not x['active'])
        before=records[first]['accepted']
        after=records[-1]['accepted']
        need(after>before and not any(r['active'] for r in records[first:]),'Queue mutation escaped')
        mutation.append(dict(motor=t.path,first_disabled=first,old_count=before,final_count=after))
    need(all(x['off']==-1 for x in rows if x['issue']=='ok'),'False stop')
    need(all(x['off']<0 and x['full_pos_A']<0 for x in rows if x['issue']=='common_sign'),
         'Coherent sign control missing')
    info.update(queue_mutants=mutation,mutation=mutant['inputs'],cases=len(rows),
           tables=[data_hash(tab(x).encode()) for x in (rows,points)],
           evidence={s:digest(HERE/s) for s in ('dual_input.py','intention.py','referee.py','messages.py',
                    'evidence/intent.json','evidence/intent-budget.json','evidence/route.json')})
    save(EVIDENCE/'dual-input.csv',tab(rows),record)
    save(EVIDENCE/'dual-points.csv',tab(points),record)
    save(EVIDENCE/'dual-input.json',canonical(info),record)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--record',action='store_true')
    verify(p.parse_args().record)
