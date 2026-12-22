"""Present the bytes individually to the upstream FPGA monitor and check manual permission."""
import argparse
from dataclasses import dataclass,replace
from functools import lru_cache
from pathlib import Path
import csv
import tempfile
import json
from . import standing as s,slip_clock as q,renewal_fit as fit,split_fit as alternate
from .renewal_fit import f,cc,receipt,EVIDENCE,digest
from .records import OUT,check

JOB='renewed.cpp'
INPUTS=[*alternate.INPUTS,alternate.__file__,s.__file__,q.__file__,f.LAB/JOB,s.HEADER,
        EVIDENCE/'standing.json',__file__]
COLS='case epoch start end select done accepted first off last count blocked reason active adjusted'.split()
STOP=3*24000+390
TRIP=206


@dataclass(frozen=True)
class Case:
    name:str
    bit:int=-1
    ppm:int=0
    trim:int=0
    origin:int=0
    length:int=7


def scenarios(quick):
    for side in (0,-1,1):
        yield Case('valid',ppm=side*100,trim=-side,length=9 if quick else 40)
    for name in ('no_ack','no_first','open','high','replay','early','pulse','timeout',
            'test','sensor','wrong_install','common_wrong','boot_reset','wrong_session',
            'payload','profile','axis','mode','when','seq','version','bad_recur','second'):
        yield Case(name)
    if not quick:
        for k in range(384):yield Case('bit',bit=k)
        yield Case('increment',length=265)
        yield Case('origin',origin=18446744073709549000)
        for k in range(7):
            yield Case('marginal_expiry',ppm=(k-3)*31,trim=1 if k>=3 else -1)
            yield Case('phase_conflict',ppm=(k-3)*23,trim=-1 if k>=3 else 1)


