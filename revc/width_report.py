"""Compare a direct per-phase pulse check with and without a frame marker."""
from contextlib import contextmanager
from dataclasses import dataclass,replace
import argparse
import math
import json
import struct
from . import pulse_marker as mark,loop_gain as lg,readhead as rh,guarded as g,exchange,sentry
from .held import HERE,EVIDENCE,WORK,digest,data_hash,need,canonical
from .variants import unique
from .baseline import rounded,save,tab

FIELDS=(*mark.FIELDS,*'w0 w1 w2 w3 w4 w5 w6 u_word v_word t0 t1 t2'.split())
SEED=0x59b1
POLY=0x3d65


def sender(code):
    code=unique(code,'} Settings;','''    unsigned session;
    unsigned short polynomial[256];
} Settings;''')
    code=unique(code,'} Result;','''    unsigned short wire[8];
} Result;
#include "share_pulse.h"''')
    code=unique(code,'    out->stop=0;','''    out->stop=0;
    for(unsigned i=0;i<8;i++)out->wire[i]=0;''')
    code=unique(code,'if(!s->division ||','if(s->division!=16u ||')
    return unique(code,'out->pulse[2]=(unsigned)(out->vw*(s->half*s->division)+.5f);',
                 '''out->pulse[2]=(unsigned)(out->vw*(s->half*s->division)+.5f);
    report_width(s,out,in->sequence,v[0],v[1]);''')


def receiver(host,marked):
    body=unique(host,'#include "verify_pulse.c"','#include "verify_width.c"')
    body=unique(body,'    explicit PulseClock():WitnessCPU("width.text") {}','''    WatchSetup setup{};
    explicit PulseClock():WitnessCPU("width.text") {
        setup.context=0x59b1u;
        for(unsigned k=0;k<256;k++) {
            unsigned c=k<<8;
            for(unsigned i=0;i<8;i++)c=((c<<1)^((c&32768u)?0x3d65u:0u))&65535u;
            setup.table[k]=static_cast<unsigned short>(c);
        }
        ok(uc_mem_write(u,config,&setup,sizeof(setup)));
    }''')
    body=unique(body,'verify_pulse(&sample,&host);','verify_pulse(&sample,&host,&setup);')
    body=unique(body,'put(UC_ARM_REG_R0,frame);','put(UC_ARM_REG_R2,config);put(UC_ARM_REG_R0,frame);')
    setup='''        auto& config=rig.ctrl.cfg;
        config.session=0x59b1u;
        std::ifstream f("poly",std::ios::binary);
        require(bool(f.read(reinterpret_cast<char*>(config.polynomial),512)),"CRC table");'''
    old='        for(auto& v:rig.ctrl.pending)v-=9u*rig.ctrl.cfg.division;'
    body=unique(body,old,setup+('\n'+old if marked else ''))
    if not marked:
        body=unique(body,'int offset=states[j%16];','int offset=0*states[j%16];')
    body=unique(body,'        if(!rig.active)return;','        if(!j || !rig.active)return;')
    body=unique(body,'        x.phase=j%16;','        x.phase=j;')
    body=unique(body,'x.phase=(j+1)%16;','x.phase=j+1;')
    body=unique(body,'        auto answer=observer.check(x);','''        x.received=7;
        for(unsigned k=0;k<7;k++)x.wire[k]=c.next.wire[k];
        if(j>=start) {
            if(fault=="word")x.wire[3]^=0x4000;
            if(fault=="short")x.received=6;
            if(fault=="status")x.status=1;
        }
        for(unsigned k=0;k<7;k++)c.observe[10+k]=x.wire[k];
        auto answer=observer.check(x);''')
    return body


def prepare(base,marked):
    code=mark.fixture(base)
    code['step.c']=sender(code['step.c'] if marked else base['step.c'])
    code['execute.hpp']=unique(unique(base['execute.hpp'],'sizeof(Settings)==8260',
        'sizeof(Settings)==8776'),'sizeof(Result)==36','sizeof(Result)==52')
    code['live.cpp']=unique(code['live.cpp'],'int observe[10]','int observe[17]')
    code['area.cpp']=unique(code['area.cpp'],'    line.setup(rig);','    line.setup(rig);cpu.setup(rig.ctrl.cfg);')
    # Save reference counts at conversion handoff. A later sample
    # may already occupy slot zero by the time we emit the trace.
    front=unique(code['read_fixture.cpp'],'    ReadPacket packet{};',
                 '    unsigned reference_mean[2]{};\n    ReadPacket packet{};')
    code['read_fixture.cpp']=unique(front,'        packet.sequence=in.sequence;', '''        for(unsigned channel=0;channel<2;channel++) {
            unsigned sum=c.ctrl.cfg.n/2;
            for(unsigned i=0;i<c.ctrl.cfg.n;i++)sum+=c.ctrl.in.raw[i][channel];
            reference_mean[channel]=sum/c.ctrl.cfg.n;
        }
        packet.sequence=in.sequence;''')
    tail='''        for(auto v:c.ctrl.observe)std::cout<<" "<<v;
        for(auto v:reference_mean)std::cout<<" "<<v;
        for(auto t:c.ctrl.next.pulse)std::cout<<" "<<t;'''
    code['read_fixture.cpp']=unique(code['read_fixture.cpp'],
        '        for(auto v:c.ctrl.observe)std::cout<<" "<<v;',tail)
    return code


