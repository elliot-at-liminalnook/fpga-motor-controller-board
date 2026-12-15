"""Limit register pressure in the monitor without changing any sample checks."""
import argparse
import json
from . import alignment as al,sentry,exchange as ex,m4run
from .held import HERE,WORK,EVIDENCE,need,data_hash,digest,canonical
from .baseline import save,tab
from .variants import unique

SAMPLE=HERE/'m0/packed.c'
BATCHES=(0,1,2,3,4,6,8,12,13,16)


def program(n):
    need(n in BATCHES,'Group size')
    body=SAMPLE.read_text()
    if not n:return body
    # Empty compiler barrier, no processor instruction. Make Clang finish
    # the accumulator updates instead of hoisting loads onto the stack.
    body=unique(body,'sum+=x;', '''sum+=x;
        __asm__ volatile("" : "+r"(high), "+r"(sum) : : "memory");''')
    return unique(body,'    for(unsigned k',f'    #pragma clang loop unroll_count({n})\n    for(unsigned k')


def benchmarks(wd,tool):
    tool(*m4run.CXX,'m0/test_batches.cpp','-l:libunicorn.so.2','-o','batch_check')
    for n in BATCHES:
        (wd/'m0/trial.c').write_text(program(n))
        meta=ex.single(wd,tool,'reduce','m0/trial.c','reduce',sentry.M0)
        count,bad,busy,words,slow=map(int,tool('./batch_check').split())
        need(count==1958 and bad==1446,'Sample or status fault count')
        yield dict(factor=n,program=meta['code'],length=meta['bytes'],trials=count,rejected=bad,
                   busy=busy,words=words,plus_wait=busy+words,slow=slow)


def replay(wd,tool,info,old):
    indices=[old['columns'].index(k) for k in ('reduce_busy','reduce_slow','total_data')]
    prior={r['group']:r for r in old['logs']}
    info['send']={}
    for n,paths in ((6,('H6',)),(7,('P','arm','H7'))):
        info['send'][n]=ex.emit(wd,tool,n,ex.STRONG,72,12)
        for s in al.conditions():
            if s.marker!='wire' or s.period!=74 or s.relative:continue
            group=[t for path in paths for t in al.scenarios(s,path,True)]
            data=f'1 {ex.STRONG} 72 12\n'+''.join(al.make_line(t,s) for t in group)
            (wd/'jobs').write_text(data)
            key=f'align-{n}-{s.title()}'
            base=WORK/(key+'.log')
            ref=prior[key]
            need(data_hash(data.encode())==ref['inputs'] and digest(base)==ref['trace'],'Baseline drift')
            text=tool('bash','-ec','exec ./simulation <jobs')
            a=base.read_text().splitlines()
            b=text.splitlines()
            peak=[0,0,0]
            oldpeak=[0,0,0]
            for before,after in zip(a,b,strict=True):
                u,v=before.split(),after.split()
                for j,k in enumerate(indices):
                    oldpeak[j]=max(oldpeak[j],int(u[k]))
                    peak[j]=max(peak[j],int(v[k]))
                    v[k]=u[k]
                need(u==v,'Changed current, outcome or trajectory')
            print('Matched',key,len(a),peak,flush=True)
            yield dict(group=key,runs=len(group),frames=len(a),baseline=digest(base),
                      result=data_hash(text.encode()),old_max=oldpeak,new_max=peak)


def verify(record=False):
    old=json.loads((EVIDENCE/'alignment.json').read_text())
    with m4run.test_program('exchange.cpp',(*al.SOURCES,'m0/test_batches.cpp')) as (wd,tool,info):
        table=list(benchmarks(wd,tool))
        selected=min(table,key=lambda x:(x['plus_wait'],x['length'],x['factor']))
        need(selected['factor']==13 and selected['plus_wait']<table[0]['plus_wait'],'Compiler result')
        (wd/'m0/packed.c').write_text(program(selected['factor']))
        info['components']=al.build(wd,tool)
        need(old['components']['packed']['code']==table[0]['program'] and
             info['components']['packed']['code']==selected['program'],'Binary mismatch')
        results=list(replay(wd,tool,info,old))
    need(len(results)==2 and sum(r['runs'] for r in results)==60,'Motor workload')
    info.update(measurements=data_hash(tab(table).encode()),variant=selected,replay=results,
                generator=digest(HERE/'batches.py'),alignment=digest(EVIDENCE/'alignment.json'))
    save(EVIDENCE/'batches.csv',tab(table),record)
    save(EVIDENCE/'batches.json',canonical(info),record)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    verify(ap.parse_args().record)
