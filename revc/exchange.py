"""End-to-end report timing from a banked Cortex-M4 to a second Armv6-M."""
from dataclasses import dataclass,replace
from itertools import combinations
import argparse
import binascii
import math
import struct
from . import referee as rf,sentry,banks,earlier,acquired,m4run,service,magnetic
from .held import EVIDENCE,HERE,WORK,digest,data_hash,canonical,need
from .baseline import tab,rounded,save

EXTRA=tuple(dict.fromkeys((*sentry.EXTRA,*banks.EXTRA,'m4/sentry.cpp','m4/send.h',
                           'm0/decode.c','m0/serial.hpp','m0/reduce.c')))
WIRE=('sent_lo sent_hi sent_top low high top elapsed error mid last acquisition tx_ops tx_ordinary tx_busy '
      'decode decode_busy decode_slow latest_busy latest_slow reduce_busy reduce_slow').split()
FAULTS=('late','endpoint','replay','short','empty','status','low','high','context','sparse','large','alias')
SPEEDS=(6,7)
STAGES=('stale','invalid','overflow','local')


def emission(n,bits=64,unit=8):
    need(n in SPEEDS,'Schedule')
    body=banks.rewrite(n,'packed')
    for old,new in (
       ('} Settings;', '    unsigned short crc[256];\n    unsigned context;\n} Settings;'),
       ('} Result;', '    unsigned wire[2];\n} Result;\n#include "send.h"'),
       ('out->stop=0;', 'out->wire[0]=out->wire[1]=0;\n    out->stop=0;'),
       ('    float a=(2.f*u-v1-w)/3.f;',
        '    send_phase(s,out,in->sequence,v[0],v[1]);\n    float a=(2.f*u-v1-w)/3.f;')):
        need(body.count(old)==1,'Changed current code')
        body=body.replace(old,new)
    need(bits in (64,72) and (unit==8 or (bits==72 and unit==12)),'Packet width')
    if unit==12:body='#define HALFWORDS\n'+body
    if bits==72:
        body='#define EXPLICIT_COUNT\n'+body.replace('wire[2]','wire[3]').replace(
                 'out->wire[0]=out->wire[1]=0;', 'out->wire[0]=out->wire[1]=out->wire[2]=0;')
    return f'#define CHANNEL_GROUPS {n}u\n'+body


def single(wd,tool,name,src,function,target):
    tool(*target,src,'-o',name+'.o')
    labels=tool('nm','-S',name+'.o').split()
    need(labels[0]=='00000000' and labels[2:]==['T',function],'Unexpected symbol '+str(labels))
    need('R_ARM_' not in tool('objdump','-r','-j','.text',name+'.o'),'Needs linked code')
    tool('objcopy','-j','.text','-O','binary',name+'.o',name+'.text')
    f=wd/(name+'.text')
    need(f.stat().st_size>=int(labels[1],16),'Extraction bounds')
    return dict(assembly=data_hash(tool('objdump','-d',name+'.o').encode()),
                bytes=f.stat().st_size,code=digest(f),args=target,source=digest(wd/src))


def emit(wd,tool,n,poly,bits,unit):
    (wd/'m4/emit.c').write_text(emission(n,bits,unit))
    info=single(wd,tool,'emit','m4/emit.c','current_step',m4run.THUMB)
    info.update(banks.price(wd,tool,'emit'))
    table=struct.pack('<256H',*(checksum(bytes((i,)),0,poly) for i in range(256)))
    (wd/'table').write_bytes(table)
    info.update(table=data_hash(table))
    return info


BASIC=0x1021
STRONG=0x3d65


def checksum(data,seed,poly):
    # Use polynomial long division rather than either device's lookup.
    power=len(data)*8
    value=(int.from_bytes(data,'big')<<16)^(seed<<power)
    while value>=65536:
        value^=(poly|65536)<<(value.bit_length()-17)
    if poly==BASIC:need(value==binascii.crc_hqx(data,seed),'Long division')
    return value


