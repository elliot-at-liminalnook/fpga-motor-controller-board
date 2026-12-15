"""Move the six-group controller from fixed-delay switching to the hot bridge.

An equal-area voltage change replaces each transition. It preserves winding
volt-seconds for a constant edge current. It cannot reproduce ringing at an
amplifier input or the stress on a semiconductor.
"""
import argparse
from contextlib import contextmanager
import csv
from dataclasses import dataclass,replace
from itertools import product
import math
import numpy as np

from . import sample_time as sample, drive_heat as heat
from .held import HERE,EVIDENCE,digest,data_hash,canonical,need
from .baseline import rounded,save,tab

link,dc,bench=sample.link,sample.dc,sample.bench
EXTRA=('m4/area.cpp',)
METRICS=('frame live sent arrived voltage_V static_W edges_W allocation_W change_A '
         'segment_squared direct_squared').split()


def patch(wd):
    # Retain the original output format for the common current scorer.
    # The area routine already contains both-off time. Do not charge it a
    # second time via the nominal capacitor in the simple switching model.
    bench.patch(wd,'area.cpp',
        ('#define M4_EXTERNAL_LOAD\n#include "live.cpp"','static std::ofstream detail("transitions.log");'),
        ('rig.voltage==48. && rig.motor.p.L>15.e-6 && rig.motor.p.L<17.e-6',
         'rig.voltage>=22. && rig.voltage<=46. && rig.motor.p.L>8.e-6 && rig.motor.p.L<17.e-6'),
        # Each switched leg also changes the floating neutral voltage
        # seen by the other two. Split each loss integral on every edge.
        ('        interval(rig,k,e.t,table);',
         '        for(int leg=0;leg<3;++leg)interval(rig,leg,e.t,table);'),
        ('        if(rig.coupling && rig.coupling->report(rig,j,stats.q,stats.peak))continue;',
         '''        c.bank=c.next.sequence;
        if(rig.coupling && rig.coupling->report(rig,j,stats.q,stats.peak))continue;'''),
        ('                 <<" "<<live<<" "<<clk.openings',
         '''                 <<" "<<c.bank.width[1][0]<<" "<<c.bank.width[1][1]<<" "<<c.bank.width[1][2]
                 <<" "<<c.hist.carry.remainder[0]<<" "<<c.hist.carry.remainder[1]
                 <<" "<<c.hist.carry.remainder[2]<<"\\n";
        detail<<rig.name<<" "<<j<<" "<<live<<" "<<clk.openings'''))
    # A zero-capacitance leg has a genuine terminal voltage, even though
    # its capacitor state is unused. Drive the hold detector from it.
    bench.patch(wd,'front.hpp',('c.motor.caps.v[j],c.voltage,bool(c.gate&(9u<<j)));\n            if(secondary',
         '(c.motor.p.pole_C>0.?c.motor.caps.v[j]:c.motor.terminal[j]),c.voltage,bool(c.gate&(9u<<j)));\n            if(secondary'),
        ('backup[j].advance(time,dt,c.motor.i[j],c.motor.caps.v[j],',
         'backup[j].advance(time,dt,c.motor.i[j],c.motor.p.pole_C>0.?c.motor.caps.v[j]:c.motor.terminal[j],'))
    bench.patch(wd,'sample_time.cpp',
        ('#include "limb_capture.hpp"','#include "limb_capture.hpp"\n#define AREA_EXTERNAL_LOAD\n#include "area.cpp"'),
        ('    std::string name;', '''    detail<<std::setprecision(12);
    std::ifstream sources("tables");
    std::map<std::string,Curves> curves;
    unsigned length;
    require(bool(sources>>length),"missing curve header");
    std::string name;
    for(unsigned i=0;i<length;i++) {
        std::string key;
        unsigned count;
        require(bool(sources>>key>>count),"missing curve");
        auto* stream=std::cin.rdbuf(sources.rdbuf());
        curves[key].read(count);
        std::cin.rdbuf(stream);
    }'''),
        ('        rig.run(core);','''        std::string expected,profile;bool refine;
        require(bool(sources>>expected>>profile>>refine) && expected==name,"switching record");
        if(profile=="simple")rig.run(core);
        else run_reduced(rig,core,curves.at(profile),refine);'''))


