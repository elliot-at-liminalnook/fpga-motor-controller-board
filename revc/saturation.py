"""Measure switching peaks and independent-fault margin with nonlinear flux."""
import argparse
import csv
from dataclasses import asdict,dataclass,replace
import math
import subprocess as sp
import shutil
from . import watch,drive,build,model,tune
from .held import HERE,HDL,WORK,EVIDENCE,canonical,digest,data_hash,need
from .baseline import save,tab,rounded
from .variants import unique
from .trials import PLANT

METRICS=('frames iq_A id_A mean_q2 ripple_A max_vector_A lowest_radial_uH dc_W coil_W '
         'shaft_W residual_J iterations flux_residual_Vs').split()
EXT=('plant/flux.hpp','plant/flux_trace.hpp','plant/hall.hpp','tools/watch.cpp')
DIR=WORK/'saturation'


def harness():
    # Retain the original motor, controller and waveform recipes for
    # the linear comparison. A disposable include tree adds a flux law.
    motor=(HERE/'plant/motor.hpp').read_text()
    for old,new in [
        ('#include "charge.hpp"','#include "../../../plant/flux.hpp"'),
        ('ChargeNetwork caps{};','ChargeNetwork caps{}; Flux flux{};'),
        ('return .5*p.L*squared(i)+caps.field(p.pole_C);',
         'return (flux.floor==1. ? .5*p.L*squared(i) : flux.stored(i,p.L))+caps.field(p.pole_C);'),
        ('double center=caps.solve(l,point);','double center=flux.solve(caps,l,point,i,dt,p.L);')]:
        motor=unique(motor,old,new)
    lab=(HERE/'plant/lab.hpp').read_text()
    for file in ('bridge','carrier'):
        lab=unique(lab,f'#include "{file}.hpp"',f'#include "../../../plant/{file}.hpp"')
    code=(HERE/'tools/watch.cpp').read_text()
    for old,new in [
        ('#include "../plant/lab.hpp"','#include "lab.hpp"\n#include "../../../plant/flux_trace.hpp"'),
        ('#include "../plant/hall.hpp"','#include "../../../plant/hall.hpp"'),
        ('    int cycles,corner,delay;', '''    int cycles,corner,delay;
    FluxTrace trace;
    double scale,knee,magnet,additional;
    if(!(std::cin>>scale>>knee>>magnet>>trace.every>>additional) || !(magnet>0.) || !(additional>=0.) ||
       !(trace.every==0 || trace.every==36 || trace.every==18 || trace.every==9))
        throw std::logic_error("flux case");'''),
        ('m.p.wire_R=.001;', 'm.p.wire_R=.001+additional;'),
        ('m.p.mode=drive::Spec::DYNO;', '''m.p.mode=drive::Spec::DYNO;
        m.flux.set(scale,knee);m.p.Kt*=magnet;'''),
        ('        int n=period-(cycles-span);','''        trace.tick(name,x,k-start,period,cycles,span);
        int n=period-(cycles-span);'''),
        ('            for(auto& d:obs.options) {','''            trace.finish(name,x);
            for(auto& d:obs.options) {''')]:
        code=unique(code,old,new)
    materials={'lab.hpp':lab,'motor.hpp':motor,'run.cpp':code}
    folder=WORK/'magnetic'/data_hash(canonical(materials).encode())[:18]
    folder.mkdir(exist_ok=True,parents=True)
    for k,s in materials.items():
        path=folder/k
        if not path.exists():path.write_text(s)
        need(digest(path)==data_hash(s.encode()),'Modified saturation variant')
    local=folder.relative_to(HERE)
    return model.target(local/'run.cpp',extra=(*PLANT,*EXT,local/'lab.hpp',local/'motor.hpp'))


