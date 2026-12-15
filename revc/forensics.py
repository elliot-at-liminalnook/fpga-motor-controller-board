"""Compare exact gate activity with and without logging. Replay isolated pulse faults."""
import argparse
from io import BytesIO
from contextlib import contextmanager
import struct
from zlib import crc32
from . import flight as log,observed as o
from .held import HERE,EVIDENCE,need,digest,data_hash,canonical,Mismatch
from .variants import unique
from .baseline import tab,save

rr=o.rr
d=o.d
EXTRA=(*o.FILES,'m4/tap.hpp','m4/record.c','m4/logged.hpp')
SLOTS=('absent','normal','blocked','failed','mutation')
NAMES=('mode sent dropped level errors high id when tag first first_tick first_tag length partial state busy calls').split()
HEADER=struct.Struct('<17I')
GATE=struct.Struct('<IdI')
PULSE=struct.Struct('<8H7Ii')
EDGE=struct.Struct('<II3H3H')
TRANSFER=struct.Struct('<IIHH32sI')


def patch(root):
    o.patch(root)
    def change(name,*pairs):
        file=root/'m4'/name
        s=file.read_text()
        for before,after in pairs:s=unique(s,before,after)
        file.write_text(s)
    change('paired_input.cpp',('#include "observed.hpp"','#include "logged.hpp"'),
           ('int main() {','int main(int argc,char**) {\n    if(argc==2)return replay_incidents();'),
           ('Observed<Magnetic>','Logged<Magnetic>'),('Observed<Joined>','Logged<Joined>'))
    p=root/'m4/paired_input.cpp'
    need(p.read_text().count('rig.run(cpu);')==2,'Fixture binding')
    p.write_text(p.read_text().replace('rig.run(cpu);','rig.run(cpu);trial.finish();'))
    change('live.cpp',('struct Controller {','''static std::string gate_path;
static void gate_event(unsigned frame,double time,unsigned value) {
    gate_path.append(reinterpret_cast<char*>(&frame),4);
    gate_path.append(reinterpret_cast<char*>(&time),8);
    gate_path.append(reinterpret_cast<char*>(&value),4);
}
struct Controller {'''),
      ('            auto events=schedule();','            gate_event(j,0.,gate);\n            auto events=schedule();'),
      ('                    } else if(e.type==READ)measure(e.word,j,cpu,stats);',
       '''                    } else if(e.type==READ)measure(e.word,j,cpu,stats);
                    if(e.type==OPEN || e.type==CLOSE)gate_event(j,e.t,gate);'''))


def read(f,n):
    data=f.read(n)
    need(len(data)==n,'Truncated recorder transfer')
    return data


def retained(f):
    size=int.from_bytes(read(f,4),'little')
    events=read(f,size)
    meta=read(f,HEADER.size)
    fields=dict(zip(NAMES,HEADER.unpack(meta),strict=True))
    need(fields['length']<=256,'Bad log length')
    payload=meta+read(f,16+76+fields['length']*16)
    return fields,events,payload


def getwords(row,tick):
    if row['rx']:return rr.WORDS.pack(*(row[f'w{i}'] for i in range(8)))
    return struct.pack('<4I',tick,0,0,0)


def capture_table():
    def lookup(i,n):
        return rr.ex.checksum(bytes([i])+bytes(n),0,rr.POLY)
    return struct.pack('<256HI256H',*(lookup(i,0) for i in range(256)),
                       rr.SEED,*(lookup(i,1) for i in range(256)))


def group(t,case,tool,wd,modes):
    text=''.join(o.encode(t,case).rstrip()+f' {m}\n' for m in modes)
    wire=d.traffic(t,case)*len(modes)
    (wd/'jobs').write_text(text)
    (wd/'traffic').write_bytes(wire)
    result=tool('bash','-ec','exec ./simulation <jobs')
    raw=(wd/'retained').read_bytes()
    stream=BytesIO(raw)
    lines=result.splitlines()
    need(len(lines)==len(modes)*d.LEN,'Lost control data')
    trials=[]
    for k,m in enumerate(modes):
        info,gates,payload=retained(stream)
        need(info['mode']==m,'Swapped trials')
        trials.append((info,gates,payload,lines[k*d.LEN:(k+1)*d.LEN]))
    need(not stream.read(),'Excess captured bytes')
    return trials,dict(job=t.name,inputs=data_hash(text.encode()),motion=data_hash(wire),
                       result=data_hash(result.encode()),recorder=data_hash(raw))