@contextmanager
def build(marked):
    with lg.experiment() as (wd,tool,info):
        (wd/'m0').mkdir(exist_ok=True)
        for f in ('m0/processor.hpp','m0/watch.c','m0/edge_clock.hpp','m0/verify_width.c','m4/share_pulse.h'):
            (wd/f).write_bytes((HERE/f).read_bytes())
            info['sources'][f]=digest(wd/f)
        code=prepare({k:(wd/'m4'/k).read_text() for k in
                      ('live.cpp','step.c','area.cpp','read_fixture.cpp','execute.hpp')},marked)
        host=wd/'m0/edge_clock.hpp'
        host.write_text(receiver(host.read_text(),marked))
        paths={'m0/edge_clock.hpp':digest(host)}
        for name,data in code.items():
            path=wd/'m4'/name
            path.write_text(data)
            paths[name]=digest(path)
        info['wire_changes']=paths
        info['driver']=exchange.single(wd,tool,'step','m4/step.c','current_step',g.m4run.THUMB)
        (wd/'function.text').write_bytes((wd/'step.text').read_bytes())
        info['monitor']=exchange.single(wd,tool,'width','m0/verify_width.c','verify_pulse',sentry.M0)
        info['base_program']=info.pop('code_hash')
        info['code_hash']=digest(wd/'function.text')
        info['current_decoder']=g.compile_check(wd,tool)
        need(info['decoder']['text']==info['current_decoder']['text'],'Position changes')
        table=struct.pack('<256H',*(exchange.checksum(bytes([x]),0,POLY) for x in range(256)))
        (wd/'poly').write_bytes(table)
        info['poly']=digest(wd/'poly')
        tool(*g.m4run.CXX,'m4/read_fixture.cpp','-l:libunicorn.so.2','-o','simulation')
        yield wd,tool,info


@dataclass(frozen=True)
class Schedule(mark.Schedule):
    def line(self):
        if self.fault in ('word','short','status'):
            original=replace(self,fault='ok')
            line=unique(original.line(),original.trial.run.name,self.trial.run.name)
            return unique(line,' ok\n',f' {self.fault}\n')
        return super().line()


