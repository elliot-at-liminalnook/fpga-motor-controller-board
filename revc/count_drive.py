"""Run the ordered integer pulse calculation in the emulated current loop."""
import argparse
from dataclasses import dataclass,replace
from contextlib import contextmanager
import csv
import math
import itertools
import numpy as np

from . import m4drive as ref, m4run, arm_tools, earlier
from .variants import unique
from .held import HERE,EVIDENCE,WORK,canonical,digest,data_hash,need
from .baseline import rounded,save,tab

FILES = ('m4/step.c','m4/fraction.c','m4/carry.h','m4/execute.hpp','m4/live.cpp',
         'plant/motor.hpp','plant/charge.hpp','m4/trace_cost.hpp')
SLOTS = ('plain','carry','middle')


def materialize(root):
    """Make an exact, disposable patch. Frozen controllers remain runnable."""
    def patch(file,*pairs):
        p = root/'m4'/file
        s = p.read_text()
        for old,new in pairs:
            s = unique(s,old,new)
        p.write_text(s)
    patch('step.c',
        ('typedef unsigned short sample;', '#include "carry.h"\ntypedef unsigned short sample;'),
        ('} Settings;', '    unsigned format; float lead;\n} Settings;'),
        ('} History;', '    Carry carry; float prior_request;\n} History;'),
        ('} Result;', '    Sequence sequence;\n} Result;'),
        ('void current_step(', 'static inline __attribute__((always_inline)) void core_step('),
        ('    const float q_v=accu_q+s->kp*err+distance*s->ff_V;',
         '''    float delta=s->kp*(demand-h->prior_request)+s->ki*demand;
    h->prior_request=demand;
    const float q_v=accu_q+s->kp*err+distance*s->ff_V+s->lead*delta;'''))
    patch('carry.h',('static inline unsigned voltage_counts(',
                     'static inline __attribute__((always_inline)) unsigned voltage_counts('))
    patch('execute.hpp',('#include "step.c"','#include "fraction.c"'),
          ('sizeof(Settings)==8256','sizeof(Settings)==8264'),
          ('sizeof(History)==40 && sizeof(Result)==36','sizeof(History)==60 && sizeof(Result)==72'))
    patch('live.cpp',
        ('    unsigned pending[3]{};', '    unsigned pending[3]{}; Sequence bank{};'),
        ('        m.L=L_uH*1.e-6;', '''        require(bool(std::cin>>s.format>>s.lead),"control mode");
        for(auto& row:c.bank.width)for(auto& t:row)t=700;
        m.L=L_uH*1.e-6;'''),
        ('unsigned t=c.pending[k];','unsigned t=c.bank.width[j][k];'),
        ('            for(int k=0;k<3;k++)ctrl.pending[k]=ctrl.next.pulse[k];',
         '''            for(int k=0;k<3;k++)ctrl.pending[k]=ctrl.next.pulse[k];
            ctrl.bank=ctrl.next.sequence;
            if(ctrl.next.stop)require(ctrl.hist.carry.mode==0,"failed to clear carry");
            for(int k=0;k<3;k++) {
                unsigned a=ctrl.bank.width[0][k],b=ctrl.bank.width[1][k],c=ctrl.bank.width[2][k];
                if(ctrl.next.stop)require(!(a|b|c) && !ctrl.hist.carry.remainder[k],"bad stop bank");
                else require(a==c && a+1>=b && b+1>=a && a>=112 && b>=112 &&
                             a<=1288 && b<=1288 && (ctrl.cfg.format==3 || a==b),"bad active bank");
            }'''),
        ('''<<ctrl.pending[2]<<"\\n";''','''<<ctrl.pending[2]
                     <<" "<<ctrl.bank.width[1][0]<<" "<<ctrl.bank.width[1][1]<<" "<<ctrl.bank.width[1][2]
                     <<" "<<ctrl.hist.carry.remainder[0]<<" "<<ctrl.hist.carry.remainder[1]
                     <<" "<<ctrl.hist.carry.remainder[2]<<"\\n";'''))


