"""Replay current and travel votes with alternative mounted counters."""
import argparse
from dataclasses import replace
import numpy as np
from . import reflect as r
from .reflect import d,orig,travel,check,reg,rating,p,T
from ..controller import activity as flags

INPUTS=[*r.INPUTS,*travel.mon.INPUTS,travel.mon.__file__,r.__file__,__file__]
IDS=range(11100,11102)


def targets(edges,pairs):
    factor=4 if edges==8192 else 2 if edges>2400 else 1
    steps=max(3,round(.9*edges/360/factor))
    gap=max(1536,round((360*pairs/edges+3)*65536/360.))
    check(3<=steps<=6,'C comparison range')
    return factor,steps,gap


def alternatives(t,fn,history,only=r.FAMILIES):
    x=t.row.nominal
    # Use the catalog entry. The laboratory may compare that with the independent plant.
    pairs=d.c.learn.winding(x.b.motor).pairs
    raw,base=travel.p.signals(x,t.row.length())
    if t.episode=='moved':base=d.pos.sense(x,t.row.length(),'moved')
    rpm=rating.rpm(t.log['disk_kHz'])
    common=flags.features(t.signals,t.row.inputs[:,:,:3])
    electrical=flags.flags(common,flags.PROFILES[5])
    a=t.log
    hazard=int(a['first_bad']>=0 and t.event!='-')
    for name in only:
        if name=='HEDS':
            read=base.counts.copy()
            if t.episode in ('lost_optical','shared_angle'):read[t.at:]=read[t.at-1]
            codes=t.signals.optical
            edges=2000
            offset=0.
            why=''
            failed=a['exceeds_disk']
            maximum=12000.
            strength=1.
        else:
            if name not in history:history[name]=r.indexed(x,name,pairs)
            disc,model,why=history[name]
            records,_=r.trace(t,disc)
            read=sum(records)
            edges=disc.edges
            maximum=disc.limit()
            failed=int(rpm>maximum)
            offset=disc.e
            strength=model.fraction if model else ''
            angle=model.radians(read) if model else pairs*read*(T/edges)
            codes=d.gate.units(angle)
        # Grade angle error externally, never inside the controller.
        when=(np.arange(t.row.length())-.5)*d.sc.SLOT
        m=x.d.plant.machine
        truth=m.axis(d.pos.sweep(x.b,when)[0])*m.order
        error=np.max(abs(p.delta(codes*(T/65536),truth)))/r.DEG
        divisor,steps,adjust=targets(edges,pairs)
        identical,_=travel.when(fn,x.b.reader,raw,read//divisor,steps,False)
        new=replace(t.signals,optical=codes)
        residual=[flags.a.motion_test(new,n)[0] for n in (12,48)]
        absolute=d.gate.distance(codes,new.angle)
        for rule,gap,index in [('same',1536,True),('pitch',adjust,True),('free',adjust,False)]:
            status=electrical.copy()
            if index:compare=residual
            else:
                # No field fit, datum or factory offset in the travel-only rule.
                free=replace(t.signals,optical=d.gate.units((read%edges)*(T*pairs/edges)))
                compare=[flags.a.motion_test(free,n)[0] for n in (12,48)]
            status|=(compare[0]>gap)*flags.ANG12
            status|=(compare[1]>gap)*flags.ANG48
            if index:status|=(absolute>4608)*flags.ABS
            if rule=='same' and name=='HEDS':
                check(np.array_equal(status,flags.flags(common,travel.mon.PROFILE)),'baseline alarm')
            flag=d.first(status!=0)
            refused=int(bool(why) and index)
            request=travel.u.earlier(flag,identical,0 if refused else -1)
            z=d.shadow(t,request+1 if request>=0 else -1)
            premature=int(z['false'] or (0<=request<t.at and t.event!='-'))
            inside=int(rpm<=rating.LIMITS[x.b.reader] and not failed)
            credit=int(hazard and inside and not premature)
            yield dict(index=x.index,motor=x.b.motor,episode=t.episode,event=t.event,
                reader=x.b.reader,pairs=pairs,backup=name,rule=rule,grade=orig.groups(t.episode),
                sensor_rpm=rpm,main_fast=int(rpm>rating.LIMITS[x.b.reader]),other_fast=failed,
                ceiling_rpm=maximum,edges=edges,offset_mm=offset,first_bad=a['first_bad'],
                injected=t.at,raw_hazard=hazard,inside=inside,eligible=credit,refused=refused,
                quality=strength if index and name!='HEDS' else '',problem=why if index else '',
                peak_deg=error if index and not why else '',peak12=compare[0].max(),peak48=compare[1].max(),
                gap=gap,steps=steps,raw_decision=identical,prior=flag,cause=status[flag] if flag>=0 else 0,
                decision=request,premature=premature,credited_late=credit*z['unsafe'],
                lead=a['first_bad']-z['cut'] if credit and z['cut']>=0 else '',**z)


def summary(samples):
    out=[]
    for key,rows in orig.cc.group(samples,['backup','rule']):
        def total(col):return sum(q[col] for q in rows)
        healthy=[q for q in rows if q['event']=='-' and q['episode']!='moved']
        hazards=total('raw_hazard')
        out.append(dict(**key,n=len(rows),ordinary=len(healthy),early=sum(q['premature'] for q in healthy),
            premature=total('premature'),outside=sum(1-q['inside'] for q in rows),
            refused=total('refused'),hazards=hazards,unsupported=sum(q['raw_hazard']*(1-q['inside']) for q in rows),
            early_hazards=sum(q['raw_hazard']*q['inside']*q['premature'] for q in rows),
            eligible=total('eligible'),late=total('credited_late'),late_all=total('unsafe'),hidden=total('hidden'),
            min_lead=min([q['lead'] for q in rows if q['lead']!=''],default=''),
            healthy_max=max([q['peak_deg'] for q in healthy if q['peak_deg']!=''],default='')))
    return out


def exercise(fn,families=r.FAMILIES,older=False):
    def replay(trials):
        out=[]
        history={}
        for t in trials:
            ident=(t.log['index'],t.log['motor'],t.episode)
            if older and ident not in travel.f.TAIL and ident not in (
                    (6507,'M83','moving_stale'),(6507,'M83','low_stale')):continue
            out.extend(alternatives(t,fn,history,families))
        return out
    return replay


def run(record=False,workers=1):
    binary,info=travel.library()
    fn=travel.connect(binary)
    data,configs=d.experiments('selection',IDS,exercise(fn),workers,extra=True)
    prior,detail=d.experiments('confirmation',[5510,6005,6007,6507],exercise(fn,older=True),workers,
                               extra=True,only=('moving_stale','forward','low_stale'))
    check(len(data)==len(IDS)*8*43*len(r.FAMILIES)*3,'missing selection histories')
    check(len(prior)==6*len(r.FAMILIES)*3,'historical guard')
    table=summary(data)
    for row in table:print(row,flush=True)
    print('past',len(prior))
    files=orig.cc.write('disc',[('trials',data,True),('history',prior,False),('options',table,False),
        ('pitch',list(map(r.tolerances,[204,408])),False)],record)
    orig.receipt('disc',INPUTS,dict(library=info,selection=configs,earlier=detail),record,files)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    ap.add_argument('--workers',type=int,default=1)
    run(**vars(ap.parse_args()))
