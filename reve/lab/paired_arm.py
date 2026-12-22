"""Use an isolated copy of the original arm program with the verified ARM tools."""
import argparse
import json
from pathlib import Path
import shutil
import subprocess as sp
import tempfile

from . import toolchain
from .records import BASE,ROOT,OUT,receipt,digest,check

BASELINE=['reve/lab/arm_origin.py']
MATERIAL=['revc/force/evidence/percussion.json','revc/force/watch/effect.h',
    'revc/force/watch/local.hpp','revc/force/watch/policy.c','revc/arm_tools.py',
    'revc/reference/architecture-packages.txt','revc/m4/arm_trial.cpp',
    'revc/force/elbow.py','revc/force/percussion.py']
INPUTS=[*MATERIAL,*BASELINE,toolchain.__file__,__file__,'docs/rev-e/REFLEX-TEST.md']


def copy(work,paths):
    for name in paths:
        source=(ROOT/name).resolve(strict=True)
        check(source.is_file() and source.is_relative_to(ROOT/'reve'),'unexpected source')
        dest=work/source.relative_to(ROOT)
        dest.parent.mkdir(exist_ok=True,parents=True)
        shutil.copyfile(source,dest)


def prepare(work,files):
    # The only C tree mounted for writing here is a disposable git archive.
    with sp.Popen(['git','archive',BASE,'revc','revb'],cwd=ROOT,stdout=sp.PIPE) as archive:
        sp.run(['tar','--no-same-owner','-xf','-'],stdin=archive.stdout,cwd=work,check=True)
        check(archive.wait()==0,'cannot unpack reference')
    for name in MATERIAL:
        check(digest(ROOT/name)==digest(work/name),'reference changed: '+name)
    for name in ('revc/out/architecture-pkg',):
        check(not (ROOT/name).is_symlink() and not (work/name).exists(),'compiler path')
        (work/name).parent.mkdir(exist_ok=True)
        sp.run(['cp','-a','--reflink=auto',ROOT/name,work/name],check=True)
    copy(work,['reve/__init__.py','reve/lab/__init__.py',*BASELINE,*files])


def invoke(module,extra=(),argv=(),timeout=2700):
    libraries=toolchain.prepare()
    with tempfile.TemporaryDirectory(prefix='arm-e-',dir=OUT) as temp:
        work=Path(temp)
        prepare(work,extra)
        call=[*toolchain.wrapper(work,libraries),'--','/usr/bin/python3','-Bum',
              'reve.lab.'+module,*argv]
        sp.run(call,timeout=timeout,check=True)
        target=work/'results'
        regular=sorted(target.iterdir())
        check(regular and all(f.is_file() and not f.is_symlink() and f.suffix in
              ('.json','.csv','.gz','.npy') for f in regular),'unexpected fixture files')
        return {f.name:f.read_bytes() for f in regular}


def run(record=False):
    results=invoke('arm_origin')
    check(set(results)=={'origin.json','region_normal.npy'},'arm origin output')
    meta=json.loads(results['origin.json'])
    dest=OUT/'region_normal.npy'
    dest.write_bytes(results['region_normal.npy'])
    check(digest(dest)==meta['source'],'calibration history')
    receipt('arm_origin',INPUTS,meta,record)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--record',action='store_true')
    run(**vars(p.parse_args()))
