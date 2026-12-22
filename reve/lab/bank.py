"""Rotate the acquisition boundary so the drive and reporter read the same banks."""
import argparse
import ctypes as ct
from pathlib import Path
import struct
import tempfile
import numpy as np
from . import panel as p,report_budget as rb,clock_manual as rm
from .panel import cc,thumb,receipt,check,OUT,EVIDENCE

SUBJECT='reve/lab/bank.c'
HEADERS=[*p.HEADERS,rb.em.HEADER,rb.HEADER,'reve/controller/bank.h']
INPUTS=[*p.INPUTS,p.__file__,*rb.INPUTS,rb.__file__,HEADERS[-1],SUBJECT,__file__,rm.__file__,
        EVIDENCE/'panel.json',EVIDENCE/'report_clock.json']
BANDS=[(6,0,6,22),(7,6,13,26),(12,13,25,31)]


def source(rng,count):
    data=np.zeros(count,rb.DTYPE)
    data['x'][:]=rng.integers(15,4070,size=data['x'].shape)
    data['x'][:,:,0]=0xffff
    return data


def oracle(table,u):
    wire=u.astype(int)
    corrected=table[np.arange(3)[None,:,None],wire%4096]
    result=corrected.sum(axis=2)
    reject=np.any((wire>=4096)|(corrected==p.s.ex.INVALID),axis=(1,2))
    return np.column_stack((result,reject)).astype('<i4')


def images():
    rng=p.s.ex.g.rng('development',11007,'electronics',6180)
    _,table=p.s.ex.samples()
    records=[];rows=[]
    for bank in (0,1):
        for n,start,earliest,latest in BANDS:
            part=source(rng,2)
            items=part['x'][bank,:,start+1:start+n+1]
            epoch=378+bank
            def add(event,stamps=None,valid=1,ident=epoch,mode=n):
                if stamps is None:stamps=[(bank*25+earliest)%50]*3
                body=part.tobytes()+struct.pack('<7I',mode,ident,epoch,valid,*stamps)
                # Independent set-membership oracle, including the wrap.
                allowed={(bank*25+a)%50 for a in range(earliest,latest+1)}
                blocked=bool(set(stamps)-allowed)or valid!=1 or ident!=epoch or mode!=n
                answer=[0,0,0,1] if blocked else oracle(table,items[None])[0]
                sticky=int(rng.choice([0,0,2,128]))
                state=struct.pack('<I',sticky)+bytes(16)
                result=struct.pack('<I4i',sticky|int(answer[3]),*answer)
                records.append(table.tobytes()+body+state+result)
                rows.append(dict(n=n,bank=bank,event=event,denied=int(blocked),error=int(answer[3])))
            add('ordinary')
            add('alias_50')
            add('status',valid=0)
            add('stale',ident=epoch-2)
            add('unexpected',mode=22)
            for j in range(3):
                for t in [earliest-1,earliest,earliest+1,latest,latest+1,earliest+25,50,51]:
                    markers=[(bank*25+earliest)%50]*3
                    markers[j]=(bank*25+t)%50 if t<50 else t
                    add('position',markers)
            for k in range(n):
                for j in range(3):
                    items[:]=20
                    items[j,k]=1
                    add('rail')
                    items[j,k]=(4096<<((k+j)%4))+300
                    add('upper')
    head=thumb.HEADER.pack(0x414d3445,len(records),32768,16384+360+28,4,16)
    return head+b''.join(records),rows


def cost():
    data,rows=images()
    with tempfile.TemporaryDirectory(dir=OUT) as wd:
        path=Path(wd)/'bank.dat'
        path.write_bytes(data)
        times,info=thumb.execute(path,SUBJECT,HEADERS,cpu='m7',save='bank.asm')
    full=[dict(**r,**t)for r,t in zip(rows,times,strict=True)]
    totals=[dict(**keys,calls=len(batch),**{k:max(t[k]for t in batch)for k in
                ('instructions','transfers','table','optimistic','busy')})
                for keys,batch in cc.group(full,['n'])]
    print(totals,flush=True)
    return full,totals,info


def library():
    path,info=rb.host.build('bank',[SUBJECT],c=True,shared=True)
    fn=ct.CDLL(str(path)).run_bank
    ptr=ct.c_void_p
    fn.argtypes=[ptr,ptr,ptr,ct.c_uint,ptr,ptr]
    fn.restype=ct.c_uint
    _,table=p.s.ex.samples()
    def check_trial(motor,event,index,x,expected,tags):
        count=len(x)
        data=np.zeros(count,rb.DTYPE)
        data['x'][:,:,1:]=x['x']
        for field in ('center','displacement','packet','tag'):data[field]=x[field]
        out=np.zeros((count,12),'u1')
        sums=np.zeros((count,3,4),'<i4')
        nc=fn(table.ctypes.data,rb.wire.CRC.ctypes.data,data.ctypes.data,count,
              sums.ctypes.data,out.ctypes.data)
        check(np.array_equal(out,expected),('telemetry',motor,event))
        for group,(n,start,_,_)in enumerate(BANDS):
            truth=oracle(table,x['x'][:,:,start:start+n])
            check(np.array_equal(truth,sums[:,group]),('converted sum',motor,event,group))
        check(nc==sums[:,:,3].sum(),'rejections')
        return dict(motor=motor,event=event,index=index,pulses=count,
                    sum_groups=3*count,rejected=nc,flagged=int((out[:,10]!=160).sum()))
    return check_trial,info


def run(record=False,workers=1,quick=False):
    work,timing,info=cost()
    test,compiler=library()
    x,expected=rb.challenge()
    examples=[test('synthetic','edge',0,x,expected,None)]
    if quick:
        check(not record,'partial coverage')
        return
    trials,model=rb.em.d.experiments('confirmation',[11010],rb.em.collect,workers,extra=True)
    check(len(trials)==8*43,'cases')
    examples.extend(test(*recording)for recording in trials)
    files=cc.write('bank',[('work',work,True),('groups',timing,False),('streams',examples,False)],record)
    receipt('bank',INPUTS,dict(target=info,native=compiler,simulation=model,
             application='RM0433 rev 9 pp. 647–650, sec.15.5.6',manual=rm.SHA),record,files)
    print('pulses',sum(v['pulses']for v in examples),'groups',sum(v['sum_groups']for v in examples))


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    ap.add_argument('--quick',action='store_true')
    ap.add_argument('--workers',type=int,default=1)
    run(**vars(ap.parse_args()))
