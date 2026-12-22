"""Hold the prepared software law and motor fixed while changing timer granularity."""
from dataclasses import replace
from . import short_challenge as before
from .short_challenge import comp,b,receipt,check,EVIDENCE,argparse
from .short import OUT,ROOT,digest,generate,build,connect
from .crest import tables

INPUTS=[*before.INPUTS,before.__file__,__file__,'docs/rev-e/CLOCK-TEST.md',
        'reve/reference/supply.tsv',EVIDENCE/'supply-sources.json',
        EVIDENCE/'held_cpu.json',EVIDENCE/'held_cpu-cases.csv.gz',EVIDENCE/'held_cpu-raw.csv']
TIMER={'exact':(4000,True),'exact_raw':(4000,False),
       'parts':(833,True),'parts_raw':(833,False)}
IDS=range(11700,11708)


def adapt(name):
    n,carry=TIMER[name]
    src,base=generate(True,True)
    dest=OUT/('resolution_'+name)
    dest.mkdir(exist_ok=True)
    files={}
    def write(p,changes):
        data=p.read_text()
        for key,update,count in changes:
            check(data.count(key)==count,'unexpected '+key)
            data=data.replace(key,update)
        x=dest/p.name
        x.write_text(data)
        files[p.name]=digest(x)
    write(src,[('../../lab/prepared_driver.hpp','prepared_driver.hpp',1)])
    for f in ('terminal.cpp','carrier.h'):write(src.parent/f,[])
    write(src.parent/'terminal.hpp',[('4000./1400.',f'{n}./1400.',3)])
    write(ROOT/'reve/lab/prepared_driver.hpp',[])
    write(ROOT/'reve/lab/short_case.h',[('../controller/prepared.h','prepared.h',1),
                                       ('../controller/advance.h','../../controller/advance.h',1)])
    guard=(8*n+99)//100
    changes=[('"dispatch.h"','"../../controller/dispatch.h"',1),
             ('EP_CODES=4000, EP_GUARD=320',f'EP_CODES={n}, EP_GUARD={guard}',1)]
    if n!=4000:
        changes.append(('desired_count,240.f,5360.f',
                      f'desired_count,{.06*n:.3f}f,{1.34*n:.3f}f',1))
    if not carry:changes.append(('s->carry[j]=desired_count-count;','s->carry[j]=0.f;',1))
    write(ROOT/'reve/controller/prepared.h',changes)
    path,info=build('resolution_'+name,[dest/src.name],shared=True)
    return path,dict(info,template=base,adapted=files,codes=n,retain=carry,guard=guard)


def library():
    variants={k:adapt(k)for k in TIMER}
    return {k:v[0]for k,v in variants.items()},{k:v[1]for k,v in variants.items()}


def entry(paths):
    fns={k:connect(v)for k,v in paths.items()}
    return lambda p:fns[p.name](p)


def run(record=False,workers=1):
    match=next(p for p in before.chosen()if p.name=='split_mid')
    plans=[replace(match,name=k)for k in TIMER]
    args=library()
    outputs=[];details={}
    for lot,name,ids in [('challenge','prior',before.IDS),('confirmation','new',IDS)]:
        info,data=comp.evaluate(lot,ids,plans,workers,False,True,lambda:args,entry)
        details[name]=info
        for key,values,packed in data:
            outputs.append((name+'-'+key,values,packed))
            if name=='prior'and key in ('cases','raw'):
                actual=[r for r in values if r['mode']=='exact']
                old=[r for r in tables('held_cpu-'+key) if r['mode']=='split_mid']
                if key=='cases':old=[r for r in old if r['condition']in comp.TRIALS]
                check(len(actual)==len(old) and len(old)>0,'coverage')
                for x,y in zip(actual,old,strict=True):
                    check(all((str(v)if v is not None else '')==y[field]for field,v in x.items()
                          if field!='mode'),'old '+key+' trial changed')
    files=b.cc.write('resolution',outputs,record)
    receipt('resolution',INPUTS,details,record,files)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--record',action='store_true')
    parser.add_argument('--workers',type=int,default=1)
    run(**vars(parser.parse_args()))
