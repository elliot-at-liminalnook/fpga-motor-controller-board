"""Verify the frozen C study independently of later force-only additions.

Do not rewrite or retarget the original receipt. Use an ephemeral Git index
to ask its original verifier to hash the archived names on the live disk.
Separately reject changes to old files, including deletions or new files
outside the authorized study paths. No checkout or change to the real index.
"""
import os
from pathlib import Path
import subprocess
import sys
import tempfile

from ..held import need
from ..receipt import FROZEN, HELD_PATHS
from . import ROOT, C_INPUT


def names(*args):
    raw = subprocess.check_output(["git", *args], cwd=ROOT)
    return {p.decode() for p in raw.split(b"\0") if p}


def permitted(path):
    return path in ("revc/README.md", "revc/HANDOVER.md") or path.startswith(
        ("revc/force/", "docs/rev-c/force/"))


def verify():
    for base, paths, test in ((FROZEN, HELD_PATHS, lambda p: False),
                              (C_INPUT, ("revc", "docs/rev-c"), permitted)):
        changes = names("diff", "--name-only", "--no-renames", "-z", base, "--", *paths)
        changes |= names("ls-files", "--others", "--exclude-standard", "-z", "--", *paths)
        blocked = sorted(p for p in changes if not test(p))
        need(not blocked, "Changes within archived scope " + str(blocked[:8]))
    with tempfile.TemporaryDirectory() as temp:
        env = dict(os.environ, GIT_INDEX_FILE=str(Path(temp) / "index"))
        subprocess.run(["git", "read-tree", C_INPUT], cwd=ROOT, env=env, check=True)
        subprocess.run([sys.executable, "-B", "-m", "revc.receipt"], cwd=ROOT, env=env, check=True)
    print("Original files and outcome receipt checked. No new full historical replay claimed.")


if __name__ == "__main__":
    verify()