@contextmanager
def build(main='counted.cpp',extra=()):
    with arm_tools.runtime() as (wd,tool,info):
        sources = tuple(dict.fromkeys((*FILES,'m4/'+main,*extra)))
        for item in sources:
            p = wd/item
            p.parent.mkdir(exist_ok=True,parents=True)
            p.write_bytes((HERE/item).read_bytes())
        materialize(wd)
        flags = arm_tools.THUMB+['-mllvm','-arm-restrict-it']
        tool(*flags,'m4/fraction.c','-o','step.o')
        syms = tool('nm','-S','step.o').split()
        need(syms[0]=='00000000' and syms[2:]==['T','current_step'],'Review Thumb symbols '+str(syms))
        need('R_ARM_' not in tool('objdump','-r','-j','.text','step.o'),'Thumb relocations')
        tool('objcopy','-j','.text','-O','binary','step.o','function.text')
        code = wd/'function.text'
        need(int(syms[1],16)==code.stat().st_size,'Unaccounted function bytes')
        asm = tool('objdump','-d','step.o')
        costs = earlier.table(asm)
        (wd/'step.cost').write_text(costs)
        tool(*m4run.CXX,'m4/'+main,'-l:libunicorn.so.2','-o','simulation')
        info.update(sources={p:digest(HERE/p) for p in sources},
                    adapted={p:digest(wd/p) for p in sources if digest(HERE/p)!=digest(wd/p)},
                    recipe=digest(HERE/'count_drive.py'),assembly=data_hash(asm.encode()),
                    table=data_hash(costs.encode()),decode=digest(HERE/'service.py'),
                    function_bytes=code.stat().st_size,code_hash=digest(code),
                    compile=flags,native=m4run.CXX)
        yield wd,tool,info


@dataclass(frozen=True)
class Run:
    case:ref.Run
    gear:int
    supply:float
    mode:str='carry'
    lead:float=0.
    wire:float|None=None
    inductance:float|None=None
    span:float|None=None

    @property
    def name(self):
        return self.case.name+'_'+self.mode

    def line(self):
        r = self.case
        need(self.mode in SLOTS and 0.<=self.lead<=1.5 and r.carrier==3 and
             self.gear in (8,10,12) and 18.<=self.supply<=55. and
             (self.wire is None or 0.<=self.wire<.1),'Ordered pulse inputs')
        args = r.line().split()
        need(len(args)==38 and int(args[12])==ref.ranges.PROF[r.motor]['gear'] and
             float(args[8])==ref.ranges.Rig(r.motor).params()['volts'],'Motor layout changed')
        args[0] = self.name
        args[12],args[8] = str(self.gear),str(self.supply)
        if self.wire is not None:args[15] = str(self.wire)
        if self.inductance is not None:
            need(self.inductance>0.,'Current inductance')
            args[10] = str(self.inductance)
        if self.span is not None:
            need(self.span>float(args[22]),'Current span')
            args[21] = str(self.span)
        return ' '.join([*args,str((0,1,3)[SLOTS.index(self.mode)]),str(self.lead)])+'\n'

KEYS = ['normal','busy',*ref.KEYS,'a2','b2','c2','ra','rb','rc']


def packet(tool,wd,batch):
    data = ''.join(r.line() for r in batch)
    (wd/'cases').write_text(data)
    raw = tool('bash','-ec','exec ./simulation <cases')
    lines = iter(raw.splitlines())
    summary = []
    for r in batch:
        wave = np.empty((r.case.frames,len(KEYS)))
        for j in range(len(wave)):
            t = next(lines).split()
            need(t[2]==r.name and len(t)==len(KEYS)+1,'Frame label')
            wave[j] = t[:2]+t[3:]
        need(np.isfinite(wave).all() and np.array_equal(wave[:,2],np.arange(r.case.frames)),
             'Incomplete trace')
        summary.append(dict(zip(KEYS,wave.T,strict=True)))
    need(next(lines,None) is None,'Trailing trace')
    return summary,dict(stimulus=data_hash(data.encode()),raw=data_hash(raw.encode()))


