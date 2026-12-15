"""Disposable edits for follow-on coupled experiments. Never change baseline fixtures."""
from . import arm_trial as arm
from .held import digest,need,data_hash,HERE
from .variants import unique

dc=arm.dc
JUMP = ('m4/angle_guard.h','m4/frame_jump.h')


def patch(wd,file,*pairs):
    p=wd/'m4'/file
    s=p.read_text()
    for before,after in pairs:s=unique(s,before,after)
    p.write_text(s)


def guard(wd,tool,kind):
    """Add the count-domain step check in the executed Thumb core."""
    need(kind in ('off','jump','change'),'Unknown angle guard')
    if kind=='off':return dict(kind=kind,code=digest(wd/'function.text'))
    flag=int(kind=='change')
    patch(wd,'step.c',('#include "carry.h"','#include "carry.h"\n#include "frame_jump.h"'),
        ('    unsigned at=h->observed&3u;',f'''    unsigned at=h->observed&3u;
    if(frame_jump(h->positions,h->observed,angle,{flag}u)) {{
        h->fault|=256u;out->stop=h->fault;return;
    }}'''))
    flags=dc.arm_tools.THUMB+['-mllvm','-arm-restrict-it']
    tool(*flags,'m4/fraction.c','-o','step.o')
    words=tool('nm','-S','step.o').split()
    need(words[0]=='00000000' and words[2:]==['T','current_step'],'Unexpected guard symbols')
    need('R_ARM_' not in tool('objdump','-r','-j','.text','step.o'),'Unresolved relocation')
    tool('objcopy','-j','.text','-O','binary','step.o','function.text')
    code=wd/'function.text'
    need(int(words[1],16)==code.stat().st_size,'Unexpected processor function length')
    asm=tool('objdump','-d','step.o')
    (wd/'step.cost').write_text(dc.earlier.table(asm))
    return dict(kind=kind,flags=flags,code=digest(code),size=code.stat().st_size,
                step=digest(wd/'m4/step.c'),asm=data_hash(asm.encode()),cost=digest(wd/'step.cost'))


def compile_arm(wd,tool,build):
    tool(*dc.m4run.CXX,'m4/arm_trial.cpp','-l:libunicorn.so.2','-o','simulation')
    return {p:digest(wd/p) for p in build['sources'] if digest(wd/p)!=digest(HERE/p)}


def extras(wd,source,keys,items):
    text=(wd/source).read_text()
    lines=text.splitlines()
    need(len(lines)==len(items),'Trace length '+source)
    values=[]
    for t,line in zip(items,lines,strict=True):
        tokens=line.split()
        need(tokens[0]==t.label and len(tokens)==len(keys)+1,'Record shift '+source)
        values.append(dict(zip(keys,map(float,tokens[1:]),strict=True)))
    return values,data_hash(text.encode())
