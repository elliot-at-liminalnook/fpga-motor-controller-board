"""Pin, verify and locally unpack selected Arch Linux dependencies without an installer."""
import argparse
from contextlib import contextmanager
from pathlib import Path
import re
import subprocess
import sys
import tempfile
from provenance import HERE, OUT, sha

CACHE=OUT/'packages'
KEYRING='/etc/pacman.d/gnupg/pubring.gpg'
LOGIC=HERE/'logic-packages.txt'
PYTHON=HERE/'python-packages.txt'


def packages(lock):
    for line in lock.read_text().splitlines():
        name,version,expected,url,size,signer=line.split()
        if not re.fullmatch(r'https://fastly\.mirror\.pkgbuild\.com/(extra|core)/os/x86_64/[A-Za-z0-9.+_:-]+\.pkg\.tar\.zst',url):
            raise ValueError('Unexpected Arch package location')
        filename=url.split('/')[-1]
        if not filename.startswith(name+'-'+version+'-'):
            raise ValueError('Unexpected package filename')
        yield name, CACHE/filename, url, int(size),expected,signer


def inputs(lock):
    paths=[Path(__file__),lock]
    for name,path,*rest in packages(lock):
        paths.extend([path,Path(str(path)+'.sig')])
    return paths


def signed(lock,fetch=False):
    for name,path,url,size,expected,signer in packages(lock):
        if fetch:
            CACHE.mkdir(parents=True,exist_ok=True)
            for suffix,bound in [('',size),('.sig',65536)]:
                target=Path(str(path)+suffix)
                if not target.exists():
                    with tempfile.NamedTemporaryFile(dir=CACHE,delete=False) as f:
                        try:
                            subprocess.run(['curl','-q','--proto','=https','-fsS','--max-time',
                                '125','--max-filesize',str(bound),'-o',f.name,url+suffix],check=True)
                            Path(f.name).rename(target)
                        finally:
                            Path(f.name).unlink(missing_ok=True)
        if path.is_symlink() or path.stat().st_size!=size or sha(path)!=expected:
            raise ValueError('Changed Arch package '+name)
        verify=subprocess.run(['gpgv','--keyring',KEYRING,'--status-fd','1',str(path)+'.sig',str(path)],
                              stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,check=True)
        verified=[s.split()[-1] for s in verify.stdout.splitlines() if s.startswith('[GNUPG:] VALIDSIG ')]
        if verified!=[signer]:
            raise ValueError('Wrong signer for '+name)
        yield name,path


@contextmanager
def mounts(*locks):
    """Extract only signed /usr payloads to a fresh root. Keep their path separate from the host."""
    with tempfile.TemporaryDirectory(dir=OUT) as tmp:
        root=Path(tmp)
        for lock in locks:
            for _,file in signed(lock):
                subprocess.run(['bsdtar','-xf',file,'--no-same-owner','--no-same-permissions',
                                '-C',root,'usr'],check=True)
        for p in root.rglob('*'):
            if p.is_symlink():
                if not p.resolve(strict=True).is_relative_to(root):
                    raise ValueError('Package link escapes its directory')
            elif not (p.is_dir() or p.is_file()):
                raise ValueError('Unsupported package object')
            elif p.suffix=='.pth':
                raise ValueError('Unexpected Python startup hook')
        yield {'/packages':root}


def environment():
    lib='/packages/usr/lib'
    return dict(LD_LIBRARY_PATH=lib+':/geo/usr/lib',PATH='/packages/usr/bin:/venv/bin:/usr/bin',
                PYTHONPATH=lib+f'/python{sys.version_info.major}.{sys.version_info.minor}/site-packages',
                ABC='/packages/usr/bin/abc',PYTHONDONTWRITEBYTECODE='1')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--fetch',action='store_true')
    parser.add_argument('locks',type=Path,nargs='*')
    args=parser.parse_args()
    for lock in args.locks or (LOGIC,PYTHON):
        for pkg,_ in signed(lock,args.fetch):
            print('VERIFIED',pkg)
