"""Compare coarse and fine pulse timing in the executed angle and current path."""
from contextlib import contextmanager
from dataclasses import dataclass,replace
import argparse
import math
import json
import statistics
from . import readhead as reader,guarded as g,reversal,gate_result
from .variants import unique
from .held import HERE,EVIDENCE,WORK,need,digest,canonical,data_hash
from .baseline import rounded,save,tab


def patch(files):
    # Only the arithmetic and timing interface change. Keep the original
    # sample, protection and switch models in the comparison.
    values=dict(files)
    body=unique(files['step.c'],'} Settings;','    unsigned division;\n} Settings;')
    body=unique(body,'    if(!s->n ||','''    if(!s->division || (s->division&(s->division-1u)) || s->division>32 ||
       s->division*s->half>65535u || !s->n ||''')
    for suffix in 'uvw':
        body=unique(body,'out->v'+suffix+'*s->half+.5f',
             'out->v'+suffix+'*(s->half*s->division)+.5f')
    values['step.c']=body
    values['execute.hpp']=unique(files['execute.hpp'],'sizeof(Settings)==8256','sizeof(Settings)==8260')
    body=unique(files['live.cpp'],'    double oriented=0.;','''    double oriented=0.;
    double skew_ns=0.,scatter_ns=0.;
    unsigned elapsed=0;
    // An assumed bounded edge perturbation. Positive skew moves the
    // first edge later and the other earlier on phase U. Phase V is
    // unchanged and phase W sees the opposite. Random terms use
    // separate addresses for each edge and no current information.
    double jitter(unsigned j,unsigned k,unsigned side) const {
        unsigned key=elapsed*18u+j*6u+k*2u+side+531u;
        key^=key<<13;key^=key>>17;key^=key<<5;
        key*=0x9e3779b1u;
        key^=key>>16;
        double q=key*(2./4294967295.)-1.;
        return ((1.-double(k))*(side?-1.:1.)*skew_ns+q*scatter_ns)*.168;
    }''')
    body=unique(body,'unsigned t=c.pending[k];','''double t=double(c.pending[k])/c.cfg.division;
                    double a=t+c.jitter(j,k,0),b=t-c.jitter(j,k,1);
                    require(a>blank+8 && a+blank+8<c.cfg.half &&
                            b>blank+8 && b+blank+8<c.cfg.half,"edge reserve");''')
    for prefix,sub in [('start+t','start+a'),('end-t','end-b')]:
        for extra in ('','+blank'):
            body=unique(body,'('+prefix+extra+')*tick','('+sub+extra+')*tick')
    values['live.cpp']=body
    body=unique(files['read_fixture.cpp'],'        last_time=(start-1.)*sample_time;', '''        auto& tr=c.ctrl;
        require(bool(std::cin>>tr.cfg.division>>tr.skew_ns>>tr.scatter_ns) &&
            tr.cfg.division>0 && tr.cfg.division<=32 && tr.cfg.half==1400 &&
            std::abs(tr.skew_ns)<=5. && tr.scatter_ns>=0. && tr.scatter_ns<=5.,"timer settings");
        for(auto& v:tr.pending)v*=tr.cfg.division;
        last_time=(start-1.)*sample_time;''')
    body=unique(body,'        auto time=step_time.finish(c.ctrl.instructions);','''        auto time=step_time.finish(c.ctrl.instructions);
        ++c.ctrl.elapsed;
        const auto& p=c.ctrl.next;
        double counts=c.ctrl.cfg.half*c.ctrl.cfg.division;
        double raw[3]={p.vu,p.vv,p.vw};
        for(int i=0;i<3;++i) {
            if(p.stop)require(!p.pulse[i],"retained output");
            else require(raw[i]>.079999 && raw[i]<.920001 &&
                 std::abs(p.pulse[i]-raw[i]*counts)<=.503,"incorrect rounded pulse");
        }''')
    values['read_fixture.cpp']=body
    return values


