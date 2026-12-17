"""Check C exactly at the December 17 checkpoint, including older protected trees."""
from pathlib import Path
import subprocess
from revc.force import baseline

ROOT = Path(__file__).resolve().parents[1]
BASE = 'f8a0dd46e966f7ed8e1c68de676fca05e04e5fab'
HELD = ['revc','docs/rev-c','board','revb','docs/rev-b','host','fpga','sim']


def verify():
    def git(*args):
        return subprocess.check_output(['git',*args], cwd=ROOT)
    git('merge-base','--is-ancestor',BASE,'HEAD')
    changed = git('diff','--name-only','--no-renames','-z',BASE,'--',*HELD)
    changed += git('diff','--name-only','--cached','-z',BASE,'--',*HELD)
    changed += git('ls-files','--others','--exclude-standard','-z','--',*HELD)
    if changed:
        raise ValueError('changes to archived paths '+repr(changed[:512]))
    baseline.verify()
    print('D baseline matches', BASE, *HELD)


if __name__ == "__main__":
    verify()
