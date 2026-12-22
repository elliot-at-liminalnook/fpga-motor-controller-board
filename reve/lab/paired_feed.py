"""Repeat a priced four-motor task on one common and two independent sources."""
from . import priced_motion as pm
from .priced_motion import (replace,Choice,check,h,jt,lt,p,receipt,product,
                           EVIDENCE,argparse,patch)
from collections import defaultdict
from inspect import getsource

INPUTS=[*pm.INPUTS,pm.__file__,__file__,'docs/rev-e/PAIRS-TEST.md',EVIDENCE/'priced_motion.json']
FIRST=11640
GROUPS=range(FIRST,FIRST+32,4)


def source_variant():
    # The original fixture allows exactly 42 V open circuit. Change that
    # experiment domain only, including matching branch and drive settings.
    text=getsource(h.evaluate)
    rule='source.voc==42.'
    check(text.count(rule)==1,'old fixture changed')
    namespace={}
    exec(compile(text.replace(rule,'source.voc in (41.7,42.)'),'<pair domain>','exec'),
         vars(h),namespace)
    return namespace['evaluate']


evaluate=source_variant()


def jobs():
    key=0
    for device,stage,pairs,kind in product(GROUPS,'GS',(0,1),('base','short','low','high','aged')):
        case=Choice(kind,.010 if kind=='high'else .005,'base'if kind=='base'else 'short',
                    aged=int(kind=='aged'),brake=2. if pairs else 1.)
        for slices in ((100,400)if device==FIRST and kind=='short'else (100,)):
            for half in range(pairs+1):
                yield key,device,stage,replace(case,slices=slices),pairs,half
            key+=1


def one(item):
    n,(key,i,stage,condition,second,half)=item
    voltage=41.7 if condition.name=='low'else 42.
    job,ports,metrics,parts=pm.batch(i,'confirmation',stage,condition)
    supply=replace(job.supply,voc=voltage)
    ports=[(replace(x,b=replace(x.b,supply=voltage)),replace(z,bus=voltage),
             v,replace(w,volts=voltage),mix)for x,z,v,w,mix in ports]
    window=slice(2*half,2*half+2)if second else slice(None)
    # Keep all-four refusals. One failed assignment must not free a different pair.
    result=replace(job,supply=supply),ports[window],metrics[window],parts
    with patch.object(pm,'batch',lambda *_:result),patch.object(h,'evaluate',evaluate):
        current,axes,_=pm.trial((n,(i,'confirmation',stage,condition)))
    current.update(group=key,split=second,half=half,voc=voltage)
    check(len(axes)==4//(1+second),'source count')
    return current,axes,[]


def summaries(sources):
    items=defaultdict(list)
    for x in sources:items[x['group']].append(x)
    results=[]
    for i,bundle in items.items():
        s=bundle[0]
        check([r['half']for r in bundle]==list(range(1+s['split'])),'pair missing')
        one={k:s[k]for k in ('stage','lot','device','common','cable','split','voc','slices')}
        one.update(name=s['name']+('_two'if s['split']else '_one'),id=i,
                  code=max(t['code']or 0 for t in bundle))
        for k in ('fits','eligible','original','passed','service'):
            one[k]=min(t[k]for t in bundle)
        if one['fits']:
            for k in ('minimum','maximum','source_max','phase','branch_amps','peak_rms','mean_error',
                      'crest_margin','voltage_margin','dump_max','wire','copper','source_W','actual_work'):
                agg=(min if k in ('minimum','crest_margin','voltage_margin')
                     else sum if k in ('wire','copper','source_W','actual_work')else max)
                one[k]=agg(t[k]for t in bundle)if not one['code']else ''
        results.append(one)
    return results


def run(record=False,workers=1):
    check(1<=workers<=4,'process count')
    tool=h.library()
    h.connect()
    sources,axes,_=jt.series(one,jobs(),workers)
    sets=summaries(sources)
    tables=[('groups',lt.columns(sets),False),('sources',lt.columns(sources),True),
            ('members',lt.columns(axes),True),('repeat',pm.compare(sets),False)]
    out=p.cc.write('paired_feed',tables,record)
    receipt('paired_feed',INPUTS,dict(groups=len(sets),sources=len(sources),axes=len(axes),
              tool=tool),record,out)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--workers',type=int,default=1)
    cli.add_argument('--record',action='store_true')
    run(**vars(cli.parse_args()))
