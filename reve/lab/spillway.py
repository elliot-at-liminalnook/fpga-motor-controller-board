"""Recheck the hot clamp slope and compare the live cable energy with short-pulse data."""
from dataclasses import replace
from itertools import product
from unittest.mock import patch
import argparse
import numpy as np
from . import island_testbed as previous
from .island_testbed import i,k,cc,receipt,b,Trip,check
from .records import EVIDENCE

INPUTS=[*previous.INPUTS,previous.__file__,__file__,EVIDENCE/'island.json',
        'reve/reference/spillway.tsv',EVIDENCE/'spillway-sources.json','docs/rev-e/SPILLWAY-TEST.md']
LABELS=('short','long','bigger','pessimistic','pair','spread')
NATIVE=i.deck


def parameters(label,temp):
    scale=1.+.00103*(temp-25.)
    lookup={
        'short':[(58.8,.101)],'long':[(58.8,.468)],
        'bigger':[(58.9,(77.4-58.9)/85.3)],
        'pessimistic':[(58.9,1.5*(77.4-58.9)/85.3)],
        'pair':[(58.8,.468),(58.8,.468)],
        'spread':[(53.2,.468),(58.8,.468)]}
    return tuple((v*scale,r*scale) for v,r in lookup[label])


def discharge(I,standing,inductance,resistance,family,temperature):
    """Compute a closed piecewise solution using the actual current sharing interval."""
    eq=parameters(family,temperature)
    g=sum(1/r for _,r in eq)
    start=sum(v/r for v,r in eq)/g
    boundary=sum((eq[-1][0]-v)/r for v,r in eq)
    def lower(amps,knee,slope):
        return i.m.fw.tail(amps,standing,resistance,inductance,i.m.fw.Limit(knee,slope))
    top=lower(I,start,1/g)
    split=lower(min(I,boundary),start,1/g)
    low=lower(min(I,boundary),*eq[0])
    value={k:top[k]-split[k]+low[k] for k in ('duration','Q','I2t','sink','wire','source')}
    value['before']=top['before'] if I>boundary else low['before']
    return value


def tail(I,standing,L,R,label,temp):
    """Independent integral over current with exact break at second knee."""
    if I<0:
        diode=(.68,.005333333333) if temp==25 else (.53,.006)
        result=i.m.fw.tail(I,standing,R,L,i.m.fw.Limit(58.8,.101,*diode))
        half=i.m.fw.tail(.5*I,standing,R,L,i.m.fw.Limit(58.8,.101,*diode))
        eq=(diode,)
    else:
        eq=parameters(label,temp)
        result=discharge(I,standing,L,R,label,temp)
        half=discharge(.5*I,standing,L,R,label,temp)
    limit=sum((eq[-1][0]-v)/r for v,r in eq)
    amps=np.linspace(0.,abs(I),8193)
    if 0.<limit<abs(I):amps=np.sort(np.r_[amps,limit])
    voltage=eq[0][0]+eq[0][1]*amps
    if len(eq)==2:
        v0,r0=eq[0]
        v1,r1=eq[1]
        voltage=np.minimum(voltage,(amps*r0*r1+v0*r1+v1*r0)/(r1+r0))
    flows=np.array([np.maximum(0.,voltage-v)/z for v,z in eq])
    check(np.max(abs(flows.sum(0)-amps))<1.e-10,'split current')
    dt=L/(voltage-standing*np.sign(I)+amps*R)
    watts=voltage*flows
    energy=np.trapezoid(dt*watts,amps,axis=1)
    error=abs(energy.sum()-result['sink'])/result['sink']
    check(error<1.e-6 and abs(result['before']-voltage[-1]*np.sign(I))<1.e-9,
          'closed-form vs quadrature')
    return dict(amps=I,V=standing,uH=L*1.e6,ohm=R,label=label,temp=temp,
         us=result['duration']*1.e6,half_us=(result['duration']-half['duration'])*1.e6,
         V0=result['before'],line_mJ=result['wire']*1e3,from_supply_mJ=result['source']*1e3,
         stored_mJ=.5*L*I*I*1.e3,combined_mJ=result['sink']*1.e3,
         largest_mJ=energy.max()*1.e3,peak_part_A=flows.max(),peak_part_W=watts.max(),
         fraction=energy.max()/energy.sum(),error=error)


