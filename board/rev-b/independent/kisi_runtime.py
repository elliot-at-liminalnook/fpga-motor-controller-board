"""The signed Node packages and the pinned upstream standalone kisi.mjs CLI."""
import argparse
from contextlib import contextmanager
import os
import re
from pathlib import Path
import subprocess
import tempfile
from arch_runtime import mounts, environment, inputs as dependencies
from isolate import launch
from provenance import OUT,HERE,PCB,read,sha,verify

NODE=HERE/'node-packages.txt'
CACHE=OUT/'provenance'
CLI=CACHE/'kisi.mjs'
APP='/cli/kisi.mjs'
BOARD='/input/RevB-H.kicad_pcb'


def pinned(path,lock):
    if path.is_symlink() or path.stat().st_size!=lock['bytes'] or sha(path)!=lock['sha256']:
        raise ValueError('Unverified kisi release asset')
    return path


def release(fetch=False):
    source=read(HERE/'sources.json')['kisi']
    verify('kisi')
    r=source['release']
    if r['url']!=f"https://github.com/riehlies/kisi/releases/download/v{source['version']}/kisi.mjs":
        raise ValueError('Wrong release URL')
    if fetch and not CLI.exists():
        CACHE.mkdir(exist_ok=True,parents=True)
        with tempfile.TemporaryDirectory(dir=CACHE) as temp:
            path=Path(temp)/'download'
            subprocess.run(['curl','-fsSL','--proto','=https','--proto-redir','=https',
                         '--max-time','45','--max-filesize',str(r['bytes']),'-o',str(path),r['url']],check=True)
            pinned(path,r).replace(CLI)
    return pinned(CLI,r)


def inputs():
    return [HERE/'kisi_runtime.py',release(),*dependencies(NODE)]


@contextmanager
def cli(work,board=PCB):
    asset=release()
    with mounts(NODE) as pkgs:
        def invoke(command,args,output,*,filename=board):
            # Keep both JS and WASM worker pools on one allowed processor.
            cpu=str(min(os.sched_getaffinity(0)))
            with output.open('wb') as target:
                launch('kisi',['taskset','-c',cpu,'node',APP,command,BOARD,*args],
                      work,board=filename,mounts={**pkgs,APP:asset,'/input/RevB-H.kicad_pro':PCB.with_suffix('.kicad_pro')},
                      env=dict(environment(),KISI_THREADS='1',KISI_CACHE='/work/cache'),output=target,
                      timeout=420,directory='/work',run_python=False)
            # isolate.launch merges progress on stderr. Separate only the
            # pinned progress line. A solver error must still fail parsing.
            raw=output.read_text()
            payload=re.sub(r'(?m)^kisi: field solver [0-9]+/[0-9]+ new cross-sections, [0-9]+ % '
                           r'of the length covered, [0-9]+ s\n','',raw)
            if raw!=payload:
                output.with_suffix('.log').write_text(raw)
                output.write_text(payload)
            return read(output)
        yield invoke


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--fetch',action='store_true')
    print('Verified',release(parser.parse_args().fetch))
