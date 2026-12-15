"""Check independent timing, every switching cycle and two concurrent motor streams."""
from fractions import Fraction as F
import argparse
import csv
import math
from . import build as b
from .held import HERE,EVIDENCE,need,digest,data_hash,canonical
from .baseline import save,tab,rounded


def clocks(samples,uncertainty_ns,trim=0):
    # At most 100 ppm on each clock. Compare two physical events. If
    # continuous separation is x monitor clocks their sampled separation
    # lies between floor(x) and ceil(x), inclusive.
    scale=F(96,168)
    delta=2*F(uncertainty_ns,1000)*96
    low=(scale*(samples-trim)/F(10001,10000)-delta)*F(9999,10000)
    high=(scale*(samples+trim)/F(9999,10000)+delta)*F(10001,10000)
    return math.floor(low),math.ceil(high)


def bounds():
    rows=[]
    for name,params,required in (('forwarded',(8,6,0),(3,6)),('inactive',(10,6,0),(4,7)),
                  ('repeat',(2800,6,0),(1598,1602)),('last',(2800,6,4),(1596,1604)),
                  ('marker',(8400,100,4),(4777,4823))):
        lo,hi=clocks(*params)
        need((lo,hi)==required,'Timing envelope changed '+name)
        rows.append(dict(event=name,drive_clocks=params[0],edge_error_ns=params[1],
                      change=params[2],first=lo,last=hi))
    return rows


def levels():
    # Inside each interval, increasing the requested half-delay shrinks
    # the high interval. The minimum delay shrinks the low interval.
    # Compare every 1/16-clock setting and both clock extremes.
    def arrive(q,sign):
        return ((q/16.)*96/168./(1-sign*.0001)+sign*.106*96)*(1+sign*.0001)
    rows=[]
    for j,at in enumerate((32,800,1600,2400,3200,4000,4766)):
        last=0
        next_edge=4777
        for code in range(1792,20609):
            if j%2:
                which=j//2
                on=(which*2800+10)*16+code
                off=((which+1)*2800-(4 if which==2 else 0))*16-code
            else:
                k=j//2
                on=(k*2800+10+(4 if k==3 else 0))*16-code
                off=k*2800*16+code
            last=max(last,math.ceil(arrive(on,1)))
            next_edge=min(next_edge,math.floor(arrive(off,-1)))
        need(last<=at<next_edge,'Invalid center sample')
        rows.append(dict(high=j%2,at=at,latest_start=last,earliest_end=next_edge,
                         margin=min(at-last,next_edge-1-at),settings=20609-1792))
    return rows


def fixture(split=False,compact=True,old=False):
    files=['repeat_clock.sv','repeat_guard.sv']
    if compact:files+=['repeat_short.sv']
    if split:files+=['repeat_two.sv']
    return b.Target('repeat_two' if split else 'repeat_guard',tuple(HERE/'rtl'/f for f in files),
                    HERE/'test'/('repeat_two.cpp' if split else 'repeat.cpp'),
                    (('-DCOMPACT',) if compact else ())+(('-DCOUNT_ONLY',) if old else ()))


def cases():
    reference=None
    info=[]
    for small,old in ((True,True),(False,False),(True,False)):
        target=fixture(compact=small,old=old)
        exe=b.compile_top('every',target)
        observed=b.run(exe,timeout=180)
        if old:previous=observed
        else:
            if reference is not None:need(reference==observed,'Alternative differs')
            reference=observed
        info.append(dict(sources=b.inputs(target),flags=target.flags,result=data_hash(observed.encode())))
        print('Completed', 'offset' if small else 'ordinary',flush=True)
    head,*body=reference.splitlines()
    fields=head.split()
    rows=[]
    old_head,*originals=previous.splitlines()
    need(old_head==head,'Earlier time columns')
    for x,earlier in zip(body,originals,strict=True):
        case,*rest=x.split()
        r=dict(zip(fields,[case,*map(int,rest)],strict=True))
        need(earlier.split()[:4]==x.split()[:4],'Unmatched trial')
        r.update(earlier_trips=int(earlier.split()[4]),earlier_max=int(earlier.split()[6]))
        if case in ('healthy','all'):need(not r['tripped'],'Coherent input')
        if case in ('clock','omit','held','blank','marker','slide') or case=='duty' and abs(r['offset'])==8:
            need(r['runs']==r['tripped'],'Undetected change '+str(r))
        rows.append(r)
    need(len(rows)==42,'Missing compiled coverage')
    delays=[r for r in rows if r['fault']=='omit']
    need(max(r['max_ticks'] for r in rows if r['fault']=='held')<800,'Stuck-on latency')
    need(max(x['max_ticks'] for x in delays)<800 and max(x['earlier_max'] for x in delays)>4000,
         'Missing pulse latency')
    return rows,info

def pair():
    target=fixture(True)
    exe=b.compile_top('pairtest',target)
    source=EVIDENCE/'observed-traces.csv'
    with source.open() as s:
        traces=list(csv.DictReader(s))
    records=[]
    for value in (.05,30.):
        selected=[r for r in traces if float(r['A'])==value and r['case']=='lag_clean_240']
        need(len(selected)==840,'Replay lengths')
        for k,r in enumerate(selected):
            need(int(r['frame'])==k and r['active']=='1' and r['report_bad']=='0' and r['pulse_bad']=='0',
                 'Unhealthy trace')
            records.append(' '.join(r[q] for q in ('a','b','c','order')))
    file=exe.parent/'tracks.txt'
    file.write_text('\n'.join(records)+'\n')
    output=b.run(exe,[file.name],timeout=180)
    head,*body=output.splitlines()
    rows=[dict(zip(head.split(),map(int,r.split()),strict=True)) for r in body]
    need(len(rows)==9 and {r['fault'] for r in rows}=={-1,0,1},'Pair coverage')
    info=dict(inputs=b.inputs(target),options=target.flags,tracks=digest(file),
              original=digest(source),result=data_hash(output.encode()))
    return rows,info


def verify(record=False):
    values=bounds()
    windows=levels()
    dual,joined=pair()
    print('Replayed two simultaneous pulse streams',flush=True)
    rows,models=cases()
    info=dict(tools=b.versions(),script=digest(HERE/'repeat.py'),models=models,replay=joined,
              tables=[data_hash(tab(x).encode()) for x in (values,rows,dual,windows)])
    save(EVIDENCE/'repeat-bound.csv',tab(values),record)
    save(EVIDENCE/'repeat-trials.csv',tab(rows),record)
    save(EVIDENCE/'repeat-pair.csv',tab(dual),record)
    save(EVIDENCE/'repeat-levels.csv',tab(windows),record)
    save(EVIDENCE/'repeat.json',canonical(info),record)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--record',action='store_true')
    verify(p.parse_args().record)
