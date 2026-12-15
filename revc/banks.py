"""Execute two-interval ADC memory layouts alongside the current loop."""
from dataclasses import replace
import argparse
import math
from . import magnetic as m, joined as j, earlier as e, acquired, m4run, service
from .held import EVIDENCE,HERE,WORK,need,canonical,data_hash,digest
from .baseline import save,rounded,tab

EXTRA=(*m.EXTRA,'m4/bank.h','m4/bank_test.hpp')
METHODS=('scalar','packed')
SIZES=(6,7,20)
SNAPSHOT=96


def rewrite(n,kind):
    # Change only the input type, bounds precondition and summation.
    # Keep all calibration, trip, control and pulse calculations shared.
    need(n in SIZES and kind in METHODS,'Unexpected bank program')
    src=(HERE/'m4/step.c').read_text()
    a=src.index('typedef struct {\n    unsigned sequence')
    b=src.index('} Measurements;')+len('} Measurements;')
    src=src[:a]+'#include "bank.h"\ntypedef SampleBank Measurements;'+src[b:]
    guard='if(!s->n || s->n>20 ||'
    need(src.count(guard)==1,'Current precondition changed')
    src=src.replace(guard,f'if(s->n!={n}u || !window_ready(in,{n}u) ||')
    a=src.index('    int v[5]={0};')
    b=src.index('    if(bad) h->fault|=2u;',a)
    func='sum_pairs' if kind=='packed' else 'sum_scalar'
    raw='    if(bad) h->fault|=2u;'
    need(src.count(raw)==1,'Invalid reading gate changed')
    # Invalid lanes can carry into the other half of a packed word.
    # Reject the entire window before comparison, angle or control.
    return (src[:a]+f'    int v[5];\n    unsigned bad={func}(in,{n}u,v);\n'
           +'    if(bad) {h->fault|=2u;out->stop=h->fault;return;}'+src[b+len(raw):])


def price(wd,tool,tag):
    assembly=tool('objdump','-d',tag+'.o')
    table=e.table(assembly)
    (wd/(tag+'.cost')).write_text(table)
    return dict(assembly=data_hash(assembly.encode()),costs=data_hash(table.encode()))


def build(wd,tool,n,mode):
    text=rewrite(n,mode)
    source='m4/'+mode+'.c'
    (wd/source).write_text(text)
    tool(*m4run.THUMB,source,'-o',mode+'.o')
    names=tool('nm','-S',mode+'.o').split()
    need(names[0]=='00000000' and names[2:]==['T','current_step'],'Bank calls external code '+str(names))
    need('R_ARM_' not in tool('objdump','-r','-j','.text',mode+'.o'),'Bank needs relocation')
    out=mode+'.text'
    tool('objcopy','-j','.text','-O','binary',mode+'.o',out)
    size=(wd/out).stat().st_size
    need(size==int(names[1],16),'Extra instructions')
    return dict(sha256=digest(wd/out),bytes=size,source=data_hash(text.encode()),**price(wd,tool,mode))


def trials(n):
    for motor in (('P','arm','H') if n==7 else ('H',)):
        for i,(case,velocity,demand) in enumerate([
                ('nominal',1.,'work'),('still',0.,'neg'),('turn',-2.,'pos'),
                ('quick',4.,'zero'),('high',1.,'peak'),('invert',1.,'work'),
                ('half',1.,'work'),('common',1.,'work')]):
            if motor=='H' and n!=6:
                t=m.setup('7' if n==7 else '20early','tone',demand,velocity,38.,case)
            else:
                t=j.Trial(j.setup(motor,3,8 if n==6 else 'spread',demand,velocity,38.,case))
            run=t.analog.run
            test=case if case in ('invert','half','common') else 'ok'
            run=replace(run,test=test,frames=320,origin=175,tail_n=110)
            yield replace(t,analog=replace(t.analog,run=run))


