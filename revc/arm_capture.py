"""Deliver actual capture and current calculations to both moving joints.

Run the direct signal in parallel for diagnosis. Model switching, hold,
noise and clock allowance separately from executed processor functions.
"""
import argparse
from contextlib import contextmanager
import csv
from dataclasses import dataclass,replace
from itertools import product
import math
from . import arm_trip as trip,joined,acquired,earlier
from .baseline import rounded,save,tab
from .held import HERE,EVIDENCE,digest,data_hash,canonical,need

bench=trip.bench
arm=trip.arm
dc=trip.dc
MODES=('direct','capture','full')
AUDIT=('total first_long raw_span during first_bad wait slow ok failures checks edges overlap '
       'oldest fastest collector midpoint last usual spare late active samples held holds dropped '
       'primary_over witness_over sensor_peak_A max_hold_A').split()
KEYS=[job+'_'+k for job in arm.AXES for k in AUDIT]
EXTRA=(*arm.MECHANICS,*trip.EXTRA,*joined.EXTRA,'m4/limb_capture.hpp')


@dataclass(frozen=True)
class Case(trip.Trial):
    feed:int=2
    path:str='full'
    state:str='trimmed'
    event:str='ok'
    event_motor:str='H'
    stamps:int=150
    counts:int=240
    seed:int=645851
    stall:int=0
    monitor:bool=False
    coupling_nH:float=0.
    tune:float=0.
    hold:int=1
    adc:float=.5

    def settings(self,job):
        need(self.feed==2 and self.path in MODES and 0<self.seed<2**31 and
             self.event in earlier.DAMAGE+('ok',) and self.event_motor in arm.AXES and
             (self.path!='direct' or self.event=='ok') and
             (self.monitor or not self.stall) and 0<=self.stall<=4800 and
             not self.noise and self.coupling_nH>=0. and self.tune>=0. and self.adc>=0.,
             'Stream configuration')
        r=joined.setup(job,3,8 if job=='H' else 'spread','zero',0.,0.,'arm',self.state,
                       seed=self.seed+(0 if job=='H' else 13799))
        r=replace(r,mode=self.hold,nH=self.coupling_nH,tune=self.tune,adc=self.adc)
        t=joined.Trial(r,self.event if job==self.event_motor else 'ok',self.stamps,self.counts)
        front=t.line().split()
        base=self.motor(job).line().split()
        need(len(front)==65 and all(base[i]==front[i] for i in (4,5,6,9,11,16,21,22,27,32)),
             'Different sensor timing, winding or scale')
        mode=MODES.index(self.path)
        fields=front[38:] if mode==2 else front[-6:]
        return [str(mode),str(int(self.monitor)),str(self.stall if job==self.event_motor else 0),*fields]

    def line(self):
        line=super().line().split()
        need(len(line)==109 and line[26:28]==[self.motor('H').name,self.shoulder] and
             line[66:68]==[self.motor('arm').name,self.elbow],'Base input shape')
        return ' '.join([*line[:66],*self.settings('H'),*line[66:106],*self.settings('arm'),*line[106:]])+'\n'


def patch(wd):
    trip.setup(wd)
    bench.patch(wd,'arm_trial.cpp',
        ('#define M4_EXTERNAL_LOAD\n#include "live.cpp"','#include "limb_capture.hpp"'),
        ('    Circuit c;','    Circuit c;\n    LimbCapture stream;'),
        (':cpu(core),meter(cost)',':stream(cost),cpu(core),meter(cost)'),
        ('    void motion(Circuit&,double) override{}','    void motion(Circuit& r,double dt) override{stream.motion(r,dt);}'),
        ('    void pulse(unsigned,int) override{}','''    void pulse(unsigned when,int count) override{stream.input.pulse(when,count);}
    void convert(Circuit& r,unsigned index) override{stream.convert(r,index);}'''),
        ('    void sample(Circuit& rig,unsigned) override {','''    void sample(Circuit& rig,unsigned when) override {
        stream.sample(rig,when);'''),
        ('        c.initialize(cpu);','        c.initialize(cpu);\n        stream.setup(c,cpu);'),
        ('        c.broken=frame>=fault;','        c.broken=frame>=fault;\n        stream.begin(c,frame);'),
        ('        standard=cost.nominal;busy=cost.busy;',
         '        standard=cost.nominal;busy=cost.busy;\n        stream.finish(c,cost);'),
        ('    std::ofstream notes("veto.log");','''    std::ofstream adc("senses.log");
    adc<<std::setprecision(17);
    std::ofstream notes("veto.log");'''),
        ('        arm.h.c.probe.write(notes);','''        arm.h.c.probe.write(notes);
        adc<<label;
        arm.h.stream.record(adc);
        arm.e.stream.record(adc);
        adc<<"\\n";'''))


