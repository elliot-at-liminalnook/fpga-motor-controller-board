"""Delay application of motor pulses after a valid calculation in a local fixture."""
import argparse
import json
import math
from dataclasses import dataclass
from contextlib import contextmanager
from . import loop_gain as lg,loop_roots as lr,readhead as rh,guarded as g
from .held import HERE,WORK,EVIDENCE,need,canonical,digest,data_hash
from .baseline import rounded,tab,save
from .variants import unique


@dataclass(frozen=True)
class Delay(lg.Trial):
    late:int=0
    disarm:bool=False
    start:int=0
    once:bool=False

    @property
    def tag(self):
        return f'delay{self.late}_{int(self.disarm)}_{self.start}_{int(self.once)}_'+super().tag

    def line(self):
        need(self.late in (0,1,2) and self.start in (0,1200) and (self.late or not (self.disarm or self.once)),'Unknown late application')
        return super().line().rstrip()+f' {self.late} {int(self.disarm)} {self.start} {int(self.once)}\n'


def delayed(code):
    code=unique(code,'    rig.motor.p.check();','''    rig.motor.p.check();
    // Deliberately buffer good calculations by up to two extra periods.
    // A separate fixture option flags the first missed transfer back to
    // the controller. Never delay its stop or a modeled hardware trip.
    unsigned delay,supervise,first,once;
    require(bool(std::cin>>delay>>supervise>>first>>once) && delay<=2 && supervise<=1 && once<=1,"delay study");
    unsigned staged[3][3]{};
    for(unsigned slot=0;slot<3;slot++)
        for(int i=0;i<3;i++)staged[slot][i]=rig.ctrl.pending[i];''')
    code=unique(code,'        for(int k=0;k<3;k++)c.pending[k]=c.next.pulse[k];','''        for(int k=0;k<3;k++) {
            staged[unsigned(j)%3][k]=c.next.pulse[k];
            bool stale=unsigned(j)>=first && (!once || unsigned(j)==first);
            unsigned which=(unsigned(j)+3-(stale?delay:0))%3;
            c.pending[k]=c.next.stop?0:staged[which][k];
        }''')
    return code


@contextmanager
def experiment():
    with lg.experiment() as (wd,tool,meta):
        path=wd/'m4/area.cpp'
        path.write_text(delayed(path.read_text()))
        fixture=wd/'m4/read_fixture.cpp'
        code=unique(fixture.read_text(),'        packet.sequence=in.sequence;', '''        // The status is supplied externally. Exercise the compiled
        // current controller's existing invalid-window path.
        if(c.ctrl.late_transfer)in.ready=0;
        packet.sequence=in.sequence;''')
        fixture.write_text(code)
        host=wd/'m4/live.cpp'
        host.write_text(unique(host.read_text(),'unsigned elapsed=0;','unsigned elapsed=0,late_transfer=0;'))
        path.write_text(unique(path.read_text(),'        if(rig.coupling)rig.coupling->begin(rig,j);',
             '''        c.late_transfer=supervise && unsigned(j)==first+1 && delay;
        if(rig.coupling)rig.coupling->begin(rig,j);'''))
        meta['late']={p.name:digest(p) for p in (path,host,fixture)}
        tool(*g.m4run.CXX,'m4/read_fixture.cpp','-l:libunicorn.so.2','-o','simulation')
        yield wd,tool,meta


