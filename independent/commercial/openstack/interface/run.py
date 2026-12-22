#!/usr/bin/env python3
"""Runs a scenario file and writes its results. SPDX-License-Identifier: MIT

  python3 -m independent.commercial.openstack.interface.run hello                 our short model
  ... run hello --level switch                                                    the maker's control code
  ... run hello --level real [--behind switch]                                    the maker's Python library, robot in memory
  ... run replay FOLDER                                                           same script, recorded answers
  ... run regress [joint|switch|real|chip] [--update]                             all scenarios of a level against baseline.json
  ... run speed                                                                   CPU time per simulated second, into speed.json
"""
import argparse, hashlib, importlib.util, json, math, sys, time, traceback
from pathlib import Path
import numpy as np
from . import bot as bots, checks, live, load, scene as scenes, standin, world as worlds
from .bot import SEEN, Bot, Halt

RUNS = load.TOP / "build/openstack/runs"; BASE = load.HERE / "baseline.json"
LABEL = dict(chip="vendor code executed, our simulation", switch="vendor code executed, our simulation", joint="our simulation", real="measurement")
NAMES = "hello swing hold ring quiet slip slip_small freeze silent".split()
QUICK = [(n, l) for n in NAMES for l in ("joint", "switch")] + [("hello", "real"), ("silent", "real")]
SLOW = [(n, "chip") for n in ("hello", "swing", "hold", "ring", "quiet", "silent")]      # the emulator cannot fake a bad encoder here, so no slip or freeze


def script_of(path):
    s = importlib.util.spec_from_file_location("scenario_script", path); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m.script


def cycle_loop(bot, link, gen, s):
    """The only loop. Same for simulation, recording and hardware. Returns how it ended and what was seen."""
    hz, rows, times, k, late = s["control_hz"], [], [], 0, 0; status, why = "finished", ""; t0 = bot._t0; n = round(s["duration_s"] * hz); live_gen = True
    try:
        while True:
            bot._tick()
            if live_gen:
                try: next(gen)
                except StopIteration: live_gen = False; bot.stop(); bot.ended = bot.t
                except Halt as e: live_gen = False; status, why = e.word, str(e); bot.ended = bot.t; bot._new.clear(); bot.stop()
                except (live.Differs, live.End): raise
                except Exception as e: live_gen = False; status, why = "error", "".join(traceback.format_exception_only(e)).strip(); bot.ended = bot.t; bot._new.clear(); bot.stop()
            rows.append(bot._row()); times.append(bot.t); bot._flush(); k += 1
            if k > n: break
            link.wait_until(t0 + k / hz); over = int((link.now() - t0) * hz + 1e-6) - k
            if over > 0: late += over; k += over                                          # woke up late: skip cycles, never send a burst
    except live.End: status, why = "recording over", ""
    except KeyboardInterrupt: status, why = "aborted", "stopped from the keyboard"
    finally:
        if status != "recording over" and not isinstance(sys.exc_info()[1], live.Differs): bot._new.clear(); bot.stop(); bot._flush()
    if bot.ended is None: bot.ended = bot.t
    return status, why, np.array(times), np.array(rows), late


def trace_of(names, times, rows, truth=None):
    """seen/ holds what the program knew. In simulation it is repeated onto the finer clock of truth/."""
    if truth: t, tr = truth; i = np.searchsorted(times, t + 1e-9, "right") - 1; i = np.clip(i, 0, len(times) - 1)
    else: t, tr, i = times, {}, slice(None)
    return dict(t=t, **{f"seen/{n}/{c}": rows[i, a, b] for a, n in enumerate(names) for b, c in enumerate(SEEN)}, **tr)