@dataclass(frozen=True)
class Trial:
    name:str
    fraction:float=1.
    knee:float=60.
    magnet:float=1.
    inductance:float=16.
    gain:float=16.
    command:float=60.
    periods:int=187
    steps:int=1
    refine:int=1
    tape:int=0
    stride:int=17
    bus:float=50.4
    stress:bool=False
    series_mohm:float=0.

    @property
    def windows(self):
        return self.periods*(4 if self.periods==94 else 2)

    def case(self,spec):
        need(self.name.isidentifier() and all(math.isfinite(z) for z in
             (self.fraction,self.knee,self.inductance,self.gain,self.magnet,self.command,self.bus))
             and 0.<=self.series_mohm<=10. and self.bus in (33.6,42.,50.4) and self.steps in (1,4,8) and self.refine in (1,4,8)
             and 1<=self.stride<=self.periods and 0.<self.fraction<=1. and self.knee>0.
             and self.inductance>0. and self.gain>0. and self.magnet>0. and
             self.tape in (0,9,18,36) and self.periods in (94,187) and 0.<self.command<=60.,
             'Nonlinear stimulus')
        original=drive.Job(self.name,volts=self.bus,periods=self.periods,uH=self.inductance,steps=self.steps)
        stage=drive.stage.CHOICES[original.stage]
        kp,ki=tune.coefficients(original.volts,original.R,self.gain,original.gain_scale,extra=stage.hot()+.0015)
        use=replace(original,kp=kp,ki=ki)
        paths=(watch.TEMPLATE,next(p for p in watch.PATHS if p.name=='offset'))
        if self.stress:
            paths+=tuple(replace(watch.TEMPLATE,name='both'+str(round(a*10)),residual_mV=25.,
                                 threshold=a) for a in (64.,64.5,65.,65.5,66.))
        return watch.Case(spec,use,paths=paths,span=self.periods,
                          refine=self.refine,amplitude=self.command,stride=self.stride)

    def line(self,spec):
        key,stimulus=self.case(spec).line().split(' ',1)
        return f'{key} {self.fraction} {self.knee} {self.magnet} {self.tape} {self.series_mohm*.001} '+stimulus


def run(spec,items):
    design=replace(harness(),rtl=drive.design(spec))
    binary=build.compile_top('flux_'+spec.name,design)
    shutil.copyfile(HDL[-1],binary.parent/HDL[-1].name)
    lines=''.join(t.line(spec) for t in items)
    raw=sp.check_output(['nice','-n','12',str(binary)],input=lines,text=True,cwd=binary.parent,
                        env=build.environment(),timeout=max(600,180*len(items)))
    DIR.mkdir(exist_ok=True,parents=True)
    (DIR/(spec.name+'-preview.txt')).write_text(raw)
    info=dict(sources=build.inputs(design),tools=build.versions(),options=design.flags,
              spec=asdict(spec),tests=[asdict(t) for t in items],inputs=data_hash(lines.encode()),
              outputs=data_hash(raw.encode()),script=digest(HERE/'saturation.py'))
    return raw,info


def parse(spec,items,raw):
    records=[];magnetic={};volts={}
    requests={t.name:t for t in items}
    need(len(requests)==len(items),'Duplicate nonlinear request')
    for row in raw.splitlines():
        key,name,*fields=row.split()
        need(name in requests,'Unrequested trial')
        if key=='M':
            need(name not in magnetic,'Duplicate work')
            magnetic[name]=dict(zip(METRICS,map(float,fields),strict=True))
        elif key=='V':
            need(len(fields)==8 and int(fields[0])==requests[name].tape,'Voltage schedule')
            volts.setdefault(name,[]).append(' '.join(fields)+'\n')
        else:records.append(row)
    need(set(magnetic)==set(requests),'Missing nonlinear motor trace')
    summary,worst,_=watch.compare([t.case(spec) for t in items],'\n'.join(records))
    for t in items:
        m=magnetic[t.name]
        trace=volts.get(t.name,[])
        count=240*1800//t.tape if t.tape else 0
        need(len(trace)==count,'Partner voltage count')
        if trace:(DIR/(spec.name+'_'+t.name+'.txt')).write_text(''.join(trace))
        need(m['frames']==t.windows and all(math.isfinite(v) for v in m.values()),'Monitor did not finish')
    result=[]
    for s in summary:
        t=requests[s['job']]
        m=magnetic[s['job']]
        r=math.sqrt(max(0.,m['mean_q2']-m['iq_A']**2))
        out=dict(**s,**m,floor=t.fraction,knee_A=t.knee,gain_uH=t.gain,
                 magnetic_factor=t.magnet,steps=t.steps,refinement=t.refine,cycles=t.periods,
                 series_mohm=t.series_mohm,series_W=m['coil_W']*t.series_mohm/39.,
                 ac_q_A=r,torque_Nm_est=m['iq_A']*t.magnet*.08*8*.9)
        result.append(rounded(out))
    return result,worst


