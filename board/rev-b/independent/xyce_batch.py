"""Only run inside isolate.launch. The upstream simulator has no network or user directory."""
from pathlib import Path
import os
import re
import subprocess
import sys

for name in sys.argv[1:]:
    if not re.fullmatch(r'[A-Za-z0-9_-]+',name):
        raise ValueError('Unexpected deck path')
    folder=Path('/work')/name
    print('Xyce',name,flush=True)
    with (folder/'xyce.log').open('w') as f:
        run=subprocess.run([os.environ['XYCE'],'xyce.cir'],cwd=folder,
                           stdout=f,stderr=subprocess.STDOUT,timeout=120)
    log=(folder/'xyce.log').read_text()
    if run.returncode or not (folder/'xyce.cir.csv').exists() or re.search(
            r'(?i)(?:user (?:fatal|error)|time step too small|simulation aborted|unrecognized parameter)',log):
        print(log[-1300:])
        raise SystemExit('Xyce failed on '+name)