def execute(scenario, level=None, *, unit=None, out=True, link=None, parts="standin", h=worlds.H, late=None, joints=None, extra=None, behind="joint", scene=None):
    """scenario: name, path or dictionary. link: a real LiveLink, for hardware. behind: with level "real" and no link, what plays the drive in memory. scene: as scene.read() gives, instead of the scenario's own world file. Returns (result, trace)."""
    s = scenario if isinstance(scenario, dict) else load.scenario(scenario); s = dict(s, **(extra or {})); level = level or s["level"]; unit = unit or s["unit"]; mem = level == "real" and link is None; hw = link is not None; wall = time.time()
    js = joints or load.robot(s["robot"], level=behind if level == "real" else level, levels={} if hw else s["levels"], unit=unit); names = [j["name"] for j in js]; files = [s["path"], s["script"], *(Path(s["robot"]) / f for f in ("robot.urdf", "joints.toml"))]
    if hw and s["levels"]: raise load.FileError("a real robot has no simulated joints. Use a scenario without levels")
    if scene is None and "world" in s: scene = scenes.read(Path(s["world"])); files.append(s["world"])
    if hw and s["fault"]: raise load.FileError("faults on hardware are made by hand (SPEC 4.8). Use a scenario without [[fault]]")
    code = [p for d in ([load.HERE] if parts == "standin" else [load.HERE, load.TOP / "openstack/twin", load.TOP / "openstack/robot"]) for g in ("*.py", "*.c*", "*.hpp") for p in sorted(d.glob(g))]; sums = {str(Path(p).relative_to(load.TOP) if Path(p).is_relative_to(load.TOP) else p): load.sha(p) for p in files}; src = hashlib.sha256("".join(load.sha(p) for p in code).encode()).hexdigest()
    key = hashlib.sha256(json.dumps([sums, src, level, behind, unit, h, parts, scene, s, js], sort_keys=True, default=str).encode()).hexdigest()[:10]; folder = RUNS / f"{s['name']}-{'memory' if mem else level}-{key}"
    w = None if hw else worlds.World(js, Path(s["robot"]) / "robot.urdf", seed=1, bus=s["bus"], faults=s["fault"], trace_hz=s["trace_hz"], h=h, parts=parts, scene=scene); link = link or (live.rehearse(w, late or (lambda t: 0.)) if mem else live.SimLink(w)); own = link
    if out: folder.mkdir(parents=True, exist_ok=True); link = live.Recorder(link, folder / "frames.txt")
    try:
        b = Bot(js, link, s["control_hz"], model=worlds.body(Path(s["robot"]) / "robot.urdf", parts)); status, why, times, rows, over = cycle_loop(b, link, script_of(s["script"])(b, s["args"]), s)
        tr = trace_of(names, times, rows, w.truth() if getattr(own, "mark", None) is live.MARK else None)              # truth only through a link that carries the simulator's mark
        ign = w.twin.ign if w and hasattr(w.twin, "ign") else {}; lim = w.limits() if w else {}
    finally:
        if out: link.close()
        if w: w.close()
        if mem: own.close()
    est = {j["name"]: sorted(k for k, v in j["basis"].items() if v.startswith("estimate")) + [f"library: {e}" for e in j["library"]["estimate"]] for j in js}
    r = finish(s, status, why, tr, b.ended) | dict(level="memory" if mem else level, levels={j["name"]: j["level"] for j in js}, unit=unit, label=LABEL[behind] + ", through the maker's Python library" if mem else LABEL[level], parts=parts, estimates=est, estimate_count=sum(map(len, est.values())), ignored_settings=ign, drive_limits=lim, outside_trusted_range=distrust(lim), gates_passed=[],
        clamped=dict(b.clamped), bad_frames=b.bad_frames, unanswered={n: b.lost[n] + max(0, len(q) - 2) for n, q in b._asked.items()}, late_cycles=over, wall_s=round(time.time() - wall, 2), sha256=sums, code_sha256=src, exchange_step_s=h, folder=str(folder) if out else None)
    if out: r["frames_sha256"] = load.sha(folder / "frames.txt"); (folder / "run.json").write_text(json.dumps(dict(r, scenario=s, joints=js), indent=1, default=str)); np.savez_compressed(folder / "trace.npz", **tr)
    return r, tr


def distrust(limits):
    """Joints that twin/README.md says not to trust: at the torque ceiling for over 5 % of the steps, cut back by heat for over 2 %, or with back-EMF above the supply."""
    out = {}
    for n, v in limits.items():
        w = [f"{t} {100 * v[k]:.0f} % of the time" for k, t, most in (("at_ceiling", "at its torque ceiling", .05), ("heat_cutback", "cut back by heat", .02)) if v[k] > most]
        if v["emf_above_supply"]: w.append("spun past what its supply can brake")
        if w: out[n] = " and ".join(w)
    return out


def finish(s, status, why, tr, ended):
    """The program must end as the scenario expects and, if end_from_s and end_to_s are given, at that time: a stop before the fault proves nothing about the fault."""
    c = [checks.score(x, tr) for x in s["check"]]; ok = s.get("end_from_s", -math.inf) - 1e-9 <= ended <= s.get("end_to_s", math.inf) + 1e-9; end = "pass" if status == s["expect"] and ok else "fail"
    if status == s["expect"] and not ok: why += f"{"; " if why else ""}ended at {ended:.3f} s, but it had to be from {s.get("end_from_s", 0.):g} to {s.get("end_to_s", math.inf):g} s"
    return dict(name=s["name"], status=status, expect=s["expect"], ended_s=ended, why=why, checks=c, verdict=checks.worst([end] + [x["verdict"] for x in c]))