@contextmanager
def fixture(control,adapt=None,extra=()):
    with dc.build('arm_trial.cpp',(*EXTRA,*extra)) as (wd,tool,base):
        patch(wd)
        if adapt:adapt(wd)
        core=bench.guard(wd,tool,control)
        collector=acquired.compile_collector(wd,tool,'m4/assemble.c')
        (wd/'collect.cost').write_text(earlier.table(tool('objdump','-d','collect.o')))
        collector['timing']=digest(wd/'collect.cost')
        files=bench.compile_arm(wd,tool,base)
        yield wd,tool,dict(core=core,collector=collector,base=base,inputs=files)


def packet(wd,tool,batch):
    waves,entry=arm.packet(wd,tool,batch)
    raw,entry['veto']=bench.extras(wd,'veto.log',trip.VARS,batch)
    sensors,entry['sensors']=bench.extras(wd,'senses.log',KEYS,batch)
    return list(zip(waves,raw,sensors,strict=True)),entry


def score(t,data,veto,report):
    a=arm.score(t,data)
    need(abs(veto['peak']-a['H_peak_A'])<1.e-5,'Current maximum')
    for job in arm.AXES:
        r={k:report[job+'_'+k] for k in AUDIT}
        need(all(math.isfinite(val) for val in r.values()) and
             r['total']==t.frames==sum(r[k] for k in ('wait','ok','slow','failures')) and
             (r['first_long']<0)==(abs(r['raw_span'])<=840000.) and
             (r['first_bad']<0)==(r['failures']==0.) and
             (r['late']<0)==(r['spare']>=0.) and r['usual']>=r['spare'] and
             r['last']==(5632 if job=='H' else 6120) and r['edges']<=24,
             'Invalid stream report '+job)
        if t.path=='full':
            need(r['samples']==3*t.frames*(6 if job=='H' else 7) and
                 r['active']==sum(data[job+'_active']),'Lost sample or wrong drive state')
        else:need(not r['samples'],'Unmodeled ADC received credit')
        if t.path!='direct' and r['first_bad']>=0:
            need(0<=a[job+'_stop']<=r['first_bad'],'Invalid edge left enabled')
        if t.monitor and r['late']>=0:
            need(0<=a[job+'_trip']<=r['late'],'Missed deadline did not inhibit')
    return rounded(dict(case=t.label,guard=t.control,divider=t.gate,path=t.path,stream=t.event,
        injected=t.event_motor,stamp_budget=t.stamps,count_budget=t.counts,calibration=t.state,
        seed=t.seed,stall=t.stall,monitor=int(t.monitor),nH=t.coupling_nH,cancel=t.tune,
        hold=t.hold,adc_codes=t.adc,phase=int(veto['phase']),backup=int(veto['fallback']),
        measured_veto_us=(veto['at']-t.fault*arm.DT)*1.e6 if veto['at']>=0 else '',
        **{k:v for k,v in a.items() if k!='case'},**report))

def trials():
    for path in MODES:
        yield Case(path,path=path)
    for control in ('off','change'):
        ref=Case(control+'_base',control=control,gate='high')
        yield ref
        yield replace(ref,label=control+'_future',law=1)
        yield replace(ref,label=control+'_fast',limit=60.,travel=1360,gate='first')
        yield replace(ref,label=control+'_backward',shoulder='backward',after=500)
    ref=Case('ref',control='change',gate='high')
    for layout in ('local','central-mcu'):
        yield replace(ref,label=layout,layout=layout)
    for job,event in product(arm.AXES,earlier.DAMAGE):
        yield replace(ref,label=job+'_'+event,event_motor=job,event=event,after=240)
    for job,fault in product(arm.AXES,('repeat','lost','common','invert','freeze','writer','lag','rail')):
        yield replace(ref,label=job+'_'+fault,after=500,**{'shoulder' if job=='H' else 'elbow':fault})
    for job,impact in product(arm.AXES,(0,64,256,4800)):
        yield replace(ref,label=job+'_busy'+str(impact),stall=impact,monitor=True,
                      event_motor=job,after=500)
    for k in ('initial','drift60'):
        yield replace(ref,label=k,state=k)
    for cost in (100,500):
        yield replace(ref,label='carrying'+str(cost),load=cost*.001)
    for name,case in (('fast_supply',dict(travel=1360,limit=60.,supply=37.8,gate='first')),
                      ('pressed',dict(barrier=2500)),('blocked',dict(barrier=25000)),
                      ('swap_arrival',dict(stamps=240,counts=150)),('ideal_hold',dict(hold=0)),
                      ('frozen_amplifier',dict(hold=2)),('second_seed',dict(seed=4210173)),
                      ('double_adc_noise',dict(adc=1.)),('low_L',dict(L=8.8)),
                      ('refined',dict(steps=2))):
        yield replace(ref,label=name,**case)
    for nH,tune in product((.1,.4),(0.,1.)):
        yield replace(ref,label=f'transfer{int(nH*1000)}_{int(tune)}',coupling_nH=nH,tune=tune)