def message(seq,u,v,counts):
    # Independent little-endian bit stream. The four version bits precede the CRC.
    need(0<=seq<=0xffffffff and 1<=u<=4094 and 1<=v<=4094 and len(counts)==3,'Input word')
    value=seq+u*2**32+v*2**44+10*2**92
    for k,t in enumerate(counts):
        need(1792<=t<=20608,'Duty outside reserve')
        value+=((t+4)//8)*2**(56+12*k)
    bits=value.to_bytes(12,'little')
    return [*struct.unpack('<6H',bits),exchange.checksum(bits,SEED,POLY)]


def check(y,last,k,s):
    if not k or not y['active']:
        need(not y['bad'] and not y['watch_busy'],'Activity before valid pulse')
        return
    p=mark.interval_clocks(s.interval,s.phase,k)
    defect=s.fault if k>=s.start else 'ok'
    need(p==y['interval'] and y['sequence_id']==k+int(defect=='skip'),'Epoch reconstruction')
    counts=[int(last['t'+str(i)]) for i in range(3)]
    raw=message(k,int(last['u_word']),int(last['v_word']),counts)
    if defect=='word':raw[3]^=0x4000
    need(raw==[int(y['w'+str(i)]) for i in range(7)],'Spurious report/CRC')
    gap=bad=0
    if defect in ('missing','short','status'):bad=1
    elif defect=='skip':bad=4
    elif defect=='word':bad=8
    else:
        for q,count in enumerate(counts):
            actual=y['low'+str(q)]
            target=2.*1400.-10.-math.floor(count/8.+.5)
            error=abs(actual*8400.-p*target)
            gap=max(gap,error)
            if error>23100:bad+=64<<q
    need((bad,gap)==(y['bad'],y['discrepancy']),'Receiver disagreement')


def score(s,data,marked):
    drive=rh.evaluate(s.source,data)
    for k,y in enumerate(data):check(y,data[k-1],k,s)
    first=next((i for i,z in enumerate(data) if z['bad']),-1)
    if first>=0:need(drive['stop']==first and not any(q['active'] for q in data[first+1:]),'Stop loss')
    changed=s.delay or s.fault!='ok'
    active=(first>=0 or drive['stop']>=0 or drive['trip']>=0)
    action=('earlier stop' if 0<=first<s.start else 'caught' if first>=0 else 'escaped') if changed else (
           'inhibit' if active else 'ran')
    end=s.start if changed else len(data)
    return rounded(dict(tag=s.tag,marked=int(marked),case=s.source.name,status=action,fault=s.fault,
        mask=s.mask,delay=s.delay,start=s.start,duration=s.duration,first=first,
        reaction_us=(1+first-s.start)*50 if first>=s.start else '',stop=drive['stop'],trip=drive['trip'],
        bad=data[first]['bad'] if first>=0 else 0,phase_A=drive['phase_A'],post_A=drive['peak_after_A'],
        max1ms_A=drive['highest_average_A'],missed=drive['missed_windows'],
        clean_gap=max(abs(r['discrepancy']) for r in data[:end])/8400.,
        watch_busy=max(r['watch_busy'] for r in data),watch_extra=max(r['watch_extra'] for r in data),
        drive_clocks=drive['max_current'],drive_margin=drive['margin_64']))


def run(jobs,tag,marked):
    rows=[]
    head=g.ar.grids(g.ar.hm.read_checked(),{'warm'})
    script=''
    path=WORK/(tag+'-trace.txt')
    with build(marked) as (wd,tool,meta),path.open('w') as f:
        for pos in range(0,len(jobs),4):
            group=jobs[pos:pos+4]
            raw,inputs=rh.block(wd,tool,head,group)
            f.write(raw)
            script+=inputs
            it=iter(raw.splitlines())
            for s in group:
                frames=[]
                for i in range(3200):
                    name,*values=next(it).split()
                    z=dict(zip(FIELDS,map(float,values),strict=True))
                    need(name==s.trial.run.name and z['frame']==i and
                        all(math.isfinite(q) for q in z.values()),'Bad pulse/receiver trace')
                    frames.append(z)
                y=score(s,frames,marked)
                print(len(rows)+1,s.source.name,y['status'],y['first'],y['max1ms_A'],y['drive_margin'],
                    y['watch_busy'],flush=True)
                rows.append(y)
            need(next(it,None) is None,'Extra capture')
            (WORK/(tag+'.csv')).write_text(tab(rows))
    meta.update(stimulus=data_hash(script.encode()),curve=data_hash(head.encode()),trace=digest(path))
    return rows,meta


def trials():
    # Include every injected fault in the four-level study and a set
    # of clean controls covering communication timing and measurement skew.
    for k,x in enumerate(mark.trials()):
        if k<60 and not (x.source.speed in (0.,6.,24.) and x.source.demand in (.05,30.,60.)):continue
        yield Schedule(**vars(x))
    for key in ('word','short','status'):
        yield Schedule(rh.Test('error_'+key,demand=.05),16,factor=.52,fault=key)


def verify(record=False):
    items=list(trials())
    need(len({t.tag for t in items})==len(items)==112,'Pulse report stimuli')
    data=[]
    comparisons={}
    ref=json.loads((EVIDENCE/'pulse-marker.json').read_text())
    for marked in (False,True):
        key='width-hybrid' if marked else 'width-direct'
        rows,meta=run(items,key,marked)
        need(meta['base_program']==ref['before_marker'],'Wrong base settings')
        comparisons[key]=meta
        for r in rows:
            if not r['delay'] and r['fault']=='ok':
                need(r['status']=='ran','Unexpected stop on good data')
            if r['fault'] in ('word','short','status','skip','missing'):
                need(r['first']==1200,'Corruption escaped')
        data.extend(rows)
    need(comparisons['width-direct']['stimulus']==comparisons['width-hybrid']['stimulus'],'Different inputs')
    info=dict(variants=comparisons,files={k:digest(HERE/k) for k in ('width_report.py','pulse_marker.py',
        'subpulse.py','loop_gain.py','readhead.py','evidence/pulse-marker.json')},table=data_hash(tab(data).encode()))
    save(EVIDENCE/'width-report.csv',tab(data),record)
    save(EVIDENCE/'width-report.json',canonical(info),record)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    verify(ap.parse_args().record)
