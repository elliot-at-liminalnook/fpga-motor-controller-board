"""Analyse every downloaded set and write results.json. SPDX-License-Identifier: MIT
Usage: python3 -B run.py [part ...]   parts: u8 deadtime thermal cogging saturation"""
import importlib
import json
import sys
from paths import HERE

PARTS = ("u8", "deadtime", "thermal", "cogging", "saturation")


def tidy(x):
    if isinstance(x, dict):
        return {k: tidy(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [tidy(v) for v in x]
    return float(f"{float(x):.5g}") if hasattr(x, "__float__") and not isinstance(x, (int, bool, str)) else x


if __name__ == "__main__":
    out = HERE / "results.json"
    r = json.loads(out.read_text()) if out.exists() else {}
    for p in sys.argv[1:] or PARTS:
        r[p] = tidy(importlib.import_module(p).run())
        print("done", p)
    out.write_text(json.dumps(r, indent=1) + "\n")
