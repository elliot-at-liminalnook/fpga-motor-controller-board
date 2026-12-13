"""Verify signed runtime objects from the NixOS cache without installing Nix or executing hooks."""
import argparse
import base64
from collections import deque
from compression import zstd
import ctypes
import hashlib
import lzma
import os
from pathlib import Path
import posixpath
import re
import struct
import subprocess
import tempfile

from provenance import OUT, read, sha

PREFIX='/nix/store/'
RELEASE='nixos-27.05pre1139489.a349d4b3ce42'
KEY='cache.nixos.org-1:6NCHdD59X431o0gWypbMrAURkbJ16ZPMQFGspcDShjY='
CACHE=OUT/'provenance'/'nix'
STORE=OUT/'nix'/'store'
SYMBOLS='0123456789abcdfghijklmnpqrsvwxyz'
IDENT=r'[0-9abcdfghijklmnpqrsvwxyz]{32}-[A-Za-z0-9+._?=-]+'
MAX=640*1024**2
XYCE='xmcdxf82pwjly2chykywmqw6aryf8jwp-xyce-7.10.0'


def require(ok,why):
    if not ok:
        raise ValueError(why)


def cache(name,fetch,bound):
    require(re.fullmatch(r'[a-z0-9]{32}\.narinfo|nar/[a-z0-9]{52}\.nar\.(?:zst|xz)',name),'URL rejected')
    dest=CACHE/name
    if not dest.exists() and fetch:
        dest.parent.mkdir(exist_ok=True,parents=True)
        with tempfile.NamedTemporaryFile(dir=dest.parent,delete=False) as f:
            try:
                subprocess.run(['curl','-q','--proto','=https','--max-time','120','--retry','2',
                    '--max-filesize',str(bound),'-fsS','-o',f.name,
                    'https://cache.nixos.org/'+name],check=True)
                Path(f.name).rename(dest)
            finally:
                Path(f.name).unlink(missing_ok=True)
    require(0<dest.stat().st_size<=bound,'Missing or oversized cache entry')
    return dest


def verify_signature(meta):
    name,key=KEY.split(':')
    who,sig=meta['Sig'].split(':')
    require(who==name,'Unknown signing authority')
    pk=base64.b64decode(key,validate=True)
    signature=base64.b64decode(sig,validate=True)
    require(len(pk)==32 and len(signature)==64,'Ed25519 size')
    refs=meta['References'].split()
    require(all(re.fullmatch(IDENT,k) for k in refs) and sorted(set(refs))==refs,'Invalid reference')
    message=';'.join(('1',meta['StorePath'],meta['NarHash'],meta['NarSize'],
                      ','.join(PREFIX+x for x in refs))).encode()
    so=ctypes.CDLL('/usr/lib/libsodium.so')
    verify=so.crypto_sign_verify_detached
    verify.argtypes=[ctypes.c_char_p,ctypes.c_char_p,ctypes.c_ulonglong,ctypes.c_char_p]
    require(so.sodium_init()>=0 and verify(signature,message,len(message),pk)==0,
            'NixOS cache Ed25519 signature mismatch')
    return refs


def metadata(package,fetch=False):
    require(re.fullmatch(IDENT,package),'Noncanonical store path')
    path=cache(package[:32]+'.narinfo',fetch,65536)
    meta={}
    for line in path.read_text().splitlines():
        k,v=line.split(':',1)
        require(k not in meta,'Repeated metadata')
        meta[k]=v.strip()
    require(meta['StorePath']==PREFIX+package,'Wrong package')
    require(meta['Compression'] in ('xz','zstd') and 0<int(meta['NarSize'])<=MAX,
            'Compression or size not supported')
    meta.setdefault('References','')  # Empty sets may be omitted by the cache.
    verify_signature(meta)
    return meta


def signature_graph(top,fetch=False,selected=None):
    todo=deque(top)
    found={}
    while todo:
        package=todo.popleft()
        if package in found:
            continue
        require(len(found)<500,'Unexpected dependency expansion')
        row=metadata(package,fetch)
        found[package]=row
        todo.extend(p for p in row['References'].split() if selected is None or p in selected)
    return found


def nix_hash(digest):
    value=int.from_bytes(digest,'little')
    return 'sha256:'+''.join(SYMBOLS[value>>shift&31] for shift in reversed(range(0,256,5)))


