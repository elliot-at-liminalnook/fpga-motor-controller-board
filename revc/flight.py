"""Check a non-blocking two-bank recorder against independent deques and real Thumb code."""
import argparse
from collections import deque
from random import Random
from . import arm_tools,exchange as ex,earlier,m4run
from .held import HERE,EVIDENCE,need,digest,canonical,data_hash
from .baseline import save,tab
from .variants import unique

FILES=('m4/step.c','m4/execute.hpp','m4/record.c','m4/tap.hpp','m4/trace_cost.hpp','m4/log_trial.cpp')
MASK=(1<<32)-1
SESSION=4170055
TRIGGER,POP,IDLE,CLEAR,ERROR,STREAM,SEAL=(1,2,4,8,16,32,64)
FIELDS=('case k sent flags data state count level id saved left partial pinned serial fault when '
        'tag first all_codes drops missing denied skipped unavailable stale cycles').split()


def compile_log(wd,tool,info,restricted=True):
    target=m4run.THUMB+(['-mllvm','-arm-restrict-it'] if restricted else [])
    info['recorder']=ex.single(wd,tool,'record','m4/record.c','record_step',target)
    cost=earlier.table(tool('objdump','-d','record.o'))
    (wd/'record.cost').write_text(cost)
    info['costs']=data_hash(cost.encode())


def execute(text):
    with arm_tools.runtime() as (wd,tool,info):
        (wd/'m4').mkdir()
        info['sources']={f:digest(HERE/f) for f in (*FILES,'flight.py','exchange.py','earlier.py','service.py')}
        for name in FILES:(wd/name).write_bytes((HERE/name).read_bytes())
        old={}
        path=wd/'m4/record.c'
        current=path.read_text()
        earlier_source=unique(current,'    unsigned active_codes;\n','')
        earlier_source=unique(earlier_source,'''    if(x->code & ~r->active_codes)r->fault_serial=log_add(r->fault_serial,1);
    r->active_codes=x->code;
    if(fresh) {''','''    if(fresh) {
        r->fault_serial=log_add(r->fault_serial,1);''')
        path.write_text(earlier_source)
        compile_log(wd,tool,old,False)
        tool(*m4run.CXX,'m4/log_trial.cpp','-l:libunicorn.so.2','-o','simulation')
        (wd/'stimulus').write_text(text)
        # Two calls suffice. Only the first requests a snapshot. The
        # second reads an empty live queue and must leave "skipped" at zero.
        (wd/'probe').write_text('few 2 123 1 1 0\n1 2 3 4 1 3 0 1 0 0 0\n5 6 7 8 2 13 0 2 0 0 0\n')
        negative=tool('bash','-ec','./simulation rw <probe >/dev/null 2>diagnostic || test "$?" = 10; cat diagnostic')
        need(negative.splitlines()==['step 1 tick 2 flags 2 code 0','at byte 108 got 1 expected 0',
                                      'at byte 4 got 16 expected 0'],'Review combined observer '+negative)
        failure=['one 148 4170055 1 256 0',*(' '.join(map(str,entry)) for entry in sequence('one',148))]
        (wd/'second').write_text('\n'.join(failure)+'\n')
        second=tool('bash','-ec','./simulation w <second >/dev/null 2>diagnostic || test "$?" = 10; cat diagnostic')
        need(second.splitlines()==['step 147 tick 4294965908 flags 98 code 0',
                                    'at byte 92 got 65 expected 64'],'Review write observer '+second)
        # A distinct functional defect. An acknowledgment prepared while
        # only one cause was known must not erase the next one.
        (wd/'stale').write_text('ack 4 123 1 1 0\n'+
                ''.join(f'1 2 3 4 {k} 3 {reason} {action} 1 123 1\n'
                        for k,(reason,action) in enumerate([(1,0),(1,0),(2,0),(0,12)])))
        def stale():
            line=tool('bash','-ec','exec ./simulation none <stale').splitlines()[3].split()
            return [int(line[FIELDS.index(k)]) for k in ('flags','state','serial','fault','all_codes')]
        old.update(combined_discrepancy=negative.splitlines(),write_discrepancy=second.splitlines(),
                   probe=digest(wd/'probe'),second=digest(wd/'second'),stale=stale())
        need(old['stale']==[4,0,1,0,0],'Stale clear mutation')
        path.write_text(current)
        tool(*m4run.CXX,'m4/log_trial.cpp','-l:libunicorn.so.2','-o','simulation')
        unrestricted={}
        compile_log(wd,tool,unrestricted,False)
        untraced=tool('bash','-ec','exec ./simulation none <stimulus')
        unrestricted.update(unwatched=data_hash(untraced.encode()))
        compile_log(wd,tool,info)
        info.update(legacy=old,stale=stale(),clear_trial=digest(wd/'stale'))
        need(info['stale']==[2,2,2,1,3],'Second cause erased')
        result=tool('bash','-ec','exec ./simulation rw <stimulus')
        write=tool('bash','-ec','exec ./simulation w <stimulus')
        other=tool('bash','-ec','exec ./simulation r <stimulus')
        plain=tool('bash','-ec','exec ./simulation none <stimulus')
        need(result==other==write and result.rsplit('\nstats ',1)[0]==plain.rsplit('\nstats ',1)[0],
             'Observer changed emulated execution')
        def functional(value):
            return [s.rsplit(' ',1)[0] for s in value.splitlines()[:-1]]
        need(functional(result)==functional(untraced),'Unrestricted build and traced build disagree')
        info.update(read=data_hash(other.encode()),write=data_hash(write.encode()),
                    unwatched=data_hash(plain.encode()),unrestricted=unrestricted)
    info.update(stimulus=data_hash(text.encode()),output=data_hash(result.encode()))
    return result,info

