#!/usr/bin/env python3
"""Route open-source boards from scratch and score the result with KiCad's own rule check.

The boards are PCBench's (github.com/PCBench/PCBench, MIT licence; each board keeps its own licence), as
selected into easy, medium and hard sets by PCBWorld (arXiv:2607.05915, configs/datasets/d3.json). They are
downloaded data, kept outside the project in ~/Datasets (see README.md beside this file).

For each board: every track, via and copper zone is removed (rule areas are kept), every net with two or more
pads is routed by negotiate.Negotiator, the board is saved to a scratch folder, and kicad-cli's rule check is
run on it. A board counts as COMPLETE when KiCad finds no unconnected pads and no copper error that the
stripped board did not already have.

usage: bench.py [--set easy|medium|hard] [--split test|train] [--first N] [--only NAME] [--pitch MM] [--rounds N]
                [--jobs N] [--out DIR] [--results FILE] [--summary] [--retry-errors]
Each result is appended to a results file as soon as its board is done (default ~/Datasets/routebench/), and a run
started again skips the boards already in it: stop it at any time and start it again to carry on.
Prints one line per board and a summary. Not covered: whether the routing is any GOOD beyond complete and
clean (length, vias, current capacity are printed, not judged); copper pours, which are removed rather than
re-poured, so nets the original board fed through a pour must be routed as tracks here.
"""
import argparse
import collections
import concurrent.futures
import json
import os
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path.home() / "Datasets"
# Freerouting (github.com/freerouting/freerouting, GPL-3.0), release v2.6.0, the Linux command-line build: downloaded on
# 2026-11-27 with the owner's permission, sha256 dafccebd...c4ca9ab5 checked against the release's checksums file.
FREEROUTING = ROOT / "tools" / "freerouting" / "freerouting-cli"
COPPER_ERRORS = {"clearance", "shorting_items", "tracks_crossing", "hole_clearance", "copper_edge_clearance",
                 "via_hole_too_small", "hole_to_hole", "track_width", "annular_width", "solder_mask_bridge"}


def drc(path):
    out = Path(str(path) + ".drc.json")
    subprocess.run(["kicad-cli", "pcb", "drc", "--format", "json", "-o", str(out), str(path)], capture_output=True, timeout=600)
    data = json.loads(out.read_text())
    errors = collections.Counter(v["type"] for v in data["violations"] if v["type"] in COPPER_ERRORS)
    return errors, len(data.get("unconnected_items", []))


def one(name, args):
    """Runs in a fresh process (pcbnew leaks and sometimes crashes on exit)."""
    # Each board in a memory-capped scope of its own: one that needs too much is stopped and listed as an error, and
    # the others carry on (a cap on the whole run stopped it all on 2026-11-27).
    cap = ["systemd-run", "--user", "--scope", "-q", "-p", f"MemoryMax={args.board_memory}M", "-p", "MemorySwapMax=0"]
    cmd = cap + [sys.executable, "-I", __file__, "--worker", name, "--pitch", str(args.pitch), "--rounds", str(args.rounds), "--out", args.out,
           "--reroute", args.reroute, "--timeout", str(args.timeout), "--router", args.router] + (["--keep"] if args.keep else [])
    began = time.time()
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=args.timeout)
        line = next((l for l in r.stdout.splitlines() if l.startswith("RESULT ")), None)
        if line:
            return json.loads(line[7:])
        if r.returncode in (-9, 137) or "oom" in r.stderr.lower():
            return {"name": name, "error": f"stopped at its {args.board_memory} MB memory cap", "seconds": time.time() - began}
        tail = [l for l in r.stderr.splitlines() if l.strip() and "Debug:" not in l]
        return {"name": name, "error": (tail or ["no output"])[-1][:300], "seconds": time.time() - began}
    except subprocess.TimeoutExpired:
        return {"name": name, "error": f"timed out after {args.timeout} s", "seconds": time.time() - began}


