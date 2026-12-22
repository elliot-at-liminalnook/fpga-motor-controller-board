"""Finds the demonstration's own scenarios, robots and worlds, and runs them. SPDX-License-Identifier: MIT

Floors, pads and free robots belong to interface/scene.py. Until 2026-12-22 this file had to lend interface/run.py a replacement World."""
from pathlib import Path
from .. import robot
from ..interface import load, run, scene as scenes
HERE = Path(__file__).resolve().parent


def read(name):
    p = HERE / "worlds" / f"{name}.toml"; return scenes.read(p) if p.exists() else dict(scenes.EMPTY)


def execute(scenario, robot_name=None, level="joint", levels=None, scene=None, bus=None, change=None, **k):
    """interface/run.execute on a file of this folder. scene: a name in worlds/ or a dictionary, instead of the scenario's own world.
    change: scenario entries to replace, for studies of one test (demo/limits.py)."""
    s = load.scenario(HERE / "scenarios" / f"{scenario}.toml"); more = dict(levels=levels or {}) | (change or {})
    if bus: more["bus"] = bus
    if robot_name: more["robot"] = str(HERE / "robots" / robot_name)
    r, tr = run.execute(s, level, parts="openstack", extra=more, out=False, scene=read(scene) if isinstance(scene, str) else scene, **k)
    return r | dict(skipped=sorted(set(s["args"].get("moves", {})) - set(r["levels"]))), tr
