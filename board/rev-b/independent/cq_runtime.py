"""Load only CadQuery's solid geometry modules in an offline interpreter.

The top-level GUI, sketch, assembly constraints and solver front ends require
additional dependencies. This adapter needs no top-level Workplane, mesher,
DXF, web viewer or nonlinear solver. No stubs or edits to the imported files.
"""
import argparse
from contextlib import contextmanager
from importlib.metadata import version
import platform
from pathlib import Path
from tempfile import NamedTemporaryFile,TemporaryDirectory
import subprocess
import sys
from zipfile import ZipFile

from provenance import HERE,OUT,verify,sha,read

LOCK=HERE/'cq-wheels.json'
CACHE=OUT/'packages'/'cq'
HOST={'numpy':'2.5.5','pyparsing':'3.3.3','matplotlib':'3.11.2'}
ROOTS={'cadquery-ocp':{'OCP','cadquery_ocp.libs','cadquery_ocp'},
       'cadquery-ocp-proxy':{'cadquery_ocp_proxy'},
       'multimethod':{'multimethod'},'runtype':{'runtype'},'vtk':{'vtkmodules','vtk.py'}}
ENV={'LD_LIBRARY_PATH':'/wheels/vtk/vtkmodules:/geo/usr/lib','VTK_SMP_MAX_THREADS':'1',
     'TBB_NUM_THREADS':'1','CSF_ThreadPoolSize':'1'}
SOURCE=('types.py','utils.py','selectors.py','occ_impl')


def validate_entry(info,roots):
    name=info.filename
    path=Path(name)
    if (not name or path.is_absolute() or '..' in path.parts or
        path.as_posix()!=name.rstrip('/') or chr(92) in name or
        path.parts[0] not in roots or path.suffix.lower() in ('.pth','.pyc') or
        info.flag_bits&1 or info.external_attr>>28 not in (0,4,8)):
        raise ValueError('Invalid wheel payload '+name)


def files(fetch=False):
    if sys.implementation.name!='cpython' or sys.version_info[:2]!=(3,14) or (
            platform.system(),platform.machine())!=('Linux','x86_64'):
        raise ValueError('Requires Linux x86-64 CPython 3.14 lock')
    for k,v in HOST.items():
        if version(k)!=v:
            raise ValueError(f'Review host {k} before updating lock')
    pins=read(LOCK)
    if len(pins)!=len(ROOTS) or {v['name'] for v in pins}!=ROOTS.keys():
        raise ValueError('Unexpected wheel set')
    for spec in pins:
        fn=spec['filename']
        url=spec['url']
        if (not url.startswith('https://files.pythonhosted.org/packages/') or
            not url.endswith('/'+fn) or Path(fn).name!=fn or not fn.endswith('.whl') or
            not 0<spec['size']<=160*1024**2):
            raise ValueError('Invalid package address or size')
        f=CACHE/fn
        if fetch and not f.exists():
            CACHE.mkdir(parents=True,exist_ok=True)
            with NamedTemporaryFile(dir=CACHE,delete=False) as tmp:
                part=Path(tmp.name)
            try:
                subprocess.run(['curl','-q','--proto','=https','-fsS','--max-time','900','--retry','2',
                          '--max-filesize',str(spec['size']),url,'-o',str(part)],check=True)
                if sha(part)!=spec['sha256']:
                    raise ValueError('Download hash '+fn)
                part.rename(f)
            finally:
                part.unlink(missing_ok=True)
        if f.is_symlink() or f.stat().st_size!=spec['size'] or sha(f)!=spec['sha256']:
            raise ValueError('Package hash '+fn)
        yield spec,f


@contextmanager
def isolated():
    root=verify('cadquery')/'cadquery'
    paths={'/cq/cadquery/'+p:root/p for p in SOURCE}
    with TemporaryDirectory(dir=OUT) as stage:
        for spec,f in files():
            name=spec['name']
            info=name.replace('-','_')+'-'+spec['version']+'.dist-info'
            with ZipFile(f) as z:
                if (sum(m.file_size for m in z.infolist())>750*1024**2 or
                    len(set(z.namelist()))!=len(z.namelist()) or info+'/METADATA' not in z.namelist()):
                    raise ValueError('Wheel metadata or size '+name)
                for entry in z.infolist():
                    validate_entry(entry,ROOTS[name]|{info})
                # Distinct root for each package. No setup, installer or hooks.
                dest=Path(stage)/name
                dest.mkdir()
                z.extractall(dest)
                paths['/wheels/'+name]=dest
        yield paths


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--fetch',action='store_true')
    p.add_argument('--check',action='store_true')
    args=p.parse_args()
    for spec,f in files(args.fetch):
        print('Verified',spec['filename'],sha(f))
    if args.check:
        from isolate import launch
        with isolated() as mounts:
            launch('cadquery',['/adapter/solid_run.py','--check'],OUT/'testimports'/'solid',
                   mounts=mounts,env=ENV,timeout=90)
