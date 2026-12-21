"""Bounded emulator of a four-argument arithmetic entry on captured records."""
from pathlib import Path
import json
import re
import shutil
import struct
import subprocess as sp
import tempfile

import numpy as np
from revc import arm_tools,service
from . import toolchain
from .records import OUT,ROOT,check,digest

C_FILES=['revc/'+n+'.py' for n in ('__init__','held','upstream','arm_tools')]
RUNNER='reve/lab/thumb_run.cpp'
TASK='reve/lab/thumb_job.py'
INPUTS=[__file__,toolchain.__file__,*C_FILES,service.__file__,arm_tools.LOCK,RUNNER,TASK]
HEADER=struct.Struct('<6I')
PC=0x10000
INSTRUCTION=re.compile(r'^\s*([\da-f]+):\s+([\da-f]{4}) (?:([\da-f]{4}))?\s*\t(\S+)\s*(.*)$')


def parse(text):
    code={}
    for raw in text.splitlines():
        line=INSTRUCTION.fullmatch(raw)
        if line and not line[4].startswith('.'):
            a=int(line[1],16)-PC
            check(0<=a<65536 and a%2==0 and a not in code,'unexpected instruction')
            code[a]=(line[4],4 if line[3] else 2,line[5].strip())
    check(0 in code,'no entry code')
    return code


def decode(info):
    name,size,args=info
    # Additional single-cycle DSP operations use the optimistic category.
    op=name.split('.')[0]
    if op in {'smlad','smlabb','smulbb','smlabt','smuad','smulbt','pkhbt','pkhtb','usat',
              'uadd16','usub16','ssat','smlatt','smultt','smlatb','bics','sel'}:
        return service.Cost(size)
    if op in ('tbh','tbb'):return service.Cost(size,1,1,branch=True)
    if op in ('vselge','vseleq','vselvs','vselgt','vmaxnm','vminnm',
              'vrintz','vrintm','vrintn','vrintp','vcvta','vcvtm','vcvtp','vcvtn'):
        return service.Cost(size,floating=True)
    return service.decode(name,size,args)


def costs(raw,table):
    check(len(raw)%2==0,'word alignment')
    items=np.frombuffer(raw,'<u2')
    used=np.zeros(65536,bool)
    offsets=[]
    i=0
    while i<len(items):
        check(i+2<=len(items),'trace framing')
        n=(int(items[i])+(int(items[i+1])<<16))
        i+=2
        check(0<n<50000 and i+n<=len(items) and (items[i]&32767)==0,'partial or invalid call')
        used[items[i:i+n]]=True
        offsets.append((i,i+n));i+=n
    lookup=np.zeros((65536,9),np.int32)
    extra=set()
    for mask in np.flatnonzero(used):
        pc=int(mask&32767)*2
        code=table[pc]
        c=decode(code)
        check(c.length==(4 if mask&32768 else 2),'width discrepancy')
        if code[0].split('.')[0] not in service.OPS:extra.add(code[0])
        lookup[mask]=[1,c.memory,c.extra,c.refills,int(c.floating),int(c.conditional),int(c.branch),
                   pc+c.length,int(code[0].startswith('vdiv'))]
    result=[]
    for start,end in offsets:
        trace=items[start:end]
        a=lookup[trace]
        n,words,add,refill,fpu,fold,_,_,div=map(int,a.sum(axis=0))
        jump=int(np.sum(a[:-1,6]*((a[:-1,7]>>1)!=(trace[1:]&32767))))+int(a[-1,6])+refill
        estimate=n+words+add+2*jump
        result.append(dict(instructions=n,transfers=words,extra=add,refill=jump,
               floating=fpu,divides=div,optimistic=n-fold,table=estimate,busy=estimate+words+jump+fpu))
    check(result,'empty trace')
    return result,dict(unique=int(used.sum()),extra_mnemonics=sorted(extra))


def execute(image,subject,headers,other=(),save=None,cpu='m4'):
    """The supplied files are local sources. Never load a target executable."""
    image=Path(image)
    check(image.resolve().is_relative_to(OUT.resolve()) and not image.is_symlink(),'private input only')
    with image.open('rb') as f:
        magic,n,a,b,c,d=HEADER.unpack(f.read(HEADER.size))
    check(magic==0x414d3445 and 0<n<=500000 and min(a,b,c,d)>0 and max(a,b,c,d)<=32768
               and image.stat().st_size==HEADER.size+(a+b+2*(c+d))*n,'image format')
    libraries=toolchain.prepare()
    with tempfile.TemporaryDirectory(prefix='emulate-',dir=OUT) as root:
        work=Path(root)
        check(cpu in ('m4','m7'),'unsupported core')
        (work/'target').write_text(cpu)
        (work/'controller').mkdir()
        def copy(name,where):
            source=(ROOT/name).resolve(strict=True)
            check(source.is_relative_to(ROOT) and not (ROOT/name).is_symlink(),'local input')
            destination=work/where
            destination.parent.mkdir(parents=True,exist_ok=True)
            shutil.copyfile(source,destination)
        for name in (*C_FILES,arm_tools.LOCK.relative_to(ROOT)):copy(name,name)
        for part in headers:
            check(Path(part).parent==Path('reve/controller') and part.endswith('.h'),'controller header')
            copy(part,'controller/'+Path(part).name)
        for path in other:
            check(Path(path).parent==Path('reve/lab') and path.endswith('.h'),'harness header')
            copy(path,'lab/'+Path(path).name)
        check(Path(subject).parent==Path('reve/lab') and subject.endswith('.c'),'arithmetic only')
        copy(subject,'lab/subject.c')
        copy(RUNNER,'lab/thumb_run.cpp')
        copy(TASK,'measure.py')
        copy(image,'calls.dat')
        cache=arm_tools.CACHE
        check(not cache.is_symlink() and cache.exists(),'tool cache')
        target=work/cache.relative_to(ROOT)
        target.parent.mkdir(parents=True,exist_ok=True)
        for line in arm_tools.LOCK.read_text().splitlines():
            for suffix in ('','.sig'):
                p=cache/(Path(line.split()[3]).name+suffix)
                copy(p,target.relative_to(work)/p.name)
        command=[*toolchain.wrapper(work,libraries),'--','/usr/bin/python3','-B','measure.py']
        job=sp.run(command,timeout=420,capture_output=True,text=True)
        if job.returncode:
            raise RuntimeError('Arm arithmetic stopped\n'+job.stderr[-2600:])
        body=json.loads((work/'information.json').read_text())
        check(body['checked']==n and body['calls']==digest(image),'record identity')
        assembly=(work/'function.asm').read_text()
        measured,traced=costs((work/'counts.dat').read_bytes(),parse(assembly))
        check(len(measured)==n,'trace count')
        if save:
            output=(OUT/save).resolve()
            check(output.is_relative_to(OUT.resolve()) and output.suffix=='.asm','scratch disassembly')
            output.write_text(assembly)
        return measured,dict(**body,**traced,sizes=dict(profile=a,record=b,state=c,answer=d))
