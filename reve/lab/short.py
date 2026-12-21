"""Compare the two-stage C implementation and the original integral controller."""
from pathlib import Path
import ctypes as ct
from dataclasses import dataclass

import numpy as np

from . import dispatch as ds,substep,slots as s,couple as c
from .records import ROOT,OUT,check,digest
from .compile import build

BASE='reve/lab/prepared_driver.hpp'
API='reve/lab/short_case.h'
JOB='reve/lab/short_case.c'
CODE='reve/controller/prepared.h'
INPUTS=[*ds.INPUTS,*substep.INPUTS,'docs/rev-e/SPLIT-TEST.md',BASE,CODE,API,JOB,__file__]


@dataclass(frozen=True)
class Plan:
    name:str
    kind:int=-1
    mix:float=.0
    mode:str='fast_full'
    n:int=12
    divider:int=4


def generate(high=False,early=False):
    """Keep the baseline fixture unchanged. Adapt timer units and insert a separate entry."""
    out=OUT/(('high' if high else 'short')+('_advance' if early else ''))
    out.mkdir(exist_ok=True)
    def write(path,changes):
        content=(ROOT/'reve'/path).read_text()
        for a,b in changes:
            check(content.count(a)==1,'edited source '+path+' '+a)
            content=content.replace(a,b)
        dest=out/Path(path).name
        dest.write_text(content)
        return dest
    even='(prepared_clock ? 4000./1400.:double(divide_ticks))' if high else 'divide_ticks'
    bridge=write('lab/terminal.hpp',[
        ('"rotation.hpp"','"../../lab/rotation.hpp"'),
        ('sent[j]>=112 && sent[j]<=1288','sent[j]>=112*'+even+' && sent[j]<=1288*'+even),
        ('(up?-1.:1.)*sent[j]', '(up?-1.:1.)*sent[j]/'+even)])
    terminal=write('lab/terminal.cpp',[
        ('"orient.cpp"','"../../lab/orient.cpp"'),
        ('"../controller/commutation.h"','"../../controller/substep.h"')])
    law=write('controller/carrier.h',[
        ('"regulate.h"','"../../controller/regulate.h"'),
        ('"commutation.h"','"../../controller/commutation.h"'),
        ('e_widths(d,','e_subpulse(divide_ticks,d,'),
        ('f->bus/1400.f','f->bus/(1400.f*divide_ticks)')])
    src=write('lab/slots.cpp',[
        ('#include "terminal.cpp"','static thread_local unsigned divide_ticks=1;\n#include "terminal.cpp"'),
        ('"../controller/carrier.h"','"carrier.h"'),
        ('e_anticipate(&g.', 'e_subpredict(divide_ticks,&g.'),
        ('e_adjust(&g.', 'e_subtime(divide_ticks,&g.'),
        ('target[k]+=double(n)/4200.;','target[k]+=double(n)/(4200.*divide_ticks);'),
        ('t.counts[j][k]=n;', 't.counts[j][k]=double(n)/divide_ticks;'),
        ('e_issued(&profile,&all,input.bus,','e_issued(&profile,&all,input.bus/divide_ticks,'),
        ('extern "C" int carriers','''#include "../../lab/prepared_driver.hpp"
static thread_local unsigned selected_method;
static thread_local float selected_mix;
static thread_local int capture_fd,capture_first,capture_calls;
static thread_local const int *capture_at;
extern "C" int begin_test(int method,float mix,unsigned timer,const int *frames,int fd,int first) {
    if(method< -1 || method>2 || mix<0 || mix>=1 ||
       (timer!=4 && (timer!=1 || method>=0)))return 0;
    selected_method=unsigned(method+1);selected_mix=mix;divide_ticks=timer;
    capture_fd=fd;capture_first=first;capture_calls=0;capture_at=frames;
    return 1;
}
extern "C" int written() {return capture_calls;}
extern "C" int carriers'''),
        ('        for(int i=0;i<n && !runner.totals.fault;++i) {','''        std::unique_ptr<short_test::Prepared> test;
        if(selected_method) {
            test=std::make_unique<short_test::Prepared>(run,selected_method-1u,selected_mix);
            test->trace.open(capture_fd,capture_first);
        }
        for(int i=0;i<n && !runner.totals.fault;++i) {'''),
        ('            run.row(unsigned(i),','''            if(test) {
                test->trace.selected=capture_at && capture_at[i];
                test->row(unsigned(i),arrival+i+prep,curve,requests+i*4,clock+50u*(i+prep),result,report);
                capture_calls=test->trace.calls;
            } else run.row(unsigned(i),''')])
    if high:
        body=src.read_text().replace('selected_method=unsigned(method+1);',
                   'prepared_clock=method>=0;selected_method=unsigned(method+1);')
        src.write_text('#define EP_CLOCK_480\nstatic thread_local bool prepared_clock;\n'+body)
    if early:src.write_text('#define EP_BOOK\n'+src.read_text())
    return src,{p.name:digest(p) for p in (src,bridge,terminal,law)}


def library(high=False,early=False):
    src,files=generate(high,early)
    binary,info=build(('short7' if high else 'short')+('_advance' if early else ''),[src],shared=True)
    return binary,dict(**info,files=files)


def connect(path=None):
    path=path or OUT/'bin/short.so'
    conventional=s.connect(path)
    host=ct.CDLL(str(path))
    first=host.begin_test
    first.argtypes=[ct.c_int,ct.c_float,ct.c_uint,ct.c_void_p,ct.c_int,ct.c_int]
    first.restype=ct.c_int
    end=host.written
    end.argtypes=[]
    end.restype=ct.c_int
    def bind(p,frames=None,file=None,new=False):
        check((frames is None)==(file is None) and (frames is None or
              (frames.dtype==np.int32 and frames.flags.c_contiguous and p.kind>=0)),'capture')
        def run(*args):
            if frames is not None:
                check(frames.shape==(args[7],),'mark dimensions')
            check(first(p.kind,p.mix,p.divider,None if frames is None else frames.ctypes.data,
                        -1 if file is None else file.fileno(),int(new)),'bad control')
            rc=conventional(*args)
            check(rc or frames is None or end()==np.count_nonzero(frames)*10,'wrong capture count')
            return rc
        return run
    return bind


def exercise():
    src,_=ds.wire.library()
    lib,_=library()
    fw=connect(lib)
    enc=ds.wire.connect(src)
    obs=ds.t.oc.guided()
    modes=s.fit.methods()
    slow=s.rc.code_to_set('rapid1')
    for name in ('M83','BW','D50'):
        x=c.prepare(enc,'development',3950,c.Spec(motor=name,case='collision'))
        h=ds.t.power('G','development',3950)
        z=ds.t.capture('development',3950)
        for plan in (Plan('baseline',divider=1),Plan('fine'),Plan('full',0),
                     Plan('shaft',1),Plan('mix',2,.96)):
            u=s.trial(fw(plan),x,h,z,modes[plan.mode],slow,'collision',plan.name,obs,samples=plan.n)
            print(name,plan.name,u['fault'],u['torque_rms'],u['torque_peak'])


if __name__=='__main__':exercise()
