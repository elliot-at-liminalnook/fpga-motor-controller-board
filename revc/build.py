"""Serial, out-of-tree software models for the Revision C experiments."""
import argparse
from dataclasses import dataclass
import json
import os
from pathlib import Path
import shutil
import subprocess as sp

from . import paths
from .held import HDL, HERE, ROOT, EVIDENCE, WORK, canonical, data_hash, digest, need

TOOLS = Path.home()/'.local/opt'
VER = TOOLS/'arch-verilator/usr'
PINS = {
    'verilator':'d74a5f9cbe9665135fcdcfe2415894e26951d98eb5f01621c38955e6845003d9',
    'verilator_bin':'bbfb523b6e1ad070f712201bfdc83c5ec4442a4246093ef11d72a41b4630f7c5'
}
ACQ = HERE/'rtl/acquisition.sv'


@dataclass(frozen=True)
class Target:
    top: str
    rtl: tuple
    bench: Path
    flags: tuple = ()
    headers: tuple = ()


def targets():
    return {
        'acquisition': Target('acquisition',(ACQ,), HERE/'test/acquisition.cpp'),
    }


def test_article():
    need(canonical(paths.report()) == (EVIDENCE/'article.json').read_text(),
         'Held inputs differ from the reviewed test article')


def environment():
    env = os.environ.copy()
    env['VERILATOR_ROOT'] = str(VER/'share/verilator')
    env['PATH'] = str(VER/'bin')+':'+env['PATH']
    for k in 'VERILATOR_BIN VERILATOR_FLAGS MAKEFLAGS MAKEFILES CXXFLAGS CPPFLAGS LDFLAGS'.split():
        env.pop(k,None)
    env.update(OMP_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1', LC_ALL='C')
    for tool,expected in PINS.items():
        need(digest(VER/'bin'/tool) == expected, f'Check local build of {tool}')
    return env


def versions():
    env = environment()
    return {exe:sp.check_output([exe,'--version'],env=env,text=True).splitlines()[0]
            for exe in ['verilator','g++','make']}


def inputs(target):
    return {str(p.relative_to(ROOT)):digest(p)
            for p in (Path(__file__),*target.rtl,target.bench,*target.headers)}


def compile_top(name, target=None):
    """Put the build in a content-keyed directory. Do not execute stale models."""
    if target is None:
        target = targets()[name]
    env = environment()
    meta = dict(tools=versions(), pins=PINS, inputs=inputs(target),
                flags=target.flags, top=target.top)
    key = data_hash(canonical(meta).encode())[:18]
    wd = WORK/'model'/f'{name}-{key}'
    wd.mkdir(parents=True,exist_ok=True)
    exe = wd/('V'+target.top)
    receipt = wd/'receipt'
    if (exe.is_file() and receipt.is_file() and
            receipt.read_text() == digest(exe)+'\n' and
            (wd/'inputs.json').read_text() == canonical(meta)):
        return exe
    (wd/'inputs.json').write_text(canonical(meta))
    cmd = ['nice','-n','12','verilator','--cc','--exe','--build','-j','1',
           '--top-module',target.top,'--Mdir',str(wd),*target.flags,
           *map(str,target.rtl),str(target.bench)]
    log = wd/'compile.log'
    with log.open('w') as out:
        job = sp.run(cmd,cwd=wd,env=env,stdout=out,stderr=sp.STDOUT)
    if job.returncode:
        raise RuntimeError(f'{log}\n'+log.read_text()[-1800:])
    need(meta['inputs']==inputs(target),'Sources changed during build')
    receipt.write_text(digest(exe)+'\n')
    return exe


def run(exe, args=(), timeout=60):
    if HDL[-1].is_file():
        shutil.copyfile(HDL[-1],exe.parent/HDL[-1].name)
    return sp.check_output(['nice','-n','12',str(exe),*args],cwd=exe.parent,
                           env=environment(),timeout=timeout,text=True)


def verify(name, record=False):
    test_article()
    target = targets()[name]
    exe = compile_top(name,target)
    result = json.loads(run(exe))
    audit = canonical(dict(inputs=inputs(target),tools=versions(),result=result))
    p = EVIDENCE/(name+'.json')
    if record:
        p.write_text(audit)
    else:
        need(p.read_text()==audit,'Review changed inputs or result for '+name)
    print(name,result)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('test',choices=targets())
    parser.add_argument('--record',action='store_true')
    args = parser.parse_args()
    verify(args.test,args.record)
