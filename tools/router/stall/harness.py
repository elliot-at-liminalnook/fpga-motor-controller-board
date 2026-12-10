#!/usr/bin/env python3
"""Run one small board through the negotiation with chosen settings and say how it went, round by round.

    python3 harness.py <router directory> <case name> [key=value ...]

The router directory is a COPY of tools/router (so trial changes never touch the project's router).
Cases are those of cases_stall.py in this directory. Settings (all optional):
    rounds=120  growth=1.6  start=0.2  hstep=1.0  pack=0  reroute=clashing  cap=1e8  seed=...
    any other KEY=value sets the constant negotiate.KEY for the run (for instance DEPTH, REACH_MAX).
Prints one line a round (nets in conflict) and a last line with the result as JSON.
"""
import json
import os
import sys
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent


def run_case(router_dir, name, rounds=120, growth=1.6, start=0.2, hstep=1.0, pack=False, reroute="clashing", settle=True,
             tune=None, hook=None, quiet=True, options=None):
    sys.path.insert(0, str(router_dir))
    sys.path.insert(0, str(HERE))
    import cases            # the copy's
    import negotiate
    import pcbnew
    import cases_stall
    bl = negotiate.bl
    case = cases_stall.CASES[name]()
    work = Path(tempfile.mkdtemp(prefix="stall-", dir=os.environ.get("TMPDIR")))
    board = cases.board_of(case["size"], case["nets"], pad=case.get("pad", 0.5), holes=case.get("holes", ()), rules=case.get("rules"),
                           round_pads=case.get("round_pads", False))
    path = work / f"{name}.kicad_pcb"
    pcbnew.SaveBoard(str(path), board)
    board = pcbnew.LoadBoard(str(path))
    pads = {}
    for fp in board.GetFootprints():
        for p in fp.Pads():
            pads.setdefault(p.GetNetname(), []).append(p)
    pads = {n: sorted(v, key=lambda p: (p.GetPosition().x, p.GetPosition().y)) for n, v in sorted(pads.items()) if n}
    rules = case.get("rules") or dict(width=cases.W, clearance=cases.C, via=0.6, drill=0.3)
    said = []
    hooked = hasattr(negotiate, "STALL_HOOK")                  # a copy with the hook in run(); without it the log line is the hook
    box = {}

    def say(line):
        said.append(line)
        if line.startswith("round "):
            if not quiet:
                print(line.split(", present")[0], file=sys.stderr, flush=True)
            if not hooked and "neg" in box:                    # (the line is written after the round's conflicts are found, before history is laid)
                neg_ = box["neg"]
                watch(neg_, int(line.split(":")[0].split()[1]) - 1, {n: neg_.conflicts(n) for n in neg_.routes}, None,
                      float(line.split("present ")[1].split(",")[0]), None)
    for k, v in (tune or {}).items():
        setattr(negotiate, k, v)
    neg = negotiate.Negotiator(board, case["layers"], width=rules["width"], clearance=rules["clearance"], via=rules["via"], drill=rules["drill"],
                               pitch=0.1, hole_gap=0.5 if "rules" not in case else rules["clearance"] + rules["drill"],
                               hole_clearance=0.25 if "rules" not in case else rules["clearance"] + (rules["via"] - rules["drill"]) / 2,
                               blocks=case.get("blocks", ()), log=say, **(case.get("router", {})))
    box["neg"] = neg
    counts = []
    def watch(neg_, rnd, clashes, todo, present, nets):
        counts.append(sum(1 for c in clashes.values() if c))
        if hook:
            hook(neg_, rnd, clashes, todo, present, nets)
    if hooked:
        negotiate.STALL_HOOK = watch
    if not settle:
        neg.settle = lambda nets, in_conflict, failed: list(in_conflict)
    began = time.time()
    result = neg.run(pads, rounds=rounds, present=start, present_growth=growth, history_step=hstep, pack=pack, reroute=reroute, **(options or {}))
    seconds = time.time() - began
    if not counts:                                           # a router with no hook: read the log
        counts = [int(line.split(" routed, ")[1].split()[0]) for line in said if line.startswith("round ")]
    out = dict(case=name, nets=len(pads), rounds=result["rounds"], in_conflict=len(result["in_conflict"]), off=len(result["clashing"]),
               no_path=result["no_path"], seconds=round(seconds, 1), counts=counts)
    return out, neg, pads, board, path


def parse(args):
    kw, tune = {}, {}
    names = dict(rounds=int, growth=float, start=float, hstep=float, pack=lambda v: v == "1", reroute=str, settle=lambda v: v == "1")
    for a in args:
        k, v = a.split("=", 1)
        if k in names:
            kw[k] = names[k](v)
        else:
            tune[k] = json.loads(v)
    return kw, tune


if __name__ == "__main__":
    kw, tune = parse(sys.argv[3:])
    out, *_ = run_case(Path(sys.argv[1]), sys.argv[2], tune=tune, quiet=False, **kw)
    print(" ".join(str(c) for c in out["counts"]))
    print(json.dumps({k: v for k, v in out.items() if k != "counts"}))
    sys.stdout.flush()
    os._exit(0)