@contextmanager
def fixture():
    with dc.build('sample_time.cpp',(*link.EXTRA,*EXTRA)) as (wd,tool,base):
        patch(wd)
        core=bench.guard(wd,tool,'change')
        collector=link.acquired.compile_collector(wd,tool,'m4/assemble.c')
        (wd/'collect.cost').write_text(link.earlier.table(tool('objdump','-d','collect.o')))
        collector['timing']=digest(wd/'collect.cost')
        tool(*dc.m4run.CXX,'m4/sample_time.cpp','-l:libunicorn.so.2','-o','simulation')
        adapted={p:digest(wd/p) for p in base['sources'] if digest(wd/p)!=digest(HERE/p)}
        yield wd,tool,dict(core=core,collector=collector,base=base,inputs=adapted)


@dataclass(frozen=True)
class Job:
    test:sample.Run
    method:str='smooth'
    refine:bool=False

    @property
    def key(self):
        r=self.test
        need(self.method in ('simple','smooth','linear','fine') and r.case.motor=='H'
             and 22.<=r.supply<=46. and r.case.feed==2 and r.path=='full' and r.mode=='carry',
             'Unknown switch fixture')
        return 'simple' if self.method=='simple' else self.method+f'_{r.supply:g}'


def mesh(surface,volts,kind):
    if kind=='linear':points=np.array(heat.pe.AMPS)
    else:
        need(kind in ('smooth','fine'),'Unrecognized interpolation')
        points=np.linspace(-60.,60.,1201 if kind=='smooth' else 2401)
    data=surface.at(volts,points,linear=kind=='linear')
    p=lambda side:sum(data[side+'_'+k+'_W'] for k in heat.hm.LOSS)
    joules=sum(data[k+'_uJ'] for k in heat.hm.LOSS)*1.e-6
    rows=np.stack((points,data['up_ns'],data['down_ns'],p('lo'),p('hi'),joules)).T
    need(np.isfinite(rows).all() and np.all(rows[:,1:3]>0.) and np.all(rows[:,3:]>=0.),
         'Invalid bridge profile')
    lines=[' '.join(f'{a:.14g}' for a in entry) for entry in rows]
    return str(len(lines))+'\n'+'\n'.join(lines)


def tables(queue,surface,previous):
    curves={}
    for job in queue:
        if job.key=='simple':continue
        if job.key not in previous:previous[job.key]=mesh(surface,job.test.supply,job.method)
        curves[job.key]=previous[job.key]
    configs=[f'{j.test.name} {j.key} {int(j.refine)}' for j in queue]
    return '\n'.join([str(len(curves)),*[k+' '+v for k,v in curves.items()],*configs])+'\n'


def auxiliary(text,batch):
    lines=iter(text.splitlines())
    groups=[]
    for job in batch:
        r=job.test
        if job.key=='simple':
            groups.append(None)
            continue
        table=np.empty((r.case.frames,len(METRICS)))
        for k in range(r.case.frames):
            tokens=next(lines).split()
            need(tokens[0]==r.name and len(tokens)==len(METRICS)+1,'Missing voltage trace')
            table[k]=tokens[1:]
        need(np.isfinite(table).all() and np.array_equal(table[:,0],np.arange(r.case.frames)),
             'Swapped transition frames')
        groups.append(dict(zip(METRICS,table.T,strict=True)))
    need(next(lines,None) is None,'Unclaimed voltage output')
    return groups


def packet(wd,tool,batch,surface,cache):
    layout=tables(batch,surface,cache)
    (wd/'tables').write_text(layout)
    items=[j.test for j in batch]
    waves,log=dc.packet(tool,wd,items)
    reader,log['readout']=bench.extras(wd,'readout.log',link.AUDIT,items)
    raw=(wd/'transitions.log').read_text()
    details=auxiliary(raw,batch)
    log.update(curves=data_hash(layout.encode()),switches=data_hash(raw.encode()),
               labels=[r.name for r in items])
    return list(zip(waves,reader,details,strict=True)),log