def evaluate(row,case):
    k,cut,last,stop,q,peak,*v=row
    need(last==case.stream.last and len(v)==12,'Last sample')
    r=dict(frame=int(k),cut=int(cut),last=int(last),stop=int(stop),q=q,peak=peak)
    for method in ('capture','original','scalar','packed'):
        for count in ('count','usual','busy'):
            value=v.pop(0)
            need(value>0 and value.is_integer(),'Path cost')
            r[method+'_'+count]=int(value)
    n=case.analog.run.n
    for budget in ('usual','busy'):
        position=r['capture_'+budget]
        start=max(cut+position,last)+service.COST_START
        for name in ('original','scalar','packed'):
            extra=SNAPSHOT if name!='original' else 0
            end=start+extra+r[name+'_'+budget]+service.RESERVED
            r[name+'_'+budget+'_left']=int(8400-end)
        # Require reading the metadata before even the next sample, at
        # least 12.5 ADC clocks before the next possible DMA write.
        r[budget+'_snapshot_left']=int(last+8400//n-start-SNAPSHOT)
    return r


def run(tests,wd,tool,n):
    raw=''.join(str(int(isinstance(t,m.Trial)))+' '+t.line() for t in tests)
    (wd/'cases').write_text(raw)
    result=tool('bash','-ec',f'exec ./simulation {n} <cases')
    (WORK/f'banks-{n}.txt').write_text(result)
    lines=iter(result.splitlines())
    records=[]
    for t in tests:
        frames=[]
        for k in range(t.analog.run.frames):
            r=evaluate(tuple(map(float,next(lines).split())),t)
            need(k==r['frame'],'Missing bank sample')
            frames.append(r)
        label,flags,adc,lost,escaped,hidden=next(lines).split()
        need(label==t.name,'Bank trace order')
        def maxv(key):return max(r[key] for r in frames)
        def minv(key):return min(r[key] for r in frames)
        table=dict(case=label,motor=t.analog.run.motor,groups=n,frames=len(frames),flags=int(flags),
                   damaged=int(adc),coherent=int(lost),accepted=int(escaped),hidden_A=float(hidden),
                   peak_A=maxv('peak'),stop=next((r['frame'] for r in frames if r['stop']),-1),
                   snapshot_left=minv('busy_snapshot_left'),capture=maxv('capture_busy'))
        for method in ('original','scalar','packed'):
            for tag in ('count','busy'):
                key=method+'_'+tag
                table[key]=maxv(key)
            for z in ('usual','busy'):
                key=method+'_'+z
                table[key+'_spare']=minv(key+'_left')
                table[key+'_late']=sum(r[key+'_left']<0 for r in frames)
        records.append(rounded(table))
    need(next(lines,None) is None,'Trailing results')
    return records,dict(stimulus=data_hash(raw.encode()),trace=data_hash(result.encode()))


def execute():
    rows=[]
    with m4run.test_program('banks.cpp',EXTRA) as (wd,tool,info):
        info['reader']=acquired.compile_collector(wd,tool,'m4/assemble.c')
        info['clocks']={tag:price(wd,tool,tag) for tag in ('step','collect')}
        cases={}
        for n in SIZES:
            programs={kind:build(wd,tool,n,kind) for kind in METHODS}
            print(n,[(k,v['bytes']) for k,v in programs.items()],flush=True)
            tests=list(trials(n))
            records,meta=run(tests,wd,tool,n)
            cases[str(n)]=dict(**meta,programs=programs)
            rows.extend(records)
            (WORK/'banks.csv').write_text(tab(rows))
    info.update(groups=cases,phase=SNAPSHOT,inputs={k:digest(HERE/k) for k in
            ('banks.py','joined.py','frontend.py','magnetic.py','sensing.py','quiet.py','acquired.py',
             'earlier.py','m4run.py','m4drive.py','service.py','ranges.py','stage.py')},
            profiles=digest(j.ranges.stage.PROFILES),readings=digest(m.SOURCE))
    return rows,info


def schedule(rows):
    for n in SIZES:
        b=[r for r in rows if r['groups']==n]
        for stall in (0,64,96,320,512,1100):
            # Apply extra time ahead of the count snapshot. The next
            # sample itself is the guard, even though the next write
            # requires another 12.5 ADC clocks.
            yield dict(groups=n,extra_clocks=stall,cases=len(b),
                  read_left=min(r['snapshot_left'] for r in b)-stall,
                  blocked_snapshots=sum(r['snapshot_left']<=stall for r in b),
                  packed_left=min(r['packed_busy_spare'] for r in b)-stall,
                  packed_late=sum(r['packed_busy_spare']<stall for r in b),
                  scalar_left=min(r['scalar_busy_spare'] for r in b)-stall,
                  scalar_late=sum(r['scalar_busy_spare']<stall for r in b))


def verify(record=False):
    rows,info=execute()
    print(tab(rows))
    need(len(rows)==40 and sum(r['frames'] for r in rows)==12800,'Transfer coverage')
    need(sum(r['flags'] for r in rows)==310 and sum(r['damaged'] for r in rows)==1880,
         'Corrupt windows not exercised')
    need(sum(r['accepted'] for r in rows)==sum(r['coherent'] for r in rows)==10 and
         max(r['hidden_A'] for r in rows)>30.,'Review plausible zero')
    need(all(r['stop']==(175 if any(x in r['case'] for x in ('_invert_','_half_')) else -1)
              and r['snapshot_left']>0 and r['packed_busy_spare']>=300 for r in rows),
         'Review bank timing')
    need(sum(r['scalar_busy_late'] for r in rows if r['groups']==20)>2200 and
         not any(r['scalar_busy_late'] for r in rows if r['groups']!=20),'Scalar margin')
    delays=list(schedule(rows))
    print(tab(delays),flush=True)
    need(all(r['blocked_snapshots']==0 for r in delays if r['extra_clocks']<=64) and
         any(r['blocked_snapshots']>0 and r['packed_late']==0 for r in delays if r['extra_clocks']==96),
         'Overlapping conversion fixture')
    curve=tab(delays)
    save(EVIDENCE/'banks-delay.csv',curve,record)
    text=tab(rows)
    info['report']=data_hash(text.encode())
    info['delay']=data_hash(curve.encode())
    save(EVIDENCE/'banks.csv',text,record)
    save(EVIDENCE/'banks.json',canonical(info),record)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--record',action='store_true')
    verify(parser.parse_args().record)
