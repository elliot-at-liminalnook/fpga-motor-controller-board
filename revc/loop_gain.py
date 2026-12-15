"""Check whether finer pulses warrant a higher current correction under uncertainty."""
import argparse
from contextlib import contextmanager
from dataclasses import dataclass,replace
import json
import math
from . import subpulse as sp,readhead as rh,guarded as g,gate_result as gr
from .variants import unique
from .held import EVIDENCE,WORK,HERE,need,canonical,digest,data_hash
from .baseline import rounded,save,tab


@dataclass(frozen=True)
class Variation:
    resistance:float=1.
    inductance:float=1.
    constant:float=1.
    gain:float=1.
    bias:float=0.
    noise:float=0.
    angle:float=38.
    def validate(self):
        need(.6<=self.resistance<=1.6 and .5<=self.inductance<=1.5 and .8<=self.constant<=1.2
            and .98<=self.gain<=1.02 and abs(self.bias)<=1. and 0.<=self.noise<=2.
            and 0.<=self.angle<360.,'Unstudied variation')


@dataclass(frozen=True)
class Trial(sp.Setting):
    factor:float=.31
    plant:Variation=Variation()
    @property
    def tag(self):return f'k{self.factor:g}_'+super().tag

    def line(self):
        self.plant.validate()
        need(.1<=self.factor<=.85,'Unstudied gain')
        r=self.trial.run
        p=self.plant
        line=super().line()
        tuned=replace(r,strength=self.factor,gain=p.gain,bias=p.bias,noise=p.noise,angle=p.angle)
        return unique(line,r.line().rstrip(),tuned.line().rstrip()).rstrip()+f' {p.resistance} {p.inductance} {p.constant}\n'


def vary(original):
    # Validate the nominal plant identification first. Perturb only the
    # winding and torque constant after processor configuration is frozen.
    return unique(original,'    rig.motor.p.pole_C=0.;','''    rig.motor.p.pole_C=0.;
    double change_r,change_l,change_f;
    require(bool(std::cin>>change_r>>change_l>>change_f)
          && change_r>=.6 && change_r<=1.6 && change_l>=.5 && change_l<=1.5
          && change_f>=.8 && change_f<=1.2,"plant variation");
    rig.motor.p.R*=change_r;
    rig.motor.p.L*=change_l;
    rig.motor.p.Kt*=change_f;
    rig.motor.p.check();''')


@contextmanager
def experiment():
    with sp.experiment() as (wd,tool,info):
        path=wd/'m4/area.cpp'
        path.write_text(vary(path.read_text()))
        info['varied']=digest(path)
        tool(*g.m4run.CXX,'m4/read_fixture.cpp','-l:libunicorn.so.2','-o','simulation')
        yield wd,tool,info


def trials():
    # Training. Reproduce the original coarse and fine results at 0.31.
    for factor in (.31,.38,.45,.52,.60,.67,.75):
        for key,amount in (('free',0.),('tiny',.05),('positive',30.)):
            yield Trial(rh.Test('tune_'+key,demand=amount),16,factor=factor)
    # Check the same job with an unchanged conventional timer.
    for factor in (.31,.45,.52,.60,.75):
        for sign in (-1.,1.):
            yield Trial(rh.Test('coarse_'+('pos' if sign>0 else 'neg'),demand=sign*.05),1,factor=factor)
    # Challenge the tuning with separately varied parameters.
    options={'cold':Variation(resistance=.8),'hot':Variation(resistance=1.4),
             'lowL':Variation(inductance=.7),'highL':Variation(inductance=1.3),
             'cold_flux':Variation(constant=1.1),'weak_flux':Variation(constant=.9),
             'gain':Variation(gain=.995),'offset':Variation(bias=1.),
             'half_noise':Variation(noise=.5),'noise':Variation(noise=1.),
             'angle':Variation(angle=91.),'deep':Variation(inductance=.5)}
    for factor in (.31,.45,.52,.60,.75):
        for key,p in options.items():
            yield Trial(rh.Test('vary_'+key,demand=.05),16,factor=factor,plant=p)
        for key,speed,amount in (('slow',.4,.05),('negative',-6.,-.05),('fast',12.,.05),
               ('stress',24.,.05),('idle',0.,.05),('load',6.,-30.),('heavy',6.,60.)):
            yield Trial(rh.Test('test_'+key,speed=speed,demand=amount),16,factor=factor)
        for key,s,t in [('late',1.,0.),('early',-1.,0.),('random',0.,1.),('adverse',-3.,3.)]:
            yield Trial(rh.Test('edge_'+key,demand=.05),16,s,t,factor=factor)
        for n in (6,7):
            for v in (6.,12.):
                yield Trial(rh.Test(f'joint_{int(v)}_{n}',speed=v,harmonic=.0004,
                    residue=5.,offset=.37,demand=.05,channels=n),16,factor=factor)
        # Combined untrained case including sensor error, weak magnets and heat.
        for amount in (.05,30.):
            p=Variation(1.3,.75,.95,.995,.25,.5,111.)
            yield Trial(rh.Test(f'combined_{int(amount*100)}',speed=6.,offset=.73,
                    harmonic=.0004,residue=5.,demand=amount),16,-1.,1.,factor=factor,plant=p)
        for tag in ('slow_frozen','fault_reverse','fault_buffer','sign_at_start','alias34'):
            z=next(j for j in rh.jobs() if j.name==tag)
            yield Trial(z,16,factor=factor)