def replay(folder, script=None):
    """Run the script again on recorded answers, from a simulation or later from hardware. Raises live.Differs at the first changed frame."""
    folder = Path(folder); r = json.loads((folder / "run.json").read_text())
    if load.sha(folder / "frames.txt") != r["frames_sha256"]: raise live.Differs("frames.txt is not the recording that run.json describes")
    s, js = r["scenario"], r["joints"]; link = live.Replay(folder / "frames.txt")
    b = Bot(js, link, s["control_hz"], model=worlds.body(Path(s["robot"]) / "robot.urdf", r["parts"])); status, why, times, rows, _ = cycle_loop(b, link, script_of(script or s["script"])(b, s["args"]), s); old = np.load(folder / "trace.npz")
    tr = trace_of([j["name"] for j in js], times, rows); return finish(s, status, why, tr, b.ended) | dict(frames=link.sent, label="replay of: " + r["label"]), tr, old


def show(r):
    print(f"{r['name']} at level {r.get('level', 'replay')}: {r['verdict'].upper()}   [{r['label']}]\n  ended: {r['status']}{' - ' + r['why'] if r['why'] else ''}{'' if r['status'] == r['expect'] else '   (expected ' + r['expect'] + ')'}")
    for c in r["checks"]:
        lim = " and ".join(f"{a} {c[k]:g}" for a, k in (("at most", "limit"), ("at least", "at_least")) if c[k] is not None); v = c["value"]; print(f"  {c['verdict']:<12}{c['name']}: {c['measure']} {v if v is None or isinstance(v, str) else format(v, '.4g')}, {lim}{'   (' + c['note'] + ')' if 'note' in c else ''}")
    for k, v in (("cut back to a limit", {a: b for a, b in r.get("clamped", {}).items() if b}), ("settings this level ignores", {a: b for a, b in r.get("ignored_settings", {}).items() if b}), ("requests never answered", {a: b for a, b in r.get("unanswered", {}).items() if b}), ("short model outside its trusted range", r.get("outside_trusted_range"))):
        if v: print(f"  note: {k}: {v}")
    if r.get("folder"): print(f"  files: {r['folder']}")


def regress(update=False, which=None, path=BASE, level=None):
    which = which or [x for x in QUICK + (SLOW if level == "chip" else []) if level in (None, x[1])]
    old = json.loads(Path(path).read_text()) if Path(path).exists() else {}; new, bad = {}, 0
    for name, level in which:
        k = f"{name}/{level}"; r, _ = execute(name, level, out=False); new[k] = {x: r[x] for x in ("status", "expect", "verdict", "checks", "label")}; d = checks.compare(old[k], r) if k in old else [("rule", "no baseline yet")]; bad += any(x[0] in ("worse", "rule", "moved") for x in d) or r["verdict"] != "pass"
        print(f"{r['verdict']:<12}{k:<16}{r['wall_s']:6.1f} s   {'same as baseline' if not d else ''}"); [print(f"             {a}: {b}") for a, b in d]
    if update: Path(path).write_text(json.dumps(old | new, indent=1) + "\n"); print("baseline written. Read the changes above before you keep it.")
    return bad


def speed(path=load.HERE / "speed.json"):
    """How long one simulated second takes on this machine, now. CPU time of this process, so a busy machine matters less. The emulator runs in its own process and is not measured here."""
    out = {}
    for level in ("joint", "switch", "real"):
        for parts in ("standin", "openstack"):
            c = time.process_time(); r, tr = execute("swing", level, out=False, parts=parts); out[f"swing/{level}/{parts}"] = round((time.process_time() - c) / tr["t"][-1], 2)
    Path(path).write_text(json.dumps(dict(command="python3 -m independent.commercial.openstack.interface.run speed", label="our simulation", unit="CPU seconds per simulated second, one joint, start-up included", values=out), indent=1) + "\n"); print(out)


def main(a=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument("scenario"); p.add_argument("folder", nargs="?"); p.add_argument("--level", choices=load.LEVELS); p.add_argument("--behind", choices=load.LEVELS[:3], default="joint"); p.add_argument("--unit"); p.add_argument("--update", action="store_true"); p.add_argument("--parts", choices=("standin", "openstack"), default="standin"); a = p.parse_args(a)
    try:
        if a.scenario == "regress": return 1 if regress(a.update, level=a.folder) else 0
        if a.scenario == "speed": return speed()
        if a.scenario == "replay": r, _, _ = replay(a.folder); show(r); print(f"  {r['frames']} frames, all identical to the recording"); return 0
        r, _ = execute(a.scenario, a.level, unit=a.unit, parts=a.parts, behind=a.behind); show(r); return {"pass": 0, "fail": 1, "cannot tell": 2}[r["verdict"]]
    except (load.FileError, live.Differs, FileNotFoundError) as e: print(f"stopped: {e}"); return 3


if __name__ == "__main__": sys.exit(main())
