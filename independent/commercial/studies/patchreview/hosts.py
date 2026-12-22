#!/usr/bin/env python3
"""Run ./headers.cc on the headers as shipped and with our fixes. SPDX-License-Identifier: Apache-2.0

  python3 -B studies/patchreview/hosts.py      # writes results/headers.json, a few seconds
"""
import json, pathlib, re, shutil, subprocess, tempfile
HERE = pathlib.Path(__file__).resolve().parent; BASE = HERE.parents[1]
IMAGE = sorted((BASE / 'studies/image/patches').glob('*.patch')); WIRE = sorted((BASE / 'studies/faultwire/patches').glob('*.patch')); FIX = sorted((HERE / 'patches').glob('*.patch'))
FIRST = [IMAGE[0], IMAGE[1], *WIRE, FIX[0], FIX[3]]
CHECK = BASE / 'studies/currentcheck/patches/0004-current-check.patch'
SHIPPED = IMAGE + WIRE; FIXED = [p for p in IMAGE if 'supervisor' not in p.name] + WIRE + FIX


def tree(to, patches):
    """The maker's fw/ with these patches, in this order. The wire patches need `patch` to skip a changed line of context (fuzz)."""
    shutil.copytree(BASE / 'vendor/moteus/fw', to / 'fw', symlinks=True)
    for p in patches:
        r = subprocess.run(['patch', '-p1', '--no-backup-if-mismatch', '-i', str(p)], cwd=to, capture_output=True, text=True)
        if r.returncode: raise RuntimeError(f'{p.name}: {r.stdout}')
    return to


def run(patches, change=None):
    with tempfile.TemporaryDirectory(prefix='patchreview-') as d:
        d = pathlib.Path(d); t = tree(d / 'tree', patches); (d / 'inc/fw').mkdir(parents=True)
        for h in (t / 'fw').glob('ext_*.h'): (d / 'inc/fw' / h.name).write_text(change(h.name, h.read_text()) if change else h.read_text())
        subprocess.run(['c++', '-std=c++20', '-O1', '-w', '-I', str(HERE / 'stubs'), '-I', str(d / 'inc'), str(HERE / 'headers.cc'), '-o', str(d / 'run')], check=True)
        return json.loads(subprocess.run([d / 'run'], check=True, capture_output=True, text=True).stdout)


def combine(name, patches, why):
    """One file against the maker's source, so that nobody has to apply ten in the right order."""
    with tempfile.TemporaryDirectory(prefix='patchreview-') as d:
        d = pathlib.Path(d); tree(d / 'b', patches); tree(d / 'a', [])
        r = subprocess.run(['diff', '-ruN', 'a/fw', 'b/fw'], cwd=d, capture_output=True, text=True).stdout
    r = re.sub(r'^((?:---|\+\+\+) \S+)\t.*$', r'\1', r, flags=re.M); r = re.sub(r'^diff -ruN .*\n', '', r, flags=re.M)
    (HERE / 'combined' / f'{name}.patch').write_text(why + '\n\nMade by hosts.py from:\n' + ''.join(f'  {p.relative_to(BASE)}\n' for p in patches) +
        '\nFor moteus dfd74db (Apache-2.0). This change is offered under the same licence.\nWritten by an independent study, not by the maker. Never run on hardware.\n---\n' + r)


def main():
    (HERE / 'combined').mkdir(exist_ok=True)
    combine('first', FIRST, 'Subject: [PATCH] First image: watchdogs, step counter, health wire, stop input')
    combine('motor', FIXED, 'Subject: [PATCH] Everything that survived the review. Unloaded motor only')
    combine('first-and-check', FIRST + [CHECK], 'Subject: [PATCH] First image, with the current check (fault 68)')
    combine('motor-and-check', FIXED + [CHECK], 'Subject: [PATCH] Everything that survived the review, with the current check (fault 68). Unloaded motor only')
    rep = {'command': 'python3 -B studies/patchreview/hosts.py', 'label': 'our own patch headers compiled for this computer; our simulation', 'as shipped': run(SHIPPED), 'with fixes': run(FIXED)}
    (HERE / 'results/headers.json').write_text(json.dumps(rep, indent=1) + '\n'); print(json.dumps(rep, indent=1))


if __name__ == '__main__': main()
