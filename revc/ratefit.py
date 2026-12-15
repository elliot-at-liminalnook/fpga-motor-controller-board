"""Build a temporary current controller with a quantization-aware rate estimate."""
from contextlib import contextmanager
from dataclasses import dataclass,replace
from statistics import fmean
import argparse
import math
import json
import numpy as np
from . import guarded as g, arearun as ar, reversal, m4run
from .variants import unique
from .held import HERE,EVIDENCE,WORK,digest,canonical,need,data_hash
from .baseline import tab,save,rounded


@dataclass(frozen=True)
class Filter:
    order:int=0
    pole:float=0.

    def gains(self):
        p=self.pole
        if self.order==0:
            need(not p,'No observer')
            return 0.,0.,0.
        need(.5<=p<=.9375 and self.order in (2,3),'Unstudied tuning')
        if self.order==2:return 1.-p*p,(1.-p)**2,0.
        return 1.-p**3,1.5*(1.-p)**2*(1.+p),(1.-p)**3

    @property
    def label(self):return f'o{self.order}p{int(16*self.pole)}'

    def line(self):return ' '.join(map(str,(self.order,*self.gains())))

    def modes(self):
        # Error dynamics for an unwrapped position measurement at each
        # frame. Verify the characteristic polynomial without root finding
        # on a repeated root.
        fs=np.array([[1.,1.,.5],[0.,1.,1.],[0.,0.,1.]])[:self.order,:self.order]
        gain=np.array(self.gains()[:self.order])
        matrix=fs-np.outer(gain,fs[0])
        for point in (-2.,-.25,0.,.55,1.,1.75):
            value=np.linalg.det(np.eye(self.order)*point-matrix)
            need(abs(value-(point-self.pole)**self.order)<1.e-12,'Filter dynamics')
        return matrix,gain


def prepare(base):
    updated=dict(base)
    c=base['step.c']
    c=unique(c,'typedef unsigned short sample;','#include "tracker.h"\ntypedef unsigned short sample;')
    c=unique(c,'} Settings;','    TrackTuning track;\n} Settings;')
    c=unique(c,'} History;','    TrackState track;\n} History;')
    c=unique(c,'    const float demand=limit(','''    float projection=distance*s->predict;
    if(s->track.order && (s->timer || !estimate_displacement(&s->track,&h->track,
                    angle,4.f*s->predict,&distance,&projection))) {
        h->fault|=64u;out->stop=h->fault;return;
    }
    const float demand=limit(''')
    c=unique(c,'(unsigned)(int)(distance*s->predict)','(unsigned)(int)projection')
    updated['step.c']=c
    header=unique(base['execute.hpp'],'sizeof(Settings)==8256','sizeof(Settings)==8272')
    header=unique(header,'sizeof(History)==40','sizeof(History)==60')
    updated['execute.hpp']=header
    text=base['guarded.cpp']
    # The experiment deliberately includes a 14-bit position source.
    # Keep the same angular fault limits when changing its resolution.
    text=unique(text,'bits>=16','bits>=14')
    anchor='        Reversal::prepared(c);'
    text=unique(text,anchor,anchor+'''
        auto& f=c.ctrl.cfg.track;
        require(bool(std::cin>>f.order>>f.position>>f.speed>>f.acceleration),"tuning input");''')
    updated['guarded.cpp']=text
    return updated


@contextmanager
def experiment():
    parts=(*g.WITH,'m4/tracker.h')
    with m4run.test_program('guarded.cpp',parts) as (wd,tool,meta):
        meta['original_code']=meta.pop('code_hash')
        meta['original_bytes']=meta.pop('function_bytes')
        meta['original_assembly']=meta.pop('assembly')
        # Rebuild only the temporary copies in the isolated calculation.
        base={f:(wd/'m4'/f).read_text() for f in ('guarded.cpp','step.c','execute.hpp')}
        patches=prepare(base)
        for item,s in patches.items():(wd/'m4'/item).write_text(s)
        meta['patches']={f:digest(wd/'m4'/f) for f in patches}
        tool(*m4run.THUMB,'m4/step.c','-o','step.o')
        syms=tool('nm','-S','step.o').split()
        need(syms[0]=='00000000' and syms[2:]==['T','current_step'],'Unexpected observer references '+str(syms))
        need('R_ARM_' not in tool('objdump','-r','-j','.text','step.o'),'Nonlocal observer')
        tool('objcopy','-j','.text','-O','binary','step.o','function.text')
        need(int(syms[1],16)==(wd/'function.text').stat().st_size,'Observer length')
        tool(*m4run.CXX,'m4/guarded.cpp','-l:libunicorn.so.2','-o','simulation')
        meta['collector']=g.acquired.compile_collector(wd,tool)
        meta['guard']=g.compile_check(wd,tool)
        meta['code_hash']=digest(wd/'function.text')
        meta['bytes']=(wd/'function.text').stat().st_size
        yield wd,tool,meta