def folded(words,initial=0):
    for n in words:initial=((initial^n)*16777619)&MASK
    return initial


def scenarios():
    yield 'ready',8200,10,150,50
    yield 'blocked',8200,10,150,50
    yield 'failed',8200,10,150,50
    yield 'quiet',8200,10,150,50
    yield 'one',3000,1,256,0
    yield 'fast',5500,1,128,128
    yield 'gaps',7200,10,150,50
    yield 'races',4000,2,201,41
    yield 'slow',7000,20,175,75


def sequence(key,count):
    data=Random(64200017)
    extra=Random(217002)
    tick=0xfffffa00
    for k in range(count):
        payload=[data.getrandbits(32) for _ in range(4)]
        flags=0 if key=='quiet' else STREAM
        if key=='failed':flags|=ERROR
        if key!='blocked' and k%20<2:flags|=POP
        code=release=ack=0
        session=SESSION
        tick=(tick+1)&MASK
        if k==2777:flags|=TRIGGER
        if k==2882:flags|=TRIGGER|CLEAR|IDLE
        if k==3303:flags|=CLEAR
        if k in (3321,3322,3323,3400,3488,3489,3490):
            flags|=IDLE|CLEAR
            release=1
        if k==3321:session^=8
        if k==3322:release=99
        if k==3323:flags&=~IDLE
        if k==3400:code=64
        if k==3401:code=32
        if k==3488:ack=1
        if k==3489:ack=2;session^=1
        if k==3490:ack=2
        if k==6011:code=2;flags|=TRIGGER|IDLE|CLEAR
        if k==6012:code=4
        if k==6227:flags|=SEAL
        if key=='gaps':
            if k in (2100,3067,6040):tick=(tick+17)&MASK
            if k==4724:tick=(tick-1)&MASK
            if k==4828:tick=(tick-7)&MASK
        if key in ('one','fast','slow','races'):
            a=extra.getrandbits(16)
            if a%71==0:flags|=TRIGGER
            if a%41==0:flags|=IDLE|CLEAR;release=extra.randint(1,3);ack=1
            if a%103==0:code=1<<(a%8)
            if a%313==0:flags|=SEAL
            if a%11==0:flags|=ERROR
            if a%3==1:flags|=POP
        yield (*payload,tick,(k*8400)&MASK,code,flags,release,session,ack)


