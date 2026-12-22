"""Measure lost braking separately from successful limitation of excess voltage."""
from dataclasses import dataclass,astuple,asdict,replace
import ctypes as ct
import argparse
from itertools import product
from multiprocessing import get_context
from . import quartet_fresh as qf
from .quartet_fresh import q,h,np,check,p,jt,receipt,EVIDENCE,lt,Group
from .hub import OUT,ROOT,digest,DT,r,f,Source

INPUTS=[*qf.INPUTS,qf.__file__,__file__,'docs/rev-e/SHED-TEST.md',EVIDENCE/'quartet_fresh.json',
       'reve/controller/coasting.h','reve/lab/spill.hpp']
SET=None
PLAN=q.Aim(24.,38.4,10,.25)
SCENES={'intact':q.SOURCE,'missing':replace(q.SOURCE,brake=2.),
         'total':replace(q.SOURCE,brake=0.),'hot':replace(q.SOURCE,disable=.059)}
NORMAL=OUT/'bin/hub.so'
CALL="""
            double observed=path.read(),actual=0.;
            if(!optional.next(i,observed,v[3],actual)){
                clocked->code=8100;return;
            }
            auto a=drive.next(v[0],v[1],v[2],actual,v[4],observed);
            optional.speed=a.reported_speed;
"""


def library():
    base=h.library()
    src=OUT/'hub'
    dest=OUT/'shed'
    dest.mkdir(exist_ok=True)
    table={}
    def save(name,code):
        path=dest/name
        path.write_text(code)
        table[name]=digest(path)
    for name,sha in base['inputs'].items():
        path=src/name
        check(digest(path)==sha,'changed input')
        text=path.read_text()
        if name=='trade.cpp':
            text=f.a.changed(text,('"../../lab/network_supply.hpp"','"online.hpp"'))
        save(name,text)
    orig=(ROOT/'reve/lab/network_supply.hpp').read_text()
    save('online.hpp',f.a.changed(orig,
          ('"rotary.hpp"','"../../lab/rotary.hpp"'),
          ('"supply.hpp"','"../../lab/supply.hpp"\n#include "../../lab/spill.hpp"'),
          ('rotary::Axis drive(*cfg);','rotary::Axis drive(*cfg); spill::Return optional{};'),
          ('auto a=drive.next(v[0],v[1],v[2],v[3],v[4],path.read());',CALL),
          ('a.clip,a.command,a.bus','double(optional.measured),a.command,optional.last')))
    _,compiled=r.build('shed',[dest/'trade.cpp'],shared=True)
    return dict(base=base,compiled=compiled,changed=table)


def connect():
    global SET,NORMAL
    h.connect()
    NORMAL=h.LOAD
    program=ct.CDLL(str(OUT/'bin/shed.so'))
    SET=program.e_choose_spill
    SET.argtypes=[ct.c_void_p,ct.c_int];SET.restype=ct.c_int
    new=program.e_shared_run
    new.argtypes=h.LOAD.argtypes;new.restype=ct.c_int
    h.LOAD=new


@dataclass(frozen=True)
class Policy:
    rule:int=0
    knee:int=45000
    width:int=0
    sign:int=1
    bias:int=0
    lag:int=0
    fault:int=0
    start:int=-1


def request(mode):
    cfg=np.array(astuple(mode),dtype='i4')
    check(SET(cfg.ctypes.data,len(cfg))==0,'profile request')


def run_case(group,mode):
    ports,devices,parts=q.bench(group)
    check(ports and all(v['speed_ok']and v['admit'] for v in devices),'incompatible test')
    if mode.sign<0:
        ports=[(x,z,cmd*[-1.,-1.,-1.,-1.,1.,1.],wire,k)for x,z,cmd,wire,k in ports]
    request(mode)
    base=group.supply
    result=h.evaluate(base,ports,group.slices)
    return result,parts,ports


