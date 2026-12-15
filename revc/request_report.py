"""Exercise signed request reports inside the two independent motor command paths."""
from contextlib import contextmanager
import argparse
from itertools import combinations
import csv
import struct
from . import dual_input as d,arm_tools,exchange as ex,earlier,sentry,acquired,m4run
from .variants import unique
from .held import HERE,EVIDENCE,digest,data_hash,canonical,need
from .baseline import rounded,tab,save

SEED=0x59b1
POLY=0x3d65
WORDS=struct.Struct('<8H')
EXTRA=('report_bad tx rx captured middle latest authorized elapsed '+ ' '.join(f'w{k}' for k in range(8))).split()
DATA=tuple(dict.fromkeys(('m4/step.c','m4/execute.hpp','m4/paired_input.cpp',*d.EXTRA,
               'm4/share_request.h','m4/check_request.hpp','m0/check_timing.hpp',
               'm0/request_stage.c','m0/receive_pulse.h')))


def syndrome(mask):
    buf=mask.to_bytes(16,'little')
    return ex.checksum(buf[:14],0,POLY)^int.from_bytes(buf[14:],'little')


def geometry():
    # A pattern of <=5 flips splits into at most three and two.
    # Check all syndromes in both sets and seek a six-bit phase alias.
    syndromes=[syndrome(1<<k) for k in range(128)]
    small={0:0}
    for a,x in enumerate(syndromes):
        need(x not in small,'Short alias')
        small[x]=1<<a
    for a,b in combinations(range(128),2):
        v=syndromes[a]^syndromes[b]
        need(v not in small,'Alias at four or fewer')
        small[v]=(1<<a)|(1<<b)
    triples={}
    alias=0
    count=0
    phase=((1<<24)-1)<<32
    for a,b,c in combinations(range(128),3):
        v=syndromes[a]^syndromes[b]^syndromes[c]
        need(v not in small,'Alias at five or fewer')
        count+=1
        if not alias and a>=32 and all(j<56 or j>=112 for j in (a,b,c)):
            word=(1<<a)|(1<<b)|(1<<c)
            mask=triples.setdefault(v,word)^word
            if mask&phase and mask&phase < (1<<41):alias=mask
    need(alias.bit_count()==6 and not syndrome(alias),'Six-bit alias')
    subtle=(0x1004<<32)|(0x864<<112)
    need(subtle.bit_count()==6 and not syndrome(subtle),'Subtle six-bit alias')
    return dict(secondary=hex(subtle),single_and_pair=len(small)-1,triples=count,alias=hex(alias),
                flips=[k for k in range(128) if alias>>k&1])


def emit(body):
    body=unique(body,'} Settings;','''    unsigned session;
    unsigned short polynomial[256];
} Settings;''')
    body=unique(body,'} Result;','''    unsigned short wire[8];
} Result;
#include "share_request.h"''')
    body=unique(body,'    out->stop=0;','''    out->stop=0;
    for(unsigned i=0;i<8;i++)out->wire[i]=0;''')
    final='    out->pulse[2]=(unsigned)(out->vw*s->half+.5f);'
    return unique(body,final,final+'\n    report_request(s,out,in->sequence,v[0],v[1],demand);')


def patch(root,alias):
    def edit(file,steps):
        f=root/file
        text=f.read_text()
        for a,b in steps:text=unique(text,a,b)
        f.write_text(text)
    path=root/'m4/step.c'
    path.write_text(emit(path.read_text()))
    edit('m4/execute.hpp',[('sizeof(Settings)==8256','sizeof(Settings)==8772'),
                           ('sizeof(Result)==36','sizeof(Result)==52')])
    edit('m0/receive_pulse.h',[('    unsigned session;','    unsigned session;\n    unsigned short upper[256];'),
                               ('} PulsePacket;','    int authorized;\n} PulsePacket;')])
    source=(root/'m0/check_timing.hpp').read_text().split('struct PhaseCheck')[0]
    source=unique(source,'#include "report_stage.c"\n#include "edge_stage.c"','#include "request_stage.c"')
    (root/'m0/request_cpu.hpp').write_text(source)
    edit('m4/sentry.cpp',[('permit(const Circuit& c,','permit(const Circuit&,'),
                           ('w.flags=(c.broken && this->error=="timeout") ? 3u:7u;',
                           'w.flags=x.valid ? 7u:3u;')])
    masks=WORDS.unpack(int(alias,16).to_bytes(16,'little'))
    edit('m4/paired_input.cpp',[('int main() {','constexpr unsigned short aliases[8]={'+
          ','.join(map(str,masks))+'};\n#include "check_request.hpp"\nint main() {'),
          ('Directed<Magnetic>','Checked<Magnetic>'),('Directed<Joined>','Checked<Joined>')])