def run(jobs,tag):
    rows=[]
    head=g.ar.grids(g.ar.hm.read_checked(),{'warm'})
    script=''
    path=WORK/(tag+'-trace.txt')
    with experiment() as (wd,tool,meta),path.open('w') as f:
        for pos in range(0,len(jobs),4):
            group=jobs[pos:pos+4]
            raw,inputs=rh.block(wd,tool,head,group)
            f.write(raw)
            script+=inputs
            it=iter(raw.splitlines())
            for s in group:
                data=rh.read(it,s)
                summary=sp.analyze(data,s)
                summary.update(rounded(sp.timing(data)))
                summary.update(factor=s.factor,**vars(s.plant))
                summary['peak_start_A']=max(abs(q['q']) for q in data[:120])
                if s.source.fault=='ok' and summary['action']=='ran':
                    need(summary['total_missed']==summary['missed_windows'],'Different current averages')
                print(len(rows)+1,s.tag,summary['action'],summary['highest_average_A'],
                   summary['missed_windows'],flush=True)
                rows.append(rounded(summary))
            need(next(it,None) is None,'Unhandled control response')
            (WORK/(tag+'.csv')).write_text(tab(rows))
    meta.update(stimulus=data_hash(script.encode()),curve=data_hash(head.encode()),trace=digest(path))
    return rows,meta


def verify(record=False):
    tests=list(trials())
    need(len({z.tag for z in tests})==len(tests)==201,'Trial coverage')
    rows,meta=run(tests,'loop-gain')
    control=json.loads((EVIDENCE/'subpulse.json').read_text())
    need(meta['code_hash']==control['code_hash'] and meta['decoder']==control['decoder'],
        'Different regulator or receiver')
    ref={z['label']:z for z in gr.read('subpulse') if z['division']==16 and z['steps']==1
         and not z['skew_ns'] and not z['scatter_ns']}
    for name,old in [('tune_free','m2_v60_t0'),('tune_tiny','m2_load0_n6'),('tune_positive','m2_load1_n6')]:
        p=next(z for z in rows if z['label']==name and z['factor']==.31)
        for key in ('peak_A','highest_average_A','missed_windows','rms_A','final_A','phase_A','margin_64'):
            need(p[key]==ref[old][key],'Changed reference '+key)
    for r in rows:
        if r['fault']=='both':need(r['final_A']< -14.,'Common calibration case changed')
        elif r['fault']!='ok':need(r['stop']>=1200,'Dropped position failure')
    meta.update(sources={path:digest(HERE/path) for path in ('loop_gain.py','readhead.py',
        'subpulse.py','evidence/subpulse.json')},table=data_hash(tab(rows).encode()))
    save(EVIDENCE/'loop-gain.csv',tab(rows),record)
    save(EVIDENCE/'loop-gain.json',canonical(meta),record)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    verify(ap.parse_args().record)
