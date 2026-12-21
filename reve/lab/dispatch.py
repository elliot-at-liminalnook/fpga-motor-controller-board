"""Record the actual Arm instructions for current and angle decisions on moving windings."""
import argparse
import ctypes as ct
from dataclasses import replace
import struct
import tempfile
import numpy as np

from . import thumb,slots as s,window_check as wc,terminal as t,couple as c,wire,coast_compare as cc
from .compile import build
from .records import check,OUT,EVIDENCE,receipt

SUBJECT='reve/lab/dispatch_case.c'
API='reve/lab/dispatch_case.h'
HARNESS='reve/lab/dispatch_capture.cpp'
HEADERS=['reve/controller/'+n+'.h' for n in (
     'angle carrier commutation current cycle dispatch edge field forecast linearize motion observe '
     'orient regulate track vector').split()]
INPUTS=[*thumb.INPUTS,*wc.INPUTS,wc.__file__,SUBJECT,API,HARNESS,*HEADERS,__file__]
SCHEDULE=('fast_full-12','fast_full-2','fast_soft-8','late_full-25')
MOTIONS=('rest','reverse','vibrate','collision')
REJECTIONS=('permit','clip','request','sequence','slot','stamp')
TASKS=('block','angle','slot0','slot1','slot2','reduce','table_map')
LOT='development'
IDS=range(3872,3876)


def library():
    return build('dispatch',[HARNESS],shared=True)


def connect(path=None):
    path=path or OUT/'bin/dispatch.so'
    f=ct.CDLL(str(path)).trial
    base=s.connect(path).argtypes
    marks=np.ctypeslib.ndpointer(dtype='i4',flags=('C_CONTIGUOUS','ALIGNED'))
    f.argtypes=[*base,base[-2],marks,ct.c_int,ct.c_int]
    f.restype=ct.c_int
    return f


def scenario(fn,i,motor,count):
    row,col=divmod(count,len(c.DUTY))
    case=MOTIONS[(col+row)%len(MOTIONS)]
    n=960 if case=='collision' else 128
    b=c.Spec(motor=motor,case=case,n=n,reader=c.s.USERS[(2*col+row+col//4)%4])
    marks=np.zeros(n,dtype=np.int32)
    marks[[0,1,3,25,65,127]]=1
    if n>=960:marks[[890,899,900,913]]=1
    if count%7==0:marks[65]=2
    key=SCHEDULE[(col+3*row+col//4)%len(SCHEDULE)]
    return c.prepare(fn,LOT,i,b),marks,key


def items(tags,marks):
    for k in np.flatnonzero(marks):
        for task in TASKS:
            if task=='slot0' and marks[k]==2:
                for issue in REJECTIONS:
                    for variant in ('loss','retry'):
                        yield dict(**tags,tick=int(k),task=variant,fault=issue)
            yield dict(**tags,tick=int(k),task=task,fault='-')


def capture(path,fn,lib,small=False):
    slow=s.rc.code_to_set('rapid1')
    policy=replace(t.oc.os.fs.POLICY,hz=slow.profile.regulator.hz)
    modes=wc.modes()
    records=[]
    with path.open('wb',buffering=0) as out:
        for count,(i,motor) in enumerate((i,k) for i in IDS for k in c.DUTY):
            if count and small:break
            x,flags,key=scenario(fn,i,motor,count)
            h=t.power(('G','I','S')[count%3],LOT,i)
            d=t.capture(LOT,i)
            v,n=modes[key]
            meta=dict(index=i,motor=motor,reader=x.b.reader,stage=h.stage,case=x.b.case,
                      mode=key,width=n)
            rows=list(items(meta,flags))
            def log(*params):
                number=lib(*params,slow.gains(x.b,0),flags,out.fileno(),int(not count))
                check(number==len(rows),f'wrong record count {number} {meta}')
                return 0
            s.run(log,x,h,d,v,slow,policy=policy,samples=n)
            records+=rows
    with path.open('r+b') as raw:
        raw.seek(4)
        raw.write(struct.pack('<I',len(records)))
    return records


def reduce(rows):
    timing=['optimistic','table','busy']
    table=[]
    for tags,group in cc.group(rows,['mode','task']):
        item=dict(**tags,width=group[0]['width'],count=len(group))
        for key in (*timing,'transfers','divides','instructions'):
            item[key]=max(r[key] for r in group)
        table.append(item)
    frames=[]
    for tags,group in cc.group(rows,['index','motor','mode','tick']):
        ops={r['task']:r for r in group if r['fault']=='-'}
        check(set(ops)==set(TASKS),'workload')
        data=dict(**tags,width=group[0]['width'])
        for key in timing:
            fast=sum(ops[j][key] for j in TASKS[1:5])
            slow=ops['block'][key]
            raw=3*ops['reduce'][key]
            mapped=3*ops['table_map'][key]
            for k,value in (('fast',fast),('block',slow),('raw',raw),('mapped',mapped),
                     ('detailed',fast+mapped),('base',slow+raw)):
                data[key+'_'+k]=value
        frames.append(data)
    return table,frames


def execute(quick=False):
    lib,driver=library()
    src,encoder=wire.library()
    with tempfile.TemporaryDirectory(dir=OUT) as folder:
        path=thumb.Path(folder)/'dispatch.dat'
        rows=capture(path,wire.connect(src),connect(lib),small=quick)
        print(len(rows),'selected arithmetic calls',flush=True)
        measured,metadata=thumb.execute(path,SUBJECT,HEADERS,[API],save='dispatch.asm')
    for row,perf in zip(rows,measured,strict=True):row.update(perf)
    print('Verified',len(rows),'calls',metadata['code_size'],'bytes',flush=True)
    return rows,dict(compiler=driver,encoder=encoder,processor=metadata)


def run(quick=False,record=False):
    check(not (quick and record),'cannot freeze a partial result')
    rows,info=execute(quick)
    table,frames=reduce(rows)
    print('single-axis 50 us',max(v['table_detailed'] for v in frames),'base',
          max(v['table_base'] for v in frames))
    if quick:return
    name='instructions'
    files=cc.write(name,[('traces',rows,True),('tasks',table,False),('frames',frames,False)],record)
    receipt(name,INPUTS,dict(lot=LOT,ids=list(IDS),**info),record,files)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--quick',action='store_true')
    ap.add_argument('--record',action='store_true')
    run(**vars(ap.parse_args()))
