"""Offline C study. Check the approved source and package pins before execution."""
from contextlib import contextmanager
from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess as sp
import tempfile
from .held import WORK,ROOT,need,digest

IMPORT=ROOT/'board/rev-b/independent'
CACHE=ROOT/'board/rev-b/out/independent'
FINGERPRINTS={
    'sources.json':'2cbe8a2fd8eed86e1f890995849a0682c6bce0afeff7c7192aedb3321b5c8e00',
    'motor-packages.txt':'26bb94f16227b52efd6909dc0b7ecb21f093d3f748f7430e052246663045d66a',
    'logic-packages.txt':'94b621ed426c2eed6a14af7cad241dcfd70d0748e71b0f05b8ac0c8d76047c5a',
    'python-packages.txt':'d020c963c411f04f105a0887c6b60c404932ed02de795ff0758818ba1ed84866',
}


def locked(name):
    need(digest(IMPORT/name)==FINGERPRINTS[name],'Changed approved dependency list')
    return (IMPORT/name).read_text()


def source(name):
    info=json.loads(locked('sources.json'))[name]
    tree=CACHE/'src'/name
    need(not tree.is_symlink() and (tree/'.git').is_dir(),'Missing '+name)
    for ref,idx in [('HEAD','commit'),('HEAD^{tree}','git_tree')]:
        oid=sp.check_output(['git','-c','core.hooksPath=/dev/null','-c','protocol.allow=never',
             '-C',str(tree),'rev-parse',ref],text=True).strip()
        need(oid==info[idx],f'Unexpected {name} {idx}')
    h=sha256()
    for p in sorted(tree.rglob('*')):
        relative=p.relative_to(tree)
        if relative.parts[0]=='.git':
            continue
        need(not p.is_symlink() and (p.is_file() or p.is_dir()),'Unexpected '+str(p))
        if p.is_file():
            h.update(relative.as_posix().encode()+b'\0'+bytes.fromhex(digest(p)))
    need(h.hexdigest()==info['sha256'],'Changed '+name)
    for file,hash_ in info['notices'].items():
        need(digest(tree/file)==hash_,'Changed notice '+name)
    return tree,info


def checked_packages(manifest,only=None):
    files={}
    for line in locked(manifest).splitlines():
        name,version,expected,url,length,signer=line.split()
        if only is not None and name not in only:
            continue
        need(re.fullmatch('https://fastly[.]mirror[.]pkgbuild[.]com/(core|extra)/os/x86_64/'
                          r'[a-zA-Z0-9.+_:-]+[.]pkg[.]tar[.]zst',url),'Unexpected package source')
        p=CACHE/'packages'/url.split('/')[-1]
        sig=Path(str(p)+'.sig')
        need(p.name.startswith(f'{name}-{version}-') and not p.is_symlink() and
             not sig.is_symlink() and p.stat().st_size==int(length) and digest(p)==expected,
             f'Missing or changed {name}')
        auth=sp.run(['gpgv','--keyring','/etc/pacman.d/gnupg/pubring.gpg','--status-fd','1',
                 str(sig),str(p)],capture_output=True,text=True,check=True)
        good=[r.split()[-1] for r in auth.stdout.splitlines() if r.startswith('[GNUPG:] VALIDSIG ')]
        need(good==[signer],'Wrong signer '+name)
        files[p]=dict(name=name,version=version,url=url,sha256=expected,signer=signer)
    if only is not None:
        need({x['name'] for x in files.values()}==set(only),'Missing packages')
    return files


@contextmanager
def dependencies(manifest,only=None):
    files=checked_packages(manifest,only)
    WORK.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=WORK,prefix='deps-') as tmp:
        for p in files:
            sp.run(['bsdtar','--no-same-owner','-xf',str(p),'-C',tmp,'usr'],check=True)
        yield Path(tmp),list(files.values())


def isolate(args,work,ro,timeout=180,env=None):
    # Allow only the named read-only sources and dedicated disposable outputs.
    need(work.resolve().is_relative_to(WORK.resolve()) and work.resolve()!=WORK.resolve(),
         'Choose a dedicated local run directory')
    work.mkdir(exist_ok=True,parents=True)
    cmd=['nice','-n','12','/usr/bin/bwrap','--unshare-all','--die-with-parent',
         '--new-session','--cap-drop','ALL','--clearenv','--ro-bind','/usr','/usr',
         '--symlink','usr/lib','/lib','--symlink','usr/lib','/lib64',
         '--symlink','usr/bin','/bin','--symlink','usr/bin','/sbin',
         '--ro-bind','/etc/fonts','/etc/fonts','--proc','/proc','--dev','/dev',
         '--tmpfs','/tmp','--dir','/tmp/home','--tmpfs','/run','--chdir','/work']
    for dest,file in ro.items():
        cmd.extend(['--ro-bind',str(file.resolve(strict=True)),dest])
    cmd.extend(['--bind',str(work.resolve()),'/work'])
    setup=dict(HOME='/tmp/home',PATH='/usr/bin',LANG='C.UTF-8',LC_ALL='C.UTF-8',
        MPLBACKEND='Agg',OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1',MKL_NUM_THREADS='1',
        NUMEXPR_NUM_THREADS='1')
    setup.update(env or {})
    for k,v in setup.items():
        cmd.extend(['--setenv',k,v])
    job=sp.run([*cmd,'--',*args],env={'PATH':'/usr/bin'},capture_output=True,
               stdin=sp.DEVNULL,timeout=timeout,text=True)
    if job.returncode:
        raise RuntimeError(f'Isolated job failed {job.returncode}\n{job.stdout[:2400]}\n{job.stdout[-500:]}\n{job.stderr[-1800:]}')
    return job