def replay(spec,trials):
    import json
    from . import upstream as up
    source,pin=up.source('motulator')
    materials={'/tool':source,'/worker.py':HERE/'tools/flux_partner.py'}
    tasks=[];files={}
    for t in trials:
        if not t.tape:continue
        voltage=DIR/(spec.name+'_'+t.name+'.txt')
        name='/v'+str(len(tasks))
        materials[name]=voltage
        files[t.name]=digest(voltage)
        tasks.append(dict(path=name,parameters=asdict(t)))
    need(tasks,'No partner cases')
    folder=DIR/'partner'
    folder.mkdir(exist_ok=True,parents=True)
    (folder/'compare.json').unlink(missing_ok=True)
    (folder/'cases.json').write_text(canonical(tasks))
    with up.dependencies('motor-packages.txt',{'python-tqdm'}) as (deps,versions):
        materials['/deps']=deps
        call=up.isolate(['/usr/bin/python3','-I','-B','/worker.py'],folder,materials)
        need(not call.stdout and not call.stderr,'Unexpected replay output '+call.stderr)
    result=json.loads((folder/'compare.json').read_text())
    rows=[rounded(r) for r in result['result']]
    need(len(rows)==len(tasks) and all(a['trial']==b['parameters']['name'] and
          a['exchanges']*b['parameters']['tape']==240*1800 for a,b in zip(rows,tasks,strict=True)),
          'Wrong magnetic replay count')
    return rows,dict(versions=result['versions'],motulator=pin,dependencies=versions,
                     tables=files,worker=digest(HERE/'tools/flux_partner.py'),isolation=digest(HERE/'upstream.py'))


def sweep(spec):
    ordinary=Trial('baseline',inductance=8.8,gain=8.8)
    mild=Trial('mild',.55,knee=60.)
    # At 60 A this synthetic case has differential inductance 8.8 uH.
    full=Trial('loaded',.10,knee=60.,tape=36 if spec.mult==3 else 0)
    severe=Trial('extreme',.10,knee=40.)
    yield ordinary
    yield Trial('linear')
    yield mild
    yield full
    yield replace(full,name='adjusted',gain=8.8,tape=0)
    yield replace(severe,stress=spec.mult==3)
    if spec.mult==3:
        yield replace(full,name='half',tape=18)
        yield replace(full,name='quarter',tape=9)
        yield replace(full,name='hot',magnet=.90,tape=0)
        yield replace(full,name='refined',steps=4,refine=4,tape=0)
        yield replace(full,name='field',periods=94,tape=0)
        yield replace(full,name='steady30',command=30.,tape=0)
        yield replace(severe,name='lightened',command=50.)
        yield replace(severe,name='reduced_gain',gain=6.)
        yield replace(severe,name='refine_extreme',steps=4,refine=4)
        yield replace(full,name='guarded',tape=0,stress=True)
        yield replace(full,name='guarded_fast',periods=94,tape=0,stress=True)
        for bus in (33.6,42.):
            for base in (severe,full):
                use=replace(base,name=base.name+'_v'+str(round(bus*10)),bus=bus,tape=0,stress=True)
                yield use
                yield replace(use,name=use.name+'_fast',periods=94)
        # In a linear series inductor, both the initial and high-current
        # slopes increase by the same amount. Omit its resistance here.
        for extra in (1.,2.,3.,5.):
            yield replace(severe,name='series_'+str(int(extra)),inductance=16.+extra,
                          fraction=(1.6+extra)/(16.+extra),stress=extra>=3.)
        # Fixed-slope proxies only. The physical part may lose more slope.
        for label,extra,loss in [('smd',2.4,1.77),('tht',3.3,.39),('tht_low',1.848,.39),
                                 ('double',3.696,.78)]:
            yield replace(severe,name=label,inductance=16.+extra,series_mohm=loss,
                          fraction=(1.6+extra)/(16.+extra),stress=True)

