"""Exercise voter and recorder with independently timestamped drive periods."""
import argparse
from dataclasses import dataclass, replace
from itertools import product
import tempfile
from .pacing import f,rec,cc,check,OUT,digest,receipt,compile_both,json,INPUTS as PARENTS
INPUTS=[*PARENTS,__file__]


@dataclass(frozen=True)
class Track:
    group:str
    oscillator:int
    motor:int
    phase:int=0
    trim:int=0
    jitter:int=0
    bad:str=''
    length:int=360


def tests(kind):
    # Include no drift, opposition and a common source at either extreme.
    for ob,drive in product((-100,0,100),repeat=2):
        yield Track('fixed_rate',ob,drive,length=420)
    if kind=='fixed':return
    for m,d,s in product((-100,100),(-100,100),(-1,1)):
        for k in (-1,0,1):
            yield Track('sweep',m,d,3*k,s,1,length=1802)
    for s in (1,-1):
        yield Track('journal',s*100,-s*100,0,s,1)
        for error in (1000,4000):
            yield Track('excess',0,s*error,bad='rate')
        for fault in ('lost','twice','packet','hard','end','high','stop'):
            yield Track('test',s*100,-s*100,bad=fault)
    yield Track('early_watch',0,-625,bad='end')


def model(t,kind):
    check(abs(t.trim)<=1,'multiple timing quanta in one slot')
    if t.group=='journal':
        periods=list(rec.synthetic(30))
    else:
        periods=[rec.Period(j,rec.test_frame(j,t.bad=='packet' and j==120),
            request=rec.command(rec.RUN,1) if j==4 else bytes(12),
            offer=int(j<60 or j>200),hard=193 if t.bad=='hard' and j==120 else -1,
            command=int(t.bad!='stop' or j<120))for j in range(t.length)]
    # Model unchanged oscillator periods using integer arithmetic. Ppm
    # numerator/denominator converts 480 MHz ticks into observer cycles.
    motor=start=net=0
    result=[]
    low=1000000+t.oscillator
    high=20*(1000000+t.motor)
    for j,p in enumerate(periods):
        changed=120*8000 if t.bad=='rate' else 0
        base=(min(motor,changed)//20)*(1000000+t.motor) if changed else 0
        turns=max(0,motor-changed)*low+base*20
        marker=(turns+high//2)//high+10+t.phase-start
        if t.jitter:
            marker+=(-1,1,1,-1,0,1,-1)[j%7]
        if j==120 and t.bad=='lost':marker=-1
        extra=15 if j==120 and t.bad=='twice' else -1
        p=replace(p,marker=marker)
        mode=int(j==120 and t.bad=='high')+2*int(j>120 and t.bad=='high')
        args=p.line().split()
        if t.bad=='end' and j>120:args[10]='0'
        line=' '.join(args+[str(extra),str(mode)])+'\n'
        # A return first sampled on edge t enters the phase test two clocks later.
        votes=[k for k in [marker,extra] if 4<=k<=16]
        trim=(int(votes[-1]>10)-int(votes[-1]<10)) if votes and kind=='track' else 0
        n=400+trim
        net+=trim
        ref=turns/high-start
        per=((119.-ref)*high/low)
        result.append(dict(p=p,n=n,net=net,line=line,ref=ref,select=per,first=start))
        if j%60==59:net=0
        start+=n
        # Alternate sign each 17 ms. At most 8 corrections per ms, a
        # maximal burst with one pulse altered in each of 8 triplets.
        adjust=t.trim*(-1 if j//1020%2 else 1) if j%60<24 and j%3==1 else 0
        motor+=8000+adjust*16
    return result


def results(kind,idx,t,events,source):
    seen=[];detail=[]
    cut=code=first=reason=-1
    peak=min_phase=0
    for j,event in enumerate(events):
        n,end,rest=next(source).split(maxsplit=2)
        n,end=int(n),int(end)
        check(n==event['n'],(kind,t,j,n,event))
        seen.append(rest)
        before,on,ok,flags,why,active,dur,data=rest.split()
        if int(active) and first<0:first=j+1
        if end>=0 and cut<0:cut=event['first']+end;code=j
        if int(why) and reason<0:reason=int(why)
        if (j in (0,49,60,119,120,121,len(events)-1) or j==code or
           (j<150 and n!=400 and t.group=='fixed_rate')):
            detail.append(dict(mode=kind,id=idx,j=j,marker=event['p'].marker,length=n,
                 net=event['net'],phase=event['ref'],earliest=event['select'],
                 start=before,at328=on,after=active,alarm=flags,reason=why,off=end))
        peak=max(peak,event['ref'])
        min_phase=min(min_phase,event['ref'])
    scope_cases=0
    if t.group=='journal':
        journal,_=rec.audit('journal',[v['p']for v in events],iter(seen),30)
        scope_cases=journal['frozen']
        check(scope_cases==200,journal)
    check(first==50,('start',kind,t,first))
    action=events[120]['first']
    elapsed=0 if cut<0 else cut-action
    if t.bad:
        check(cut>=0,('missed',t))
        if t.bad in ('high','end'):
            check(0<elapsed-32<=47992,('expired',t,elapsed))
        if t.bad=='packet':check(elapsed==318,('packet',t,elapsed))
        if t.bad=='lost':check(elapsed==19,('absence',t,elapsed))
        if t.bad=='twice':check(elapsed==17,('extra',t,elapsed))
        if t.bad=='hard':check(elapsed==193,('veto',t,elapsed))
        if t.bad=='stop':check(elapsed==0,('command',t,elapsed))
    elif t.group!='journal':
        check((cut<0)==(kind=='track' or t.motor==t.oscillator),('drift failure',t,cut))
    return dict(mode=kind,id=idx,**vars(t),slots=len(events),ticks=sum(x['n']for x in events),
           short=sum(x['n']==399 for x in events),long=sum(x['n']==401 for x in events),
           max_net=max(abs(x['net'])for x in events),min_offset=min_phase,max_offset=peak,
           earliest=min(x['select'] for x in events),latest=max(x['select']for x in events),
           on=first,off=code,why=reason,when=cut,delay=elapsed,histories=scope_cases),detail


def run(record=False):
    binaries,hashes=compile_both()
    info={};out=[];details=[]
    for kind,exe in binaries.items():
        specs=list(tests(kind))
        with tempfile.TemporaryDirectory(dir=OUT) as td:
            a,b=f.Path(td)/'return.in',f.Path(td)/'return.out'
            with a.open('w') as stream:
                for spec in specs:stream.writelines(e['line']for e in model(spec,kind))
            edges=int(f.simulate(exe,a,b,timeout=480).split()[-1])
            with b.open() as lines:
                for idx,spec in enumerate(specs):
                    row,points=results(kind,idx,spec,model(spec,kind),lines)
                    out.append(row)
                    details.extend(points)
                check(next(lines,None) is None,'extra periods')
            check(edges==sum(q['ticks']*2+8 for q in out if q['mode']==kind),'clock coverage')
            info[kind]=dict(in_bytes=digest(a),out_bytes=digest(b),edges=edges,
                       build=json.loads((exe.parent/'inputs.json').read_text()))
            print(kind,edges,flush=True)
    files=cc.write('slip_clock',[('cases',out,False),('markers',details,False)],record)
    receipt('slip_clock',INPUTS,dict(programs=info,source=hashes),record,files)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--record',action='store_true')
    run(**vars(cli.parse_args()))
