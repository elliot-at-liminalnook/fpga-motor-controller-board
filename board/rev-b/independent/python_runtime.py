"""Verify locally cached pure Python wheels and expose only inside isolate.launch."""
import argparse
from contextlib import contextmanager
from pathlib import Path
import re
import subprocess
import tempfile
import sys
import zipfile
from arch_runtime import signed,environment
from provenance import OUT,read,sha

CACHE=OUT/'provenance'/'python'


def wheels(lock,fetch=False):
    if fetch:
        CACHE.mkdir(parents=True,exist_ok=True)
    for item in read(lock):
        url=item['url']
        name=f"{item['name']}-{item['version']}-py3-none-any.whl"
        if (not re.fullmatch(r'[-\w.]+',name) or
            not re.fullmatch(r'https://files\.pythonhosted\.org/packages/[0-9a-f/]+/'+re.escape(name),url)):
            raise ValueError('Expected a pinned PyPI wheel')
        path=CACHE/name
        if fetch and not path.exists():
            with tempfile.TemporaryDirectory(dir=CACHE) as temp:
                tmp=Path(temp)/'wheel'
                subprocess.run(['curl','-q','-fsS','--proto','=https','--max-time','90',
                                '--max-filesize',str(item['size']),'-o',str(tmp),url],check=True)
                if tmp.stat().st_size!=item['size'] or sha(tmp)!=item['sha256']:
                    raise ValueError('Wrong package hash')
                tmp.replace(path)
        if path.is_symlink() or path.stat().st_size!=item['size'] or sha(path)!=item['sha256']:
            raise ValueError('Changed wheel '+name)
        with zipfile.ZipFile(path) as f:
            for entry in f.infolist():
                k=Path(entry.filename)
                if (k.is_absolute() or '..' in k.parts or k.suffix in ['.pth','.so','.pyd']
                    or k.parts[0] not in [item['name'],f"{item['name']}-{item['version']}.dist-info"]):
                    raise ValueError('Unexpected package payload')
        yield path


@contextmanager
def with_wheels(lock,*arch):
    packages={'/pure/'+path.name:path for path in wheels(lock)}
    # Only load signed Python modules. An upstream /usr/share/licenses
    # symlink is absolute. Keep the whole signed file for notice lookup,
    # and omit /usr/share from this private interpreter view.
    with tempfile.TemporaryDirectory(dir=OUT) as tmp:
        root={'/packages':Path(tmp)}
        lib=f'usr/lib/python{sys.version_info.major}.{sys.version_info.minor}/site-packages'
        for spec in arch:
            for _,file in signed(spec):
                subprocess.run(['bsdtar','-xf',file,'--no-same-owner','--no-same-permissions',
                                '-C',tmp,lib],check=True)
        for p in Path(tmp).rglob('*'):
            if p.is_symlink() or p.suffix=='.pth' or not (p.is_file() or p.is_dir()):
                raise ValueError('Unsupported package object in private Python path')
        env=environment()
        env['PYTHONPATH']=':'.join(['/tool','/adapter',*packages,env['PYTHONPATH']])
        yield {**root,**packages},env


if __name__=='__main__':
    args=argparse.ArgumentParser(description=__doc__)
    args.add_argument('--fetch',action='store_true')
    args.add_argument('lock',type=Path)
    opt=args.parse_args()
    for item in wheels(opt.lock,opt.fetch):
        print('VERIFIED',item.name)
