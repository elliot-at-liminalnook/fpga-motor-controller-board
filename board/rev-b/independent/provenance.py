"""Pin read-only upstream inputs. Downloads require the explicit --fetch option."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile

HERE = Path(__file__).resolve().parent
DESIGN = HERE.parent
OUT = DESIGN / 'out' / 'independent'
PCB = DESIGN / 'kicad' / 'RevB-H.kicad_pcb'


def sha(path):
    with Path(path).open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def read(path):
    return json.loads(Path(path).read_text())


def save(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    data = json.dumps(value, ensure_ascii=False, allow_nan=False, indent=2) + '\n'
    with tempfile.NamedTemporaryFile('w', dir=path.parent, delete=False) as f:
        f.write(data)
    Path(f.name).replace(path)


def digest(tree):
    """Hash actual worktree bytes, including additions. No symlinks or submodules."""
    result = hashlib.sha256()
    for p in sorted(tree.rglob('*')):
        rel = p.relative_to(tree)
        if rel.parts[0] == '.git':
            continue
        if p.is_symlink() or not (p.is_file() or p.is_dir()):
            raise ValueError(f'Unexpected entry {p}')
        if p.is_file():
            result.update(rel.as_posix().encode() + b'\0' + bytes.fromhex(sha(p)))
    return result.hexdigest()


def git(tree, *args):
    return subprocess.check_output(['git', '-c', 'core.hooksPath=/dev/null',
        '-c', 'protocol.allow=never', '-c', 'protocol.https.allow=always',
        '-c', 'fetch.fsckObjects=true', '-C', str(tree), *args], text=True).strip()


def pins():
    return read(HERE / 'sources.json')


def verify(tool, fetch=False):
    pin = pins()[tool]
    target = OUT / 'src' / tool
    if not target.exists() and fetch:
        target.parent.mkdir(exist_ok=True, parents=True)
        with tempfile.TemporaryDirectory(dir=target.parent) as tmp:
            stage = Path(tmp) / tool
            stage.mkdir()
            git(stage, 'init', '--quiet')
            git(stage, 'fetch', '--depth=1', '--no-tags', '--no-recurse-submodules',
                pin['url']+'.git', pin['commit'])
            # Materialize Git symlinks as their target text. This affects only
            # an unused SymbiYosys test link. No live links are trusted.
            git(stage, 'config', 'core.symlinks', 'false')
            git(stage, 'checkout', '--detach', pin['commit'])
            git(stage, 'fsck', '--strict', '--no-dangling')
            check(stage, pin)
            stage.rename(target)
    check(target, pin)
    return target


def check(target, pin):
    if target.is_symlink() or not (target / '.git').is_dir():
        raise FileNotFoundError(f'No local checkout of {target.name}')
    if (git(target, 'rev-parse', 'HEAD') != pin['commit'] or
            git(target, 'rev-parse', 'HEAD^{tree}') != pin['git_tree'] or
            digest(target) != pin['sha256']):
        raise ValueError(f'Wrong revision or changed files in {target.name}')
    for name, checksum in pin['notices'].items():
        if sha(target / name) != checksum:
            raise ValueError(f'{name} changed in {target.name}')


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--fetch', action='store_true', help='obtain missing upstream commits only')
    p.add_argument('names', nargs='*', help='one or more names in sources.json, defaults to all')
    a = p.parse_args()
    for key in a.names or pins():
        verify(key, a.fetch)
        print('VERIFIED', key, pins()[key]['commit'])