def clipping(a,xyce,label):
    text=NATIVE(a,xyce)
    if a.case!='local':return text
    tv=text.split('Btv ka 0 I={')[1].split(' -\n')[0]
    shapes=parameters(label,a.temp)
    calc=' + '.join(f'max(v(ka)-{v:.11g},0)/{r:.11g}' for v,r in shapes)
    # Compare slopes first. Keep the same combined pad capacitance.
    return text.replace('Btv ka 0 I={'+tv,'Btv ka 0 I={'+calc)


def soa(voltage,temp):
    """Manual lower guide to the 100 us upper and high-voltage boundaries."""
    v=np.maximum(voltage,30.)
    exponent=np.log(390./57)/np.log(100./30)
    return np.where(v<=100.,390*(v/30.)**(-exponent)*(175.-temp)/150.,0.)


def energy(a,t,z):
    # Check simultaneous terminal dissipation. Record excursions outside Vds
    # separately. Ignore reverse body conduction for the forward SOA screen.
    results={}
    for u in ('a','b'):
        v=z['ds'+u]
        amps=z['i'+u]
        eligible=(v>0.)&(v<=100.)&(amps>0.)
        ratio=np.divide(amps,soa(v,a.temp),where=eligible,out=np.zeros_like(v))
        index=np.argmax(ratio)
        watts=np.maximum(amps*v,0.)
        results.update({u+'_fraction':ratio[index],u+'_V':v[index],u+'_A':amps[index],
            u+'_over_ns':np.trapezoid((v>100).astype(float),t),
            u+'_above_mJ':np.trapezoid(watts*(v>100.),t)*1.e-6})
    return results


def series():
    hot=Trip(case='local',amps=72.,common_nH=3.,temp=125.,slow=True,gate_nH=8.,nH=20.,
             bulk_nH=8.,esl=3.,aux=False,sink=.52)
    for label in LABELS:
        yield replace(hot,tag=label),label,2
        yield replace(hot,tag=label+'_95',amps=95.),label,1
    for label in ('short','long','pair'):
        for key,kw in [('clamp',dict(nH=2.)),('charge',dict(aux=True)),('little',dict(nF=22.)),
                       ('damped',dict(nF=220.,esr=.25)),('gate',dict(rg=12.)),
                       ('stiff',dict(rg=3.3)),('cool',dict(temp=25.)),
                       ('shorter',dict(amps=66.)),('refine',dict(step=.125))]:
            yield replace(hot,tag=label+'_'+key,**kw),label,2 if key=='refine' else 1
    for step in (.5,.125):
        yield Trip(tag='missing'+str(step),step=step,reverse='absent'),'missing',2
    for case,sign in [('local',1),('external',-1)]:
        yield Trip(tag='model',amps=sign*72.,case=case,storage='supplier',step=.125),'short',2


def run(record=False):
    trials=[];logs=[]
    tails=[tail(a,V,L*1.e-6,.00205,l,t) for a,L,l,t in
        product((65.,72.,95.),(1.812,2.23,2.45,4.42),LABELS,(25.,125.)) for V in (42.,0.)]
    tails+=[tail(-a,V,L*1.e-6,.00205,'diode',t) for a,L,t,V in
        product((65.,72.,95.),(1.812,2.23,2.45,4.42),(25.,125.),(0.,3.,12.))]
    with k.solvers()as tools:
        for a,label,count in series():
            for xyce in (False,True)[:count]:
                audit={}
                original=i.grade
                def grade(c,t,z):
                    audit.update(energy(c,t,z))
                    return original(c,t,z)
                with patch.object(i,'deck',lambda c,x:clipping(c,x,label)),patch.object(i,'grade',grade):
                    row,_,log=i.trial(a,xyce)
                logs.append(log)
                trials.append(dict(row,clipping=label,**audit))
                print(len(trials),row['tag'],row['solver'],row['completed'],row.get('bounds'),
                      row.get('block_V'),flush=True)
    pairs=list(previous.pairs(trials))
    output=cc.write('spillway',[('leads',tails,False),('options',b.columns(trials),False),
                                ('pairs',pairs,False)],record)
    receipt('spillway',INPUTS,dict(solvers=tools,logs=logs,runs=len(trials),
              solved=sum(z['completed'] for z in trials)),record,output)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    run(**vars(ap.parse_args()))