def examples():
    """The same 90 ordered stimuli, with speed ramp and current feedback."""
    from . import pulse_carry as pc
    for i,(d,p,k,deg) in enumerate(pc.points()):
        plant = ref.ranges.Rig(d.job).params()
        phase = p.speed*p.axis.G*7.*50.e-6
        # The imposed motion ramps for 60 frame times after 27 at rest.
        # Match electrical angle on the midpoint of the scored frames.
        angle = (deg+math.degrees(56.5*phase))%360.
        case = ref.Run(d.job,f'grid{i:02d}',request=p.amps*k,speed=p.speed,feed=2,n=d.groups,
                       angle=angle,frames=pc.FRAMES,tail_n=pc.WINDOW)
        wire = p.axis.Rs-p.axis.R-plant['Ron']-plant['shunt']
        for mode in SLOTS:
            yield Run(case,int(p.axis.G),p.v,mode,wire=wire,
                      inductance=round(p.inductance*1.e6,6),span=d.step*1.6384)


def schedule(r,ticks=0,lag=None,steps=1):
    """Use the previously selected delay. Only the first-order sensor is present here."""
    from . import joined
    m = r.case.motor
    need(m in ('H','P','arm') and ticks in (-1,0,1) and steps in (1,2,4),'Comparison schedule')
    p = joined.setup(m,3,8 if m=='H' else 'spread','zero',0.,0.,'observed').run
    need(p.n==r.case.n and p.carrier==r.case.carrier,'Different sample counts')
    shift = p.shift-4*ticks
    need(lag is None or lag>0.,'Sensor lag')
    return replace(r,case=replace(r.case,shift=shift,lag=p.lag if lag is None else lag,steps=steps))


def challenges(grid):
    # Repeat the moving heavy zero requests with a single change each.
    for case in grid:
        c = case.case
        if c.request or c.motor!='H' or not c.speed or case.mode!='plain':continue
        yield schedule(case,-1)
        yield schedule(case,1)
        yield schedule(case,lag=150.)
        yield schedule(case,steps=2)


def anchors():
    for c in ref.trials():
        if c.label not in ('normal','maximum','gentle_still','back_still','zero','step',
                           'half','common','invert','repeat','lost','disable','rail'):continue
        setup = ref.ranges.Rig(c.motor).params()
        for mode in SLOTS:
            yield Run(c,setup['gear'],setup['volts'],mode)


def evaluate(r,t):
    c = r.case
    def event(k):
        hits = np.flatnonzero(t[k])
        return int(hits[0]) if len(hits) else -1
    stop,analog = event('fault'),event('trip')
    tail = slice(max(c.frames-c.tail_n,c.origin+15),None)
    window = t['q'][tail]
    goal = t['request_uA'][-1]*1.e-6
    err = (window-goal)*1000.
    cum = np.r_[0.,err.cumsum()]
    block = np.convolve(err,np.ones(20)/20.,mode='valid')
    need(len(err)>=20 and np.max(abs((cum[20:]-cum[:-20])/20.-block))<1.e-7,'Current integral')
    limit = {'P':2.,'arm':10.,'H':20.}[c.motor]+abs(goal)*5.
    live = t['fault']==0.
    a = np.stack([t[key] for key in 'abc'])
    b = np.stack([t[key+'2'] for key in 'abc'])
    rem = np.stack([t['r'+key] for key in 'abc'])
    need(np.all((a[:,live]>=112)&(a[:,live]<=1288)&(b[:,live]>=112)&(b[:,live]<=1288))
         and np.max(abs(a-b))<=int(r.mode=='middle') and np.min(rem)>=-2048. and
         np.max(rem)<2048. and not np.any(a[:,~live]) and not np.any(b[:,~live]) and
         not np.any(rem[:,~live]),'Output bank limits')
    if stop>=0:
        need(not np.any(live[stop:]) and not np.any(t['active'][stop+1:]),'Restarted after stop')
    result = ('stopped' if stop>=0 or analog>=0 else 'unscored' if c.motor=='arm'
              else 'outside' if abs(err.mean())>limit else 'inside')
    return rounded(dict(case=c.name,mode=r.mode,job=c.motor,gear=r.gear,supply_V=r.supply,
        L_uH=float(r.line().split()[10]),ang_deg=c.angle,speed=c.speed,samples=c.n,lead=r.lead,
        shift=c.shift,lag_ns=c.lag,refinement=c.steps,
        frames=c.frames,scored=len(window),target_A=goal,mean_A=float(window.mean()),
        seen_A=float(t['sensed'][tail].mean()),peak_A=float(t['peak'].max()),
        mean_error_mA=float(err.mean()),rms_ac_mA=float(err.std()),max_1ms_mA=float(abs(block).max()),
        max_frame_mA=float(abs(err).max()),limit_mA='' if c.motor=='arm' else limit,assessment=result,
        first_stop=stop,analog=analog,flags=int(t['fault'][-1]),different=int((a!=b).sum()),
        instructions=int(max(t['instructions'])),table_ticks=int(max(t['normal'])),busy_ticks=int(max(t['busy'])),
        post_ADC_ticks=c.slack,table_left=c.slack-300-int(max(t['normal'])),
        busy_left=c.slack-300-int(max(t['busy']))))