def freerouting(board, stem, args):
    """Route the board with Freerouting instead: KiCad writes it out as a Specctra design (.dsn), Freerouting routes it
    and writes a session (.ses), KiCad reads the tracks back. One thread for its optimiser, so that each router has
    one processor core, and the time left of this board's limit. Returns a result in negotiate.route_board's shape;
    "rounds" is Freerouting's own count of passes, from its log."""
    import pcbnew
    import re
    dsn, ses = Path(f"{stem}.dsn"), Path(f"{stem}.ses")
    if not pcbnew.ExportSpecctraDSN(board, str(dsn)):
        raise RuntimeError("KiCad could not write the Specctra design")
    run = subprocess.run([str(FREEROUTING), "-de", str(dsn), "-do", str(ses), "-mt", "1"], capture_output=True, text=True,
                         timeout=max(10, args.timeout * 0.8))
    if not ses.exists():
        raise RuntimeError("Freerouting wrote no session: " + (run.stdout.strip().splitlines() or ["(nothing)"])[-1][-200:])
    if not pcbnew.ImportSpecctraSES(board, str(ses)):
        raise RuntimeError("KiCad could not read Freerouting's session")
    passes = re.findall(r"pass #?(\d+)", run.stdout, flags=re.I)
    return {"rounds": int(passes[-1]) if passes else 0, "pitch": 0.0, "clashing": [], "no_path": 0}


def strip_copper(text):
    """The board file with every top-level track, arc, via and copper zone taken out (keep-out areas stay).

    Done on the text, because removing tracks through KiCad 9.0.8's Python module breaks it: afterwards it hands
    back bare pointers instead of objects (seen 2026-11-27). The file is an S-expression; its top-level children
    are found by counting brackets, outside quoted strings."""
    out, i, n = [], 0, len(text)
    depth, start, in_str = 0, None, False
    keep_from = 0
    while i < n:
        ch = text[i]
        if in_str:
            if ch == "\\":
                i += 1
            elif ch == '"':
                in_str = False
        elif ch == '"':
            in_str = True
        elif ch == "(":
            depth += 1
            if depth == 2:
                start = i
        elif ch == ")":
            if depth == 2:
                head = text[start + 1:start + 12].split()[0] if text[start + 1:start + 12].split() else ""
                chunk = text[start:i + 1]
                drop = head in ("segment", "arc", "via") or (head == "zone" and "(keepout" not in chunk and "(rule_area" not in chunk)
                if drop:
                    out.append(text[keep_from:start])
                    keep_from = i + 1
            depth -= 1
        i += 1
    out.append(text[keep_from:])
    return "".join(out)


def net_class_clearances(text):
    """{net: clearance} from the (net_class NAME "..." (clearance X) ... (add_net "N") ...) blocks of an older board
    file. A net in no block takes the "Default" class's clearance."""
    import re
    out, default = {}, None
    for m in re.finditer(r'\(net_class\s+("[^"]*"|\S+)(.*?)\n\s*\)', text, flags=re.S):
        name, body = m.group(1).strip('"'), m.group(2)
        c = re.search(r"\(clearance ([\d.]+)\)", body)
        if not c:
            continue
        value = float(c.group(1))
        if name == "Default":
            default = value
        for n in re.findall(r'\(add_net\s+("[^"]*"|[^)\s]+)\)', body):
            out[n.strip('"')] = value
    if default is not None:
        return collections.defaultdict(lambda: default, out)
    return out