def obs(data,j):
    # Cross-check every angle and controller decision. Compare against
    # the linear model for the same sample positions and resistance.
    obs=rh.evaluate(j.source,data)
    p=j.plant
    c=lr.Case(j.source.channels,p.inductance,p.resistance,p.gain,j.late)
    prediction=next(x for x in c.analyze() if x['factor']==j.factor)
    def crossing(limit):
        return next((i for i,s in enumerate(data) if abs(s['q']-s['request']*1.e-6)>limit),-1)
    peak=max(abs(q['q']) for q in data)
    end=math.sqrt(math.fsum((q['q']-.05)**2 for q in data[-200:])/200.)
    label=('interlock' if obs['stop']==j.start+1 and j.disarm else 'modeled trip' if obs['trip']>=0 else
           'logic stop' if obs['stop']>=0 else 'large oscillation' if end>1. else 'bounded')
    if j.disarm:
        need(label=='interlock' and not any(x['active'] for x in data[j.start+2:]),'Supervision bypass')
    return rounded(dict(tag=j.tag,setting=j.source.name,groups=j.source.channels,
        factor=j.factor,ratio_L=p.inductance,ratio_R=p.resistance,gain=p.gain,
        late=j.late,start=j.start,once=int(j.once),supervised=int(j.disarm),radius=prediction['radius'],
        small_signal_stable=prediction['stable'],observed=label,peak_q_A=peak,max_phase_A=obs['phase_A'],
        crosses_1A=crossing(1.),crosses_10A=crossing(10.),trip=obs['trip'],stop=obs['stop'],end_rms_A=end))


def run(tests,tag):
    rows=[]
    head=g.ar.grids(g.ar.hm.read_checked(),{'warm'})
    script=''
    path=WORK/(tag+'-trace.txt')
    with experiment() as (wd,tool,meta),path.open('w') as f:
        for pos in range(0,len(tests),4):
            batch=tests[pos:pos+4]
            raw,text=rh.block(wd,tool,head,batch)
            f.write(raw)
            script+=text
            it=iter(raw.splitlines())
            for j in batch:
                z=obs(rh.read(it,j),j)
                print(len(rows)+1,j.tag,z['radius'],z['observed'],z['peak_q_A'],z['crosses_1A'],flush=True)
                rows.append(z)
            need(next(it,None) is None,'Spurious trial')
            (WORK/(tag+'.csv')).write_text(tab(rows))
    meta.update(stimulus=data_hash(script.encode()),curve=data_hash(head.encode()),trace=digest(path))
    return rows,meta


def trials():
    for gain in (.31,.45,.52,.60,.75):
        for name,plant in [('base',lg.Variation()),('lower',lg.Variation(inductance=.7)),
                  ('half',lg.Variation(inductance=.5)),('adverse',lg.Variation(.8,.5,1.,1.02)),
                  ('high',lg.Variation(inductance=1.3))]:
            source=rh.Test(name,speed=0.,demand=.05)
            for k in (0,1,2):
                yield Delay(source,16,factor=gain,plant=plant,late=k)
            if name=='half':
                for start,disarm,once in [(0,True,False),(1200,False,False),(1200,True,False),
                                          (1200,False,True),(1200,True,True)]:
                    yield Delay(source,16,factor=gain,plant=plant,late=1,start=start,disarm=disarm,once=once)


def verify(record=False):
    jobs=list(trials())
    need(len({j.tag for j in jobs})==len(jobs)==100,'Actuation coverage')
    observed,meta=run(jobs,'late-pulse')
    ref=json.loads((EVIDENCE/'loop-gain.json').read_text())
    need((ref['code_hash'],ref['decoder'])==(meta['code_hash'],meta['decoder']),'Regulator changed')
    for case in observed:
        if case['setting']=='half' and case['factor']==.52 and not case['start'] and not case['supervised']:
            if case['late']==1:need(case['peak_q_A']>40. and case['trip']>=0,'Lost unstable example')
            elif not case['late']:need(case['peak_q_A']<.1 and case['trip']<0,'Changed linear reference')
    meta.update(sources={f:digest(HERE/f) for f in ('late_pulse.py','loop_roots.py','loop_gain.py',
        'evidence/loop-gain.json','evidence/loop-roots.json')},table=data_hash(tab(observed).encode()))
    save(EVIDENCE/'late-pulse.csv',tab(observed),record)
    save(EVIDENCE/'late-pulse.json',canonical(meta),record)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--record',action='store_true')
    verify(parser.parse_args().record)
