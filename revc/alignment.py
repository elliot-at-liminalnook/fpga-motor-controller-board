"""Resynchronize an independent current monitor each frame and test crossed clocks."""
from dataclasses import dataclass,replace
import argparse
import math
from . import referee as rf,sentry,m4run,exchange as ex,magnetic
from .held import EVIDENCE,HERE,WORK,digest,data_hash,canonical,need
from .baseline import tab,rounded,save

NOMINAL=32/4*29*2/6
EARLIEST=512
THRESHOLD=598
JITTER=.100
SOURCES=(*ex.EXTRA,'m4/aligned.hpp','m0/packed.c')
EXTRAS='standard_busy standard_slow total_data'.split()


@dataclass(frozen=True)
class Sync:
    relative:float       # monitor oscillator relative error
    main:float           # motor oscillator relative error
    period:int           # timer ticks per alternating sample
    marker:str           # align on select or on a dedicated strobe

    @property
    def hz(self):return NOMINAL*(1.+self.relative)  # MHz

    @property
    def f(self):return self.hz/(1.+self.main)       # in main processor time

    @property
    def interval(self):return self.period/self.f

    @property
    def elapsed(self):
        # At most two extra clocks for timestamp synchronization.
        return math.ceil((16+16*72)*self.f/168+max(16*self.f/168,8))+2

    def delay(self,shift):
        # The select line precedes the reference window by one partial
        # frame. A dedicated strobe can coincide with the window origin.
        need(self.marker in ('wire','select') and self.period in (72,74,76,78),'Unknown strobe')
        start=0. if self.marker=='wire' else 50.-shift/168.
        return start,round((start+25.)*NOMINAL-25*self.period)

    def skew(self,shift):
        start,count=self.delay(shift)
        return count/self.f-start

    def center(self,shift):
        return self.skew(shift)+25.*(self.interval-1.)

    def end(self,shift):
        # Time of last sample, relative to the beginning of this control frame.
        return 49.5*self.interval+self.skew(shift)-shift/168.

    def gap(self):return 50.-49.*self.interval-2*JITTER

    def title(self):
        return f'{self.marker}{self.period}_{round(self.relative*1e6)}_{round(self.main*1e6)}'


def change(src,edits):
    for a,b in edits:
        need(src.count(a)==1,'Source marker mismatch '+a)
        src=src.replace(a,b)
    return src


def build(wd,tool):
    # The original executable remains pinned and runnable. Only compile
    # the reduced expiry and changed sample clock in a disposable copy.
    source=wd/'m4/exchange.cpp'
    main=source.read_text()
    body,launch=main.split('int main() {')
    code=change(body,(
       ('struct Wire {',f'constexpr unsigned report_deadline={THRESHOLD},first_possible={EARLIEST};\nstruct Wire {{'),
       ('unsigned runtime=0;', 'unsigned runtime=0,delivery=0; SumsCPU original{"standard.text"};'),
       ('sums=earlier.measure(data);', '''sums=earlier.measure(data);
            auto check=original.measure(data);
            require(bool(sums.bad)==bool(check.bad) && (sums.bad ||
                    !std::memcmp(&sums,&check,sizeof(Reduction))),"changed reduction");'''),
       ('<<earlier.costs.extra();','''<<earlier.costs.extra()
            <<" "<<original.costs.busy()<<" "<<original.costs.extra()
            <<" "<<(rx.words+earlier.costs.words+observed.costs.words);'''),
       ('unsigned elapsed=bits==72 ? 565:504,flags=7;', 'unsigned elapsed=delivery,flags=7;'),
       ('elapsed=641;', 'elapsed=mask?first_possible-1:report_deadline+1;'),('elapsed=640;', 'elapsed=mask?first_possible:report_deadline;')))
    need(launch.count('Combined<')==2,'Program entry')
    source.write_text(code+'#include "aligned.hpp"\nint main() {'+launch.replace('Combined<','Aligned<'))
    decoder=wd/'m0/decode.c'
    decoder.write_text(change(decoder.read_text(),(('x->elapsed>640u',f'x->elapsed-{EARLIEST}u>{THRESHOLD-EARLIEST}u'),)))
    monitor_header=wd/'m0/serial.hpp'
    monitor_header.write_text(change(monitor_header.read_text(),(
        ('SumsCPU():WitnessCPU("reduce.text")', 'SumsCPU(const char* file="reduce.text"):WitnessCPU(file)'),)))
    tool(*m4run.CXX,'m4/exchange.cpp','-l:libunicorn.so.2','-o','simulation')
    info=ex.prepare(wd,tool)
    (wd/'reduce.text').rename(wd/'standard.text')
    info.update(header=digest(monitor_header),
            packed=ex.single(wd,tool,'reduce','m0/packed.c','reduce',sentry.M0))
    info.update(monitor=ex.monitor(wd,tool,True),driver=digest(source),decode=digest(decoder))
    return info


