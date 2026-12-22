"""Multi-rate dynamometers with coupled branch currents on a shared supply."""
import ctypes as ct
from dataclasses import dataclass,astuple
import platform
from . import trade as tr
from .trade import r,d,p,f,np,DT,receipt,check,replace,EVIDENCE,ROOT,OUT,digest,PART

HEADERS=['reve/lab/'+h+'.hpp'for h in ('coordinator','supply','network_supply')]
INPUTS=[*tr.INPUTS,tr.__file__,*HEADERS,__file__,'docs/rev-e/HUB-TEST.md',EVIDENCE/'weight.json',
        EVIDENCE/'interrupt_branch.json',EVIDENCE/'systems-sources.json','reve/reference/systems.tsv']
SAMPLE='end volts source demand dump low high enabled'.split()
SUMMARY="""elapsed volts low high source_max source_min dump_max forward backward
       copper dump stored branches positive negative coupling_J max_difference
       time_on closures first last highest contact over low_at high_at""".split()
REPORT='q u peak torque net shaft clips command control'.split()
LOAD=OPEN=None


@dataclass(frozen=True)
class Source:
    voc:float=42.
    resistance:float=.015
    capacity:float=.0008
    accept:int=0
    brake:float=2.
    on:float=2.35
    off:float=.75
    delay:float=2.e-6
    disable:float=10.


def library():
    base=tr.library()
    source=OUT/'feed'
    target=OUT/'hub'
    target.mkdir(exist_ok=True)
    changed=f.a.changed
    meta={}
    def save(filename,text):
        path=target/filename
        path.write_text(text)
        meta[filename]=digest(path)
    feed=changed((ROOT/f.HEADER).read_text(),('namespace feed {',
       '#include "../../lab/coordinator.hpp"\nnamespace feed {'),
       ('static thread_local Local node;','static thread_local Local node;\n'
         'static thread_local Local *selected;'),
       ('double source=hit?c.after:c.volts;','double source=assembly::source();'),
       ('m.input+=dt*i*source;','m.input+=dt*i*source; assembly::draw(dt*i);'))
    save('hub_feed.hpp',feed)
    inputs=dict(base['parent']['feed']['changed'],**{'trade.cpp':base['generated'],
                                                        'blend.hpp':base['prepared']})
    for name,sha in inputs.items():
        if name in ('slots.cpp','bench.hpp'):continue
        path=source/name
        check(digest(path)==sha,'parent version')
        text=path.read_text()
        if name=='trade.cpp':
            text=changed(text,('"bench.hpp"','"../../lab/network_supply.hpp"'))
        if name=='terminal.hpp':
            text=changed(text,('"../../lab/feed.hpp"','"hub_feed.hpp"'),
                   ('auto &wire=feed::node;','auto &wire=*feed::selected;'),
                   ('double t0=start+now;','double t0=start+now; assembly::align(t0,start,until);'))
        save(name,text)
    _,details=r.build('hub',[target/'trade.cpp'],shared=True)
    return dict(secondary=base,inputs=meta,compiled=details,host=platform.libc_ver())


def connect():
    global LOAD,OPEN
    tr.connect()
    LOAD=ct.CDLL(str(OUT/'bin/hub.so')).e_shared_run
    LOAD.restype=ct.c_int
    LOAD.argtypes=[ct.c_int]*3+[ct.c_void_p]*11
    OPEN=ct.CDLL(str(OUT/'bin/hub.so')).e_source_open
    OPEN.argtypes=[ct.c_int,ct.c_double,ct.c_void_p,ct.c_int,ct.c_void_p,ct.c_void_p]
    OPEN.restype=ct.c_int