def evaluate(job,t,s,w):
    r=job.test
    a=sample.evaluate(r,t,s)
    tail=slice(-r.case.tail_n,None)
    complete=error=power=allocation=rise=loss=ns=''
    if w is not None:
        live=w['live']==1.
        need(np.all(w['sent'][live]==18) and np.all(w['arrived'][live]==18)
             and np.all(w['sent']>=w['arrived']),'Missing effective edges')
        complete=int(np.count_nonzero(live))
        q=np.abs(w['segment_squared']-w['direct_squared'])
        error=float(max(q[live]/np.maximum(w['direct_squared'][live],1.)))
        rise=float(max(w['change_A']))
        if np.all(live[tail]):
            power=float(w['static_W'][tail].mean()+w['edges_W'][tail].mean())
            allocation=float(abs(w['allocation_W'][tail].mean())*.5)
            loss=float(w['direct_squared'][tail].mean()*float(r.case.line().split()[9]))
            ns=float(np.max(np.abs(w['voltage_V'][tail]))*50.e3/r.supply)
    return rounded(dict(**a,method=job.method,predict=int(job.refine),complete=complete,
                        bridge_W=power,assignment_W=allocation,conductor_W=loss,
                        current_change_A=rise,current_integral_ratio=error,combined_ns=ns,
                        modeled_input_W=float(np.mean(t['dc'][tail]))*r.supply))

def shifted(run,clocks,tag,group):
    # Shift a complete number of conversion clocks first. Achieve the
    # remaining relative displacement with an integer pulse offset.
    need(run.case.motor=='H' and run.case.n==6 and isinstance(clocks,int) and -20<=clocks<=12,
         'Relative phase')
    coarse=4*math.floor((clocks+1)/4)
    return replace(run,case=replace(run.case,label=tag,shift=2068+coarse),
                   fraction=clocks-coarse,block=group)


def search():
    for j,(L,(v,speed)) in enumerate(product((8.8,16.),((26.1,12.),(37.8,12.),(37.8,24.)))):
        run=sample.experiment('fit','H','middle6',speed=speed,supply=v,L=L,angle=41.,frames=1000,window=800)
        for offset in range(-12,5):
            yield Job(shifted(run,offset,f'train{j}_{offset}','scan'))


def choose(data):
    # The training score cannot see the independent comparison cases.
    groups={}
    for d in data:
        need(d['group']=='scan' and d['method']=='smooth','Wrong phase selection set')
        groups.setdefault(d['relative_ticks'],[]).append(d)
    need(sorted(groups)==list(range(-12,5)),'Incomplete phase coverage')
    profile=[]
    for ticks,rows in groups.items():
        need(len(rows)==6 and len({(t['supply_V'],t['speed'],t['L_uH']) for t in rows})==6,
             'Incomplete timing comparison')
        profile.append(rounded(dict(ticks=ticks,stops=sum(t['first_stop']>=0 for t in rows),
            passed=sum(t['assessment']=='inside' for t in rows),
            worst_mA=max(abs(t['mean_error_mA']) for t in rows),
            peak_1ms_mA=max(t['max_1ms_mA'] for t in rows),
            spare=min(t['adc_spare'] for t in rows))))
    eligible=[r for r in profile if not r['stops'] and r['spare']>=0]
    need(eligible,'No live phases')
    best=min(eligible,key=lambda a:(a['worst_mA'],a['peak_1ms_mA'],abs(a['ticks'])))
    return best['ticks'],profile


def previous():
    with (EVIDENCE/'sample-time-trials.csv').open() as f:return {r['case']:r for r in csv.DictReader(f)}


def comparisons(best):
    items=[r for r in (*sample.comparison(),*sample.working()) if r.case.motor=='H' and
           r.block in ('candidate','candidate_work')]
    for i,r in enumerate(items):
        for group,adj in (('hot',2),('tuned',best)):
            yield Job(shifted(r,adj,group+'_'+r.case.label,group))
        if i in (0,4,10,19,26,38,48,55,63,70):
            yield Job(shifted(r,2,'simple_'+r.case.label,'simple'),'simple')


def probes(best):
    for j,(L,(v,speed,current)) in enumerate(product((8.8,16.),((26.1,12.,0.),(37.8,24.,0.),
                                                   (26.1,12.,20.),(37.8,-12.,-30.)))):
        r=sample.experiment('probe','H','middle6',speed=speed,supply=v,request=current,
                         L=L,angle=117.,seed=2037501+j,frames=1000,window=800)
        for kind in ('main','mesh','time','linear','motion','lead','lag'):
            t=shifted(r,best,f'{kind}{j}',kind)
            u=replace(t,case=replace(t.case,steps=2 if kind=='time' else 1),
                      delta_ns={'lead':-10.,'lag':10.}.get(kind,0.))
            yield Job(u,{'mesh':'fine','linear':'linear'}.get(kind,'smooth'),kind=='motion')


