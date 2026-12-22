"""Which of our files are not under the plain MIT licence, and whether NOTICE.md names them. SPDX-License-Identifier: MIT

    python3 -B studies/fresh2/licences.py            prints what NOTICE.md leaves out, and what it finds

It reads the first 60 lines of each file for a licence line. It cannot tell that a file without one was copied from somewhere."""
import os, re, sys
from pathlib import Path
TOP = Path(__file__).resolve().parents[2]
SKIP = {'vendor', 'build', '__pycache__', 'target'}                   # not published: git ignores them
CODE = {'.py', '.c', '.cc', '.cpp', '.h', '.hpp', '.rs', '.sh', '.toml', '.patch', '.bzl', '.ld'}
LINE = re.compile(r'SPDX-License-Identifier:\s*([\w.+-]+)|^\W*license\s*=\s*"([\w.+-]+)"|Licensed under the (Apache) License', re.M)
HERE = 'studies/fresh2/'
OFFER = re.compile(r'\(Apache-2\.0\)|License(?:-Identifier)?: (Apache-2\.0|MIT)')     # how our patches say it, above the first changed file


def files(top=TOP):
    for d, sub, names in os.walk(top):
        sub[:] = [s for s in sub if s not in SKIP and not (s == 'raw' and Path(d).name == 'data')]
        for n in names: yield (Path(d) / n).relative_to(top).as_posix()


def licence(text):
    """The first licence other than MIT that the head of a file states."""
    for m in LINE.finditer('\n'.join(text.splitlines()[:60])):
        w = next(filter(None, m.groups()))
        if w.startswith(('Apache', 'GPL')): return 'GPL-3.0-or-later' if w.startswith('GPL') else 'Apache-2.0'


def found(top=TOP):
    """path -> licence, for code and patches that are not plain MIT or are patches with no line."""
    out = {}
    for f in files(top):
        if f.startswith(HERE) or Path(f).suffix not in CODE: continue
        t = (top / f).read_text(errors='replace')
        if f.endswith('.patch'): m = OFFER.search(re.split(r'^(?:---|diff) ', t, maxsplit=1, flags=re.M)[0]) or re.search(r'License-Identifier: (MIT)', t); l = 'no licence line' if not m else m[1] or 'Apache-2.0'
        else: l = licence(t)
        if l and l != 'MIT': out[f] = l
    return out


def named(path, notice):
    """NOTICE.md names a file by its own path or by a folder above it, in code quotes."""
    quoted = {q.rstrip('/').removesuffix('/*') for q in re.findall(r'`([^`]+)`', notice)}
    p = Path(path); return any(x.as_posix() in quoted for x in (p, *p.parents))


def main():
    notice = (TOP / 'NOTICE.md').read_text(); f = found(); lost = {p: l for p, l in f.items() if not named(p, notice)}
    for l in sorted(set(f.values())): print(l, sum(v == l for v in f.values()))
    for p, l in sorted(f.items()):
        if l == 'no licence line': print('no line of its own:', p)
    for p, l in sorted(lost.items()): print('NOT IN NOTICE.md:', l, p)
    return bool(lost)


if __name__ == '__main__': sys.exit(main())