def conditions():
    for source in ('wire','select'):
        for ticks in (72,74):
            for a,b in ((-.03,.0001),(0.,0.),(.03,-.0001)):
                yield Sync(a,b,ticks,source)


def scenarios(profile,path,full):
    for index,(test,kind,speed) in enumerate((
            ('ok','work',-1.),('ok','peak',0.),('ok','zero',0.),('ok','work',0.),
            ('common','work',-1.),('once','work',-1.),('wrong','work',-1.),
            ('attenuate','work',-1.),('both','work',0.),('backward','work',0.),
            ('ramp','pos',-.5),('endpoint','work',0.),('late','work',0.))):
        if not full and index not in (0,1,4,5,11,12):continue
        wire=test if test in ('late','endpoint') else 'ok'
        fault='ok' if wire!='ok' or test=='ramp' else test
        n,origin=(1500,1320) if test=='ramp' else (280,150)
        group=profile.title()+'_'+test
        z=rf.setup(path,group,kind,speed,38.,fault,index,n,origin,enabled=7,midpoint=1)
        if test=='ramp':
            z=replace(z,drive=replace(z.drive,acceleration=rf.ranges.PROF[z.run.motor]['accel']))
        z=replace(z,skew=profile.skew(z.run.shift))
        yield ex.Trial(z,wire)
        if wire!='ok':yield ex.Trial(z,wire,mask=1)


def make_line(t,s):
    return t.line().rstrip()+f' {s.interval:.15g} {JITTER} {s.elapsed}\n'

def schedule(t,s,frames,wait,delay=0.):
    """Charge the previous finish against the next ADC read and enforce buffer reuse."""
    f=s.f
    shift=t.scenario.run.shift
    finish=0
    margin=idle=overwrite=100000
    missed=queued=0
    for i,z in enumerate(frames):
        def charge(label):
            if wait=='original' and label=='reduce_':label='standard_'
            fast=z[label+'busy']
            # SRAM alternative places the small, repetitive summer in
            # fast memory. Other routines pay two extra cycles per fetch.
            if wait=='sum':cost=0 if label=='reduce_' else 2
            elif wait=='original':cost=1
            elif wait=='sram':cost=0
            else:cost=wait
            return fast+cost*(z[label+'slow']-fast)
        local=s.end(shift)+JITTER*(-1 if i%2 else 1)
        arrived=math.ceil(f*((i+1)*50+JITTER))+z['elapsed']
        ready=math.ceil(f*(i*50+local+delay))
        gap=ready-finish
        idle=min(idle,gap)
        queued+=int(gap<0)
        # Charge an extra arbitration cycle on *every* data access
        # before any overlap with serial, including stack and literals.
        bus=z['total_data'] if wait=='sram' else 0
        reduced=max(finish,ready)+ex.OVERHEAD+charge('reduce_')+bus
        reuse=math.floor(f*(100.+i*50-shift/168.+s.skew(shift)-JITTER))
        overwrite=min(overwrite,reuse-reduced)
        finish=max(reduced,arrived)+charge('decode_')+charge('')+ex.RESERVE
        left=math.floor(f*((i+2)*50-JITTER))-finish
        missed+=int(left<0)
        margin=min(margin,left)
    return margin,missed,overwrite,queued,idle


