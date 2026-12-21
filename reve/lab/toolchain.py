"""Restore the exact two C tool libraries in a disposable mount namespace.

Only the optional --fetch operation uses HTTPS. No package hooks, privileged
install, system downgrade, executable image, or global environment changes.
"""
import argparse
from dataclasses import dataclass
from hashlib import file_digest
from pathlib import Path
import re
import subprocess as sp
import tempfile

from ..baseline import ROOT

VERSION = '23.1.7-1'
CACHE = ROOT/'reve/out'/('arch-' + VERSION)
KEYRING = '/etc/pacman.d/gnupg/pubring.gpg'
FINGERPRINT = '2191B89431BAC0A8B96DE93D244740D17C7FD0EC'


@dataclass(frozen=True)
class Archive:
    name: str
    digest: str
    length: int
    library: str
    lib_digest: str

    @property
    def file(self):
        return self.name + '-' + VERSION + '-x86_64.pkg.tar.zst'

    @property
    def url(self):
        return f'https://archive.archlinux.org/packages/{self.name[0]}/{self.name}/{self.file}'


SPECS = (
    Archive('clang-libs', '1f04b4c6c8f54dc9cb4bba5e5318f241337ae9c6e7a1720a12b5937464206052',
            34135040, 'libclang-cpp.so.23.1',
            'c19b18002c63873b64ae619839d67327cb6e760801f6ec0008cfd56e37d3300a'),
    Archive('llvm-libs', '28eb1f78dd3b538043bdabe92c2e37dbf16127ed2a111b3b1fcb6f620e4330d2',
            43456452, 'libLLVM.so.23.1',
            'edd0ff8c7e5144d01045164ddb2a32c472e9f27a608987859ed4885ee122db2a')
)


def sha(path):
    if path.is_symlink() or not path.is_file():
        raise ValueError(f'Expected a regular file at {path}')
    with path.open('rb') as f:
        return file_digest(f, 'sha256').hexdigest()


def signature_ok(status):
    flags = [line.split()[1:] for line in status.splitlines()
             if line.startswith('[GNUPG:] ')]
    return ([r[1] for r in flags if r and r[0] == 'VALIDSIG' and len(r) > 1] ==
            [FINGERPRINT] and not any(r[0] in (
                'BADSIG', 'ERRSIG', 'EXPSIG', 'EXPKEYSIG', 'REVKEYSIG',
                'KEYEXPIRED', 'KEYREVOKED', 'NO_PUBKEY') for r in flags if r))


def acquire(s, suffix, fetch):
    path = CACHE / (s.file + suffix)
    limit = 8192 if suffix else s.length
    if not path.exists() and fetch:
        with tempfile.NamedTemporaryFile(dir=CACHE) as tmp:
            sp.run(['curl', '-q', '-fsS', '--proto', '=https', '--max-time', '160',
                    '--max-filesize', str(limit), s.url+suffix], check=True, stdout=tmp)
            path.hardlink_to(tmp.name)
    if not path.is_file() or path.is_symlink() or not 0 < path.stat().st_size <= limit:
        raise ValueError(f'Missing or invalid {path}. See reve/README.md.')
    return path


def prepare(fetch=False):
    CACHE.mkdir(parents=True, exist_ok=True, mode=0o700)
    if CACHE.is_symlink() or CACHE.stat().st_mode & 0o022:
        raise ValueError('Check permissions on the private library cache')
    files = {}
    for s in SPECS:
        pkg = acquire(s, '', fetch)
        sig = acquire(s, '.sig', fetch)
        if pkg.stat().st_size != s.length or sha(pkg) != s.digest:
            raise ValueError(f'Review {s.name} package')
        log = sp.run(['gpgv', '--keyring', KEYRING, '--status-fd', '1', sig, pkg],
                     check=True, capture_output=True, text=True)
        if not signature_ok(log.stdout):
            raise ValueError(f'Unexpected signing identity for {s.name}')
        info = sp.check_output(['bsdtar', '-xOf', pkg, '.PKGINFO'], text=True)
        if not {f'pkgname = {s.name}', f'pkgver = {VERSION}', 'arch = x86_64',
                'license = Apache-2.0 WITH LLVM-exception',
                'url = https://llvm.org/'}.issubset(info.splitlines()):
            raise ValueError(f'Review {s.name} manifest')
        lib = CACHE / s.library
        if not lib.exists():
            with tempfile.NamedTemporaryFile(dir=CACHE) as tmp:
                sp.run(['bsdtar', '-xOf', pkg, 'usr/lib/'+s.library], check=True, stdout=tmp)
                lib.hardlink_to(tmp.name)
        if sha(lib) != s.lib_digest:
            raise ValueError(f'Review {lib.name} binary')
        elf = sp.check_output(['readelf', '-d', lib], text=True)
        libs = re.findall(r'\(NEEDED\).*?\[([^]]+)\]', elf)
        if not libs or 'RPATH' in elf or 'RUNPATH' in elf or any(
                '/' in name or not (Path('/usr/lib')/name).is_file() for name in libs):
            raise ValueError(f'Review {lib.name} dependencies')
        files[s.library] = lib
    return files


def wrapper(work, libraries):
    """Expose only the signed library files, verified checkout and needed tools."""
    work = Path(work).resolve(strict=True)
    if not work.is_relative_to((ROOT/'reve/out').resolve()) or work == ROOT/'reve/out':
        raise ValueError('Use a private workspace in reve/out')
    cmd = ['/usr/bin/bwrap', '--unshare-all', '--die-with-parent', '--new-session',
           '--cap-drop', 'ALL', '--clearenv', '--ro-bind', '/usr', '/usr',
           '--symlink', 'usr/lib', '/lib', '--symlink', 'usr/lib', '/lib64',
           '--symlink', 'usr/bin', '/bin', '--symlink', 'usr/bin', '/sbin',
           '--ro-bind', KEYRING, KEYRING, '--ro-bind', '/etc/fonts', '/etc/fonts',
           '--proc', '/proc', '--dev', '/dev', '--tmpfs', '/tmp', '--tmpfs', '/run',
           '--dir', '/tmp/home', '--bind', str(work), '/study', '--chdir', '/study']
    for spec in SPECS:
        lib = libraries[spec.library]
        cmd += ['--ro-bind', str(lib), '/usr/lib/'+spec.library]
    for k, v in dict(PATH='/usr/bin', HOME='/tmp/home', LANG='C.UTF-8',
                     OPENBLAS_NUM_THREADS='1', MKL_NUM_THREADS='1', OMP_NUM_THREADS='1',
                     MPLBACKEND='Agg', PYTHONDONTWRITEBYTECODE='1').items():
        cmd += ['--setenv', k, v]
    ver = '.local/opt/arch-verilator/usr'
    if (Path.home()/ver).exists():
        cmd += ['--ro-bind', str(Path.home()/ver), '/tmp/home/'+ver]
    return cmd


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--fetch', action='store_true')
    print('Verified in cache', ', '.join(prepare(ap.parse_args().fetch)))