def parse_archive(src,root):
    """Accept canonical directories, ordinary files and internal links only."""
    def number():
        size=struct.unpack('<Q',src.read(8))[0]
        require(size<MAX,'NAR member too large')
        return size
    def word(expected=None):
        n=number()
        require(n<65536,'Invalid NAR token')
        k=src.read(n)
        require(len(k)==n and src.read(-n%8)==bytes(-n%8),'Invalid NAR padding')
        data=k.decode('utf-8')
        if expected is not None:
            require(data==expected,'Unexpected token')
        return data
    def take(path,depth=0):
        require(depth<90,'NAR nesting')
        word('(')
        word('type')
        ty=word()
        if ty=='regular':
            key=word()
            mode=0o644
            if key=='executable':
                word('')
                mode=0o755
                key=word()
            require(key=='contents','Unknown file encoding')
            n=number()
            remain=n
            with path.open('xb') as f:
                while remain:
                    b=src.read(min(remain,1024*1024))
                    require(b,'Short read')
                    f.write(b)
                    remain-=len(b)
            require(src.read(-n%8)==bytes(-n%8),'File alignment')
            path.chmod(mode)
            word(')')
        elif ty=='directory':
            path.mkdir()
            previous=''
            while True:
                key=word()
                if key==')':
                    break
                require(key=='entry','Directory member')
                word('(')
                word('name')
                name=word()
                require(name>previous and name not in ('.','..') and '/' not in name and
                        '\0' not in name,'Invalid component or order')
                previous=name
                word('node')
                take(path/name,depth+1)
                word(')')
        elif ty=='symlink':
            word('target')
            link=word()
            base=PREFIX+str(path.parent.relative_to(root.parent))
            require(posixpath.normpath(posixpath.join(base,link)).startswith(PREFIX),
                    'Foreign target '+link)
            path.symlink_to(link)
            word(')')
        else:
            raise ValueError('Unsupported filesystem object '+ty)
    word('nix-archive-1')
    take(root)
    require(not src.read(1),'Trailing data')


def nar_hash(root):
    # Recreate the canonical archive hash from the actual runtime, including
    # program bytes, the executable bit, every filename and symlink target.
    h=hashlib.sha256()
    def length(n):
        h.update(struct.pack('<Q',n))
    def words(*tokens):
        for token in tokens:
            raw=token.encode()
            length(len(raw))
            h.update(raw)
            h.update(bytes(-len(raw)%8))
    def add(path):
        words('(','type')
        if path.is_symlink():
            words('symlink','target',os.readlink(path))
        elif path.is_dir():
            words('directory')
            for p in sorted(path.iterdir(),key=lambda p:p.name):
                words('entry','(','name',p.name,'node')
                add(p)
                words(')')
        elif path.is_file():
            words('regular')
            if path.stat().st_mode&0o100:
                words('executable','')
            words('contents')
            n=path.stat().st_size
            length(n)
            with path.open('rb') as f:
                while b:=f.read(1024*1024):
                    h.update(b)
            h.update(bytes(-n%8))
        else:
            raise ValueError('Unexpected runtime member')
        words(')')
    words('nix-archive-1')
    add(root)
    return nix_hash(h.digest())


def install(name,row,fetch):
    tar=cache(row['URL'],fetch,int(row['FileSize']))
    require(nix_hash(bytes.fromhex(sha(tar)))==row['FileHash'],'Compressed hash')
    STORE.mkdir(exist_ok=True,parents=True)
    with tempfile.TemporaryDirectory(dir=STORE.parent) as d:
        archive=Path(d)/'file.nar'
        stage=Path(d)/name
        reader={'xz':lzma.open,'zstd':zstd.open}[row['Compression']]
        with reader(tar,'rb') as f,archive.open('xb') as raw:
            while data:=f.read(1024*1024):
                require(raw.tell()+len(data)<=int(row['NarSize']),'Archive size')
                raw.write(data)
        require(archive.stat().st_size==int(row['NarSize']) and
                nix_hash(bytes.fromhex(sha(archive)))==row['NarHash'],'Signed payload hash')
        with archive.open('rb') as f:
            parse_archive(f,stage)
        require(nar_hash(stage)==row['NarHash'],'Unpacked object differs from signed data')
        stage.rename(STORE/name)


def runtime(manifest,*,prepare=False,fetch=False):
    desc=read(manifest)
    packages=desc['packages']
    meta=signature_graph(desc['top'],fetch,selected=set(packages))
    require({k:v['NarHash'] for k,v in meta.items()}==packages,'Unpinned runtime component')
    mounts={}
    for k,v in meta.items():
        path=STORE/k
        if prepare and not path.exists():
            print('Preparing',k,flush=True)
            install(k,v,fetch)
        if not path.exists():
            raise FileNotFoundError(k)
        require(path.is_dir() and not path.is_symlink() and nar_hash(path)==packages[k],
                'Changed local runtime '+k)
        mounts[PREFIX+k]=path
    return mounts


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--fetch',action='store_true',help='obtain missing signed runtime files')
    p.add_argument('manifest',type=Path,nargs='+')
    a=p.parse_args()
    for path in a.manifest:
        print('VERIFIED',len(runtime(path,prepare=True,fetch=a.fetch)),'store paths in',path)