def score(t,s,lines):
    a=t.scenario
    data=[next(lines) for _ in range(a.run.frames)]
    result=ex.assess(t,True,ex.STRONG,72,12,(line.rsplit(' ',len(EXTRAS))[0] for line in data))
    live=[]
    gap=0.
    for index,line in enumerate(data):
        fields=line.split()
        v=rf.read(t.name,index,' '.join(fields[:len(rf.FIELDS)]))
        x=dict(zip(sentry.BITS+ex.WIRE+EXTRAS,map(int,fields[len(rf.FIELDS):]),strict=True))
        elapsed=THRESHOLD+int(t.action=='late') if index==a.run.origin and t.action!='ok' else s.elapsed
        if index==a.run.origin and t.mask:elapsed=EARLIEST-int(t.action=='late')
        need(elapsed==x['elapsed'],'Clock injected into wrong frame')
        if v['active'] and not v['stop']:
            live.append(x)
            gap=max(gap,abs(v['u']-v['x']),abs(v['v']-v['y']))
    need(live,'No active frames')
    meta={}
    for name,wait,delay in (('original','original',0.),('fast',0,0.),('one',1,0.),
                            ('two',2,0.),('sum','sum',0.),('sram','sram',0.),('extra','sram',2.)):
        margin,late,reuse,queued,idle=schedule(t,s,live,wait,delay)
        meta.update({name+'_left':margin,name+'_late':late,name+'_reuse':reuse,
                     name+'_queued':queued,name+'_idle':idle})
    keys=('name','path','N','test','case','speed_rad_s','command_A','origin','frames',
          'first','primary','hard','applied','first_off','peak_after_A','main_left')
    return rounded(dict(**{k:result[k] for k in keys},profile=s.title(),running=len(live),
          marker=s.marker,spacing=s.period,relative=s.relative,main=s.main,
          boundary=('early' if t.mask else 'late') if t.action!='ok' else '',
          center_us=s.center(a.run.shift),gap_us=s.gap(),delivery=s.elapsed,
          maximum_delta_A=gap,**{k:max(z[k] for z in live) for k in
              ('standard_busy','standard_slow','reduce_busy','reduce_slow','total_data')},**meta))


def run(full=True):
    rows=[]
    logs=[]
    with m4run.test_program('exchange.cpp',SOURCES) as (wd,tool,info):
        info.update(components=build(wd,tool),send={})
        for n,paths in ((6,('H6',)),(7,('P','arm','H7'))):
            info['send'][n]=ex.emit(wd,tool,n,ex.STRONG,72,12)
            for s in conditions():
                group=[t for path in paths for t in scenarios(s,path,full)]
                data=f'1 {ex.STRONG} 72 12\n'+''.join(make_line(t,s) for t in group)
                (wd/'jobs').write_text(data)
                text=tool('bash','-ec','exec ./simulation <jobs')
                key=f'align-{n}-{s.title()}'
                (WORK/(key+'.log')).write_text(text)
                lines=iter(text.splitlines())
                for t in group:rows.append(score(t,s,lines))
                need(next(lines,None) is None,'Extra transfer')
                logs.append(dict(group=key,cases=len(group),inputs=data_hash(data.encode()),
                                 trace=data_hash(text.encode())))
                (WORK/'alignment.csv').write_text(tab(rows))
                print(key,len(rows),sum(r['frames'] for r in rows),flush=True)
    info.update(logs=logs,columns=rf.FIELDS+sentry.BITS+ex.WIRE+EXTRAS,
       routines={k:digest(HERE/k) for k in ('alignment.py','exchange.py','sentry.py','banks.py','referee.py',
         'joined.py','magnetic.py','frontend.py','earlier.py','sensing.py','m4drive.py','m4run.py',
         'arm_tools.py','ranges.py','acquired.py','service.py','quiet.py','stage.py')},
       motor=digest(rf.ranges.stage.PROFILES),response=digest(magnetic.SOURCE))
    return rows,info

MINIMUM=3733
MAXIMUM=4001


