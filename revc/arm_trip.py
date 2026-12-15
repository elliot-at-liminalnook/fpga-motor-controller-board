"""Compare an earlier signed current cutoff and a pre-pulse angle check.

All gates are hypothetical. The analog channel observes true phase current
with a bounded threshold and a lumped delay. It has no shared transducer
fault. No release credit or removal of the original trip.
"""
import argparse
import csv
from dataclasses import dataclass,replace
from functools import lru_cache
from itertools import product
import math
import subprocess as sp

from . import arm_bench as bench,trip_pair as pair,native
from .baseline import rounded,save,tab
from .held import HERE,EVIDENCE,digest,data_hash,canonical,need
arm=bench.arm
dc=arm.dc
EXTRA=(*bench.JUMP,'m4/phase_veto.hpp')
VARS='phase fallback at since level slope peak max_after'.split()
PROFILES=('old','high','late','lower','first','lowfirst')


@lru_cache(maxsize=10)
def profile(name):
    need(name in PROFILES,'Unknown divider')
    if name=='old':
        return dict(pos_A=0.,neg_A=0.,delay_ns=0.,large_k=0.,small_k=0.,growth_A_us=0.,
                    bound_A=0.,first_A=0.,normal_A=0.,kind='unchanged')
    lower=name in ('lower','lowfirst')
    first=name in ('first','lowfirst')
    # Keep the chosen resistors unchanged when sensitivity changes.
    c=pair.Case(sensor=500. if lower else 150.,normal=50. if lower else 63.)
    p=pair.score(c)
    extra=.350 if name=='late' else 0.
    def amperes(sign):
        if first:return p[sign+'_first_A']
        return p[sign+'_last_A']-c.delay*c.rate
    return dict(pos_A=amperes('positive'),neg_A=amperes('negative'),
        delay_ns=0. if first else (c.delay+extra)*1000.,large_k=p['large_k'],small_k=p['small_k'],
        growth_A_us=c.rate,bound_A=p['last_A']+extra*c.rate,first_A=p['first_A'],
        normal_A=c.normal,kind='earliest' if first else 'latest')


@dataclass(frozen=True)
class Trial(arm.Trial):
    gate:str='old'
    control:str='off'
    L:float=16.

    def motor(self,job):
        t=super().motor(job)
        return replace(t,inductance=self.L) if job=='H' else t

    def line(self):
        need(self.control in ('off','jump','change') and 8.8<=self.L<=16.,'Unsupported test')
        p=profile(self.gate)
        return super().line().rstrip()+' '+' '.join(str(p[k]) for k in ('pos_A','neg_A','delay_ns'))+'\n'


def trials():
    common=Trial('base',shoulder='backward',after=500)
    for i in (1,2,4):
        for g in ('old','high','late','lower'):
            yield replace(common,label=f'{g}_ref{i}',gate=g,steps=i)
    for v,l in ((26.1,8.8),(37.8,16.),(37.8,8.8)):
        for timing,g in product((960,1150,1640),('old','high','late','lower')):
            yield replace(common,label=f'{g}_{int(v*10)}_{int(l*10)}_{timing}',supply=v,
                          L=l,gate=g,fault=timing,after=160)
    # Can an early channel stop a legitimate movement?
    for volts,g,limit in product((26.1,37.8),('old','first','lowfirst'),(40,60)):
        yield Trial(f'valid_{int(volts*10)}_{g}_{limit}',supply=volts,travel=1360,
                    gate=g,limit=limit)
    for mode in ('off','jump','change'):
        for start in (400,480,630,810,960,1130,1240,1320,1360,1370,1500,1690,1930,2300):
            yield replace(common,label=f'{mode}_reverse_{start}',gate='high',control=mode,
                          fault=start,after=160)
        for effect in ('freeze','writer','common','lag','lost'):
            yield replace(common,label=mode+'_'+effect,gate='high',control=mode,shoulder=effect)
        yield Trial(mode+'_fast',travel=1360,limit=60,control=mode,gate='first')
        yield replace(common,label=mode+'_charged',control=mode,gate='high',supply=37.8,L=8.8)
        yield replace(common,label=mode+'_start',control=mode,gate='high',fault=400,after=1600)


def setup(wd):
    bench.patch(wd,'live.cpp',
        ('#include "execute.hpp"','#include "execute.hpp"\n#include "phase_veto.hpp"'),
        ('    double hold[5]{},elapsed_above=0.;','    PhaseVeto probe;\n    double hold[5]{},elapsed_above=0.;'),
        ('        if(elapsed_above>=333.333333e-9) {',
         '''        if(probe.observe(old,motor.i,frame*frame_s+local+duration,duration,
                         elapsed_above>=333.333333e-9)) {'''))
    bench.patch(wd,'arm_trial.cpp',
        ('        e.initialize(30.);','''        e.initialize(30.);
        double plus,minus,ns;
        require(bool(std::cin>>plus>>minus>>ns),"trip inputs");
        h.c.probe.configure(plus,minus,ns*1.e-9);'''),
        ('    std::string label;','''    std::ofstream notes("veto.log");
    notes<<std::setprecision(17);
    std::string label;'''),
        ('        arm.execute(label);','''        arm.execute(label);
        notes<<label;
        arm.h.c.probe.write(notes);
        notes<<"\\n";'''))