@contextmanager
def build(*,variant=None,extra=()):
    inputs=DATA+tuple(extra)
    with arm_tools.runtime() as (wd,tool,info):
        info.update(geometry=geometry(),source={f:digest(HERE/f) for f in inputs})
        for name in inputs:
            (wd/name).parent.mkdir(exist_ok=True,parents=True)
            (wd/name).write_bytes((HERE/name).read_bytes())
        patch(wd,info['geometry']['alias'])
        if variant is not None:variant(wd)
        info['compiled_inputs']={f:digest(wd/f) for f in (*inputs,'m0/request_cpu.hpp')}
        info['controller']=ex.single(wd,tool,'function','m4/step.c','current_step',m4run.THUMB)
        info['reader']=acquired.compile_collector(wd,tool,'m4/assemble.c')
        for name,output in [('function','step'),('collect','collect')]:
            cost=earlier.table(tool('objdump','-d',name+'.o'))
            (wd/(output+'.cost')).write_text(cost)
            info[name+'_timing']=data_hash(cost.encode())
        info['watch']=sentry.compile_code(tool,wd,'paired')
        info['permit']=ex.single(wd,tool,'permit','m0/intention.c','intention',sentry.M0)
        info['decoder']=ex.single(wd,tool,'request','m0/request_stage.c','request_stage',sentry.M0)
        tool(*m4run.CXX,'m4/paired_input.cpp','-l:libunicorn.so.2','-o','simulation')
        yield wd,tool,info


def extract(t,lines):
    packet=[]
    parent=[]
    for _ in range(d.LEN):
        fields=next(lines).rsplit(' ',len(EXTRA))
        packet.append(dict(zip(EXTRA,map(int,fields[1:]),strict=True)))
        parent.append(fields[0])
    rows=d.consume(t,iter(parent))
    for r,data in zip(rows,packet,strict=True):r.update(data)
    return rows