def worker(name, args):
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import pcbnew
    import negotiate
    src = ROOT / "PCBench" / "PCBs" / name / "processed.kicad_pcb"
    out = Path(args.out); out.mkdir(parents=True, exist_ok=True)
    stripped = out / f"{name}.stripped.kicad_pcb"
    stripped.write_text(strip_copper(src.read_text()))
    board = pcbnew.LoadBoard(str(stripped))
    # read first: after tracks are removed the settings object comes back as a bare SWIG pointer (seen on KiCad 9.0.8)
    ds = board.GetDesignSettings()
    mm = pcbnew.ToMM
    # The board's own default rules. Floors are ours, so that no board asks for something finer than a cheap factory makes.
    width = max(mm(ds.GetCurrentTrackWidth()), 0.15)
    clearance = max(mm(ds.GetSmallestClearanceValue()), 0.15)
    via, drill = max(mm(ds.GetCurrentViaSize()), 0.5), max(mm(ds.GetCurrentViaDrill()), 0.25)
    edge = mm(ds.m_CopperEdgeClearance)
    hole = mm(ds.m_HoleClearance)
    narrowest = max(mm(ds.m_TrackMinWidth), 0.15)
    base_errors, base_unconnected = drc(stripped)
    layers = [pcbnew.LayerName(L) for L in board.GetEnabledLayers().CuStack()]
    nets = collections.defaultdict(list)
    for fp in board.GetFootprints():
        for pad in fp.Pads():
            if pad.GetNetname() and pad.GetAttribute() != pcbnew.PAD_ATTRIB_NPTH:
                nets[pad.GetNetname()].append(pad)
    nets = {n: p for n, p in nets.items() if len(p) > 1}
    # Each net's clearance as KiCad's rule check will judge a track on it: the larger of its net class's (read from
    # the file's own net_class blocks; KiCad 9's Python module cannot hand them over) and its pads' own.
    classes = net_class_clearances(src.read_text())
    net_clearance = {n: max([mm(p.GetOwnClearance(p.GetPrincipalLayer())) for p in ps] + [classes.get(n, 0.0)]) for n, ps in nets.items()}
    began = time.time()
    if args.router == "freerouting":
        result = freerouting(board, out / name, args)
    else:
        result = None
    pitches = (args.pitch, args.pitch / 2)
    router, result = (None, result) if result is not None else negotiate.route_board(board, nets, layers, pitches=pitches, rounds=args.rounds, time_limit=args.timeout * 0.6,
                                           log=lambda m: print(m, file=sys.stderr), width=width, clearance=clearance, via=via,
                                           drill=drill, edge_clearance=edge, net_clearance=net_clearance, hole_clearance=hole,
                                           min_width=min(narrowest, width), reroute=args.reroute)
    routed = out / f"{name}.routed.kicad_pcb"
    pcbnew.SaveBoard(str(routed), board)
    errors, unconnected = drc(routed)
    new_errors = {k: v - base_errors.get(k, 0) for k, v in errors.items() if v > base_errors.get(k, 0)}
    print("RESULT " + json.dumps({
        "name": name, "layers": len(layers), "nets": len(nets), "pads": sum(len(p) for p in nets.values()),
        "rounds": result["rounds"], "pitch": result["pitch"], "clashing": len(result["clashing"]), "no_path": result["no_path"],
        "unconnected": unconnected, "base_unconnected": base_unconnected, "new_errors": new_errors,
        "complete": unconnected == 0 and not new_errors, "seconds": round(time.time() - began, 1),
        "width": width, "clearance": clearance}), flush=True)
    if not args.keep:                # the scratch folder may be in memory (tmpfs): do not let 677 boards pile up there
        for f in out.glob(f"{name}.*"):
            f.unlink()
    os._exit(0)                     # pcbnew can crash while Python shuts down; the result is already printed


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--set", default="easy"); ap.add_argument("--split", default="test")
    ap.add_argument("--first", type=int, default=0); ap.add_argument("--only", default="")
    ap.add_argument("--pitch", type=float, default=0.1); ap.add_argument("--rounds", type=int, default=30)
    ap.add_argument("--jobs", type=int, default=2); ap.add_argument("--timeout", type=int, default=300)
    ap.add_argument("--out", default=str(Path(os.environ.get("TMPDIR", "/tmp")) / "routebench"))
    ap.add_argument("--worker", default=""); ap.add_argument("--reroute", default="clashing")
    ap.add_argument("--router", default="negotiate", choices=["negotiate", "freerouting"],
                    help="which router to test; freerouting needs the program in ~/Datasets/tools/freerouting")
    ap.add_argument("--board-memory", type=int, default=900, help="memory cap for each board's own process, MB")
    ap.add_argument("--results", default="", help="results file (JSON lines); default ~/Datasets/routebench/SET_SPLIT.jsonl")
    ap.add_argument("--summary", action="store_true", help="only print the totals from the results file")
    ap.add_argument("--retry-errors", action="store_true", help="run again the boards whose last result was an error")
    ap.add_argument("--keep", action="store_true", help="keep each board's stripped and routed files and rule-check reports")
    args = ap.parse_args()
    if args.worker:
        try:
            return worker(args.worker, args)
        except BaseException:                     # print it ourselves: pcbnew can crash while Python reports it
            import traceback
            traceback.print_exc()
            sys.stderr.flush()
            os._exit(1)
    d3 = json.loads((ROOT / "pcbworld_d3.json").read_text())
    names = [args.only] if args.only else [n[5:] for n in d3[args.set][args.split]]
    if args.first:
        names = names[:args.first]
    # Every result is appended to this file the moment its board is done, one JSON object per line, so a crash or a
    # stop loses at most the boards in progress. A second run with the same file skips the boards already in it.
    suffix = "" if args.router == "negotiate" else f"_{args.router}"
    results_file = Path(args.results or ROOT / "routebench" / f"{args.set}_{args.split}{suffix}.jsonl")
    results_file.parent.mkdir(parents=True, exist_ok=True)
    if args.summary:
        return summary(results_file)
    done = {}
    if results_file.exists():
        for line in results_file.read_text().splitlines():
            try:
                r = json.loads(line)
            except json.JSONDecodeError:              # a line cut short by a crash
                continue
            done[r["name"]] = r
    if args.retry_errors:
        done = {n: r for n, r in done.items() if "error" not in r}
    todo = [n for n in names if n not in done]
    version = subprocess.run(["git", "describe", "--always", "--dirty"], capture_output=True, text=True,
                             cwd=Path(__file__).parent).stdout.strip()
    print(f"{args.set} {args.split}: {len(names)} boards, {len(names) - len(todo)} already in {results_file}, {len(todo)} to run "
          f"(router {version}, {args.jobs} at a time, {args.board_memory} MB and {args.timeout} s each)", flush=True)
    began = time.time()
    count = 0
    with concurrent.futures.ThreadPoolExecutor(args.jobs) as pool, results_file.open("a") as log:
        futures = {pool.submit(one, n, args): n for n in todo}
        for fut in concurrent.futures.as_completed(futures):
            try:
                r = fut.result()
            except Exception as e:                    # never let one board stop the run
                r = {"name": futures[fut], "error": f"harness: {e!r}"[:300]}
            r["router"], r["when"] = version, time.strftime("%Y-%m-%d %H:%M:%S")
            log.write(json.dumps(r) + "\n")
            log.flush()
            os.fsync(log.fileno())
            count += 1
            left = (time.time() - began) / count * (len(todo) - count)
            tag = f"[{count}/{len(todo)}, about {left / 60:.0f} min left]"
            if "error" in r:
                print(f"  ERROR    {r['name'][:44]:44s} {r['error']} {tag}", flush=True)
            else:
                print(f"  {'COMPLETE' if r['complete'] else 'partial ':8s} {r['name'][:44]:44s} nets {r['nets']:4d} rounds {r['rounds']:3d} "
                      f"clash {r['clashing']:3d} nopath {r['no_path']:3d} unconnected {r['unconnected']:3d} new errors {r['new_errors'] or '-'} "
                      f"{r['seconds']:6.1f} s {tag}", flush=True)
    summary(results_file, names)


