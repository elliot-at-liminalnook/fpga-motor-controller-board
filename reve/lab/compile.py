"""Compile only named local research sources, for the host, into ignored scratch."""
from pathlib import Path
import re
import subprocess as sp
from .records import OUT,ROOT,check,digest

CXX=Path('/usr/bin/c++')
CC=Path('/usr/bin/cc')
WARN=['-Wall','-Wextra','-Wpedantic','-Werror','-Wshadow']
FP=['-fno-fast-math','-ffp-contract=off']


def build(name, files, c=False, opt='-O3', shared=False, check_math=True):
    check(re.fullmatch('[a-z0-9_-]+',name) and opt in ('-O2','-O3','-Os'),name)
    files=[(ROOT/f).resolve(strict=True) for f in files]
    check(all(f.is_relative_to(ROOT/'reve') and f.suffix in ['.cpp','.c'] for f in files),
          'local sources only')
    destination=OUT/'bin'
    destination.mkdir(parents=True,exist_ok=True)
    program=destination/(name+('.so' if shared else ''))
    compiler=CC if c else CXX
    flags=['-std=c17' if c else '-std=c++20',opt,*WARN,*(FP if check_math else []),
           *(['-fPIC','-shared'] if shared else [])]
    sp.run([compiler,*flags,*files,'-o',program,'-lm'],check=True,cwd=ROOT)
    return program,dict(compiler=sp.check_output([compiler,'-dumpfullversion'],text=True).strip(),
                       binary_sha256=digest(compiler),flags=flags)
