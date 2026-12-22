"""What stands around the robot: a floor, pads, a body that is free to move. SPDX-License-Identifier: MIT. OUR SIMULATION.

A scenario names a world file with `world = "..."`. Scripts are not told. What the body feels is recorded as truth/body/... (SPEC 4.9)."""
import math
import numpy as np
from .. import robot
from . import load
BODY = "push_x_n push_y_n push_z_n base_x_m base_y_m base_z_m tilt_rad".split()
# law: contact stiffness, damping and friction, names as robot.LAW
WORLD, PAD, EMPTY = dict(floor=bool, free=bool, pad=list, law=dict), dict(centre_m=list, size_m=list), dict(floor=False, free=False, pad=[])


def check(s, where):
    load.keys(s, WORLD, where)
    for k, v in s.items():
        if not isinstance(v, WORLD[k]): raise load.FileError(f"{where}: '{k}' must be {WORLD[k].__name__}, got {v!r}")
    for x in s.get("pad", []):
        load.keys(x, PAD, f"{where} pad")
        if set(x) != set(PAD) or any(len(v) != 3 for v in x.values()): raise load.FileError(f"{where}: a pad needs centre_m and size_m, three numbers each")
    return EMPTY | s


def read(path): return check(load.toml(path), path.name)


def empty(s): return not (s["floor"] or s["free"] or s["pad"])


class Body(robot.Robot):
    """A robot in its scene. A free one starts with its lowest foot sphere just touching the floor."""
    def __init__(self, path, scene):
        self.scene, self.push_sum, self.count = scene, np.zeros(3), 0; self.touching = bool(scene["floor"] or scene["pad"])
        super().__init__(path, scene["free"], dict(floor=scene["floor"], boxes=[(p["centre_m"], p["size_m"]) for p in scene["pad"]], **scene.get("law", {})) if self.touching else None)

    def reset(self, q, qd=None, base=None, base_vel=None):
        super().reset(q, qd, base, base_vel)
        if self.scene["free"] and base is None:
            low = min((lambda w: w[1][2] + (w[0] @ x)[2] - r)(self.where(l.name)) for l in self.model.links for x, r in l.balls); super().reset(q, qd, [0, 0, -low, 0, 0, 0, 1], base_vel)

    def step(self, h, tau):
        super().step(h, tau); self.count += 1; c = self.contacts() if self.touching else ()
        if len(c): self.push_sum += c[:, 4:].sum(0)

    def felt(self):
        """Mean force of the surroundings since the last call, base position, and tilt from upright. Order as BODY."""
        f = self.push_sum / max(1, self.count); self.push_sum, self.count = np.zeros(3), 0; b = self.base(); return [*f, *b[:3], math.acos(min(1., max(-1., 1 - 2 * (b[3]**2 + b[4]**2))))]