def summary(results_file, names=None):
    """Totals from a results file: complete, partial (and why), errors."""
    rows = {}
    for line in results_file.read_text().splitlines():
        try:
            r = json.loads(line)
        except json.JSONDecodeError:
            continue
        rows[r["name"]] = r                            # a board run twice counts by its latest result
    if names is not None:
        rows = {n: r for n, r in rows.items() if n in set(names)}
    ok = [r for r in rows.values() if "error" not in r]
    complete = [r for r in ok if r["complete"]]
    why = collections.Counter()
    for r in ok:
        if not r["complete"]:
            why["still in conflict" if r["clashing"] else "no path" if r["no_path"] else "unconnected" if r["unconnected"] else "new rule errors"] += 1
    errors = collections.Counter(r["error"].split(":")[0][:40] for r in rows.values() if "error" in r)
    nets = sorted(r["nets"] for r in ok)
    print(f"{results_file.name}: {len(complete)} of {len(rows)} boards complete and clean ({len(complete) / max(len(rows), 1):.0%})"
          + (f"; {len(names) - len(rows)} not run yet" if names is not None and len(names) > len(rows) else ""))
    print(f"  not complete: {dict(why) or 'none'}; errors: {dict(errors) or 'none'}")
    if ok:
        print(f"  nets per board: median {nets[len(nets) // 2]}, largest {nets[-1]}; time per board: median "
              f"{sorted(r['seconds'] for r in ok)[len(ok) // 2]:.1f} s, total {sum(r['seconds'] for r in ok) / 60:.0f} min")

if __name__ == "__main__":
    main()
