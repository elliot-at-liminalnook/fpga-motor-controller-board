"""Execute current-control code on the emulated instruction set."""
from contextlib import contextmanager
import argparse
from .arm_tools import runtime,THUMB
from .held import HERE,EVIDENCE,need,canonical,data_hash,digest
from .baseline import save

M4=HERE/'m4'
CXX=['g++','-B/usr/bin/','-std=c++17','-ffp-contract=off','-O2','-Wall','-Wextra','-Werror',
     '-I/arch/usr/include','-L/arch/usr/lib']


@contextmanager
def test_program(main,extra=()):
    with runtime() as (wd,tool,info):
        sources={}
        for item in ('m4/step.c','m4/execute.hpp','m4/'+main,*extra):
            dest=wd/item
            dest.parent.mkdir(exist_ok=True,parents=True)
            dest.write_bytes((HERE/item).read_bytes())
            sources[item]=digest(dest)
        tool(*THUMB,'m4/step.c','-o','step.o')
        syms=tool('nm','-S','step.o').split()
        need(syms[0]=='00000000' and syms[2:]==['T','current_step'],'Unexpected references')
        # This single function has no runtime dependencies or relocations
        # in .text. Discard debug/unwind data. No bootable image is created.
        rel=tool('objdump','-r','-j','.text','step.o')
        need('R_ARM_' not in rel,'Needs relocation')
        tool('objcopy','-j','.text','-O','binary','step.o','function.text')
        code=wd/'function.text'
        need(int(syms[1],16)==code.stat().st_size,'Unexpected literal contents')
        tool(*CXX,'m4/'+main,'-l:libunicorn.so.2','-o','simulation')
        info.update(sources=sources,compile=THUMB,native=CXX,code_hash=digest(code),
                    function_bytes=code.stat().st_size,
                    assembly=data_hash(tool('objdump','-d','step.o').encode()))
        yield wd,tool,info


def verify(record=False):
    with test_program('test.cpp') as (_,tool,info):
        result=tool('./simulation')
        need('Checked 18 calls max' in result,'Incomplete Arm arithmetic replay')
    print(result,flush=True)
    info.update(cases=result.splitlines())
    save(EVIDENCE/'m4run.json',canonical(info),record)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    verify(ap.parse_args().record)
