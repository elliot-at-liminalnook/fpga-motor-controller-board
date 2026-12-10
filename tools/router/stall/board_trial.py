#!/usr/bin/env python3
"""The whole channel board through the negotiation, in a COPY of the project, with chosen settings, and no further:
the run stops when the negotiation returns. Nothing of the project is written.

    cd <copy>/board/channel && ROUTER_DIR=<copy of tools/router> python3 <this file> NAME [rounds=120] [KEY=value ...]

KEY=value sets the constant negotiate.KEY. Written beside NAME: NAME.rounds.log (the router's log), NAME.probe.json
(probe.py's entry for every round; read it with probe_read.py). The copy's layout.py must call the router's run();
this driver replaces the arguments it gives (rounds, no patience, no packing) and installs the hook.
"""
import builtins
import json
import os
import sys
import time
from pathlib import Path

name = sys.argv[1]
settings = dict(a.split("=", 1) for a in sys.argv[2:])
rounds = int(settings.pop("rounds", 120))
sys.argv = ["layout.py"]
sys.path.insert(0, ".")
sys.path.insert(0, os.environ["ROUTER_DIR"])
sys.path.insert(0, str(Path(__file__).resolve().parent))
os.environ.setdefault("STALL_DIR", str(Path(__file__).resolve().parent))
import negotiate                      # noqa: E402  (the copy named by ROUTER_DIR)
import probe                          # noqa: E402
import layout as lay                  # noqa: E402

for k, v in settings.items():
    setattr(negotiate, k, json.loads(v))
rows = []
hook = probe.make_hook(rows, save=name + ".probe.json")
_run = negotiate.Negotiator.run


def run(self, nets, **k):
    negotiate.STALL_HOOK = hook
    k.update(rounds=rounds, patience=None, pack=False, time_limit=None)
    began = time.time()
    result = _run(self, nets, **k)
    print(json.dumps(dict(name=name, settings=settings, nets=len(nets), rounds=result["rounds"], in_conflict=len(result["in_conflict"]),
                          left_off=sorted(result["clashing"]), no_path=result["no_path"], seconds=round(time.time() - began))), flush=True)
    os._exit(0)


negotiate.Negotiator.run = run
real_open = builtins.open


def safe_open(path, *a, **k):
    if str(path).endswith("negotiate-rounds.log"):
        path = name + ".rounds.log"
    return real_open(path, *a, **k)


builtins.open = safe_open
lay.main()