def verify(record=False):
    refs={r['variant']:r for r in csv.DictReader((EVIDENCE/'watch.csv').read_text().splitlines())
          if r['path']=='candidate' and r['job']=='charged'}
    groups=[];data=[];faults=[];other=[];partner={}
    for n in (3,2,5):
        spec=drive.Power('m'+str(n),n)
        items=list(sweep(spec))
        for start in range(0,len(items),5):
            chunk=items[start:start+5]
            raw,group=run(spec,chunk)
            rows,worst=parse(spec,chunk,raw)
            for r in rows:
                if r['path']=='candidate':
                    print(spec.name,r['job'],r['healthy_peak_A'],r['needed_A'],r['worst_A'],
                          r['above_72'],r['residual_J'],flush=True)
            groups.append(group);data+=rows;faults+=worst
        code=spec.name
        base=next(r for r in data if r['variant']==code and r['job']=='baseline' and r['path']=='candidate')
        for field in ('healthy_peak_A','needed_A','worst_A','events','above_72'):
            need(base[field]==float(refs[code][field]),'Linear reference changed '+field)
        if n==3:
            other,partner=replay(spec,items)
            print(tab(other),flush=True)
    need(len(other)==3 and all(r['position_error']<1.e-8 and abs(r['mean_torque_Nm']-r['reference_Nm'])<1.e-4
          and r['largest_vector_error_A']<.01 for r in other),'Partner disagreement')
    need(other[-1]['rms_A']<other[0]['rms_A'] and other[-1]['max_torque_error_Nm']<other[0]['max_torque_error_Nm'],
         'Replay convergence')
    for row in data:
        need(row['frames']%row['cycles']==0.,'Fractional revolution')
        if row['series_mohm']:
            ideal=1.5*row['demand_A']**2*row['series_mohm']*.001
            need(abs(row['series_W']-ideal)<ideal*.01,'Series copper loss comparison')
        need(abs(row['residual_J'])<.0001 and row['flux_residual_Vs']<1.e-15,'Nonlinear energy check')
    byname={r['job']:r for r in data if r['variant']=='m3' and r['path']=='candidate'}
    for pair in (('loaded','refined'),('extreme','refine_extreme')):
        a,b=[byname[x] for x in pair]
        need(abs(a['worst_A']-b['worst_A'])<.25 and abs(a['healthy_peak_A']-b['healthy_peak_A'])<.25,
             'Peak sensitivity')
        need(abs(b['residual_J'])<abs(a['residual_J'])*.15,'Energy convergence')
    need(byname['loaded']['above_72']==0 and byname['extreme']['above_72']>0 and
         byname['extreme']['early_conflict'],'Saturation risk changed')
    for key,table in [('saturation',data),('flux-fault',faults),('flux-partner',other)]:
        save(EVIDENCE/(key+'.csv'),tab(table),record)
    filelist=['watch.py','drive.py','sweep.py','tune.py','trip.py','evidence/watch.csv','evidence/trip.json']
    save(EVIDENCE/'saturation.json',canonical(dict(groups=groups,replay=partner,
         references={k:digest(HERE/k) for k in filelist})),record)
    print(len(data),'path tests,',sum(r['events'] for r in data),'fault injections.')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--record',action='store_true')
    verify(parser.parse_args().record)