def compare(rows):
    old=previous()
    out=[]
    for r in rows:
        if r['group'] not in ('hot','tuned','simple'):continue
        name='H_'+r['case'].split('_',2)[2]
        reference=old[name]
        for k in ('gear','supply_V','L_uH','ang_deg','speed','samples','lag_ns','frames',
                  'target_A','seed','adc_samples'):
            need(r[k]==float(reference[k]),'Different reference '+k)
        if r['group']=='simple':
            for k in ('first_stop','flags','adc_held','adc_spare','peak_A','mean_error_mA','max_1ms_mA','seen_A'):
                need(r[k]==float(reference[k]),'Bypass changed '+k)
        cond=('forced' if r['supply_V']==26.1 and abs(r['speed'])==24. else
              'work' if abs(r['target_A'])>1. else 'small')
        def metric(k):return float(reference[k])
        out.append(rounded(dict(before=name,after=r['case'],method=r['group'],set=cond,
             supply=r['supply_V'],L=r['L_uH'],speed=r['speed'],target=r['target_A'],
             old_mA=metric('mean_error_mA'),new_mA=r['mean_error_mA'],peak_1ms_mA=r['max_1ms_mA'],
             before_spare=metric('adc_spare'),spare=r['adc_spare'],peak_A=r['peak_A'],
             old_grade=reference['assessment'],new_grade=r['assessment'],stop=r['first_stop'],
             estimated_bridge_W=r['bridge_W'],winding_W=r['conductor_W'])))
    need(len(out)==154 and sum(r['method']=='simple' for r in out)==10,'Missing observations')
    return out


def run(wd,tool,items,surface,cache,logs):
    scored=[]
    for start in range(0,len(items),6):
        batch=items[start:start+6]
        records,entry=packet(wd,tool,batch,surface,cache)
        logs.append(entry)
        for j,res in zip(batch,records,strict=True):
            t=j.test
            offset=t.case.shift-2068+t.fraction
            r=evaluate(j,*res)
            scored.append(dict(**r,relative_ticks=offset))
        print(len(scored),'of',len(items),'cases',flush=True)
    return scored


def transfer(surface,data):
    results=[]
    for r in data:
        if r['purpose']=='grid':continue
        predicted=surface.at(r['rail'],r['current'])
        results.append(rounded(dict(case=r['case'],solver=r['solver'],purpose=r['purpose'],
             volts=r['rail'],amperes=r['current'],up_ns=r['up_ns'],down_ns=r['down_ns'],
             up_error_ns=float(predicted['up_ns']-r['up_ns']),
             down_error_ns=float(predicted['down_ns']-r['down_ns']))))
    need(len(results)==36,'Missing independent switching comparisons')
    return results


def verify(record=False):
    data=heat.read()
    curves=heat.Surfaces(data)
    validation=transfer(curves,data)
    logs,cache=[],{}
    with fixture() as (wd,tool,build):
        fit=run(wd,tool,list(search()),curves,cache,logs)
        best,phases=choose(fit)
        print('Selected timing',best,flush=True)
        values=run(wd,tool,[*comparisons(best),*probes(best)],curves,cache,logs)
    rows=fit+values
    need(len({r['case'] for r in rows})==len(rows)==312,'Unexpected experiment')
    meta=dict(inputs={k:digest(HERE/k) for k in ('hot_path.py','sample_time.py','arm_capture.py',
        'arm_bench.py','drive_heat.py','heat_map.py','evidence/pack-edges.csv','evidence/pack-edges.json',
        'evidence/sample-time-trials.csv')},build=build,logs=logs,selected=best,
        calls=sum(2*r['frames'] for r in rows),tables={k:data_hash(v.encode()) for k,v in cache.items()},files={})
    for label,records in (('transfer',validation),('scan',phases),('trials',rows),('pairs',compare(values))):
        raw=tab(records)
        meta['files'][label]=dict(entries=len(records),sha256=data_hash(raw.encode()))
        save(EVIDENCE/f'hot-path-{label}.csv',raw,record)
    save(EVIDENCE/'hot-path.json',canonical(meta),record)
    print(len(rows),'runs',meta['calls'],'capture and current calls')


if __name__=='__main__':
    args=argparse.ArgumentParser(description=__doc__)
    args.add_argument('--record',action='store_true')
    verify(**vars(args.parse_args()))