@contextmanager
def extended():
    # The shared, serial drive harness derives source, expected intervals
    # and decoder length from the same two experiment parameters. Keep
    # the other trials unchanged when this invocation returns or aborts.
    short,profile=d.LEN,d.shape
    need(short==840 and profile(0)==profile(40)==0.,'Changed original drive')
    try:
        d.LEN=2480
        d.shape=lambda slot:profile(slot%40)
        yield
    finally:
        d.LEN,d.shape=short,profile


def jobs():
    for p in d.rf.CONFIGS:
        for case in ('lag_clean_1840','lag_wide_1840','lag_missing_1840','lag_third_1840'):
            yield d.case(p,case)
    for p in ('P','H6'):
        yield d.case(p,'lead_clean_1840',d.ranges.TINY[p[0]],-.25)
        yield d.case(p,'lead_shift_1840','work',-.25)

def frames(data,session,identity):
    need(0<len(data)<=65535 and session and identity,'Invalid incident')
    chunks=[]
    for i in range(0,len(data),32):
        prefix=TRANSFER.pack(session,identity,i//32,len(data),data[i:i+32],0)[:-4]
        chunks.append(prefix+struct.pack('<I',crc32(prefix)))
    return chunks


def recover(chunks,session,identity,expected):
    need(0<expected<=65535 and session and identity and len(chunks)==(expected+31)//32,'Incomplete record')
    content=bytearray()
    for index,wire in enumerate(chunks):
        need(len(wire)==TRANSFER.size,'Short record')
        s,i,k,n,b,check=TRANSFER.unpack(wire)
        need(check==crc32(wire[:-4]),'Corrupt record')
        need((s,i,k,n)==(session,identity,index,expected),'Unexpected record')
        content+=b
    need(not any(content[expected:]),'Nonzero padding')
    return bytes(content[:expected])


def challenge(payload,number):
    s=log.SESSION
    chunks=frames(payload,s,number)
    def drop(changes,s=s,num=number):
        try:recover(changes,s,num,len(payload))
        except Mismatch:return
        need(False,'Accepted damaged incident')
    drop(chunks[:-1])
    drop([chunks[1],chunks[0],*chunks[2:]])
    drop([chunks[0]]+chunks[:-1])
    drop([chunks[0][:-1]]+chunks[1:])
    drop(chunks,s+1)
    drop(chunks,num=number+1)
    for bit in range(384):
        obj=bytearray(chunks[0])
        obj[bit//8]^=1<<(bit%8)
        drop([obj]+chunks[1:])
    return recover(chunks,s,number,len(payload))


def verify_gates(data,rows):
    n=-1
    left=0.
    for k,when,mask in GATE.iter_unpack(data):
        need(mask<64 and not (mask&(mask>>3)),'Overlapping switches')
        if k!=n:
            need(k==n+1 and when==0.,'Unordered gate log')
            left=0.
            n=k
        need(left<=when<51e-6 and (rows[k]['active'] or not mask),'Unexpected gate transition')
        left=when
    need(n==len(rows)-1,'Lost gate period')


def compare(trials,rows):
    _,baseline,_,reference=trials[0]
    verify_gates(baseline,rows)
    for info,gates,payload,output in trials[1:]:
        mode=info['mode']
        if mode==4:
            i=next((j for j,(a,b) in enumerate(zip(output,reference,strict=True)) if a!=b),-1)
            k=next((u[0] for u,v in zip(GATE.iter_unpack(gates),GATE.iter_unpack(baseline)) if u!=v),-1)
            need(k==360 and i>=360,'Backpressure mutation escaped')
        else:
            need(gates==baseline,'Recording changed gate waveform')
            need(output==reference,'Recording changed control or protection')
            need(payload[HEADER.size:]==trials[1][2][HEADER.size:],'Reader changed frozen evidence')


def check_log(info,payload,rows):
    mode=info['mode']
    if not mode:
        need(not any(payload),'Unexpected log')
        return b''
    need(info['calls']==2478 and info['length']==200 and info['id']==1 and not info['partial']
         and info['state']==2 and info['when']==1840,'Incomplete snapshot')
    need((info['sent'],info['level'],info['dropped'],info['errors'])==
         {1:(246,2,0,0),2:(0,32,216,0),3:(0,0,248,2478)}[mode],'Inconsistent loss')
    need(info['tag']==1840*8400+rows[1840]['total'],'Trigger time')
    full=challenge(payload,info['id'])
    need(full==payload and len(full)==3360,'Reconstruction')
    need(full[160:]==b''.join(getwords(rows[k-1],k) for k in range(341,2332,10)),'Snapshot contents')
    cause=rows[1840]['pulse_bad']
    need(info['first']==cause,'First fault missing')
    if not cause:
        need(not any(full[68:160]) and not info['first_tick'] and not info['first_tag'],'Spurious incident')
        return b''
    prior,r=rows[1839:1841]
    need((info['first_tick'],info['first_tag'])==(1840,info['tag']) and
         full[68:84]==full[84:100]==getwords(prior,1840),'Lost first report')
    packet=PULSE.unpack_from(full,84)
    seq,qty,status,elapsed,now,last,old,signed=packet[8:]
    need((seq,qty,status,elapsed,signed)==(1840,8,0,prior['elapsed'],prior['authorized']) and
         ((now-last)&log.MASK,(now-old)&log.MASK)==(prior['observed_step'],prior['observed_span']),
         'Incorrect edge epoch')
    edges=EDGE.unpack_from(full,132)
    need(edges[:2]==(r['pulse_seq'],r['pulse_status']) and
         [(x-now)&65535 for x in edges[2:]]==[r[f'{p}{i}'] for p in ('rise','fall') for i in range(3)],
         'Lost capture')
    need(struct.unpack_from('<II',full,152)==(cause,info['tag']),'Wrong verdict')
    return full[84:152]

def replay(tool,wd,records):
    wire=capture_table()+b''.join(bytes.fromhex(a['capture']) for a in records)
    (wd/'incidents').write_bytes(wire)
    result=tool('bash','-ec','exec ./simulation replay <incidents')
    for r,line in zip(records,result.splitlines(),strict=True):
        args=list(map(int,line.split()))
        raw=bytes.fromhex(r['capture'])
        bits=int.from_bytes(raw[:16],'little')
        u=((bits>>32)&4095)-2048
        v=((bits>>44)&4095)-2048
        expected=[0,r['verdict'],1840,PULSE.unpack_from(raw)[12],u,v]
        need(args==expected,'Fault replay mismatch')
        r['replay']=args[1]
    return dict(inputs=data_hash(wire),result=data_hash(result.encode()),setup=data_hash(wire[:1028]))


def verify(record=False):
    with extended():run(record)


def run(record):
    table=[]
    records=[]
    probes=[]
    with rr.build(variant=patch,extra=EXTRA) as (wd,tool,info):
        info['edge_program']=rr.ex.single(wd,tool,'quick','m0/quick_edge.c','edge_stage',rr.sentry.M0)
        log.compile_log(wd,tool,info)
        info['harness']={n:digest(HERE/n) for n in ('forensics.py','flight.py','observed.py','paced.py',
                                               'dual_input.py','request_report.py','earlier.py','service.py')}
        info['runs']=[]
        info['recorder_limits']=digest(EVIDENCE/'flight.json')
        import json
        limit=json.loads((EVIDENCE/'flight.json').read_text())['busy']
        for t,f in jobs():
            modes=range(5 if '_clean_' in f else 4)
            trials,proof=group(t,f,tool,wd,modes)
            info['runs'].append(proof)
            rows=o.decode(t,iter(trials[0][-1]))
            metric=o.assess(t,f,rows)
            compare(trials,rows)
            middle=min(r['middle'] for r in rows)
            for meta,gates,payload,lines in trials:
                mode=meta['mode']
                if mode==4:
                    probes.append(dict(name=t.name,onset=360,unit='1/16 tick',gates=data_hash(gates)))
                    continue
                capture=check_log(meta,payload,rows)
                if capture:
                    records.append(dict(name=t.name,mode=SLOTS[mode],verdict=meta['first'],capture=capture.hex()))
                need(meta['busy']<=limit and middle>=limit+256+128,'Insufficient early slot')
                table.append(dict(name=t.name,path=t.path,test=f,reader=SLOTS[mode],A=metric['A'],
                         veto=metric['veto'],off=metric['off'],start_ticks=middle,spare_ticks=middle-limit-256-128,
                         late_ticks=metric['margin_ticks'],events=len(gates)//16-d.LEN,
                         **meta,gate_sha256=data_hash(gates),response_sha256=data_hash('\n'.join(lines).encode()),
                         bank_sha256=data_hash(payload[160:]),record_sha256=data_hash(payload)))
            print(t.path,f,metric['off'],flush=True)
        info['replay']=replay(tool,wd,records)
    need(len(info['runs'])==20 and len(table)==80 and len(records)==30 and len(probes)==6,'Reader coverage')
    info.update(controls=probes,corrupt_trials=60*390,frames=d.LEN,early=limit,
                tables=[data_hash(tab(r).encode()) for r in (table,records)])
    save(EVIDENCE/'forensics.csv',tab(table),record)
    save(EVIDENCE/'replays.csv',tab(records),record)
    save(EVIDENCE/'forensics.json',canonical(info),record)
    print(len(records),'exact replays',len(probes),'deliberate interference cases detected')


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--record',action='store_true')
    verify(cli.parse_args().record)
