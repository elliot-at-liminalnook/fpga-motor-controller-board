"""End-to-end serial recorder exercise. Independent lists, byte comparison, fault injection."""
import argparse
from binascii import crc_hqx
from collections import Counter
import csv
from dataclasses import dataclass
import json
import struct
import tempfile
from . import scope_fit as fit,coast_compare as cc
from .scope_fit import f,SOURCES,TOP,EVIDENCE,check,receipt
from .records import digest,OUT

BENCH='scope.cpp'
SOURCE=EVIDENCE/'logic_sensor.json'
INPUTS=[*fit.INPUTS,fit.__file__,f.LAB/BENCH,__file__,SOURCE,EVIDENCE/'logic-streams.csv']
SESSION=0xd1309f11
STATUS,START,READ,FIRST,CLEAR,RUN,PAUSE,LIVE,NO=1,2,3,4,5,6,7,8,255
PACKED='>IIHHIHHIIHBB'
FLAGS=['previous','permit','eligible','proof','consent','hard','raw','missed','manual','start',
       'new','due','waiting','frozen','bank','first']


def seal(message):
    return message+crc_hqx(message,65535).to_bytes(2,'big')


def unseal(packet):
    check(len(packet)==36 and crc_hqx(packet,65535)==0,'damaged response')
    return packet[:2],packet[2:34]


