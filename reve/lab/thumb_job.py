"""Inside an isolated workspace only. Invoke the original checked ARM package tools."""
import json
from pathlib import Path
import re
import shutil

from revc.arm_tools import runtime,THUMB
from revc.held import need,digest

WORK=Path('/study')
INTEGER='''#ifndef E_LOCAL_STDINT_INCLUDED
#define E_LOCAL_STDINT_INCLUDED
typedef __INT8_TYPE__ int8_t;
typedef __UINT8_TYPE__ uint8_t;
typedef __INT16_TYPE__ int16_t;
typedef __UINT16_TYPE__ uint16_t;
typedef __INT32_TYPE__ int32_t;
typedef __UINT32_TYPE__ uint32_t;
typedef __INT64_TYPE__ int64_t;
typedef __UINT64_TYPE__ uint64_t;
#endif
'''
LINK='''ENTRY(entry)
SECTIONS
{
    . = 0x10000;
    .text : { *(.text.entry) *(.text*) *(.rodata*) }
    /DISCARD/ : { *(.ARM.exidx*) *(.ARM.extab*) *(.comment) *(.note*) }
}
'''
SUPPORT='''/* No system calls. Provide freestanding byte moves where an aggregate
   assignment would introduce a dependency on an embedded runtime. */
void __aeabi_memcpy(void *dst,const void *src,unsigned length) {
    volatile unsigned char *to=dst;
    const volatile unsigned char *from=src;
    while(length--)*to++=*from++;
}
void __aeabi_memclr(void *dst,unsigned length) {
    volatile unsigned char *to=dst;
    while(length--)*to++=0;
}
void __aeabi_memset(void *dst,unsigned length,int value) {
    volatile unsigned char *to=dst;
    while(length--)*to++=(unsigned char)value;
}
#define ALIAS(name,size) extern __typeof__(name) name##size __attribute__((alias(#name)));
ALIAS(__aeabi_memcpy,4)
ALIAS(__aeabi_memcpy,8)
ALIAS(__aeabi_memclr,4)
ALIAS(__aeabi_memclr,8)
ALIAS(__aeabi_memset,4)
ALIAS(__aeabi_memset,8)
'''


def run():
    need(Path.cwd()==WORK,'run from the E instrument wrapper')
    target=(WORK/'target').read_text()
    need(target in ('m4','m7'),'CPU type')
    with runtime() as (wd,tool,info):
        for name in ['controller','lab']:
            shutil.copytree(WORK/name,wd/name)
        for name in ('calls.dat',):shutil.copyfile(WORK/name,wd/name)
        for path,body in [('stdint.h',INTEGER),('link.txt',LINK),('moves.c',SUPPORT)]:
            (wd/path).write_text(body)
        cflags=[*THUMB,'-ffunction-sections','-fdata-sections','-I.']
        if target=='m7':
            cflags[cflags.index('-mcpu=cortex-m4')]='-mcpu=cortex-m7'
            cflags[cflags.index('-mfpu=fpv4-sp-d16')]='-mfpu=fpv5-d16'
        for name,source in [('subject','lab/subject.c'),('moves','moves.c')]:
            tool(*cflags,source,'-o',name+'.o')
        tool('ld','-T','link.txt','--gc-sections','subject.o','moves.o','-o','functions.o')
        symbols=tool('nm','-Sn','functions.o')
        need(re.search(r'^00010000 [0-9a-f]+ T entry$',symbols,re.M),'unexpected entry')
        need(not re.search(r'^.* [BUbDd] ',symbols,re.M),'unsupported data dependencies')
        need('R_ARM_' not in tool('objdump','-r','functions.o'),'needs relocation')
        tool('objcopy','-j','.text','-O','binary','functions.o','program.text')
        assembly=tool('objdump','-d','functions.o')
        (WORK/'function.asm').write_text(assembly)
        host=['g++','-B/usr/bin/','-std=c++20','-O2','-Wall','-Wextra','-Werror',
            '-I/arch/usr/include','-L/arch/usr/lib','lab/thumb_run.cpp','-l:libunicorn.so.2','-o','runner']
        if target=='m7':host.insert(1,'-DTARGET_HIGH')
        tool(*host)
        status=tool('./runner')
        need(status.endswith(' complete and bit-identical\n'),'incomplete processor check')
        info.update(compiler_flags=cflags,host=host,
             code=digest(wd/'program.text'),code_size=(wd/'program.text').stat().st_size,
             disassembly=digest(WORK/'function.asm'),calls=digest(wd/'calls.dat'),
             counts=digest(wd/'counts.dat'),checked=int(status.split()[0]))
        shutil.copyfile(wd/'counts.dat',WORK/'counts.dat')
        (WORK/'information.json').write_text(json.dumps(info,sort_keys=True))


if __name__=='__main__':run()
