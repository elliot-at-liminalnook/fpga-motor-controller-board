"""Light syntax-only check of the embedded bench (no optimisation, no object)."""
import subprocess as sp
from pathlib import Path
from tempfile import TemporaryDirectory
from .... import finger as f
from .elab import SRC, OUT

OUT.mkdir(parents=True, exist_ok=True)
with TemporaryDirectory(dir=OUT) as work:
    here = Path(work)
    (here / "m4").mkdir()
    for k in ("step.c", "execute.hpp"):
        (here / "m4" / k).write_bytes((f.M4 / k).read_bytes())
    f.carry(here)
    (here / "m4/step.c").rename(here / "carried.inc")
    opts = [o for o in f.OPTIONS if o not in ("-O3", "-shared", "-fPIC")]
    r = sp.run([*opts, "-fsyntax-only", "-O0", "-I", str(here), str(SRC / "main.cpp")],
               capture_output=True, text=True)
    print(r.returncode); print(r.stderr[-6000:])