def same(group):
    mode=Policy()
    first,_,ports=run_case(group,mode)
    code=h.LOAD
    h.LOAD=NORMAL
    try:
        second=h.evaluate(group.supply,ports,group.slices)
    finally:h.LOAD=code
    check(first[0]==second[0] and first[1]==second[1],'reference state')
    for i in (2,3,4,5):
        for k in first[i]:
            if i==4 and k in ('clips','control'):continue
            check(np.array_equal(first[i][k],second[i][k]),('reference',i,k))
    return dict(elapsed=first[1]['elapsed'],identical=1,code=first[0])


def assess(index,group,mode,trace=False):
    (code,m,y,t,c,v),parts,ports=run_case(group,mode)
    n=len(y['end'])
    start,end=parts['brake']
    brake=slice(start,min(end,n))
    command=np.asarray([cmd[:n,3] for x,z,cmd,w,k in ports])
    reduced=c['command']
    check(np.all(reduced*command>=0.)and np.all(abs(reduced)<=abs(command)+1.e-9),
          'unexpected reversal or larger request')
    diff=abs(command-reduced)>.0005
    check(np.array_equal(c['control'],np.maximum.accumulate(diff,axis=1)),'lost event')
    affected=np.any(diff,axis=0)
    significant=np.sum(abs(np.diff(reduced[:,brake],axis=1)),axis=1)
    first=np.flatnonzero(affected)
    duration=(end-start)*DT
    delivered=-mode.sign*group.config.ratio*np.sum(c['torque'][:,brake],axis=1)*DT
    required=19.2*duration
    row=dict(id=index,device=group.index,lot=group.lot,event=group.case,wire=group.lead,
       drift=group.drift,ratio=group.factor,storage=group.supply.capacity,
       resistance=group.supply.brake,vdel=group.supply.delay,grid=group.slices,
       **asdict(mode),code=code,ticks=n,elapsed=m['elapsed'],maximum=max(v['maximum']),
       minimum=min(v['minimum']),phase=max(v['peak']),wire_peak=max(max(v['draw']),-min(v['reverse'])),
       source=m['source_max'],sink=m['dump_max'],rate=m['highest'],absorbed=m['dump'],
       changed=int(bool(len(first))),actions=int(np.sum(affected)),affected=int(sum(diff.any(axis=1))),
       first_us=(int(first[0])-start)*50 if len(first)else '',
       start_us=int(start*50),break_us=(n-start)*50,window_us=int((end-start)*50),
       requested=required,total_motion=max(significant) if n>start else '',
       retained=min(delivered)/required if not code else '',
       average=np.mean(delivered)/required if not code else '',
       stable=int(not code and max(v['maximum'])<=47. and min(v['minimum'])>=40.
            and max(v['peak'])<=72. and max(max(v['draw']),-min(v['reverse']))<36.))
    row.update(electrical=int(row['stable']and m['source_max']<=120. and m['dump_max']<=80.
                                and m['highest']<15000.+1.e-6))
    waves=[]
    if trace:
        for j in range(start-20,n):
            waves.append(dict(id=index,us=(j-start)*50,source=y['volts'][j],high=max(t['high'][:,j]),
                voltage=c['clips'][0,j],q=c['q'][0,j],before=command[0,j],after=reduced[0,j],
                torque=c['torque'][0,j]*group.config.ratio,return_A=-y['demand'][j],
                brake_A=y['dump'][j],reported=c['control'][0,j]))
    return row,waves


def trial():
    print(library()['compiled'],flush=True)
    connect()
    with p.j.extended():
        for name,src in SCENES.items():
            group=Group(10110,'development',PLAN,name,src,lead='base')
            print(name,same(group),flush=True)
            for rule,sign in product((0,1,2,3),(1,-1)):
                mode=Policy(rule,45000,800,sign)
                row,_=assess(0,group,mode)
                print(rule,sign,*[row[k]for k in ('code','ticks','maximum','first_us','retained',
                   'total_motion','stable')],flush=True)


if __name__=='__main__':trial()
