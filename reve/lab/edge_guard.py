"""Use a lower count threshold on the 816-edge wheel. No change to reference C source."""
from dataclasses import replace
from itertools import product
from types import SimpleNamespace
import argparse
import numpy as np
from . import disc_stress as stress
from .disc_stress import held,orig,d,r,p,check
from .disc_held import base,travel
from ..controller import axis_proof as ax

INPUTS=[*stress.INPUTS,stress.__file__,__file__,ax.__file__,orig.EVIDENCE/'disc_held.json',
        'docs/rev-e/EDGE-CHECK-TEST.md']
OLDER=((11113,'M83'),(11114,'MAD'),(6005,'MAD'),(6007,'M83'),(6507,'M83'))
CHALLENGE=range(11180,11212)
FRESH=range(11220,11224)


def when(fn,reader,word,pos,step):
    # Existing C uses 3..6 integer units. Two units per physical edge.
    # Check there is no half-circle alias on these records.
    check(int(pos.max()-pos.min())<16384,'count displacement')
    return travel.when(fn,reader,word,2*pos,2*step,False)[0]


def oracle(reader,word,pos,step):
    _,age,words=travel.f.policy(reader)
    k=np.arange(0,len(word),3)
    k=k[k>=age]
    raw=word[k]
    changed=raw!=np.roll(raw,1)
    changed[0]=True
    j=np.arange(len(k))
    anchor=np.maximum.accumulate(np.where(changed,j,0))
    travel_edges=abs(pos[k-age]-pos[k[anchor]-age])
    alarms=k[(j-anchor+1>=words)&(travel_edges>=step)]
    return int(alarms[0]) if len(alarms) else -1


def counter(i,motor,scene):
    # Reconstruct the mechanical inputs of the independent absolute reader fixture.
    v=d.c
    name,case,stress0,speed=scene
    j=list(v.DUTY).index(motor)
    rng=p.rng('challenge',i,'mechanics',39179+j)
    b=v.Spec(motor=motor,case=case,n=1440 if case=='collision' else 800,
             v=speed,initial=rng.uniform(-np.pi,np.pi),phase=rng.uniform(-np.pi,np.pi))
    x=SimpleNamespace(b=b,index=i,lot='challenge')
    disc=r.device(x,'K')
    t=(np.arange(b.n*3)-.5)*d.sc.SLOT
    return sum(disc.observe(lambda u:d.pos.sweep(b,u),t,disc.jitter))


def scenes(fn):
    for i,motor,scene in product(CHALLENGE,d.c.DUTY,travel.SCENES):
        label,reader,raw,_,at=travel.p.sensor('challenge',i,motor,scene)
        pos=counter(i,motor,scene)
        changed=travel.n.variations(at,p.SENSORS[reader][1],raw,pos)
        for step in (2,3):
            times={k:when(fn,reader,*v,step) for k,v in changed.items() if k in
                   ('healthy','freeze','both','jitter','disk','edge','three')}
            check(times['healthy']==oracle(reader,raw,pos,step) and
                  times['freeze']==oracle(reader,*changed['freeze'],step),'raw alignment')
            yield dict(id=i,motor=motor,task=label,reader=reader,step=step,at=at,
                moving=int(label not in ('still','rest_trigger')),span=int(np.ptp(pos[at:])),**times)


def live(fn,old=False):
    def collect(trials):
        history,addon={},{}
        data=[]
        for t in trials:
            x=t.row.nominal
            if old and (x.index,x.b.motor) not in OLDER:continue
            table=list(base.alternatives(t,fn,history,only=('K','capacitive')))
            oldmap={item['backup']:item for item in table if item['rule']=='same'}
            corrected=next(held.extend(t,fn,oldmap,addon))
            censored,zero,rom,reason=addon['K']
            pos=sum(r.trace(t,censored)[0])
            word=travel.p.signals(x,t.log['inputs'])[0]
            selected=when(fn,x.b.reader,word,pos,2)
            check(selected==oracle(x.b.reader,word,pos,2)
                    and when(fn,x.b.reader,word,pos,3)==corrected['raw_decision'],'new edge policy')
            request=travel.u.earlier(selected,corrected['prior'],0 if corrected['refused'] else -1)
            z=d.shadow(t,request+1 if request>=0 else -1)
            premature=int(z['false'] or (0<=request<t.at and t.event!='-'))
            credit=int(corrected['raw_hazard'] and corrected['inside'] and not premature)
            new=dict(corrected,rule='two',steps=2,raw_decision=selected,
                eligible=credit,premature=premature,decision=request,credited_late=credit*z['unsafe'],
                lead=corrected['first_bad']-z['cut'] if credit and z['cut']>=0 else '',**z)
            data.extend([corrected,new,oldmap['capacitive']])
        return data
    return collect


def directions():
    for i,motor in product(range(11260,11268),d.c.DUTY):
        x=stress.sample(motor,i)
        reg=r.device(x,'K')
        for label in ('base','swap_leads','rotate_leads','wrong_revision','copied','shared_reversal'):
            pair=stress.recorded(x,reg,'swap_leads' if label=='shared_reversal' else label).register
            sign=x.d.plant.machine.order
            # Test fixture injects an independently assumed signed record.
            primary=ax.Evidence('marked','witnessed_direction','a',d.c.learn.winding(motor).pairs,
                sign*(-1 if label=='shared_reversal' else 1),0.,True)
            secondary=ax.Evidence('marked' if label=='copied' else 'meter','voltage_counter',
                'b' if label=='wrong_revision' else 'a',pair.pairs,pair.hand,0.,True)
            reply=ax.mismatch('a',primary,secondary)
            yield dict(id=i,motor=motor,test=label,expected=primary.sequence,derived=secondary.sequence,
                        refused=int(bool(reply)),why=reply)


def run(workers=1,record=False):
    binary,info=travel.library()
    fn=travel.connect(binary)
    data,config=d.experiments('confirmation',FRESH,live(fn),workers,extra=True)
    past,meta=d.experiments('confirmation',sorted({k[0] for k in OLDER}),live(fn,True),
                            workers,extra=True,only=('low_stale',))
    noisy=list(scenes(fn))
    table=base.summary(data)
    for line in table:print(line)
    check(len(data)==len(FRESH)*8*43*3 and len(past)==len(OLDER)*3 and
          len(noisy)==len(CHALLENGE)*8*35*2,'history count')
    files=orig.cc.write('edge_guard',[('options',table,False),('trials',data,True),
                ('earlier',past,False),('noisy',noisy,True),('direction',list(directions()),False)],record)
    orig.receipt('edge_guard',INPUTS,dict(library=info,confirmation=config,earlier=meta,
                 challenge=list(CHALLENGE),scenes=len(noisy)),record,files)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    ap.add_argument('--workers',type=int,default=1)
    run(**vars(ap.parse_args()))