def evaluate(source,ports,slices=50):
    check(1<=len(ports)<=8 and type(slices)is int and 1<=slices<=1500 and
          np.isfinite(astuple(source)).all() and source.voc==42. and
          source.resistance>=0. and source.capacity>=1.e-5 and source.accept in (0,1)
          and source.brake>=0. and 0.<=source.off<source.on and source.delay>=0.
          and (source.resistance or (source.accept and not source.brake)),'source domain')
    size=len(ports)
    owners=[]
    n=len(ports[0][2])
    for x,z,v,wire,mix in ports:
        check(v.shape==(n,6) and 1<=n<=50000 and source.voc==wire.volts==z.bus
              and np.isfinite(v).all() and np.isfinite(astuple(wire)).all()
              and wire.start>n*DT and wire.L>0. and -1.<=mix<=1.,'branch domain')
        owners.append(p.setup(x,z,n))
    buffers=(p.d.Buffers*size)(*owners)
    cfg=np.array(astuple(source),dtype='f8')
    lines=np.array([astuple(w)for x,z,v,w,m in ports],dtype='f8')
    settings=np.array([m for x,z,v,w,m in ports],dtype='f8')
    values=np.ascontiguousarray([v for x,z,v,w,m in ports],dtype='f8')
    width=np.array([len(cfg),lines.shape[1],len(SAMPLE),len(SUMMARY),len(f.TRACE),
                    len(REPORT),len(f.METER)],dtype='i4')
    common=np.zeros((n,len(SAMPLE)))
    meter=np.zeros(len(SUMMARY))
    branches=np.zeros((size,n,len(f.TRACE)))
    outputs=np.zeros((size,n,len(REPORT)))
    stats=np.zeros((size,len(f.METER)))
    code=LOAD(size,n,slices,width.ctypes.data,cfg.ctypes.data,ct.addressof(buffers),
          *(q.ctypes.data for q in [lines,settings,values,common,meter,branches,outputs,stats]))
    check(code>=0 and all(np.isfinite(v).all() for v in (common,meter,branches,outputs,stats)),
          ('supply',code))
    ticks=int(np.count_nonzero(common[:,0]))
    master=dict(zip(SUMMARY,map(float,meter),strict=True))
    log=dict(zip(SAMPLE,common[:ticks].T,strict=True))
    tapes=dict(zip(f.TRACE,branches[:,:ticks].transpose(2,0,1),strict=True))
    control=dict(zip(REPORT,outputs[:,:ticks].transpose(2,0,1),strict=True))
    drives=dict(zip(f.METER,stats.T,strict=True))
    if not code:validate(master,log,tapes,control,drives,source,n)
    return code,master,log,tapes,control,drives


def validate(m,log,t,c,v,s,n):
    check(n==len(log['end']) and abs(m['elapsed']-n*DT)<1.e-11 and
        np.max(abs(t['end']-log['end']))<1.e-10,'time alignment')
    # The difference is work evaluated at the predicted and corrected common voltage.
    gross=m['positive']+m['negative']
    work=m['forward']-m['backward']-m['copper']-m['dump']-m['stored']
    check(abs(m['branches']-sum(v['input']))<2.e-8 and
          abs(m['branches']-m['positive']+m['negative'])<2.e-8 and
          abs(work-m['branches']+m['coupling_J'])<1.e-8 and
          abs(m['coupling_J'])<.001*gross+1.e-5,'supply energy')
    check(np.all(v['error']<1.e-6*(1.+abs(v['input']))) and
        max(abs(np.sum(c['net'],axis=1)*DT-v['active']))<1.e-7,'feeder work')
    check(abs((m['forward']-m['backward'])/s.voc-sum(log['source'])*DT)<1.e-8 and
        abs(sum(log['source']-log['demand']-log['dump'])*DT-
                          s.capacity*(m['volts']-s.voc))<1.e-9,'charge closure')


def port(lot,index,motor='H',gear=8,lead='base',corner='typ',amps=60.,speed=24.,
         direction='both',slope=8,early=.003,hold=.005,down=.03,end=.003,
         plateau=.01,fast=.035,blend=-1.,cap=1.):
    x,z,cmd,parts=f.prepare(lot,index,motor,gear,speed,call=amps,early=early,hold=hold,down=down,
                              end=end,plateau=plateau,fast=fast)
    wire=PART.profile(lead,corner,z.gear)
    cable=replace(wire,alarm=0,high=76.,low=7.,cap=cap*wire.cap)
    check(direction in ('both','return','draw','vanish','idle','pause'),'duty')
    if direction in ('draw','vanish'):
        a,v=parts['brake']
        cmd[a:v,3]=z.call*8./gear if direction=='draw' else 0.
    if direction in ('return','idle','pause'):
        cmd[:parts['push'][1],3]=0.
        if direction=='idle':cmd[:,3]=0.
        if direction=='pause':
            i=parts['brake'][0]
            cmd[i:i+round(.003/DT),3]=0.
    if blend>=0.:z=replace(z,shape=7)
    return (x,z,r.apply(cmd,slope),cable,blend),parts


def demo():
    print(library()['host'])
    connect()
    with p.j.extended():
        ports=[port('development',10101+i)[0]for i in range(4)]
        for source,number,slices in [
              (Source(resistance=0.,brake=0.,accept=1),1,1),
              (Source(),1,50),(Source(),2,50),(Source(),4,50),
              (Source(accept=1,brake=0.),4,50),(Source(brake=.67),4,50)]:
            code,m,t,g,c,v=evaluate(source,ports[:number],slices)
            print(number,code,m,'low',v['minimum'],'high',v['maximum'],flush=True)
            if number==1 and slices==1:
                x,z,cmd,wire,blend=ports[0]
                tr.ENTER(blend)
                status,solo,trace,summary,_=f.evaluate(wire,x,z,cmd)
                print(status,all(np.array_equal(g[k][0],w)for k,w in trace.items()),
                     max(abs(solo['q']-c['q'][0])),max(abs(summary[k]-w[0])for k,w in v.items()))


if __name__=='__main__':demo()
