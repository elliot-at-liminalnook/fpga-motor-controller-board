"""Independent held trials for cheap angle witnesses. Leave the original alarms in the tables."""
from dataclasses import replace
import argparse
import numpy as np
from . import disc_trials as base
from .disc_trials import d,orig,r,travel,check,rating,flags,p,T
from ..controller import disc_map

IDS=range(11110,11116)
INPUTS=[*base.INPUTS,base.__file__,disc_map.__file__,__file__,
        'docs/rev-e/DISC-HELD-TEST.md',orig.EVIDENCE/'disc.json']


def fit(x,name,pairs):
    disc=r.device(x,name)
    try:
        model=disc_map.estimate(disc.edges,*r.turn(x,disc),pairs)
        return disc,model,model.table(),''
    except ValueError as exc:return disc,None,None,str(exc)


def extend(t,fn,old,history):
    x=t.row.nominal
    pairs=d.c.learn.winding(x.b.motor).pairs
    bits=flags.features(t.signals,t.row.inputs[:,:,:3])
    electric=flags.flags(bits,flags.PROFILES[5])
    time=(np.arange(t.row.length())-.5)*d.sc.SLOT
    m=x.d.plant.machine
    target=m.axis(d.pos.sweep(x.b,time)[0])*m.order
    for name in ('K','KK','P','PP'):
        if name not in history:history[name]=fit(x,name,pairs)
        disc,model,rom,why=history[name]
        data,_=r.trace(t,disc)
        counter=sum(data)
        width=disc_map.limit(disc.edges,len(disc.heads),pairs)
        row=old[name]
        denied=int(rom is None)
        stamp=rom[counter%disc.edges].astype(np.int32) if rom is not None else np.zeros_like(counter)
        refined=replace(t.signals,optical=stamp)
        error=np.max(abs(p.delta(stamp*(T/65536),target)))/r.DEG
        a,b=[flags.a.motion_test(refined,n)[0] for n in (12,48)]
        score=electric.copy()
        score|=(a>width)*flags.ANG12
        score|=(b>width)*flags.ANG48
        score|=(d.gate.distance(refined.angle,stamp)>4608)*flags.ABS
        flag=d.first(score!=0)
        request=travel.u.earlier(flag,row['raw_decision'],0 if denied else -1)
        z=d.shadow(t,request+1 if request>=0 else -1)
        premature=int(z['false'] or (0<=request<t.at and t.event!='-'))
        credit=int(row['raw_hazard'] and row['inside'] and not premature)
        yield dict(row,rule='mapped',eligible=credit,refused=denied,
            quality=model.register.fraction if model else '',problem=why,
            peak_deg=error if model else '',peak12=a.max(),peak48=b.max(),gap=width,
            prior=flag,cause=score[flag] if flag>=0 else 0,decision=request,
            premature=premature,credited_late=credit*z['unsafe'],
            lead=row['first_bad']-z['cut'] if credit and z['cut']>=0 else '',**z)


def bench(fn,older=False):
    def run(tests):
        history,addon={},{}
        rows=[]
        for t in tests:
            key=(t.log['index'],t.log['motor'],t.episode)
            if older and key not in travel.f.TAIL and key not in (
                    (6507,'M83','moving_stale'),(6507,'M83','low_stale')):continue
            comparison=list(base.alternatives(t,fn,history))
            rows.extend(comparison)
            rows.extend(extend(t,fn,{v['backup']:v for v in comparison if v['rule']=='same'},addon))
        return rows
    return run


def run(record=False,workers=1):
    binary,info=travel.library()
    fn=travel.connect(binary)
    data,config=d.experiments('confirmation',IDS,bench(fn),workers,extra=True)
    past,detail=d.experiments('confirmation',[5510,6005,6007,6507],bench(fn,True),workers,
                              extra=True,only=('moving_stale','forward','low_stale'))
    check(len(data)==len(IDS)*8*43*22 and len(past)==6*22,'bench count')
    table=base.summary(data)
    for item in table:print(item,flush=True)
    files=orig.cc.write('disc_held',[('trials',data,True),('history',past,False),('options',table,False)],record)
    orig.receipt('disc_held',INPUTS,dict(library=info,confirmation=config,earlier=detail),record,files)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    ap.add_argument('--workers',type=int,default=1)
    run(**vars(ap.parse_args()))