def clock_table():
    for source in ('select','wire'):
        for ticks in (72,74,76,78):
            for a,b in ((-.03,.0001),(-.00005,.00005),(0.,0.),(.00005,-.00005),(.03,-.0001)):
                s=Sync(a,b,ticks,source)
                f=s.f
                drift=abs(50.*(NOMINAL/f-1.))
                earliest=math.floor((50.-2*JITTER)*f-2)
                latest=math.ceil((50.+2*JITTER)*f+2)
                need(MINIMUM<=earliest<=latest<=MAXIMUM,'Clock acceptance')
                # The arrival history never justifies rearming after a timeout.
                # Treat the next sample after a marker as a scheduled event,
                # not an immediate overwrite of the current sample count.
                yield rounded(dict(profile=s.title(),MHz=s.hz,marker=source,spacing=ticks,
                    min_ticks=earliest,max_ticks=latest,
                    first_frame_beyond_2us=math.floor(2./drift)+1 if drift else '',
                    gap_us=s.gap(),gap_at_min_ticks=MINIMUM-49*ticks,
                    worst_center_us=max(abs(s.center(v)) for v in (1680,2068))+JITTER,
                    t_last_us=max(s.end(v) for v in (1680,2068))+JITTER,
                    elapsed=s.elapsed,remaining_ticks=THRESHOLD-s.elapsed,
                    previous_max_us=642/s.hz,accepted_max_us=(THRESHOLD+2)/s.hz))


def summaries(rows):
    for profile in dict.fromkeys(t['profile'] for t in rows):
        group=[t for t in rows if t['profile']==profile]
        normal=[t for t in group if t['case']=='ok' and t['test']!='late']
        base=dict(profile=profile,executed=len(group),frames=sum(t['frames'] for t in group),
              running=sum(r['running'] for r in group),healthy=len(normal),
              unwanted=sum(t['first']>=0 for t in normal),
              maximum_delta_A=max(t['maximum_delta_A'] for t in normal),
              slowest_attenuation_us=max(50*(t['first_off']-t['origin']) for t in group
                                         if t['case']=='attenuate'),
              elapsed=max(t['delivery'] for t in group))
        for mode in ('original','one','two','sum','sram','extra','fast'):
            for metric in ('left','late','queued','reuse','idle'):
                key=mode+'_'+metric
                base[key]=(sum if metric in ('late','queued') else min)(r[key] for r in group)
        yield base


def verify(record=False):
    rows,info=run()
    stats=list(summaries(rows))
    clocks=list(clock_table())
    print(tab(stats),flush=True)
    need(len(rows)==720 and len({r['name'] for r in rows})==len(rows)
          and sum(t['frames'] for t in stats)==260160,'Drift coverage')
    for r in rows:
        onset=r['first']
        if r['test']=='late' or r['case'] in ('once','common'):
            need(onset in (r['origin'],r['origin']+int(r['case']=='common')),'Substitution')
        elif r['case']=='wrong':need(onset==r['origin']+2,'Wrong sign')
        elif r['case']=='attenuate':
            need(0<onset-r['origin']<=17,'Gradual bias')
        else:need(onset==-1,'New fault or shared blind spot')
        need(r['first_off']==(-1 if onset<0 else onset+2) and r['primary']==r['hard']==-1,
             'Earlier controller stop')
        need(r['reduce_slow']<r['standard_slow'] and r['reduce_busy']<r['standard_busy'],
             'Packed summation cost')
        need(r['main_left']>0 and EARLIEST<r['delivery']<THRESHOLD,'Control or transfer overrun')
    for group in stats:
        need(group['healthy']==28 and not group['unwanted'],'False stop')
        for variant in ('fast','one','sram','extra'):
            need(group[variant+'_left']>0 and group[variant+'_reuse']>0 and
                 not group[variant+'_late'],'Processing overload '+variant)
        if '-30000' in group['profile']:
            need(group['original_late']>0,'Lost backlog example')
        need(group['two_late']>0,'Check full flash penalty')
    need(max(t['accepted_max_us'] for t in clocks)<8. and
         min(t['remaining_ticks'] for t in clocks)>0,'Serial deadline')
    data={'alignment':rows,'align-summary':stats,'align-periods':clocks}
    info.update(reports={k:data_hash(tab(v).encode()) for k,v in data.items()},
                pair_test=digest(EVIDENCE/'packed-test.json'))
    for name,records in data.items():save(EVIDENCE/(name+'.csv'),tab(records),record)
    save(EVIDENCE/'alignment.json',canonical(info),record)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--record',action='store_true')
    verify(parser.parse_args().record)
