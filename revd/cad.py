"""Check D-only geometry in a temporary offline CadQuery runtime.

Reuse the already pinned source verifier and read-only wheel cache, never
the prior board model, environment or execution directory.
"""
from pathlib import Path
import argparse
import contextlib
import json
import sys
import tempfile
import subprocess
from . import study as T

PINS=T.HERE.parent/'board/rev-b/independent'
ENGINE=T.HERE/'solid.py'


@contextlib.contextmanager
def runtime(fetch=False):
    # Isolate all extracting and writing under D, and permit a clean
    # checkout to populate a D-only cache using the earlier exact pins.
    sys.path.insert(0,str(PINS))
    try:
        import provenance as p
        import cq_runtime as cq
    finally:
        sys.path.pop(0)
    home=T.OUT/'cad'
    home.mkdir(exist_ok=True,parents=True)
    out,qout,cache=p.OUT,cq.OUT,cq.CACHE
    try:
        cq.OUT=home
        if fetch or (home/'src/cadquery').is_dir():
            p.OUT=home
            cq.CACHE=home/'packages/cq'
            p.verify('cadquery',fetch=fetch)
            if fetch: list(cq.files(fetch=True))
        with cq.isolated() as mounts:
            yield mounts,cq.ENV
    finally:
        p.OUT,cq.OUT,cq.CACHE=out,qout,cache


def run(input_data,fetch=False):
    with runtime(fetch) as (mounts,env),tempfile.TemporaryDirectory(dir=T.OUT) as stage:
        io=Path(stage)
        (io/'cases.json').write_text(T.pack(input_data))
        args=['/usr/bin/bwrap','--unshare-all','--die-with-parent','--new-session',
              '--cap-drop','ALL','--clearenv','--ro-bind','/usr','/usr',
              '--symlink','usr/lib','/lib','--symlink','usr/lib','/lib64',
              '--symlink','usr/bin','/bin','--ro-bind','/etc/fonts','/etc/fonts',
              '--proc','/proc','--dev','/dev','--tmpfs','/tmp','--dir','/tmp/home',
              '--tmpfs','/run','--chdir','/work','--bind',str(io),'/work']
        for dest,path in sorted((mounts|{'/check.py':ENGINE}).items()):
            args+=['--ro-bind',str(path.resolve(strict=True)),dest]
        values=dict(env,HOME='/tmp/home',PATH='/usr/bin',LANG='C.UTF-8',LC_ALL='C.UTF-8',
                    LD_LIBRARY_PATH='/wheels/vtk/vtkmodules',OPENBLAS_NUM_THREADS='1',
                    OMP_NUM_THREADS='1',MKL_NUM_THREADS='1',NUMEXPR_NUM_THREADS='1')
        for key,v in sorted(values.items()):
            args+=['--setenv',key,v]
        args+=['--','/usr/bin/python3','-I','-B','-u','/check.py']
        subprocess.run(args,timeout=600,check=True,stdin=subprocess.DEVNULL,env={'PATH':'/usr/bin'})
        return json.loads((io/'results.json').read_text())


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--fetch',action='store_true',help='obtain verified inputs in a new checkout')
    parser.add_argument('--record',action='store_true')
    parser.add_argument('--check',action='store_true')
    a=parser.parse_args()
    if a.check: print(run([],a.fetch))
    else:
        from . import carriage
        rows=run(carriage.cases(),a.fetch)
        carriage.verify(rows)
        T.check_or_save(T.EVIDENCE/'solids.json',T.pack(rows),a.record)