@contextmanager
def experiment():
    with reader.compiled() as (wd,tool,info):
        for field in ('function_bytes','code_hash','assembly','decoder'):
            info['original_'+field]=info.pop(field)
        files={k:(wd/'m4'/k).read_text() for k in ('step.c','execute.hpp','live.cpp','read_fixture.cpp')}
        updated=patch(files)
        for k,v in updated.items():(wd/'m4'/k).write_text(v)
        info['patches']={k:digest(wd/'m4'/k) for k in updated}
        tool(*g.m4run.THUMB,'m4/step.c','-o','step.o')
        symbols=tool('nm','-S','step.o').split()
        need(symbols[0]=='00000000' and symbols[2:]==['T','current_step'],'Unexpected dependencies')
        need('R_ARM_' not in tool('objdump','-r','-j','.text','step.o'),'References outside controller')
        tool('objcopy','-j','.text','-O','binary','step.o','function.text')
        need(int(symbols[1],16)==(wd/'function.text').stat().st_size,'Arithmetic length')
        tool(*g.m4run.CXX,'m4/read_fixture.cpp','-l:libunicorn.so.2','-o','simulation')
        info['decoder']=g.compile_check(wd,tool)
        need(info['decoder']['text']==info['original_decoder']['text'],'Angle guard changed')
        info['code_hash']=digest(wd/'function.text')
        info['bytes']=(wd/'function.text').stat().st_size
        yield wd,tool,info


@dataclass(frozen=True)
class Setting:
    source:reader.Test
    division:int
    skew:float=0.
    scatter:float=0.
    steps:int=1

    @property
    def tag(self):
        return f'x{self.division}_j{self.skew:g}_{self.scatter:g}_d{self.steps}_{self.source.name}'

    @property
    def trial(self):
        return replace(self.source.trial,label=self.tag,steps=self.steps)

    def line(self):
        need(self.division in (1,2,4,8,16,32) and self.steps in (1,2,4)
            and -5.<=self.skew<=5. and 0.<=self.scatter<=5.,'Pulse timing outside trial')
        base=self.source.line()
        old=self.source.trial.run.line().rstrip()
        need(base.startswith(old+' '),'Missing source case')
        return self.trial.run.line().rstrip()+base[len(old):].rstrip()+f' {self.division} {self.skew} {self.scatter}\n'


def analyze(z,s):
    result=reader.evaluate(s.source,z)
    result.update(tag=s.tag,division=s.division,skew_ns=s.skew,scatter_ns=s.scatter,steps=s.steps)
    for label,a,b in [('high',960,1200),('zero',1900,2100),('end',2800,3200)]:
        errors=[r['q']-r['request']*1.e-6 for r in z[a:b]]
        ref=reversal.observation(errors,.020+.005*abs(s.source.demand))
        for f in ['peak_A','highest_average_A','mean_A','rms_A','missed_windows']:
            result[label+'_'+f]=ref[f]
    return rounded(result)


def run(jobs,tag):
    rows=[]
    head=g.ar.grids(g.ar.hm.read_checked(),{'warm'})
    script=''
    path=WORK/(tag+'-trace.txt')
    with experiment() as (wd,tool,meta),path.open('w') as f:
        for pos in range(0,len(jobs),5):
            group=jobs[pos:pos+5]
            raw,inputs=reader.block(wd,tool,head,group)
            f.write(raw)
            script+=inputs
            it=iter(raw.splitlines())
            for s in group:
                data=reader.read(it,s)
                summary=analyze(data,s)
                print(len(rows)+1,s.tag,summary['action'],summary['highest_average_A'],
                   summary['missed_windows'],flush=True)
                rows.append(summary)
            need(next(it,None) is None,'Unhandled motor samples')
            (WORK/(tag+'.csv')).write_text(tab(rows))
    meta.update(stimulus=data_hash(script.encode()),curve=data_hash(head.encode()),trace=digest(path))
    return rows,meta


