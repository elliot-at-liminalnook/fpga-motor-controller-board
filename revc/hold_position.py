"""Test a bounded transmission correction near a requested stop."""
import argparse
import math
import json
from dataclasses import dataclass,replace
from itertools import product
from . import gearbox as g, joint, tactile
from .held import HERE,EVIDENCE,need,digest,data_hash,canonical
from .baseline import save,tab,rounded
from .variants import unique,scratch

BANDS=(0.,.0005,.001,.002)
REGULAR=.001
FILES=(*tactile.EXTRA,'tools/tactile.cpp','plant/friction.hpp')


def bench():
    p=g.bench()
    s=p.read_text()
    s='#include "../../../plant/friction.hpp"\n'+s
    s=unique(s,'    y.job.read(std::cin);','''    double band, expected;
    if(!(std::cin>>band>>expected)) throw std::logic_error("compensation");
    y.job.read(std::cin);''')
    return scratch(p,unique(s,'servo[a].update(word,ref)',
              'friction::update(servo[a],word,ref,band,expected)'))


@dataclass(frozen=True)
class Correction(g.Move):
    band:float=REGULAR
    estimate:float=.90

    @property
    def key(self):
        return super().key+'_b'+str(round(self.band*1.e6))

    def line(self):
        raw=super().line()
        token=' '+self.task+' '
        need(self.band in BANDS and 0.<self.estimate<=1.,'Hold configuration')
        return unique(raw,token,f' {self.band} {self.estimate}'+token)


def error(hold,gains,real,estimated,drag,band):
    """Largest positive and negative errors permitting static equilibrium.

    For positive gravity the motor at rest may balance anywhere between
    the reverse and forward drive torques. q error is target minus output.
    """
    need(hold>drag>=0 and gains>0 and 0.<real<=1. and 0.<estimated<=1.
         and band>=0.,'Static hold inputs')
    def root(m):
        def command(q):
            weight=1. if not band else max(-1.,min(1.,q/band))
            scale=1.+weight*((1./estimated-1.) if weight>=0 else (1.-estimated))
            return (hold+gains*q)*scale
        lo,hi=-hold/gains,(m/estimated)/gains
        for _ in range(60):
            mid=.5*(lo+hi)
            if command(mid)<m:lo=mid
            else:hi=mid
        need(abs(command(hi)-m)<1.e-7,'Hold root')
        return hi
    return root((hold-drag)*real),root((hold+drag)/real)


def static_cases():
    for ratio,eff,eta,drag,band in product((8,12),(.75,.8,.85,.9,.95,1.),(.8,.9,1.),(0.,.864),BANDS):
        c=Correction(actual=ratio,band=band,estimate=eta,efficiency=eff)
        k=c.inertia*(math.tau*c.bandwidth)**2
        low,high=error(c.rating,k,eff,eta,drag,band)
        yield rounded(dict(reduction=ratio,efficiency=eff,estimate=eta,drag_Nm=drag,band_mrad=band*1.e3,
               K=k,low_mrad=low*1.e3,high_mrad=high*1.e3,bound_mrad=1.e3*max(abs(low),abs(high))))


def jobs():
    for ratio in (8,12):
        ref=Correction(actual=ratio,gravity=1.,label='gravity')
        for band in BANDS:yield replace(ref,band=band)
        for target in (
            replace(ref,label='slow',acceleration=.49,T=.068/.7,periods=5550),
            replace(ref,label='low_eta',efficiency=.80),
            replace(ref,label='high_eta',efficiency=.98),
            replace(ref,label='light_load',gravity=.25),
            replace(ref,label='more_drag',drag=.05),
            replace(ref,label='underestimate',gravity_ff=.85),
            replace(ref,label='overestimate',gravity_ff=1.15),
            replace(ref,label='tiny',acceleration=.05,gravity=0.),
            replace(ref,label='touch',task='wall',gain=-.8,cap=.9,gravity=0.),
            replace(ref,label='lost',fault='lost',event=1800,periods=2400),
        ):
            for b in (0.,REGULAR):
                yield replace(target,band=b)


