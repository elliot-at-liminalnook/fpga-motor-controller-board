#!/usr/bin/env python3
"""From a fresh copy to the virtual joint. SPDX-License-Identifier: MIT

    python3 -B independent/commercial/studies/fresh2/start.py            (repository root)

Builds only what the joint's fast level needs: the maker's control source with our repairs, compiled for this computer. Nothing is installed.
It writes to vendor/ and build/, which git ignores. A shallow or partial copy is enough, because no old commit is read.
Never replaces a joint library that is already there, so it is safe in a folder where the full build was made.
"""
import argparse, importlib, importlib.util, os, shutil, subprocess as sp, sys, time, types
from pathlib import Path
TOP = Path(__file__).resolve().parents[2]; ROOT = TOP.parents[1]
NEED = ('moteus', 'mjlib')                                        # of the six sources in vendor.lock, the two that the joint runs


def missing(which=shutil.which, exists=os.path.exists, has=None, boost=None):
    """Arch package names that are not there."""
    has = has or (lambda m: importlib.util.find_spec(m) is not None)
    out = [p for c, p in (('g++', 'gcc'), ('git', 'git'), ('patch', 'patch'), ('diff', 'diffutils')) if not which(c)]
    out += [p for m, p in (('numpy', 'python-numpy'), ('scipy', 'python-scipy')) if not has(m)]
    if not exists('/usr/include/fmt/format.h'): out.append('fmt')
    if not exists(f"{boost or os.environ.get('BOOST_INCLUDE', '/usr/include')}/boost/version.hpp"): out.append('boost')
    return out


def locked():
    return {w[0]: (w[1], w[2]) for w in (l.split() for l in (TOP / 'vendor.lock').read_text().splitlines()) if w and not w[0].startswith('#')}


def fetch(name, url, sha):
    """One commit, checked by its hash, as bin/fetch-vendor does."""
    d = TOP / 'vendor' / name; g = lambda *a, **k: sp.run(['git', '-C', str(d), '-c', 'core.hooksPath=/dev/null', '-c', 'advice.detachedHead=false', *a], **k)
    if not (d / '.git').exists(): d.mkdir(parents=True, exist_ok=True); sp.run(['git', 'init', '-q', str(d)], check=True); g('remote', 'add', 'origin', url, check=True)
    if g('cat-file', '-e', sha + '^{commit}', stderr=sp.DEVNULL).returncode: g('fetch', '-q', '--depth', '1', 'origin', sha, check=True)
    if g('rev-parse', 'HEAD', capture_output=True, text=True).stdout.strip() != sha: g('checkout', '-q', sha, check=True)
    head = g('rev-parse', 'HEAD', capture_output=True, text=True).stdout.strip(); dirty = g('status', '--porcelain', capture_output=True, text=True).stdout.strip()
    if head != sha or dirty: raise SystemExit(f'vendor/{name} is not the locked source. Move it away and run this again.')


def boost():
    """A folder that holds only Boost: g++ breaks when /usr/include itself is given as an extra system folder."""
    real = Path(os.environ.get('BOOST_INCLUDE', '/usr/include')).resolve(); inc = TOP / 'build/inc'
    if real == inc.resolve(): return inc
    inc.mkdir(parents=True, exist_ok=True); link = inc / 'boost'
    if link.is_symlink() and link.resolve() != real / 'boost': link.unlink()
    if not link.exists(): link.symlink_to(real / 'boost')
    return inc


def library():
    """joint_x1.so and joint_n1.so from the committed patch, with the functions of joint/image/build.py. The chip image is left out: it needs the maker's 6 GB build."""
    sys.path[:0] = [p for p in (str(ROOT),) if p not in sys.path]; b = importlib.import_module('independent.commercial.joint.image.build')
    if (b.WORK / 'joint_x1.so').exists(): return 'there already'
    inc = boost(); env = dict(os.environ, BOOST_INCLUDE=str(inc), RTIMEOUT='1800'); os.environ['RTIMEOUT'] = '1800'        # bin/light stops a job after 120 s by default: too short for one file on a busy or slow computer
    sp.run([str(TOP / 'adapters/moteus/build.sh')], env=env, check=True, stdout=sp.DEVNULL)
    b.WORK.mkdir(parents=True, exist_ok=True); b.tree(b.WORK / 'moteus/joint', [b.ALL], fuzz=0)                          # fuzz 0: the committed patch must fit exactly
    b.re = types.SimpleNamespace(search=lambda *a: (None, str(inc)))                                                    # host() reads the Boost folder out of another script, where it is one person's home folder
    try: return b.host()
    finally: b.re = importlib.import_module('re')


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument('--no-run', action='store_true', help='build only'); a = p.parse_args(); t = time.time()
    if m := missing(): raise SystemExit('Missing Arch Linux packages. Install them with:\n  sudo pacman -S --needed ' + ' '.join(m))
    say = lambda s: print(f'[{time.time() - t:5.0f} s] {s}', flush=True)
    for n in NEED: say(f"fetching the maker's source: {n}"); fetch(n, *locked()[n])
    say('compiling the drive program for this computer (the slow part)'); library(); say('ready')
    if not a.no_run: sys.exit(sp.run([sys.executable, '-B', '-m', 'independent.commercial.studies.fresh2.watch'], cwd=ROOT).returncode)


if __name__ == '__main__': main()