def evaluate(t,data,raw):
    a=arm.score(t,data)
    p=profile(t.gate)
    need(all(math.isfinite(v) for v in raw.values()),'Bad trip log')
    need(abs(raw['peak']-a['H_peak_A'])<1.e-5,'Unmatched peak current')
    triggered=a['H_trip']>=0
    phase=int(raw['phase'])
    backup=raw['fallback']==1.
    need(abs(phase)<=3 and raw['phase']==phase and raw['fallback'] in (0.,1.) and
         (raw['at']>=0.)==triggered==bool(phase or backup) and not(phase and backup),
         'Wrong trip source')
    wait=0.
    if triggered:
        need(abs(raw['at']/arm.DT-.5-a['H_trip'])<.500001,'Trip timestamp')
    if phase:
        positive=phase>0
        level=raw['level'] if positive else -raw['level']
        wait=(raw['at']-raw['since'])*1.e9
        need(raw['since']>=0. and level>=p['pos_A' if positive else 'neg_A'] and
             -.00001<=wait-p['delay_ns']<=arm.DT*1.e9/(1800*t.steps)+.00001,
             'Trip delay or threshold mismatch')
    delay=(raw['at']-t.fault*arm.DT)*1.e6 if triggered else ''
    return rounded(dict(case=t.label,guard=t.control,divider=t.gate,fault=t.shoulder,
        volts=t.supply,uH=t.L,limit_A=t.limit,steps=t.steps,inject=t.fault,frames=t.frames,**p,
        phase=phase,backup=int(backup),window_ns=wait,offset_us=delay,level_A=raw['level'],
        after_A=raw['max_after'],max_rate_A_us=raw['slope']*1.e-6,
        above=int(raw['peak']>pair.LIMIT),**{k:a[k] for k in
        ('H_peak_A','H_stop','H_flags','H_trip','arm_stop','H_last_active','arm_last_active',
         'H_busy_margin','arm_busy_margin','H_worst_current_A','H_max_speed','tip_peak_mm','excursion_mm')}))


def check(rows):
    d={r['case']:r for r in rows}
    need(len(rows)==len(d) and list(d)==[t.label for t in trials()],'Changed trip stimulus')
    with (EVIDENCE/'arm-trial-results.csv').open() as f:base={r['case']:r for r in csv.DictReader(f)}
    for new,old in (('old_ref1','H_backward'),('valid_261_old_40','region_fast40'),('valid_261_old_60','region_fast60')):
        need(all(d[new][k]==float(base[old][k]) for k in ('H_peak_A','H_stop','H_trip','arm_stop',
            'H_busy_margin','H_worst_current_A','tip_peak_mm','excursion_mm')),'Baseline mismatch '+new)
    for mode in ('jump','change'):
        need(d[mode+'_reverse_960']['H_flags']==256 and d[mode+'_reverse_960']['H_stop']==960,
             'Angle fault got through')
        need(d[mode+'_lost']['H_flags']==1,'Changed shutdown precedence')
    for g in ('old','high','late','lower'):
        group=[d[g+'_ref'+str(i)] for i in (1,2,4)]
        need(len({(r['phase'],r['H_trip'],r['H_stop']) for r in group})==1,'Inconsistent trip under refinement')


def analytic():
    exe,meta=native.compile_native('signed_trip',HERE/'test/phase_veto.cpp',[HERE/k for k in EXTRA])
    meta['result']=sp.check_output([str(exe)],text=True).strip()
    need(meta['result']=='6 signed dwells, original veto, angle boundaries and wrap','Check guards')
    return meta


def verify(record=False):
    suite=list(trials())
    rows=[]
    info=dict(inputs={k:digest(HERE/k) for k in ('arm_bench.py','arm_trip.py','trip_pair.py','arm_trial.py',
        'evidence/arm-trial-results.csv','evidence/trip-pair.json')},checks=analytic(),builds=[],packets=[])
    for control in ('off','jump','change'):
        with dc.build('arm_trial.cpp',(*arm.MECHANICS,*EXTRA)) as (wd,tool,build):
            setup(wd)
            core=bench.guard(wd,tool,control)
            adapted=bench.compile_arm(wd,tool,build)
            info['builds'].append(dict(core=core,base=build,inputs=adapted))
            selected=[t for t in suite if t.control==control]
            for j in range(0,len(selected),4):
                batch=selected[j:j+4]
                raw,entry=arm.packet(wd,tool,batch)
                extra,sha=bench.extras(wd,'veto.log',VARS,batch)
                info['packets'].append(dict(**entry,channel=sha))
                for case,data,v in zip(batch,raw,extra,strict=True):
                    r=evaluate(case,data,v)
                    rows.append(r)
                    print(case.label,r['H_peak_A'],r['H_stop'],r['H_flags'],r['phase'],flush=True)
    check(rows)
    out=tab(rows)
    info.update(sha256=data_hash(out.encode()),count=len(rows),calls=sum(2*t.frames for t in suite))
    save(EVIDENCE/'arm-trip.csv',out,record)
    save(EVIDENCE/'arm-trip.json',canonical(info),record)
    print(info['count'],'cases',info['calls'],'joint current updates')


if __name__=='__main__':
    args=argparse.ArgumentParser(description=__doc__)
    args.add_argument('--record',action='store_true')
    verify(**vars(args.parse_args()))