def execute():
    trials=list(jobs())
    sets=[]
    path=HERE/'out'/'held_motion'
    path.mkdir(parents=True,exist_ok=True)
    for offset in range(0,len(trials),4):
        cases=trials[offset:offset+4]
        raw,meta=joint.exercise(cases,g.design(),label='friction',bench=bench(),extra=FILES)
        meta['table']=tactile.KEYS
        hashes={}
        for c,rows in joint.split(cases,raw,tactile.KEYS):
            body=tab(rows)
            f=path/(c.key+'.csv')
            f.write_text(body)
            hashes[c.key]=digest(f)
        sets.append(dict(record=meta,traces=hashes))
        print('Position',*hashes,flush=True)
    save(path/'sets.json',canonical(sets),True)
    return sets

def tail_metrics(c,data,a):
    fs=joint.RATE
    def samp(field):return [x[a+'_'+field] for x in data]
    settled=data[-int(.01*fs):]
    # One distinct update every 500 us. Check the actual voltage grant and
    # sensor response from every 50 us frame in the same interval.
    me=samp('command')[::10]
    final=me[-20:]
    near=me[round((.012+.025+2*c.T-.005)*fs/10):]
    def delta(xs):
        return max((abs(b-a) for a,b in zip(xs,xs[1:])),default='')
    def extent(k):
        series=[x[a+'_'+k] for x in settled]
        return max(series)-min(series)
    reference=0.
    if c.gravity:reference=c.gravity*c.rating/(c.rig.actual*c.rig.p['kt'])
    return dict(band_mrad=c.band*1.e3,episode=c.label,eta=c.efficiency,estimated_eta=c.estimate,
         gravity_scale=c.gravity_ff,hold_A=reference,
         command_change_A=delta(me),arrival_change_A=delta(near),
         final_command_mean_A=sum(final)/len(final),final_command_pp_A=max(final)-min(final),
         final_motion_urad=extent('output')*1.e6,final_force_pp_Nm=extent('transmitted'),
         final_feedback_pp_A=extent('iq'),
         final_error_mrad=abs(data[-1][a+'_output'])*1000.)


def check(groups):
    trials=list(jobs())
    root=HERE/'out/held_motion'
    hashes={k:v for group in groups for k,v in group['traces'].items()}
    need(len(hashes)==len(trials)==48 and len(groups)==12,'Incomplete rest trials')
    old=json.loads((EVIDENCE/'gearbox.json').read_text())
    initial={k:v for group in old['groups'] for k,v in group['traces'].items()}
    rows=[]
    for c in trials:
        path=root/(c.key+'.csv')
        need(hashes[c.key]==digest(path),'Rest trial hash')
        if c.band==0. and c.label in ('gravity','tiny','slow','touch'):
            earlier={'slow':'loaded_slow','touch':'wall'}.get(c.label,c.label)
            need(hashes[c.key]==initial[f'g{c.actual}_{earlier}'],'Zero correction did not replay '+c.key)
        data=g.records(c,path)
        for a in ('a','b'):
            r=g.summarize(c,data,a)
            need(all(abs(s[a+'_command'])<=c.rig.current_cap+1.e-9 for s in data),
                 'Position task escaped its command limit')
            if c.fault=='lost':
                need(r['live']==int(a=='b'),'Lost command isolation')
            rows.append(rounded(r|tail_metrics(c,data,a)))
    return rows


def export(groups,rows,record):
    limits=list(static_cases())
    need(len(limits)==288 and len(rows)==96,'Coverage')
    doc=dict(sources={k:digest(HERE/k) for k in ('hold_position.py','gearbox.py','tactile.py',
            'joint.py','evidence/friction-test.json','evidence/gearbox.json')},groups=groups,tables={})
    for name,values in [('trial',rows),('static',limits)]:
        body=tab(values)
        doc['tables'][name]=data_hash(body.encode())
        save(EVIDENCE/f'hold-position-{name}.csv',body,record)
    save(EVIDENCE/'hold-position.json',canonical(doc),record)
    print(len(limits),'static equilibria and',len(rows),'simulated outputs. Recheck actual friction.')


def verify(record=False):
    sets=execute()
    export(sets,check(sets),record)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--record',action='store_true')
    verify(p.parse_args().record)