def reference(key,count,step,before,after):
    # Use lists for triggered samples and a single logical history.
    # No circular addresses or shared state with the C program.
    running=deque(maxlen=256)
    queue=deque()
    snap=[]
    pending=None
    fixed=False
    partial=False
    first=None
    mask=0
    last=None
    active=set()
    serial=accepted=lost=missing=denied=ignored=errors=stale=continuous=0
    fingerprint=0
    for k,inputs in enumerate(sequence(key,count)):
        payload=inputs[:4]
        tick,tag,code,flags,release,session,ack=inputs[4:]
        issue=0
        event=bool(flags&TRIGGER)
        causes={j for j in range(32) if (code>>j)&1}
        serial+=bool(causes-active)
        active=causes
        if code and first is None:
            first=(code,tick,tag,folded(payload))
            event=True
        mask|=code
        if flags&CLEAR:
            if fixed and (release,session,ack)==(accepted,SESSION,serial) and (
                    flags&IDLE) and not code and not event:
                first=None
                mask=0
                snap=[]
                fixed=partial=False
                fingerprint=0
                issue|=4
            else:denied+=1;issue|=2
        if last is not None and (tick-last)&MASK!=1:
            age=(tick-last)&MASK
            if 1<age<1<<31:missing+=age-1
            else:stale+=1
            continuous=0
            if pending is not None:partial=True
            issue|=8
        last=tick
        message=None
        if flags&ERROR:errors+=1
        elif flags&POP and queue:message=queue.popleft()
        if k%step==0:
            running.append(payload)
            continuous+=1
            if flags&STREAM:
                if len(queue)==32 or flags&ERROR:lost+=1
                else:queue.append(payload)
            if pending is not None:
                snap.append(payload)
                pending-=1
        if event:
            if fixed or pending is not None:ignored+=1;issue|=16
            else:
                accepted+=1
                snap=list(running)[-before:]
                pending=after
                partial=continuous<before
        if pending is not None and (not pending or flags&SEAL):
            partial|=bool(pending)
            fixed=True
            fingerprint=folded((word for block in snap for word in block),2166136261)
            running.clear()
            continuous=0
            issue|=32
            pending=None
        yield [k,int(message is not None),issue,folded(message or ()),
               2 if fixed else int(pending is not None),len(running),len(queue),accepted,len(snap),
               pending or 0,int(partial),fingerprint,serial,*(first or (0,0,0,0)),mask,
               lost,missing,denied,ignored,errors,stale]


def verify(record=False):
    inputs=[]
    for name,n,step,before,after in scenarios():
        inputs.append(f'{name} {n} {SESSION} {step} {before} {after}')
        inputs.extend(' '.join(map(str,entry)) for entry in sequence(name,n))
    text,info=execute('\n'.join(inputs)+'\n')
    stream=iter(text.splitlines())
    points=[]
    cases=[]
    for args in scenarios():
        name,n,step,before,after=args
        high=sent=0
        for wanted in reference(*args):
            tag,*nums=next(stream).split()
            values=list(map(int,nums))
            need(tag==name and values[:-1]==wanted,f'Mismatch {name} {wanted} {values}')
            row=dict(zip(FIELDS,[tag,*values],strict=True))
            k=row['k']
            high=max(high,row['cycles'])
            sent+=row['sent']
            if k in (0,n-1,2777,3270,3400,3488,3490,6011,6227) or (row['flags']&36):
                points.append(row)
        cases.append(dict(name=name,frames=n,period=step,pre=before,post=after,delivered=sent,
                          max_cycles=high,**{k:row[k] for k in FIELDS[6:-1]}))
    need(cases[0]['drops']==0 and cases[1]['drops']==788 and cases[2]['drops']==820,'Loss accounting')
    need(cases[6]['missing']==51 and cases[6]['stale']==2,'Counter wrap and gaps')
    need(cases[0]['serial']==4 and cases[0]['all_codes']==6,'Recognize recurring events')
    for k in ('pinned','saved','first','serial','fault','partial'):
        need(len({r[k] for r in cases[:4]})==1,'Flow changed snapshot')
    tag,*values=next(stream).split()
    need(tag=='stats' and next(stream,None) is None,'Final summary')
    info.update(dict(zip(('bytes','stack','busy','nominal','calls','malformed'),map(int,values),strict=True)))
    need(info['calls']==sum(a[1] for a in scenarios())+17 and info['malformed']==16,'Coverage')
    info['tables']=[data_hash(tab(x).encode()) for x in (cases,points)]
    save(EVIDENCE/'flight.csv',tab(cases),record)
    save(EVIDENCE/'flight-points.csv',tab(points),record)
    save(EVIDENCE/'flight.json',canonical(info),record)
    print(info['calls'],'steps. Maximum cost',info['busy'],'clocks,', info['bytes'],'bytes')


if __name__=='__main__':
    cmd=argparse.ArgumentParser(description=__doc__)
    cmd.add_argument('--record',action='store_true')
    verify(cmd.parse_args().record)