def packet(u,v,seq,key,poly=STRONG,bits=64):
    need(-2048<=u<=2047 and -2048<=v<=2047 and 0<=seq<=0xffffffff and
         0<key<65536,'Packet fields')
    need(bits in (64,72),'Encoded length')
    a=(u+2048)|((v+2048)<<12)|((seq if bits==72 else seq&0xffffff)<<24)
    crc=checksum(a.to_bytes(bits//8-2,'little'),key if bits==72 else key^(seq>>24),poly)
    return (crc<<(bits-16))|a


def decode(wire,sequence,key,poly=STRONG,bits=64):
    data=wire.to_bytes(bits//8,'little')
    u=(wire&4095)-2048
    v=(wire>>12&4095)-2048
    word=int.from_bytes(data[3:-2],'little')
    expected=checksum(data[:-2],key if bits==72 else key^(sequence>>24),poly)
    bad=2*int(min(u,v)<=-2048 or max(u,v)>=2047)
    bad|=4*int(word!=(sequence if bits==72 else sequence&0xffffff))
    bad|=8*int(expected!=wire>>(bits-16))
    return u,v,bad


def undetected_example(poly,bits=64):
    # Two different three-bit changes with the same syndrome identify
    # a six-bit escape, independently checked on a legal zero report.
    base=packet(0,0,0xfa000007,0x7283,poly,bits)
    seen={}
    for loc in combinations((*range(24),*range(bits-16,bits)),3):
        change=sum(1<<bit for bit in loc)
        test=change^base
        syndrome=(test>>(bits-16))^checksum(test.to_bytes(bits//8,'little')[:-2],
                       0x7283 if bits==72 else 0x7283^0xfa,poly)
        for previous in seen.get(syndrome,[]):
            mask=previous^change
            if mask.bit_count()==6 and decode(base^mask,0xfa000007,0x7283,poly,bits)[2]==0:
                return mask
        seen.setdefault(syndrome,[]).append(change)
    raise AssertionError('No six-bit escape')


def damage(poly=STRONG,bits=64):
    original=packet(0,0,0xfa000007,0x7283,poly,bits)
    for size in range(1,5):
        totals=miss=sequence_pass=unnoticed=0
        example=''
        for indices in combinations(range(bits),size):
            mask=sum(1<<bit for bit in indices)
            _,_,status=decode(original^mask,0xfa000007,0x7283,poly,bits)
            totals+=1
            if not (status&8):
                miss+=1
                if not (status&4):sequence_pass+=1
                if not status:
                    unnoticed+=1
                    if not example:example=f'{mask:016x}'
        yield dict(poly=hex(poly),length=bits,bits=size,tests=totals,crc_miss=miss,sequence_miss=sequence_pass,
                   accepted=unnoticed,first_mask=example)


@dataclass(frozen=True)
class Trial:
    scenario:rf.Trial
    action:str='ok'
    mask:int=0
    key:int=0x7283
    start:int=0

    @property
    def name(self):return self.scenario.name+f'_{self.action}_{self.mask:x}_{self.start:x}'

    def line(self):
        need(self.action in FAULTS+STAGES+('ok','top','padding') and 0<=self.mask<2**32 and
              0<self.key<65536 and 0<=self.start<2**32 and self.start%2==0,'Transfer parameters')
        parts=self.scenario.line().split()
        parts[0]=self.name
        return ' '.join([*parts,str(self.key),self.action,str(self.mask),str(self.start)])+'\n'


def cases(n,staged=True,bits=64,unit=8):
    need(n in SPEEDS,'Exchange grouping')
    for p in (('H6',) if n==6 else ('P','arm','H7')):
        for i,kind in enumerate(('zero','pos','work','peak')):
            for speed in (0.,-1.):
                base=rf.setup(p,'measure',kind,speed,19.+29.*i,'ok',i,320,160,
                              enabled=7,midpoint=1)
                yield Trial(base)
        for i,error in enumerate(('common','once','wrong','double','both','backward','attenuate')):
            yield Trial(rf.setup(p,'sense','work',-1.,38.,error,i+40,320,160,
                                 enabled=7,midpoint=1))
        t=rf.setup(p,'transport','work',-1.,38.,'ok',500,260,140,enabled=7,midpoint=1)
        for start in (0xffff80,0xffffff80):yield Trial(t,start=start)
        if bits==72:yield Trial(t,'top')
        if unit==12:yield Trial(t,'padding')
        for mode in FAULTS+(STAGES if staged else ()):
            if mode in ('low','high'):
                for mask in (1,0x80000000,0x428002,0x88108):yield Trial(t,mode,mask)
            else:yield Trial(t,mode)

def monitor(wd,tool,staged):
    if staged:
        code=(HERE/'m0/watch.c').read_text()
        target='void observe(const Parameters* c,const Window* x,MonitorState* s,Decision* r) {'
        need(code.count(target)==1,'Monitor entry')
        code=code.replace(target,"""typedef struct {
    Window input;
    unsigned cycle,bad,a,b,zero;
} Complete;
void observe(const Parameters* c,const Complete* p,MonitorState* s,Decision* r) {
    const Window* x=&p->input;""")
        a=code.index('    int a=0,b=0,origin=0;')
        b=code.index('    if(lost || absolute(origin-51200)',a)
        code=code[:a]+"""    if(p->cycle!=x->seq || p->bad ||
       p->a<25u || p->b<25u || p->zero<25u ||
       p->a>102350u || p->b>102350u || p->zero>102350u) {
        r->stop=r->immediate=s->latched=8u;
        r->warning=0;
        return;
    }
    int a=(int)p->a,b=(int)p->b,origin=(int)p->zero;
"""+code[b:]
        (wd/'m0/consume.c').write_text(code)
        return single(wd,tool,'monitor','m0/consume.c','observe',sentry.M0)
    return sentry.compile_code(tool,wd,'paired')


def prepare(wd,tool):
    info={'reader':acquired.compile_collector(wd,tool,'m4/assemble.c')}
    for name in ('step','collect'):info[name]=banks.price(wd,tool,name)
    info['receiver']=single(wd,tool,'receive','m0/decode.c','receive',sentry.M0)
    info['earlier']=single(wd,tool,'reduce','m0/reduce.c','reduce',sentry.M0)
    return info


def trial_input(tests,staged,poly,bits,unit):
    return f'{int(staged)} {poly} {bits} {unit}\n'+''.join(t.line() for t in tests)

OVERHEAD=120   # local ADC-ready allowance, clocks at 80 MHz
RESERVE=256    # handoff, output and interrupt allowance


def timing(x,shift,staged,delay=0):
    # Start at the common update boundary. A pulse cannot assume an
    # estimate prepared after the pulse latch. Include bank status time.
    tx_start=max(x['mid']+x['acquisition'],x['last'])+service.COST_START+banks.SNAPSHOT
    tx_end=tx_start+x['tx_busy']+service.RESERVED
    # A completed packet is sent at the following fixed boundary.
    # A late CPU can still be reported. No unscheduled early release here.
    arrival=max(4000,(tx_end*10+20)//21)+x['elapsed']
    local=4000-shift*10//21+delay
    reuse=8000-math.ceil(shift*10/21)+delay
    result=dict(main_left=8400-tx_end,arrival=arrival)
    for kind in ('busy','slow'):
        cost=x[kind]
        read=x['latest_'+kind]
        rx=x['decode_'+kind]
        begin=local if staged else max(local,arrival)
        if staged:
            ready=begin+OVERHEAD+x['reduce_'+kind]
            consumed=ready
            finish=max(ready,arrival)+rx+cost+RESERVE
        else:
            begin+=OVERHEAD+rx
            # If the accepted-state latch prevented all ADC reads,
            # exclude this frame from the normal running margin.
            consumed=begin+read
            finish=begin+cost+RESERVE
        result[kind+'_left']=8000-finish
        result[kind+'_read_left']=reuse-consumed
    return result


def assess(t,staged,poly,bits,unit,lines):
    trial=t.scenario
    n=trial.run.frames
    src=trial.run
    q=3.3/4096./trial.drive.analog.scale
    ready=-1
    applied=-1
    first=-1
    messages=0
    primary=trip=-1
    peak=0.
    margins=[]
    shifted=[]
    checked=0
    expected_active=1
    fault={}
    n1=len(rf.FIELDS)
    for index in range(n):
        parts=next(lines).split()
        v=rf.read(t.name,index,' '.join(parts[:n1]))
        r=dict(zip(sentry.BITS+WIRE,map(int,parts[n1:]),strict=True))
        need(v['active']==expected_active,'Missing stop or pulse')
        seq=(index+1+t.start)&0xffffffff
        original=r['sent_lo']|(r['sent_hi']<<32)|(r['sent_top']<<64)
        received=r['low']|(r['high']<<32)|(r['top']<<64)
        if not v['stop']:
            u,other=round(v['u']/q),round(v['v']/q)
            need(original==packet(u,other,seq,t.key,poly,bits),'Independent serial encoding')
            messages+=1
        error=t.action if index==src.origin else 'ok'
        expected_key=t.key^int(error in ('context','alias'))
        _,_,status=decode(received,seq^(0x1000000 if error=='alias' else 0),expected_key,poly,bits)
        if error in ('empty','short','late','status'):status|=1
        if error=='padding':status|=16
        need(r['error']==status,'Independent transfer check')
        checked+=1
        if index>=src.origin:peak=max(peak,v['peak'])
        if r['off'] and first<0:first=index
        if v['stop'] and v['active'] and primary<0:primary=index
        if v['hard'] and trip<0:trip=index
        if v['applied'] and applied<0:applied=index
        need(v['applied']==int(first>=0 and index>=first+trial.lag),'Unimplemented veto')
        if v['applied'] or v['stop'] or v['hard']:expected_active=0
        if not v['active'] and ready<0:ready=index
        if index==src.origin:
            fault=dict(syndrome=status,decision=r['off'],delta=f'{(original^received):016x}',
                       sent=f'{original:016x}',input_word=f'{received:016x}')
        if v['active'] and not v['stop']:
            margins.append(timing(r,src.shift,staged))
            shifted.append(timing(r,src.shift,staged,160))
    need(margins and checked==n,'Timing coverage')
    cols=('main_left','busy_left','slow_left','busy_read_left','slow_read_left')
    smallest={k:min(z[k] for z in margins) for k in cols}
    return rounded(dict(name=t.name,path=trial.path,N=src.n,staged=int(staged),
              crc=hex(poly),bits=bits,unit=unit,start=t.start,test=t.action,condition=trial.group,case=trial.fault,
              speed_rad_s=src.speed,command_A=src.request,origin=src.origin,frames=src.frames,
              sent_count=messages,**fault,first=first,primary=primary,hard=trip,
              applied=applied,first_off=ready,peak_after_A=peak,**smallest,
              worst_shift=min(z['slow_left'] for z in shifted),
              late=sum(z['slow_left']<0 for z in margins),
              overwritten=sum(z['slow_read_left']<0 for z in margins)))


def run():
    rows=[]
    logs={}
    with m4run.test_program('exchange.cpp',EXTRA) as (wd,tool,info):
        info.update(components=prepare(wd,tool))
        for staged,poly,bits,unit in ((False,BASIC,64,8),(False,STRONG,64,8),
                (True,STRONG,64,8),(True,STRONG,72,8),(True,STRONG,72,12)):
            receiver=monitor(wd,tool,staged)
            for n in SPEEDS:
                tx=emit(wd,tool,n,poly,bits,unit)
                group=list(cases(n,staged,bits,unit))
                need(len({t.name for t in group})==len(group),'Repeated packet')
                data=trial_input(group,staged,poly,bits,unit)
                (wd/'jobs').write_text(data)
                text=tool('bash','-ec','exec ./simulation <jobs')
                name=f'exchange-{int(staged)}-{poly:04x}-{bits}-{unit}-{n}'
                (WORK/(name+'.log')).write_text(text)
                lines=iter(text.splitlines())
                for t in group:rows.append(assess(t,staged,poly,bits,unit,lines))
                need(next(lines,None) is None,'Extra transfer')
                logs[name]=dict(observer=receiver,controller=tx,cases=len(group),
                          inputs=data_hash(data.encode()),trace=data_hash(text.encode()))
                (WORK/'exchange.csv').write_text(tab(rows))
                print(name,len(rows),sum(r['frames'] for r in rows),flush=True)
    info.update(logs=logs,columns=rf.FIELDS+sentry.BITS+WIRE,
       routines={k:digest(HERE/k) for k in ('exchange.py','sentry.py','banks.py','referee.py',
         'joined.py','magnetic.py','frontend.py','earlier.py','sensing.py','m4drive.py','m4run.py',
         'arm_tools.py','ranges.py','acquired.py','service.py','quiet.py','stage.py')},
       motor=digest(rf.ranges.stage.PROFILES),response=digest(magnetic.SOURCE))
    return rows,info

def summary(rows):
    order=dict.fromkeys((v['staged'],v['crc'],v['N'],v['bits'],v['unit']) for v in rows)
    for s,p,n,count,size in order:
        block=[r for r in rows if (r['staged'],r['crc'],r['N'],r['bits'],r['unit'])==(s,p,n,count,size)]
        counts=('frames','sent_count','late','overwritten')
        limits=('main_left','busy_left','slow_left','slow_read_left','worst_shift')
        yield dict(staged=s,crc=p,N=n,bits=count,unit=size,trials=len(block),
              **{k:sum(r[k] for r in block) for k in counts},
              **{k:min(r[k] for r in block) for k in limits})


def integrity(rows):
    for r in rows:
        fault=r['test']
        if r['condition']=='measure':
            stress=r['path'].startswith('H') and r['command_A']<=.05 and r['speed_rad_s']<0
            need(r['first']==(34 if stress else -1),'Check fast acceleration')
        if r['condition']!='transport':continue
        # Only the first window changes. A real command or motor fault
        # cannot cause these tests to count as successful transport checks.
        need(r['primary']==-1 and r['hard']==-1,'Contaminated transfer')
        if fault in ('ok','endpoint') or (fault=='alias' and r['bits']==64):
            need(r['first']==-1 and r['syndrome']==0,'Timing boundary')
            continue
        if fault in STAGES:
            need(r['syndrome']==0 and r['decision']==8,'Bad local capture')
        elif fault in ('sparse','large') and r['crc']==hex(STRONG):
            need(r['syndrome']==0,'Review explicit six-bit escape')
            if fault=='sparse':
                need(r['first']==-1,'Expected one-code escape')
                continue
            need(r['decision']==1,'Large escape not caught by independent current')
        elif r['delta']=='0000000000088108' and r['crc']==hex(BASIC):
            need(r['syndrome']==0 and r['decision']==1,'Review four-bit weakness')
        else:need(r['syndrome']!=0 and r['decision']==8,'Missing communication fault')
        need(r['first']==r['origin'] and r['applied']==r['origin']+1 and
             r['first_off']==r['origin']+2,'Late permission withdrawal')
    # Under equivalent inputs, moving local ADC reduction earlier must
    # leave the exact transmission, motor and veto behavior unchanged.
    equivalent={r['name']:r for r in rows if r['crc']==hex(STRONG) and r['staged'] and r['bits']==64}
    same='sent_count sent input_word syndrome first applied primary hard first_off peak_after_A'.split()
    for r in rows:
        if r['crc']==hex(STRONG) and not r['staged']:
            need(all(r[key]==equivalent[r['name']][key] for key in same),'Pipeline changed response')


    # Both physical word sizes must carry exactly the same logical report.
    wider={r['name']:r for r in rows if r['unit']==12}
    for r in rows:
        if r['bits']==72 and r['unit']==8:
            need(all(r[k]==wider[r['name']][k] for k in same),'12-bit packing changed outcome')


def verify(record=False):
    rows,info=run()
    results=list(summary(rows))
    print(tab(results),flush=True)
    need(len(rows)==760 and sum(r['frames'] for r in rows)==215600 and len(results)==10,
         'Incomplete serial experiment')
    integrity(rows)
    for r in results:
        need(r['overwritten']==0 and r['main_left']>200 and r['busy_left']>600,
             'Busy estimate missed')
        if r['staged']:need(not r['late'] and r['worst_shift']>750,'Timing regression')
        else:need(r['late']>5000,'Sequential stress changed')
    bits=[]
    for poly,length in ((BASIC,64),(STRONG,64),(STRONG,72)):
        cases=list(damage(poly,length))
        bits.extend(cases)
        need(sum(r['tests'] for r in cases)==(679120 if length==64 else 1091058) and
                not any(r['crc_miss'] for r in cases[:-1]),'Incomplete CRC enumeration')
        need(cases[-1]['crc_miss']==(84 if poly==BASIC else 0),'CRC result')
        need((poly|65536).bit_count()%2==0,'Odd-weight guarantee')
        need(undetected_example(poly,length).bit_count()==6,'No explicit escape')
    tables={'exchange':rows,'exchange-summary':results,'exchange-code':bits}
    info.update(allowance=OVERHEAD,reserve=RESERVE,
        reports={k:data_hash(tab(v).encode()) for k,v in tables.items()})
    for name,data in tables.items():save(EVIDENCE/(name+'.csv'),tab(data),record)
    save(EVIDENCE/'exchange.json',canonical(info),record)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--record',action='store_true')
    verify(parser.parse_args().record)
