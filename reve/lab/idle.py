"""Run a slow thermal offset on fresh drives and preserve the actual processor calls."""
from multiprocessing import get_context
from . import park as p0,short_cost as cpu
from .park import s,h,p,T,ROOT,OUT,EVIDENCE,check,receipt,a,build,ct,np
import argparse

CONTROL='reve/controller/idle.h'
WRAP='reve/lab/idle_case.h'
INPUTS=[*p0.INPUTS,p0.__file__,__file__,CONTROL,WRAP,EVIDENCE/'park.json','docs/rev-e/IDLE-TEST.md']
MEASURE=TRACE=None
BINARY=OUT/'bin/idle.so'
PROBE="""
static thread_local int enabled=0,spot=0,maximum=0;
static thread_local int *audit=nullptr;
extern "C" int choose_offset(int code,int,int,int *record,int n) {
    if(!record){
        int k=spot;spot=0;maximum=0;audit=nullptr;
        return k;
    }
    if((code!=0 && code!=720) || audit || n<1)return -1;
    enabled=code>0;spot=0;maximum=n;audit=record;
    return 0;
}
"""
CAPTURE="""
extern "C" void idle_records(int fd,int first,const int *mark) {
    capture_at=mark;capture_fd=fd;capture_first=first;capture_calls=0;
}
"""


def compile_instrument():
    ref,meta=s.m.library()
    folder=OUT/'idle'
    origin=OUT/'heatmotion'
    folder.mkdir(exist_ok=True)
    for f,sha in meta['instrument'].items():
        src=origin/f
        check(s.digest(src)==sha,'prior compilation')
        t=src.read_text()
        if f=='slots.cpp':
            t=a.changed(t,('"../../lab/prepared_driver.hpp"','"driver.hpp"'),
                ('#include "../../lab/push_axis.hpp"',CAPTURE+'\n#include "dynamo.hpp"'),
                ('#include "../../lab/leg_axis.hpp"','#include "foot.hpp"'))
        (folder/f).write_text(t)
    def raw(k):return (ROOT/'reve/lab'/k).read_text()
    structure=a.changed(raw('prepared_driver.hpp'),
        ('#include "short_case.h"','#include "../../lab/idle_case.h"\n'+PROBE),
        ('es_step(&plan,&x,&history,&r);','''ei_step(&plan,&x,&history,&r);
        if(!r.fault && r.valid) {
            auto &applied=history.core.sent;
            if(!enabled)for(int j=0;j<3;j++)r.width[j]=applied.width[j];
            int offset=(int)r.width[0]-(int)applied.width[0];
            need(audit && spot<maximum,"bad shift log");
            for(int j=0;j<3;j++)need(offset==(int)r.width[j]-(int)applied.width[j] &&
                r.width[j]>=EP_GUARD && r.width[j]<=EP_CODES-EP_GUARD,"changed vector");
            audit[spot++]=offset;
        }'''))
    for left,right in [('ESBody','EIStep'),('state.h','state.core.h'),
                       ('state.sent','state.core.sent'),('state.prep','state.core.prep')]:
        structure=structure.replace(left,right)
    (folder/'driver.hpp').write_text(structure)
    (folder/'axis.hpp').write_text(a.changed(raw('rotary.hpp'),
        ('pulse=std::make_unique<short_test::Prepared>(*system,0,0.f);',
          'pulse=std::make_unique<short_test::Prepared>(*system,0,0.f);\n'
          '        if(capture_at)pulse->trace.open(capture_fd,capture_first);'),
        ('fault=pulse->row','pulse->trace.selected=capture_at && capture_at[servo];\n'
          '        fault=pulse->row'),('++servo;++transfer;',
          'capture_calls=pulse->trace.calls;++servo;++transfer;')))
    (folder/'dynamo.hpp').write_text(a.changed(raw('push_axis.hpp'),
         ('"rotary.hpp"','"axis.hpp"'),('pulse->state.sent','pulse->state.core.sent')))
    (folder/'foot.hpp').write_text(a.changed(raw('leg_axis.hpp'),('"rotary.hpp"','"axis.hpp"'),
         ('"landing.hpp"','"../../lab/landing.hpp"'),
         ('"../controller/stance.h"','"../../controller/stance.h"')))
    lib,info=build('idle',[folder/'slots.cpp'],shared=True)
    path,gate=build('floating',[s.fl.C],c=True,shared=True)
    return dict(native=meta,compiler=info,changed={k:s.digest(folder/k)
      for k in ['driver.hpp','axis.hpp','dynamo.hpp','foot.hpp','slots.cpp']},gate=gate)


def connect():
    global MEASURE,TRACE
    s.CONTROL=s.m.connect()
    s.LAB=s.m.connect(BINARY)
    lib=ct.CDLL(str(BINARY))
    s.OPTIONS=lib.choose_offset
    s.OPTIONS.argtypes=[ct.c_int]*3+[ct.c_void_p,ct.c_int]
    s.OPTIONS.restype=ct.c_int
    MEASURE=lib.idle_records
    MEASURE.argtypes=[ct.c_int,ct.c_int,ct.c_void_p]
    MEASURE.restype=None
    TRACE=lib.written
    TRACE.argtypes=[]
    TRACE.restype=ct.c_int
    s.BOOTS=s.fl.executable()
    s.HEAT=s.f.Map()


def jobs():
    for idx,(index,*condition) in enumerate(p0.scenarios()):
        yield idx,(index+20,*condition)


def compute(job):
    idx,(i,motor,gear,velocity,mode)=job
    x,z,inputs,times=p0.bench(i,motor,gear,velocity,mode)
    limit=a.boundaries(x,z)['mapped']
    common=dict(id=idx,device=i,motor=motor,gear=gear,mode=mode,speed=velocity,at=x.b.initial,
              admit=int(abs(velocity)*gear<=limit))
    return [dict(**common,**s.metrics(key,x,z,inputs,times,verify=key==0)) for key in (0,5)]


def run(record=False,workers=1):
    check(1<=workers<=4,'workers')
    generated=compile_instrument()
    connect()
    data=[]
    with p.j.extended(),get_context('fork').Pool(workers)as pool:
        for k,v in enumerate(pool.imap(compute,jobs()),1):
            data.extend(v)
            if k%12==0:print(k,len(data),flush=True)
    files=p.cc.write('idle',[('response',h.land.columns(data),True)],record)
    receipt('idle',INPUTS,dict(compiled=generated,trials=len(data)),record,files)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--workers',type=int,default=1)
    cli.add_argument('--record',action='store_true')
    run(**vars(cli.parse_args()))