def options():
    return [Filter(),*(Filter(n,p) for n in (2,3) for p in (.5,.75,.875,.9375))]


@dataclass(frozen=True)
class Case:
    drive:g.Trial
    design:Filter

    def input(self):
        return replace(self.drive,label=self.design.label+'_'+self.drive.label)

    def stimulus(self):
        trial=self.input()
        text=trial.code()
        prefix=trial.job.code().rstrip()
        # Job.code uses zero effort by default. The guard trial may
        # deliberately override that setting in the input row.
        prefix=trial.run.line().rstrip()+prefix[len(trial.job.run.line().rstrip()):]
        need(text.startswith(prefix+' '),'Controller parameters')
        return prefix+' '+self.design.line()+text[len(prefix):]


def exercises():
    for design in options():
        if design.order:design.modes()
        for label,rate in (('slow',.4),('mid',3.),('heavy',6.),('stress',24.)):
            yield Case(g.Trial(label,speed=rate),design)
        for bits in (14,18):
            yield Case(g.Trial('bits'+str(bits),bits=bits),design)
        for tag,mod in [('quiet',dict(speed=0.,demand=.05)),('gentle',dict(demand=.05)),
              ('loaded',dict(demand=30.)),('negative',dict(demand=-30.,speed=-6.)),
              ('alternate',dict(n=7)),('shift',dict(offset=91.)),
              ('errors',dict(jitter_us=.3,skew_us=1.,other_rad=.0015,harmonic=.0003)),
              ('stale',dict(pipeline=1)),('freeze',dict(fault='freeze')),
              ('reverse',dict(fault='reverse')),('fault',dict(fault='direction')),
              ('hidden',dict(fault='common_start',strength=32768,demand=15.,speed=0.))]:
            yield Case(g.Trial(tag,**mod),design)


def sample(z,case):
    label=case.drive.label
    t=case.input()
    # Use the same angle checks and current monitor, including the
    # arithmetic and communication timing, on every controller.
    y=g.analyze(t,z,{})
    y.update(order=case.design.order,pole=case.design.pole,job=label,tag=case.design.label)
    for tag,a,b in (('hold',960,1200),('ramp',1200,2800),('zero',1900,2100),('end',2800,3200)):
        window=z[a:b]
        measurements=reversal.observation([i['q']-i['request']*1.e-6 for i in window],.020+.005*abs(t.demand))
        for k in ('mean_A','peak_A','rms_A','highest_average_A','missed_windows'):
            y[tag+'_'+k]=measurements[k]
        y[tag+'_peak_phase_A']=max(i['high'] for i in window)
    return rounded(y)


def execute(items,trace='ratefit'):
    need(len(items)==len({z.input().run.name for z in items}),'Duplicate rate experiments')
    output=WORK/(trace+'-trace.txt')
    head=ar.grids(ar.hm.read_checked(),{'warm'})
    result=[]
    stimulus=''
    with experiment() as (wd,tool,info),output.open('w') as f:
        for start in range(0,len(items),5):
            jobs=items[start:start+5]
            lines=''.join(j.stimulus() for j in jobs)
            stimulus+=lines
            (wd/'cases').write_text(head+lines)
            output_text=tool('bash','-ec','exec ./simulation <cases')
            f.write(output_text)
            iterator=iter(output_text.splitlines())
            for case in jobs:
                setup=case.input().run
                data=[]
                for _ in range(setup.frames):
                    tag,*values=next(iterator).split()
                    need(tag==setup.name,'Unexpected case')
                    data.append(dict(zip(g.FIELDS,map(float,values),strict=True)))
                row=sample(data,case)
                result.append(row)
                print(len(result),row['tag'],row['job'],row['outcome'],row['ramp_highest_average_A'],flush=True)
            need(next(iterator,None) is None,'Excess records')
            (WORK/(trace+'.csv')).write_text(tab(result))
    info.update(inputs=data_hash(stimulus.encode()),curve=data_hash(head.encode()),results=digest(output))
    return result,info