def experiments():
    for division in (1,2,4,8,16,32):
        for t in reader.jobs():
            if t.name in ('m2_v60_t0','m2_v4_t0','m2_v-60_t0','m2_v240_t0','m0_v60_t0',
                          'm2_load0_n6','m2_load1_n6','m2_load2_n6','m2_load0_n7','m2_load1_n7',
                          'm2_delay5_s6','m2_delay10_s24','m3_v60_t55','m2_v60_t55'):
                yield Setting(t,division)
        for name,speed in (('rest',0.),('reverse',-6.)):
            yield Setting(reader.Test(name,speed=speed,demand=.05),division)
    for division in (1,4,16,32):
        for skew,scatter in [(0.,.25),(0.,1.),(0.,3.),(-1.,0.),(1.,0.),(1.,1.),(3.,3.)]:
            for amount,key in [(0.,'free'),(.05,'move')]:
                yield Setting(reader.Test(key,demand=amount),division,skew,scatter)
        for scale in (1,4):
            yield Setting(reader.Test('refine',demand=.05),division,steps=scale)
        for t in reader.jobs():
            if t.name in ('fault_error','fault_freeze','fault_time','slow_frozen','sign_at_start','alias34'):
                yield Setting(t,division)


def compare(z,baseline):
    # Cost follows the compiled variation. Dynamic results, time stamps,
    # current and fault states must match at original resolution.
    if z['division']==1 and z['label'] in baseline:
        original=baseline[z['label']]
        for k,v in original.items():
            if k.startswith('margin_') or k=='max_current':continue
            need(v==z[k] or str(v)==str(z[k]),'Changed coarse output '+str((z['tag'],k,z[k],v)))
        return True
    return False


def timing(rows):
    # Every window during the imposed reversal, including both ends.
    data=[r['q']-r['request']*1.e-6 for r in rows[1200:2800]]
    cap=.020+.005*abs(rows[1200]['request']*1.e-6)
    series=[math.fsum(data[k:k+20])/20. for k in range(len(data)-19)]
    over=[k for k,v in enumerate(series) if abs(v)>cap]
    return dict(first_us=over[0]*50 if over else '',last_us=over[-1]*50 if over else '',
                max_at_us=max(range(len(series)),key=lambda i:abs(series[i]))*50,
                inner_1ms_A=max(map(abs,series[50:-50])),inner_missed=sum(50<=i<len(series)-50 for i in over),
                total_missed=len(over))


def verify(record=False):
    tests=list(experiments())
    need(len({z.tag for z in tests})==len(tests)==184,'Pulse trial coverage')
    rows,meta=run(tests,'subpulse')
    reference=json.loads((EVIDENCE/'readhead.json').read_text())
    need(meta['original_code_hash']==reference['code_hash'] and
         meta['decoder']['text']==reference['decoder']['text'],'Different controller')
    baseline={z['label']:z for z in gate_result.read('readhead')}
    checked=sum(compare(z,baseline) for z in rows)
    need(checked==20,'Missing 1x comparison')
    with (WORK/'subpulse-trace.txt').open() as f:
        for z,test in zip(rows,tests,strict=True):
            local=timing(reader.read(f,test))
            if z['fault']=='ok':
                need(z['action']=='ran' and z['missed_windows']==local['total_missed'],'Mismatch in error window')
            elif z['fault']=='both':need(z['final_A']< -14.,'Wrong-angle control')
            else:need(z['veto']>=1200,'Missed input error')
            z.update(rounded(local))
        need(next(f,None) is None,'Extra frames')
    meta.update(comparisons=checked,files={k:digest(HERE/k) for k in (
        'readhead.py','subpulse.py','reversal.py','evidence/readhead.json')},table=data_hash(tab(rows).encode()))
    save(EVIDENCE/'subpulse.csv',tab(rows),record)
    save(EVIDENCE/'subpulse.json',canonical(meta),record)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--record',action='store_true')
    verify(p.parse_args().record)
