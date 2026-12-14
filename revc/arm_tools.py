"""Build an ephemeral ARM arithmetic test. No boot code, flash image or device access."""
from contextlib import contextmanager
from pathlib import Path
import argparse
import re
import subprocess as sp
import tempfile
from .held import HERE,WORK,need,digest
from .upstream import isolate

LOCK=HERE/'reference/architecture-packages.txt'
PIN='e7e07052f2ae7b9ccd46c4bba2ba24cb28a8328e5441595dfa4431a9fc597b67'
MIRROR='https://fastly.mirror.pkgbuild.com/extra/os/x86_64/'
CACHE=WORK/'architecture-pkg'
LIBRARIES={'libclang-cpp.so.23.1':'c19b18002c63873b64ae619839d67327cb6e760801f6ec0008cfd56e37d3300a',
           'libLLVM.so.23.1':'edd0ff8c7e5144d01045164ddb2a32c472e9f27a608987859ed4885ee122db2a'}
HEADERS='arm arm64 m68k mips platform ppc riscv s390x sparc tricore unicorn x86'.split()
FILES={'clang':['usr/bin/clang-23'],
       'arm-none-eabi-binutils':['usr/arm-none-eabi/bin/'+n for n in ('ld','objdump','nm','objcopy')],
       'unicorn':['usr/include/unicorn/'+n+'.h' for n in HEADERS]+['usr/lib/libunicorn.so.2']}
ENV=dict(PATH='/arch/usr/bin:/arch/usr/arm-none-eabi/bin:/usr/bin',
         LD_LIBRARY_PATH='/arch/usr/lib')
THUMB=['clang-23','--target=thumbv7em-none-eabi','-mcpu=cortex-m4','-mthumb',
       '-mfpu=fpv4-sp-d16','-mfloat-abi=hard','-std=c11','-O3','-ffp-contract=off',
       '-ffreestanding','-fno-builtin','-fno-unwind-tables','-fno-asynchronous-unwind-tables',
       '-nostdinc','-Werror','-Wall','-Wextra','-c']


def acquire(dest,url,cap,prepare):
    if not dest.exists() and prepare:
        partial=dest.with_suffix(dest.suffix+'.part')
        need(not partial.is_symlink() and not dest.is_symlink(),'Invalid cache')
        sp.run(['curl','-q','--proto','=https','--fail','--silent','--show-error','--max-time','90',
                '--max-filesize',str(cap),url,'-o',str(partial)],check=True)
        partial.replace(dest)
    need(not dest.is_symlink() and dest.is_file() and dest.stat().st_size<=cap,
         'Missing or invalid cached object '+str(dest))


def packages(prepare=False):
    need(digest(LOCK)==PIN,'Changed ARM tool lock')
    CACHE.mkdir(exist_ok=True,parents=True)
    results={}
    for line in LOCK.read_text().splitlines():
        name,version,sha,url,size,signer=line.split()
        need(name in FILES and url==MIRROR+name+'-'+version+'-x86_64.pkg.tar.zst','Unapproved package')
        pkg=CACHE/url.split('/')[-1]
        sig=Path(str(pkg)+'.sig')
        acquire(pkg,url,int(size),prepare)
        acquire(sig,url+'.sig',8192,prepare)
        need(pkg.stat().st_size==int(size) and digest(pkg)==sha,'Damaged '+name)
        check=sp.run(['gpgv','--keyring','/etc/pacman.d/gnupg/pubring.gpg','--status-fd','1',
                      str(sig),str(pkg)],capture_output=True,text=True,check=True)
        valid=[s.split()[-1] for s in check.stdout.splitlines() if s.startswith('[GNUPG:] VALIDSIG ')]
        need(valid==[signer] and 'REVOKED' not in check.stdout and 'REVKEYSIG' not in check.stdout,
             'Unexpected signer '+name)
        results[name]=pkg
    need(set(results)==set(FILES),'Missing tool')
    return results


@contextmanager
def runtime(prepare=False):
    pkgs=packages(prepare)
    for lib,sha in LIBRARIES.items():
        need(digest(Path('/usr/lib')/lib)==sha,'Review system library '+lib)
    with tempfile.TemporaryDirectory(dir=WORK,prefix='arm-') as tmp:
        temp=Path(tmp)
        tools=temp/'verified'
        tools.mkdir()
        libs=set()
        for name,pkg in pkgs.items():
            # Extract only regular files named in this manifest. Ignore post-
            # install scripts, package paths, links and archive permissions.
            for item in FILES[name]:
                dest=tools/item
                dest.parent.mkdir(parents=True,exist_ok=True)
                with dest.open('xb') as out:
                    sp.run(['bsdtar','-xOf',str(pkg),item],stdout=out,check=True)
                need(0<dest.stat().st_size<=25000000,'Unexpected package member')
                if item.endswith('.h'):continue
                dest.chmod(0o500)
                dynamic=sp.check_output(['readelf','-d',str(dest)],text=True)
                libs.update(re.findall(r'Shared library: \[([^\]]+)\]',dynamic))
        need(all('/' not in lib and (Path('/usr/lib')/lib).is_file() for lib in libs),
             'Missing shared library or unexpected search path')
        run=temp/'local'
        mounts={'/arch':tools}
        def invoke(*args):
            command=isolate(list(args),run,mounts,env=ENV,timeout=180)
            need(not command.stderr.strip(),'Review tool diagnostic '+command.stderr[-300:])
            return command.stdout
        versions={t:invoke(t,'--version').splitlines()[0] for t in ('clang-23','objdump','ld','gcc')}
        need('clang version 23.1.7' in versions['clang-23'] and '2.47' in versions['ld'],'Wrong tool')
        yield run,invoke,dict(packages=PIN,shared_objects=sorted(libs),libraries=LIBRARIES,tools=versions)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--prepare',action='store_true',help='Fetch only the pinned and signed packages')
    with runtime(ap.parse_args().prepare) as (_,tool,versions):
        print(versions)