def baseline(path):
    # The order-zero build contains the additional branch and frame
    # state. Compare dynamic records except names and execution cost.
    original={'slow_m3':'slow','mid_m3':'mid','heavy_m3':'heavy','stress_m3':'stress',
              'fast_direction_3':'fault','fast_freeze_3':'freeze','fast_reverse_3':'reverse',
              'loaded_common_start_3':'hidden'}
    left={'H_'+k+'_angle':v for k,v in original.items()}
    right={'H_o0p0_'+v+'_angle':v for v in original.values()}
    source=WORK/'guarded-trace.txt'
    previous=json.loads((EVIDENCE/'guarded.json').read_text())
    need(previous['traces']==digest(source),'Regenerate the original position checks')
    def read(keys,trace):
        grouped={job:[] for job in keys.values()}
        with trace.open() as f:
            for line in f:
                name,rest=line.split(' ',1)
                if name in keys:
                    z=rest.split()
                    need(len(z)==len(g.FIELDS),'Current trace columns')
                    grouped[keys[name]].append(' '.join(z[:16]+z[22:]))
        need(all(len(v)==3200 for v in grouped.values()),'Bypass trial incomplete')
        return grouped
    a,b=read(left,source),read(right,path)
    for name in a:need(a[name]==b[name],'Bypass trace changed at '+name)
    return {k:data_hash(('\n'.join(r)+'\n').encode()) for k,r in a.items()}


def sensitivity(tune):
    # Infinite-horizon white position-error gain and response to one
    # erroneous code, calculated separately from any controller output.
    leap=4.*(.25*(1.+2068./8400.+144.68631190172303/50000.))
    if tune.order:
        state,gain=tune.modes()
        y=gain.copy()
        response=[]
        angle=[]
        d=np.array([0.,1.,leap])[:tune.order]
        p=np.array([1.,leap,.5*leap*leap])[:tune.order]
        for j in range(1536):
            response.append(float(d@y))
            angle.append(float(p@y))
            y=state@y
        need(np.max(abs(y))<1.e-10,'Impulse truncation')
        need(abs(sum(response))<1.e-9 and abs(sum(angle)-1.)<1.e-9,'DC gain')
        need(abs(sum(k*v for k,v in enumerate(response))+1.)<1.e-8,'Uniform velocity response')
    else:
        response=[.25,0.,0.,0.,-.25]
        angle=[1.+.25*leap,0.,0.,0.,-.25*leap]
    unit=lambda x:math.sqrt(math.fsum(z*z for z in x))
    end=sum(k*k*z for k,z in enumerate(response))*.5
    return rounded(dict(label=tune.label,order=tune.order,pole=tune.pole,lead=leap,
           rate_gain=unit(response),phase_gain=unit(angle),first=response[0],
           peak=max(map(abs,response)),acceleration_offset_frames=end-leap,
           first_moment=sum(k*v for k,v in enumerate(response))))


def verify(record=False):
    jobs=list(exercises())
    response=[sensitivity(f) for f in options()]
    need(len(jobs)==162 and len(response)==9,'Number of trials')
    rows,meta=execute(jobs)
    prior=baseline(WORK/'ratefit-trace.txt')
    for cfg in options():
        parts=[r for r in rows if r['tag']==cfg.label]
        need(len(parts)==18,'Unpaired tuning')
        for p in parts:
            if p['job'] in ('fault','reverse','freeze'):
                need(p['logic_stop']==1200,'Changed integrity veto')
            if p['job']=='hidden':need(p['wrong_direction'],'Lost shared-angle counterexample')
    meta.update(code_sources={k:digest(HERE/k) for k in ('guarded.py','ratefit.py','reversal.py',
        'evidence/guarded.json','evidence/tracker-test.json')},bypassed=prior,
        data_file=data_hash(tab(rows).encode()),impulse=data_hash(tab(response).encode()))
    save(EVIDENCE/'rate-scan.csv',tab(rows),record)
    save(EVIDENCE/'rate-noise.csv',tab(response),record)
    save(EVIDENCE/'rate-scan.json',canonical(meta),record)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--record',action='store_true')
    verify(parser.parse_args().record)
