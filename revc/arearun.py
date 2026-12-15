"""Execute the heavy-axis current controller through reduced switching waveforms."""
import argparse
from dataclasses import dataclass,replace
from statistics import fmean
import json
import numpy as np
from . import heat_map as hm, m4drive as md,m4run,gate_result
from .held import HERE,WORK,EVIDENCE,digest,canonical,need,data_hash
from .baseline import tab,rounded,save

EXTRA='complete sent arrived voltage_change steady_W switching_W assignment_W current_change_A segment_I2 direct_I2'.split()
SOURCES=(*md.BASE,'m4/live.cpp')


@dataclass(frozen=True)
class Job:
    table:str
    run:md.Run
    midpoint:bool=False

    @property
    def name(self):
        return f'{self.table}_{self.run.name}'

    def encode(self):
        need(self.run.motor=='H','Invalid plant')
        line=self.run.line()
        return f'{self.table} {int(self.midpoint)} {self.table}_'+line


def grids(data,requested,cubic=False):
    # The C++ plant accepts a sampled table and interpolates linearly.
    # A separate trial adds cubic-interpolated data every 0.05 A.
    lines=[]
    for mode in sorted(requested-{'base'}):
        rows=[x for x in data if x['profile']==mode]
        need(rows and not any(r['quality'] for r in rows),'Unresolved switching table '+mode)
        table=hm.Axis(rows)
        need(table.ie[0]==-80. and table.ie[-1]==80. and table.rail==48.,'Grid range')
        amp=np.linspace(-80.,80.,3201) if cubic else table.ie
        y=table.at(amp)
        loss=lambda side:sum(y[side+'_'+k+'_W'] for k in hm.LOSS)
        total=sum(y[k+'_uJ'] for k in hm.LOSS)*1.e-6
        lines.append(f'{mode} {len(amp)}')
        for fields in zip(amp,y['up_ns'],y['down_ns'],loss('lo'),loss('hi'),total,strict=True):
            lines.append(' '.join(f'{x:.13g}' for x in fields))
    return str(len(requested-{'base'}))+'\n'+'\n'.join(lines)+'\n'


def execute(batch,data,cubic=False):
    need(len(batch)==len({j.name for j in batch}),'Duplicate current scenario')
    header=grids(data,{r.table for r in batch},cubic)
    with m4run.test_program('area.cpp',SOURCES) as (wd,tool,info):
        raw=''
        cases=''
        for head in range(0,len(batch),20):
            chunk=batch[head:head+20]
            code=''.join(t.encode() for t in chunk)
            cases+=code
            (wd/'cases').write_text(header+code)
            raw+=tool('bash','-ec','exec ./simulation <cases')
            print('simulated',head+len(chunk),'of',len(batch),flush=True)
    it=iter(raw.splitlines())
    streams={}
    for j in batch:
        records=[]
        cols=md.KEYS+([] if j.table=='base' else EXTRA)
        for k in range(j.run.frames):
            identity,*values=next(it).split()
            need(identity==j.name and len(values)==len(cols),'Plant trace schema')
            z=dict(zip(cols,map(float,values),strict=True))
            need(np.isfinite(list(z.values())).all() and z['frame']==k,'Plant trace data')
            if j.table!='base':
                if z['complete']:
                    need(z['sent']==z['arrived']==6*j.run.carrier,'Incomplete switching period')
                if not z['active']:need(not (z['sent'] or z['arrived']),'Commands after stop')
            records.append(z)
        streams[j.name]=records
    need(next(it,None) is None,'Extra motor trace')
    info.update(stimuli=data_hash(cases.encode()),curves=data_hash(header.encode()),
            regimes=digest(md.ranges.stage.PROFILES),raw=data_hash(raw.encode()))
    return streams,raw,info


def summary(j,records):
    r=j.run
    y=r.summary(records)
    stopped=y['stop_frame']>=0 or y['analog_frame']>=0
    affected=r.test in ('half','common','invert','repeat','lost','rail','disable','freeze')
    # For these fixtures the proposed error screen applies to the settled
    # commanded moving or steady current, not a test-injected failure.
    criterion=.020+.005*abs(y['target_A'])
    score='fault stimulus' if affected else ('stopped' if stopped else
          'inside' if abs(y['error_A'])<=criterion else 'outside')
    rest=dict(command_interval_W='',pair_W='',alternate_split_W='',bridge_W='',angle_model_W='',
              direct_copper_W='',interpolated_copper_W='',worst_edge_A='',effective_frames='',
              pulses='',min_count='',max_count='')
    sections=records[-r.tail_n:]
    pulse=[d[k] for d in sections if d['active'] and not d['fault'] for k in ('a','b','c')]
    if pulse:
        rest.update(min_count=int(min(pulse)),max_count=int(max(pulse)))
    if j.table!='base':
        live=[x for x in records if x['complete']]
        rest.update(effective_frames=len(live),pulses=int(sum(v['arrived'] for v in records)),
                    worst_edge_A=max(x['current_change_A'] for x in live))
        if not stopped and all(x['complete'] for x in sections):
            def avg(k):return fmean(x[k] for x in sections)
            power=avg('steady_W')+avg('switching_W')+3.*hm.IDLE
            rest.update(command_interval_W=avg('steady_W'),pair_W=avg('switching_W'),
                   alternate_split_W=.5*abs(avg('assignment_W')),bridge_W=power,
                   direct_copper_W=avg('direct_I2')*hm.R,interpolated_copper_W=avg('segment_I2')*hm.R)
    return rounded(dict(profile=j.table,midpoint=int(j.midpoint),error_limit_A=criterion,screen=score,
                        **y,**rest))


