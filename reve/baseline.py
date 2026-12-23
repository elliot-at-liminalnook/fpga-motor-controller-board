"""Check held A–D files, including the index. Never run old board generators."""
from pathlib import Path
import subprocess

BASE = 'a16aeba982c757b4c649875311ef08153294c5ba'
ROOT = Path(__file__).resolve().parents[1]
# Revision E may update shared narrative and guidance. Older plans stay frozen.
# site/ holds the source of getairunning.com, added 2026-12-23. No study reads it.
SHARED = frozenset(name + '.md' for name in (
    'AGENTS', 'CLAUDE', 'README', 'DECISIONS', 'PRODUCT-VISION', 'REQUIREMENTS',
    'ROADMAP', 'ARCHITECTURE', 'STATUS', 'VERIFICATION', 'REV-E-PLAN'))


def git(*args):
    return subprocess.check_output(['git', *args], cwd=ROOT)


def unexpected(files):
    return sorted(p for p in files if p and p not in SHARED
                  and not p.startswith(('reve/', 'docs/rev-e/', 'site/')))


def verify():
    git('merge-base', '--is-ancestor', BASE, 'HEAD')
    for args in (('--cached', BASE), (BASE,), (BASE, 'HEAD')):
        names = git('diff', '--name-only', '-z', '--no-renames', *args, '--')
        bad = unexpected(names.decode().split('\0'))
        if bad:
            raise ValueError(f'Changed held files {args!r} {bad[:8]}')
    others = git('ls-files', '--others', '--exclude-standard', '-z', '--',
                 'board', 'fpga', 'host', 'tools', 'sim', 'revb', 'revc', 'revd',
                 'docs/reference', 'docs/research', 'docs/rev-b', 'docs/rev-c', 'docs/rev-d')
    for extra in others.decode().split('\0'):
        # The untracked owner brief at intake is outside the evidence set.
        if extra and extra != 'docs/rev-d/COMMERCIAL-OPTIMIZATION-PROMPT.md':
            raise ValueError('Unversioned file in a held tree ' + extra)
    from revd.baseline import verify as verify_previous
    verify_previous()
    print('Checked A–D source against', BASE, 'including staging and working trees.')


if __name__ == '__main__':
    verify()