def wire_feed(t,f):
    wire=d.traffic(t,f)
    if f=='steady_gap':
        packet=bytearray(wire)
        pos=len(wire)-d.PAIR.size*(d.LEN//20+2-10)
        need(struct.unpack_from('<I',packet,pos)[0]==300,'Motion record')
        struct.pack_into('<I',packet,pos,0xffffffff)
        return bytes(packet)
    return wire


def run(jobs,*,variant=None,extra=(),encode=d.trial_text,decode=extract):
    with build(variant=variant,extra=extra) as (wd,tool,info):
        info['blocks']=[]
        for i in range(0,len(jobs),10):
            group=jobs[i:i+10]
            text=''.join(encode(t,e) for t,e in group)
            wire=b''.join(wire_feed(t,e) for t,e in group)
            (wd/'jobs').write_text(text)
            (wd/'traffic').write_bytes(wire)
            result=tool('bash','-ec','exec ./simulation <jobs')
            info['blocks'].append(dict(stimulus=data_hash(text.encode()),frames=data_hash(wire),
                                     response=data_hash(result.encode())))
            lines=iter(result.splitlines())
            for t,f in group:yield t,f,decode(t,lines),info
            need(next(lines,None) is None,'Trailing report rows')

EXERCISES={'flip_word':8,'previous_word':4,'short_wire':1,'slow_wire':1,'report_status':1,
           'old_style':4,'bad_interval':2,'outside':64,'diff2':64,'late_ok':0,'early_ok':0,
           'alias':0,'minor_alias':0,'shift':0,'cover':0,'steady_gap':0}


def cases():
    yield from d.experiments()
    for path in d.rf.CONFIGS:
        for issue in EXERCISES:yield d.case(path,issue)
        motor='H' if path.startswith('H') else path
        yield d.case(path,'cover',d.ranges.TINY[motor])
        for ratio in (.4,.5,.6,.99,1.5):
            yield d.case(path,'main_sign',ratio*d.SPACING[motor])


def independent(t,f,r):
    if not (r['active'] and not r['stop']):
        need(not r['rx'] and not r['report_bad'],'Out-of-cycle report')
        return 0
    k=r['frame']
    packet=WORDS.pack(*(r[f'w{i}'] for i in range(8)))
    fields=int.from_bytes(packet,'little')
    need(r['rx']>0,'Unexecuted receiver')
    tag=ex.checksum(packet[:14],SEED,POLY)
    q=int.from_bytes(packet[12:14],'little',signed=True)
    shift=r['authorized']
    a,b=((fields>>v)&4095 for v in (32,44))
    widths=tuple((fields>>v)&4095 for v in (56,68,80))
    at=k==240
    if not 930<=r['elapsed']<=990 or (at and f in ('short_wire','report_status')):bad=1
    elif at and f=='bad_interval':bad=2
    elif fields&0xffffffff!=k+1 or fields>>92&15!=11:bad=4
    elif tag!=r['w7']:bad=8
    elif min(a,b)<1 or max(a,b)>4094:bad=16
    elif min(widths)<224 or max(widths)>2576:bad=32
    elif abs(shift)>13107 or abs(q-shift)>1:bad=64
    else:bad=0
    need(bad==r['report_bad'],f'Receiver result {t.name} frame {k}')
    if not (at and f=='previous_word'):
        need(widths==tuple(2*r[n] for n in ('a','b','c')),'Pulse word disagrees with motor output')
    unit=d.SPACING[t.run.motor]
    if not bad:
        for word,name in ((a,'u'),(b,'v')):
            need(abs((word-2048)*unit*8-r[name])<1.e-8,'Reported phase disagrees with receiver')
    else:need(not r['valid'] and r['off'],'No stop on invalid report')
    if (f!='cover' or k<240) and not (at and f in ('previous_word','flip_word','diff2','outside')):
        need(abs(r['sent_uA']/(1.e6*unit)-q)<=.504,'Demand encoding')
    return abs(q-shift)


def assess(t,f,rows,reference):
    stats=d.audit(t,f,rows)
    if f in EXERCISES:
        origin={'shift':280,'steady_gap':180}.get(f,240)
        off=stats['off']
        stats.update(origin=origin,latency_us=(off-origin)*50 if off>=origin else '',
            q_after_A=max(abs(r['winding']) for r in rows[origin:]))
    first=next((r['frame'] for r in rows if r['report_bad']),-1)
    if first>=0:need(0<=stats['off']<=first+2,'Late report veto')
    if f in EXERCISES:need(rows[240]['report_bad']==EXERCISES[f],'Unexpected receiver status')
    if f in ('ok','late_ok','early_ok','common_sign'):need(stats['off']<0,'False or coherent stop')
    if f in ('miss_motion','motion_stops','late_motion','shift'):need(stats['off']==283,'Missing interval')
    if f=='steady_gap':
        need(stats['commands']==43 and stats['intents']==44 and stats['off']<0,
             'Steady gap test did not omit a duplicate value')
    if f=='wrong':need(stats['off']==242,'Incorrect execution escaped')
    before=reference.get(t.name)
    if before and f=='ok':
        for key in before:
            if str(stats[key])!=before[key]:
                need(float(stats[key])==float(before[key]),'Undamaged trial changed '+key)
    difference=max(independent(t,f,r) for r in rows)
    margin=min(earlier.margin(r['middle'],r['captured'],r['tx'],64,r['latest'])
                       for r in rows if r['active'])
    need(f not in ('alias','minor_alias') or rows[240]['rx']>0,'Unused injection')
    return rounded(dict(**stats,first_bad=first,reason=rows[first]['report_bad'] if first>=0 else 0,
           old_off=int(before['off']) if before else '',delta_units=difference,
           old_latency_us=before['latency_us'] if before else '',
           received=sum(r['rx']>0 for r in rows),drive_margin=margin,
           drive_clocks=max(r['tx'] for r in rows),decode_wait=max(r['rx'] for r in rows)))


def verify(record=False):
    jobs=list(cases())
    with (EVIDENCE/'dual-input.csv').open() as stream:
        reference={r['name']:r for r in csv.DictReader(stream)}
    need(len({t.name for t,_ in jobs})==len(jobs) and set(reference).issubset({t.name for t,_ in jobs}),
         'Case identity')
    scores=[]
    points=[]
    for t,f,rows,info in run(jobs):
        scores.append(assess(t,f,rows,reference))
        if len(scores)%20==0:print('Exercised',len(scores),'trajectories',flush=True)
        if t.path=='H6' and t.run.speed>0 and (
                 t.run.request==30. and f in ('ok','wrong','alias','minor_alias','miss_motion','steady_gap','shift','cover')
                 or t.run.request==.05 and f in ('main_sign','wrong','cover')):
            for obs,r in zip(d.display(t,f,rows,'reported'),rows,strict=True):
                points.append(dict(**obs,reported=(r['w6']^32768)-32768,valid=r['valid'],
                                   bad=r['report_bad'],decoder=r['rx']))
    need(len(scores)==len(jobs),'Lost trajectories')
    info.update(cases=len(scores),presented=sum(x['received'] for x in scores),
             sources={p:digest(HERE/p) for p in ('request_report.py','dual_input.py','exchange.py',
                   'earlier.py','service.py','evidence/dual-input.csv','evidence/dual-input.json')},
             tables=[data_hash(tab(x).encode()) for x in (scores,points)])
    save(EVIDENCE/'request-report.csv',tab(scores),record)
    save(EVIDENCE/'request-traces.csv',tab(points),record)
    save(EVIDENCE/'request-report.json',canonical(info),record)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--record',action='store_true')
    verify(parser.parse_args().record)