def command(op,index=0,bank=0,event=0,session=SESSION,flip=None):
    bits=seal(struct.pack('>IHHBB',session,bank,event,op,index))
    if flip!=None:
        bad=bytearray(bits)
        bad[flip//8]^=128>>(flip%8)
        bits=bytes(bad)
    return bits


def test_frame(j,bad=False):
    def pair(seed,code,w):
        data=struct.pack('>HHhhhB',j%65536,0,4500,-1800,w,code)
        byte=seed
        for value in data:
            byte^=value
            for _ in range(8):
                byte=(byte<<1)^(7 if byte&128 else 0)
        return data+bytes([byte%256])
    return pair(90,160,-2700)+pair(165,80,3103)[:-1]+bytes([pair(165,80,3103)[-1]^bad])


@dataclass(frozen=True)
class Period:
    n:int
    raw:bytes
    request:bytes=bytes(12)
    session:int=SESSION
    offer:int=1
    idle:int=0
    command:int=1
    hard:int=-1
    marker:int=8
    expected:int=-1

    def line(self):
        j=self.n
        return ' '.join(str(int(v)) if isinstance(v,bool) else str(v) for v in [
            j==0,f'{self.session:08x}',self.raw.hex(),self.request.hex(),self.offer,self.idle,
            self.command,j==1,j>1,j==49,j%60==0 or j==2,self.hard,self.marker])+'\n'


def synthetic(stride):
    # Trigger after a physical address wrap. Preserve a fault during that
    # capture and another after it closes. Exercise a recurrence and an old clear.
    at=stride*304
    first=at+stride*10
    second=at+stride*60
    read=second+130
    clear=read+212
    plan={4:command(RUN,1),at:command(START),at+5:command(CLEAR,0,1),
          first+7:command(FIRST,0,1,1),second:command(CLEAR,0,1,1),
          second+5:command(CLEAR,0,1,1),second+6:command(CLEAR,0,1,2,session=SESSION-1),
          second+7:command(FIRST,0,1,2),second+8:command(STATUS,0),
          second+9:command(STATUS,1,1,2),second+10:command(START,0,1,2),
          clear-6:command(READ,200,1,2),clear-4:command(CLEAR,0,1,2),
          clear-2:command(FIRST,0,1,2),clear:command(CLEAR,0,1,2),
          clear+1:command(READ,0,1,2),clear+2:command(STATUS,1,1,2),
          clear+5:command(RUN,3,1,2),clear+160:command(PAUSE,0,1,2),
          clear+182:command(STATUS)}
    for k in range(96):plan[k+second+12]=command(CLEAR,0,1,2,flip=k)
    for k in range(200):plan[read+k]=command(READ,k,1,2)
    for k in range(clear+190):
        bad=first<=k<first+3 or k==second
        blocked=(70<=k<at-5) or (k%37==1 and k not in plan)
        yield Period(k,test_frame(k,bad),request=plan.get(k,bytes(12)),offer=int(not blocked),
                 idle=int(k>first and k!=clear-4),command=int(k<=first))


def short(stride):
    at=stride*8+73
    for k in range(at+stride*54+48):
        q=k-at-stride*51
        cmd={4:command(RUN,1),at:command(START),at+1:command(START,0,1),
             at+stride*51:command(STATUS),at+stride*51+1:command(STATUS,1,1),
             at+stride*51+2:command(READ,0,1),at+stride*51+3:command(READ,199,1)}
        yield Period(k,test_frame(k),request=cmd.get(k,bytes(12)))


def physical():
    with (EVIDENCE/'logic-streams.csv').open() as f0:
        cases=list(csv.DictReader(f0))
    path=OUT/'vote_stream/input.bin'
    check(digest(path)==json.loads(SOURCE.read_text())['results']['source'],'rerun monitor_wire')
    with path.open('rb') as inp:
        for c in cases:
            n=int.from_bytes(inp.read(2),'big')
            check(int(c['inputs'])==n,'stream framing')
            packets=inp.read(n*26)
            if c['episode'] in ('forward','low_stale','frozen','moving_stale','invalid','stale_rest'):
                steps=[]
                for j in range(n):
                    bits=packets[j*26:(j+1)*26]
                    # Saturate the channel with requests, stop servicing, resume.
                    request=command(RUN,1) if j==3 else bytes(12)
                    if 100<=j<410 or j in (n-2,n-5):request=command(STATUS)
                    steps.append(Period(j,bits[:24],request,offer=int(not 550<=j<=931),
                                expected=int.from_bytes(bits[24:],'big')))
                yield c['motor']+'-'+c['episode'],steps
        check(not inp.read(1),'trailing bytes')


def response(kind,echo,data=bytes(32)):
    assert len(data)==32
    return seal(bytes([kind,echo])+data)


def decode(request,session,count,events,j):
    msg,bank_id,event,op,offset=struct.unpack('>IHHBB',request[:10])
    if not (j>0 and msg and msg==session and not crc_hqx(request,65535)):return NO,offset
    if (bank_id,event)!=(count,events) and (op,offset)!=(STATUS,0):return NO,offset
    return op,offset


def audit(label,steps,output,stride):
    entries=[]
    saved=None
    seq=event=lost=overlap=mask=mark=first_cause=first_seq=prior=prev_reason=prev=0
    bank=origin=extent=head=remaining=0
    live=0;every=1;next_live=0
    first=None
    results=Counter()
    answer=None
    notes=[]
    code=-1
    eligible=0
    start=-1
    early=0
    for j,step in enumerate(steps):
        s,active,ok,alarm,why,on,calls,data=next(output).split()
        s,active,ok,alarm,why,on,calls=map(int,(s,active,ok,alarm,why,on,calls))
        check(j==step.n,'lost reset')
        if step.expected!=-1:check(step.expected==alarm,(label,j,'changed alarm',alarm,step.expected))
        if on and start==-1:start=j+1
        if active:eligible+=1
        if alarm and code<0:code=j
        reply=None if data=='-' else bytes.fromhex(data)
        if reply is not None:
            hdr,body=unseal(reply)
            results[hdr[0]]+=1
            if hdr[0]!=LIVE and (hdr[0]!=READ or hdr[1] in (0,149,199)) and len(notes)<40:
                notes.append(dict(case=label,period=j,reply=hdr[0],index=hdr[1],payload=body.hex()))
        check(reply==answer,(label,j,'reply',data,answer.hex() if answer else '-'))
        answer=None
        # History stores chronological records. No emulated addresses.
        level=alarm | (why & ~prev_reason)
        fresh=bool(level & ~prior)
        tx=step.offer and any(step.request)
        op,k=decode(step.request,step.session,seq,event,j) if tx else (0,0)
        manual=op==START
        free=saved is None and remaining==0 and seq<65535
        trigger=free and (fresh or manual)
        due=j%stride==0
        controls=[prev,active,ok,step.n>1,step.command,step.hard!=328,1,0,
                  manual,trigger,fresh,due,remaining>0,saved!=None,bank,first!=None]
        check(len(controls)==len(FLAGS),'format')
        flags=sum(int(v)<<(15-i) for i,v in enumerate(controls))
        sample=struct.pack('>IHH',j,level,flags)+step.raw
        if tx:
            answer=response(NO,k)
            if op==STATUS and k==0:
                answer=response(op,k,struct.pack(PACKED,step.session,j,seq,event,first_seq,
                        first_cause,mask,mark,lost,overlap,extent,remaining<<2))
            if op==STATUS and k==1:
                info=[early,0,live,first!=None,saved!=None,bank,remaining>0,free]
                status=sum(int(v)<<(7-i) for i,v in enumerate(info))
                answer=response(op,k,struct.pack('>II16x8B',step.session,j,origin,head,min(149,len(entries)),
                    every,next_live,stride,1,status))
            if op==START and trigger:answer=response(op,k)
            if op==READ and saved!=None and k<len(saved):answer=response(op,k,saved[k])
            if op==FIRST and first!=None:answer=response(op,k,first)
            if op==CLEAR and (saved!=None and step.idle and step.hard!=328 and not active
                              and not step.command and not level and max(event,seq)<65535):
                answer=response(op,k)
                saved=first=None;mask=first_seq=first_cause=early=0
            if (op==RUN and k>0) or op==PAUSE:answer=response(op,k)
        if fresh:
            if first==None:first=sample;first_seq=j;first_cause=level
            event=min(event+1,65535);mask|=level
        if not free and (fresh or manual):overlap=min(overlap+1,65535)
        if due or fresh or trigger:
            if live:
                if next_live==0:
                    if not step.offer or tx:lost+=1
                    else:answer=response(LIVE,0,sample)
                    next_live=every-1
                else:next_live-=1
            entries.append(sample)
            head=(head+1)%256
            if trigger:
                entries=entries[-150:]
                early=int(len(entries)<150)
                extent=len(entries)+50
                origin=(head-len(entries))%256
                mark=j;seq+=1;remaining=50
            elif remaining:
                remaining-=1
                if not remaining:
                    saved=entries;entries=[];bank^=1;head=0
                    check(len(saved)==extent,'snapshot size')
            if len(entries)>256 and not remaining:entries=entries[-256:]
        if op==RUN and k:live=1;every=k;next_live=0
        if op==PAUSE:live=0
        prior=level;prev_reason=why;prev=active
    return dict(case=label,stride=stride,slots=len(steps),replies=sum(results.values()),
            streaming=results[LIVE],frozen=results[READ],incident=results[FIRST],cleared=results[CLEAR],
            rejected=results[NO],lost=lost,snapshot=seq,events=event,overlap=overlap,short=early,
            active=eligible,first_vote=start,first_alarm=code),notes

def compile_model(stride):
    check(stride in (1,30),'scope rate')
    flags=['-DREVE_TEST','-DE_TWIN']
    if stride!=30:flags+=["-GSTRIDE=6'd1"]
    return f.compile_model(TOP,SOURCES,BENCH,flags)


def exercise(stride,include):
    exe=compile_model(stride)
    samples=[('commands',list(synthetic(stride))),('early',list(short(stride)))]
    if include:samples.extend(physical())
    with tempfile.TemporaryDirectory(dir=OUT) as td:
        a,b=f.Path(td)/'test.in',f.Path(td)/'test.out'
        with a.open('w') as fp:
            for k,items in samples:
                fp.writelines(p.line() for p in items)
        result=f.simulate(exe,a,b,timeout=480)
        edges=int(result.split()[-1])
        rows=[];notes=[]
        with b.open() as fp:
            for label,items in samples:
                row,brief=audit(label,items,fp,stride)
                rows.append(row)
                if label in ('commands','early'):
                    print(row,flush=True)
                    notes.extend(brief)
            check(next(fp,None) is None,'trailing slots')
        check(edges==sum(r['slots']*800+8 for r in rows),'clock coverage')
        return rows,notes,dict(input=digest(a),reply=digest(b),edges=edges,
                    design=json.loads((exe.parent/'inputs.json').read_text()))


def run(record=False,quick=False):
    versions={}
    rows=[];notes=[]
    for stride in (30,1):
        group,detail,versions[str(stride)]=exercise(stride,not quick)
        rows.extend(group)
        notes.extend(dict(stride=stride,**v) for v in detail)
    if quick:return
    files=cc.write('scope',[('runs',rows,False),('examples',notes,False)],record)
    receipt('scope',INPUTS,dict(build=versions,slots=sum(z['slots'] for z in rows),
            frames=sum(z['replies'] for z in rows),observations=sum(v['edges'] for v in versions.values())),
            record,files)


if __name__=='__main__':
    q=argparse.ArgumentParser(description=__doc__)
    q.add_argument('--record',action='store_true')
    q.add_argument('--quick',action='store_true')
    run(**vars(q.parse_args()))
