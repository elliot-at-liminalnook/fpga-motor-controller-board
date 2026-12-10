#!/usr/bin/env python3
"""Run one case and write down, for every round, WHO is in conflict with WHOM, WHERE, and what the cells in conflict
had cost before (their history). Answers three questions about a stall:
  1. is it the same few nets, or do the conflicts pass from net to net?
  2. does a conflict stay where it is, so that history can build up there, or does it move to fresh cells?
  3. what do the conflicts look like: a bare crossing of one track (9 cells: see README.md) or a long squeeze?

    python3 probe.py <router directory> <case> <output .json> [key=value ...]   (settings as for harness.py)
"""
import json
import os
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import harness


def make_hook(rows, save=None):
    """The hook a negotiation calls once a round (negotiate.STALL_HOOK). It adds one entry to `rows`, and writes
    them all to `save` (a path) every round if one is given, so a long run can be read while it goes."""
    def hook(neg, rnd, clashes, todo, present, nets):
        nx = neg.nx
        hist = neg.history
        owner = {}                                           # (layer, cell) -> nets whose centre line is there
        for net, r in neg.routes.items():
            for k, cells in r.cells.items():
                for c in cells:
                    owner.setdefault((k, c), []).append(net)
        row = dict(round=rnd + 1, present=present, nets={}, hist_cells=int((hist > 0).sum()), hist_max=float(hist.max()))
        for net, cl in clashes.items():
            if not cl:
                continue
            cells = [(k, c) for k, c in cl if k >= 0]
            vias = [c for k, c in cl if k < 0]
            h = np.array([hist[k].ravel()[c] for k, c in cells]) if cells else np.zeros(0)
            xs = [c % nx for _, c in cl]; ys = [c // nx for _, c in cl]
            # the partners: nets whose centre line comes within the halo of one of this net's cells in conflict
            near = set()
            reach = int(round((neg.clearance + neg.width) / neg.pitch)) + 1
            for k, c in cl[::3]:
                x, y = c % nx, c // nx
                for dy in range(-reach, reach + 1):
                    for dx in range(-reach, reach + 1):
                        for kk in (range(len(neg.layers)) if k < 0 else [k]):
                            for other in owner.get((kk, (y + dy) * nx + x + dx), ()):
                                if other != net:
                                    near.add(other)
            row["nets"][net] = dict(cells=len(cells), vias=len(vias), fresh=int((h == 0).sum()), hist_mean=float(h.mean()) if len(h) else 0.0,
                                    x=(min(xs) + max(xs)) / 2 * neg.pitch, y=(min(ys) + max(ys)) / 2 * neg.pitch,
                                    layers=sorted({k for k, _ in cl}), partners=sorted(near),
                                    key=hash((tuple(sorted(cl)))) % 10**9,
                                    route=hash(tuple((k, tuple(sorted(v))) for k, v in sorted(neg.routes[net].cells.items()))) % 10**9)
        rows.append(row)
        if save:
            json.dump(dict(rounds=rows), open(save, "w"))
    return hook


def main():
    router, case, out = Path(sys.argv[1]), sys.argv[2], sys.argv[3]
    kw, tune = harness.parse(sys.argv[4:])
    rows = []
    hook = make_hook(rows)
    res, *_ = harness.run_case(router, case, tune=tune, hook=hook, quiet=False, **kw)
    json.dump(dict(result={k: v for k, v in res.items()}, rounds=rows), open(out, "w"))
    print(json.dumps({k: v for k, v in res.items() if k != "counts"}))
    sys.stdout.flush()
    os._exit(0)


if __name__ == "__main__":
    main()