def contract(n):
    # Same group count, timing and first-order lag as the two H
    # acquisition proposals. No ADC register, front end or DMA execution.
    need(n in (6,7),'Phase sample groups')
    return md.Run(n=n,feed=2,angle=38.,shift=2068 if n==6 else 1680,
                   lag=144.68631190172303 if n==6 else 190.,frames=440,tail_n=220,origin=125)


def tasks(models=('base','room','warm','eight','droop')):
    for n in (6,7):
        prototype=contract(n)
        for label,current,speed in (
                ('zero',0.,0.),('tiny',.05,0.),('negative',-.05,0.),('hold',30.,0.),
                ('rotate',0.,12.),('gentle',.05,12.),('pull',30.,12.),('push',-30.,12.),
                ('peak',60.,12.),('return',-60.,12.),('rapid',30.,42.)):
            for table in models:
                yield Job(table,replace(prototype,label=f'{n}_{label}',speed=speed,request=current))
        for label,current,speed in (
                ('step',30.,0.),('reversal',0.,12.),('flip',30.,12.),
                ('half',15.,12.),('common',15.,12.),('invert',15.,12.),
                ('repeat',15.,12.),('lost',15.,12.),('disable',15.,12.),
                ('rail',15.,12.),('freeze',0.,12.)):
            for table in ('base','warm'):
                yield Job(table,replace(prototype,label=f'{n}_{label}',test=label,speed=speed,request=current))

def validation():
    for n in (6,7):
        for op,v,i in (('hold',0.,.05),('free',12.,0.),('pull',12.,30.),('peak',12.,60.)):
            for table in ('warm','droop'):
                yield Job(table,replace(contract(n),label=f'{n}_{op}',speed=v,request=i))


def compare(data):
    items=list(validation())
    fine=[replace(j,run=replace(j.run,steps=4,label=j.run.label+'_fine')) for j in items]
    mid=[replace(j,midpoint=True,run=replace(j.run,label=j.run.label+'_mid')) for j in items]
    runs,raw,info=execute(items+fine+mid,data)
    curve,_,other=execute(items,data,cubic=True)
    result=[]
    for a,b,c in zip(items,fine,mid):
        y=summary(a,runs[a.name])
        row=dict(table=a.table,case=a.run.name,mean=y['mean_A'],frame_rms=y['frame_rms_A'],
                 bridge=y['bridge_W'],peak=y['peak_A'],held_A=y['worst_edge_A'])
        for tag,j,z in (('timestep',b,runs),('timing',c,runs),('cubic',a,curve)):
            detail=summary(j,z[j.name])
            row[tag+'_state']=int((y['stop_frame'],y['analog_frame'])==
                                  (detail['stop_frame'],detail['analog_frame']))
            for k in ('mean_A','frame_rms_A','waveform_rms_A','bridge_W','peak_A'):
                row[tag+'_'+k]=detail[k]-y[k] if y[k]!='' and detail[k]!='' else ''
        result.append(rounded(row))
    return result,info,other


def compare_baseline(data):
    tests=[item for item in tasks() if item.table=='base' and item.run.n==6 and
           item.run.label in ('6_zero','6_peak','6_push','6_reversal','6_invert')]
    original,meta,_=md.execute([z.run for z in tests])
    current,_,meta2=execute(tests,data)
    need(len(tests)==5 and meta['code_hash']==meta2['code_hash'],'Changed Arm routine')
    for job in tests:
        need(original[job.run.name]==current[job.name],'Altered control experiment')
    return dict(count=len(tests),baseline=meta['raw'],area=meta2['raw'],executed=meta['code_hash'])


def evaluate(streams,items,tables):
    rows=[]
    for j in items:
        block=streams[j.name]
        y=summary(j,block)
        if y['bridge_W']!='' and y['screen'] in ('inside','outside'):
            angle=hm.losses(tables[j.table],j.run.carrier*20000.,abs(y['target_A']))
            y['angle_model_W']=rounded(angle)['bridge_W']
        rows.append(y)
    return rows


def verify(record=False):
    data=hm.read_checked()
    items=list(tasks())
    checks=compare_baseline(data)
    streams,raw,info=execute(items,data)
    rows=evaluate(streams,items,{t.profile:t for t in hm.profiles(data)})
    (WORK/'area-trace.txt').write_text(raw)
    (WORK/'area-drive.csv').write_text(tab(rows))
    validation_rows,fine,cubic=compare(data)
    classes={key:[x for x in rows if x['screen']==key] for key in
             ('inside','outside','stopped','fault stimulus')}
    print({k:len(v) for k,v in classes.items()})
    need(len(rows)==sum(map(len,classes.values()))==154 and len(validation_rows)==16,'Coverage')
    need(all(x['stop_flags'] and x['last_on']<=126 for x in rows
             if x['test'] in ('half','invert','repeat','lost','rail','disable')),'Lost safety trip')
    need(any(x['test']=='common' and not x['stop_flags'] and x['mean_A']>25. for x in rows),
         'Missing shared gain counterexample')
    info.update(controller=checks,recipe=digest(HERE/'arearun.py'),
        table=digest(EVIDENCE/'edge-settle.json'),heat=digest(HERE/'heat_map.py'),
        fixture=digest(HERE/'m4drive.py'),comparison=fine,interpolation=cubic,
        fitted_rows=data_hash(tab(rows).encode()),rechecks=data_hash(tab(validation_rows).encode()))
    save(EVIDENCE/'area-drive.csv',tab(rows),record)
    save(EVIDENCE/'area-validate.csv',tab(validation_rows),record)
    save(EVIDENCE/'area-drive.json',canonical(info),record)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    verify(ap.parse_args().record)