def spec(t):
    p=s.Role(first=t.origin or s.HOME,duration=2000,axis=5,profile=7,session=0xa99ef0fe908b5471)
    bad=replace(p,session=p.session-100,axis=14,profile=3)
    old=replace(p,session=p.session-1)
    ref=s.message(bad if t.name in ('wrong_install','common_wrong') else
                  old if t.name=='boot_reset' else p,0)
    packets=[]
    for j in range(t.length):
        body=s.message(bad if t.name=='common_wrong' else old if t.name=='boot_reset' else p,2*j,
                       when=(p.first+1000*j)&s.MAX)
        if t.name=='no_first' and j==0:body=bytes(48)
        if j==3 or (t.name=='second' and j==4):
            event=t.name
            if event in ('phase_conflict','marginal_expiry','open','second'):body=bytes(48)
            if event=='high':body=bytes([255])*48
            if event=='replay':body=packets[-1]
            if event=='early':body=s.message(p,2*j+2)
            if event=='wrong_session':body=s.message(p,2*j,token=p.session-1)
            if event=='payload':body=s.message(p,2*j,x=16)
            if event in ('profile','axis','mode','when','seq','version'):
                body=s.message(p,2*j,**{event:0})
            if t.bit>=0:
                b=bytearray(body)
                b[t.bit//8]^=1<<(t.bit%8)
                body=bytes(b)
        if t.name=='bad_recur'and j>=3:body=packets[2]
        packets.append(body)
    return ref,packets


@lru_cache(maxsize=24)
def sensor(ppm,trim,trip,length):
    steps=q.model(q.Track('clock',ppm,-ppm,phase=0,trim=trim,jitter=int(bool(ppm)),
                         length=60*length),'track')
    text=[];control=0
    for k in range(length):
        group=steps[k*60:k*60+60]
        def datum(u):
            p=u['p']
            return f"{p.marker} {u['n']} {q.rec.test_frame(p.n,p.n==trip).hex()}\n"
        text.append(''.join(datum(u)for u in group))
        control+=sum(z['n']for z in group)
    return text,control


def emit(stream,idx,t):
    ref,commands=spec(t)
    loss,hard,withdraw=[STOP if t.name==k else -1 for k in ('timeout','pulse','test')]
    trip=TRIP if t.name=='sensor' else -1
    stream.write(f"{idx} {t.length} {loss} {hard} {withdraw} {trip} {int(t.name!='no_ack')} {ref.hex()}\n")
    steps,total=sensor(t.ppm,t.trim,trip,t.length)
    for packet,pins in zip(commands,steps,strict=True):stream.write(packet.hex()+'\n'+pins)
    return total


def assess(t,idx,seq):
    for j,r in enumerate(seq):
        check(r['case']==idx and r['epoch']==j and r['done']==r['select']+1537 and
              19180<=r['select']<=19220 and r['done']<=22678,('renewal window',r))
        if r['accepted']!=-1:check(r['accepted']==r['start'],'off grid')
    last=seq[-1]
    name=t.name
    if name in ('no_first','wrong_install'):
        check(last['count']==0 and last['first']==-1,'bad setup accepted')
    elif name=='origin':
        check(last['count']==2 and last['off']>=0,('wrap',last))
    elif name in ('valid','increment','boot_reset','common_wrong','no_ack'):
        check(last['count']==t.length-1 and last['off']==-1 and (
             (last['first']==-1)==(name=='no_ack')),('healthy',last))
    else:
        if name in ('pulse','sensor','test'):
            check(last['count']==t.length-1,('retained network',last))
            check(last['off']==(TRIP*400+318 if name=='sensor'else STOP),('late veto',last))
        elif name=='timeout':
            check(last['count']==3 and last['off']==STOP,('qualification',last))
        else:
            check(last['count']==3 and seq[4]['accepted']==-1 and last['blocked'] and
                  last['off']-last['last']<=47992,('silence and expiry',last))
        check(0<last['first']<last['off'],'no withdrawal')
    return dict(**vars(t),case=idx,first=last['first'],cut=last['off'],grants=last['count'],
           delay=-1 if last['off']<0 else last['off']-seq[3]['last'],blocked=last['blocked'],
           active=sum(v['active']for v in seq),corrections=last['adjusted'],
           auth_gap=int(name in ('common_wrong','boot_reset')))


def program(design):
    dest,keys=design.inputs()
    # The top-level input name "reference" is reserved by this C++ model.
    # Change only the external pin name. Keep instance port names unchanged.
    verilog=(dest/'renewed.sv').read_text()
    wrapper=fit.p.change(verilog,[('qualified,reference,incoming','qualified,serial_id,incoming'),
                                  ('.reference(reference)','.reference(serial_id)')])
    pin=dest/'audit_top.sv'
    pin.write_text(wrapper)
    keys[pin.name]=digest(pin)
    files=[pin if k=='renewed.sv' else dest/k for k in design.SOURCES]
    return f.compile_model('e_renewed',files,JOB,['-DREVE_TEST','-DE_AUDIT']),keys


def run(record=False,quick=False,split=False):
    check(not(quick and record),'short test')
    exe,keys=program(alternate if split else fit)
    tag='split' if split else 'renewal'
    groups=list(scenarios(quick))
    results=[];details=[]
    with tempfile.TemporaryDirectory(dir=OUT)as wd:
        a,b=Path(wd)/'entry',Path(wd)/'output'
        with a.open('w')as fp:
            slots=sum(emit(fp,i,t)for i,t in enumerate(groups))
        levels=int(f.simulate(exe,a,b,timeout=1500).split()[-1])
        check(levels==2*slots+8*len(groups),'edge count')
        with b.open()as fp:
            words=csv.reader(fp)
            for idx,t in enumerate(groups):
                rows=[dict(zip(COLS,map(int,next(words)),strict=True))for _ in range(t.length)]
                results.append(assess(t,idx,rows))
                details+=rows
            check(next(words,None)is None,'trailing permission')
        print(len(groups),levels,len(details))
        if quick:return
        files=cc.write(tag,[('trials',results,False),('dates',details,True)],record)
        receipt(tag,INPUTS,dict(design=keys,source=digest(a),replay=digest(b),
               build=json.loads((exe.parent/'inputs.json').read_text()),levels=levels),record,files)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--record',action='store_true')
    cli.add_argument('--quick',action='store_true')
    cli.add_argument('--split',action='store_true')
    run(**vars(cli.parse_args()))