VIEW=('direct','capture','full','change_base','change_future','change_fast',
      'change_backward','arm_busy256','H_counter','blocked','H_writer')


def check(rows):
    d={r['case']:r for r in rows}
    need(len(rows)==len(d) and list(d)==[t.label for t in trials()],'Changed inputs')
    with (EVIDENCE/'arm-trial-results.csv').open() as f:b=next(r for r in csv.DictReader(f) if r['case']=='timer')
    a=d['direct']
    need(all(a[k]==float(b[k]) for k in ('H_peak_A','H_stop','arm_stop','arm_flags','tip_peak_mm',
         'tip_rms_mm','net_J','H_busy_margin','arm_busy_margin')) and
         a['arm_first_long']==a['arm_stop']==698 and abs(a['arm_raw_span'])>840000,
         'Direct control no longer reproduces the slow-speed defect')
    for path in ('capture','full','change_base'):
        rec=d[path]
        need(rec['arm_stop']==rec['H_stop']==-1 and rec['tip_peak_mm']<1.5 and rec['arm_slow']>0,
             'Healthy slow move regression '+path)
    for job in arm.AXES:
        for event in earlier.DAMAGE:
            rec=d[job+'_'+event]
            need(rec['change_frame']<=rec[job+'_first_bad']==rec[job+'_stop'] and
                 rec[job+'_flags']==32,'Unchecked input '+rec['case'])
        need(d[job+'_busy4800'][job+'_trip']>=0,'Long stall passed')


def verify(record=False):
    suite=list(trials())
    notes,series=[],[]
    info=dict(inputs={k:digest(HERE/k) for k in ('arm_capture.py','arm_trial.py','arm_trip.py',
        'arm_bench.py','joined.py','frontend.py','earlier.py','acquired.py','sensing.py','quiet.py',
        'evidence/arm-trial-results.csv','evidence/arm-trip.json')},builds=[],packets=[],files={})
    for control in ('off','change'):
        with fixture(control) as (wd,tool,build):
            info['builds'].append(build)
            cases=[t for t in suite if t.control==control]
            for k in range(0,len(cases),2):
                batch=cases[k:k+2]
                signals,entry=packet(wd,tool,batch)
                for t,signals_one in zip(batch,signals,strict=True):
                    r=score(t,*signals_one)
                    notes.append(r)
                    if t.label in VIEW:series.extend(arm.samples(t,signals_one[0]))
                    print(t.label,*(r[j] for j in ('H_stop','arm_stop','H_spare','arm_spare','tip_peak_mm',
                        'H_flags','arm_flags','H_held','arm_held')),flush=True)
                info['packets'].append(entry)
    check(notes)
    need({row['case'] for row in series}==set(VIEW),'Lost sample set')
    for label,rows in (('results',notes),('samples',series)):
        content=tab(rows)
        info['files'][label]=dict(entries=len(rows),sha256=data_hash(content.encode()))
        save(EVIDENCE/f'arm-capture-{label}.csv',content,record)
    info.update(calls=sum(4*t.frames for t in suite),cases=len(suite))
    save(EVIDENCE/'arm-capture.json',canonical(info),record)
    print(info['calls'],'emulated capture and current updates,',info['cases'],'coupled tests')


if __name__=='__main__':
    flags=argparse.ArgumentParser(description=__doc__)
    flags.add_argument('--record',action='store_true')
    verify(**vars(flags.parse_args()))