def groups(rows):
    for motor,moving,mode in itertools.product(('P','H'),(False,True),SLOTS):
        sub = [r for r in rows if r['job']==motor and bool(r['speed'])==moving and r['mode']==mode]
        ok = [r for r in sub if r['assessment']!='stopped']
        def worst(k):
            return max((abs(t[k]) for t in ok),default='')
        yield dict(job=motor,moving=int(moving),mode=mode,cases=len(sub),stops=len(sub)-len(ok),
            misses=sum(r['assessment']=='outside' for r in ok),
            bias_mA=worst('mean_error_mA'),spread_mA=worst('rms_ac_mA'),worst_ms_mA=worst('max_1ms_mA'),
            worst_frame_mA=worst('max_frame_mA'),table_margin=min(r['table_left'] for r in sub),
            busy_margin=min(r['busy_left'] for r in sub))


def integrity(reference):
    with (EVIDENCE/'m4drive.csv').open() as fp:old = {r['case']:r for r in csv.DictReader(fp)}
    for row in reference:
        if row['mode']=='plain':
            prior = old[row['case']]
            need(row['mean_A']==float(prior['mean_A']) and row['seen_A']==float(prior['seen_A'])
                 and row['peak_A']==float(prior['peak_A']) and row['first_stop']==int(prior['stop_frame']),
                 'Lost original comparison '+row['case'])
        if row['case'] in ('H_half','H_invert','H_repeat','H_lost','H_disable','H_rail'):
            need(120<=row['first_stop']<=122,'Lost stop '+row['case'])
        if row['case']=='H_common':
            need(row['first_stop']==-1 and row['mean_A']>27.,'Shared gain failure changed')


def verify(record=False):
    extra,grid = list(anchors()),list(examples())
    need(len(grid)==270 and len({r.name for r in extra+grid})==len(extra+grid),'Duplicate test')
    logs = []
    with build() as (wd,tool,info):
        def run(batch):
            results = []
            for j in range(0,len(batch),24):
                piece = batch[j:j+24]
                waves,hashes = packet(tool,wd,piece)
                logs.append(hashes)
                results.extend(evaluate(r,t) for r,t in zip(piece,waves,strict=True))
                print('Checked',len(results),'of',len(batch),flush=True)
            return results
        refrows = run(extra)
        integrity(refrows)
        rows = run(grid)
        fixed = run([schedule(r) for r in grid])
        nearby = run(list(challenges(grid)))
    info.update(logs=logs,inputs={p:digest(HERE/p) for p in ('earlier.py','m4drive.py','pulse_carry.py',
          'ranges.py','turn_voltage.py','joined.py','phase.py','evidence/m4drive.csv','evidence/pulse-carry.json')},
          samples=sum(t['frames'] for t in rows+refrows+fixed+nearby),tables={})
    for key,data in [('anchors',refrows),('grid',rows),('summary',list(groups(rows))),
                     ('aligned',fixed),('comparison',list(groups(fixed))),('sensitivity',nearby)]:
        body = tab(data)
        info['tables'][key] = dict(rows=len(data),sha256=data_hash(body.encode()))
        save(EVIDENCE/('count-drive-'+key+'.csv'),body,record)
    save(EVIDENCE/'count-drive.json',canonical(info),record)
    print(info['samples'],'emulated calls,',len(rows+fixed+nearby),'pulse cases,',len(refrows),'anchors')


if __name__=='__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--record',action='store_true')
    verify(**vars(p.parse_args()))
