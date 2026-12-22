"""What a git commit of this work would contain, and what in it would not work on another computer. SPDX-License-Identifier: MIT

From independent/commercial:  python3 -B studies/fresh/audit.py [--save]      --save writes studies/fresh/audit.json
Reads the working tree only. Runs `git ls-files`, which changes nothing.
"""
import collections, json, os, re, subprocess as sp, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
TOP = HERE.parents[1]
ROOT = TOP.parents[1]
OURS = ('independent/commercial', 'docs/independent-commercial')
BIG = 5_000_000                                   # bytes; the brief's limit for one file
CODE = re.compile(r'(\.(py|c|cc|cpp|h|hpp|rs|sh|patch|toml|bzl)|/Makefile|/bin/\w[\w-]*|/cargo|/vendor-bazel)$')
HOME = re.compile(r'/home/(?!stranger)[a-z]\w*/|Path\.home\(\)|~/\.(local|cargo|cache)')
HASHED = re.compile(r'build/bazel/[0-9a-f]{32}')  # bazel names this folder after the path of the checkout
SPDX = re.compile(r'SPDX-License-Identifier:?\s*([A-Za-z0-9.-]+[A-Za-z0-9])|license = "([\w.-]+)"')
GPL = re.compile(r'vendor/bldc|bldc/(?=[a-z]+/?[a-z_]*\.c)')


def committed():
    r = sp.run(['git', '-C', str(ROOT), 'ls-files', '-coz', '--exclude-standard', *OURS], capture_output=True, check=True).stdout
    return sorted(p for p in r.decode().split('\0') if p and (ROOT / p).is_file())


def findings(path, text):
    """[(kind, line, detail)] for one file."""
    out = []
    if not CODE.search(path) and not path.endswith('.md'): return out
    prose = path.endswith('.md')
    for n, line in enumerate(text.splitlines(), 1):
        if m := HOME.search(line): out.append(('personal path', n, m[0]))
        if not prose and (m := HASHED.search(line)): out.append(('folder named after one checkout', n, m[0]))
    if not prose and not SPDX.search(text) and 'Apache License' not in text[:3000]: out.append(('no licence line', 1, ''))
    return out


def audit():
    fs = committed(); sizes = {f: (ROOT / f).stat().st_size for f in fs}; hits = collections.defaultdict(list); lic = collections.Counter()
    for f in fs:
        if f.startswith('independent/commercial/studies/fresh/') or 'test_fresh' in f: continue
        if CODE.search(f) or f.endswith('.md'):
            t = (ROOT / f).read_text(errors='replace')
            if CODE.search(f): m = SPDX.search(t); lic[(m[1] or m[2]).rstrip('.') if m else 'none stated'] += 1
            for kind, n, d in findings(f, t): hits[kind].append(f'{f}:{n}' + (f' {d}' if d else ''))
    return {'files': len(fs), 'bytes': sum(sizes.values()), 'over_5_MB': {f: s for f, s in sizes.items() if s > BIG},
            'largest': dict(sorted(sizes.items(), key=lambda x: -x[1])[:8]), 'licence_lines_in_code': dict(lic), 'hits': dict(hits)}


if __name__ == '__main__':
    a = audit()
    print(f"{a['files']} files, {a['bytes'] / 1e6:.1f} MB; over 5 MB: {a['over_5_MB'] or 'none'}")
    for f, s in a['largest'].items(): print(f'  {s / 1e6:5.2f} MB  {f}')
    print('licence lines in code:', a['licence_lines_in_code'])
    for k, v in a['hits'].items():
        print(f'\n{k}: {len(v)}'); print('\n'.join('  ' + x for x in (v if k != 'no licence line' else v[:0])))
    if '--save' in sys.argv: (HERE / 'audit.json').write_text(json.dumps(a, indent=1) + '\n')
