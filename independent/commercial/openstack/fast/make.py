"""Writes the robots of this folder. SPDX-License-Identifier: MIT.   python3 -m independent.commercial.openstack.fast.make

robot48     the demonstration's robot plus waist, neck and two five-finger hands. It exists to load the program, not as a design: every joint,
            fingers too, has the demonstration's one motor and gear
strong...   the demonstration's knee1 and stand24 with the project's heavy motor H in every joint, which returns real power when it brakes
stand24     the demonstration's standing robot with one change a builder can make: see HOLD below
All masses and sizes are ESTIMATES."""
from pathlib import Path
import xml.etree.ElementTree as ET
from ..demo import make as dm
from ..demo.make import JOINT
from ..robot import make as rm
# A finger link weighs 15 g. On the demonstration's gear (1614 N.m/rad) its own damping swings it further every 50 us step, and the run stops
# with "the body's speed ran away". By hand: damping .1 sqrt(1614 x 5.6e-5 x 81) = 0.27 N.m.s/rad, x 50 us / 6e-6 kg.m2 = 2.2, above the limit of 2.
SOFT = """[joint.{name}.set]
k_nm_rad = 50.0
[joint.{name}.basis]
k_nm_rad = "estimate: soft enough to be stepped at 50 us with a 15 g finger link. Not a real gear"
"""
# After its 0.1 s time-out a moteus by default only damps the joint (mode 12). Mode 10 brings it to rest and then holds the angle with position
# control (vendor/moteus docs/reference/configuration.md, servo.timeout_mode).
HOLD = '"servo.timeout_mode" = 10\n'
# The maker advises max_voltage no less than 5 V above the highest supply voltage: 33.6 + 5 = 38.6, rounded up (docs/guides/electrical-setup.md:104).
LOWER = dict(strongstand24='"servo.max_voltage" = 40.0\n'); MARK = '"servo.pid_position.ki" = 0.0\n'
OUT = Path(__file__).resolve().parent / "robots"


def text():
    d = rm.Doc("robot48"); d.link("pelvis", rm.slab(1.5, (.15, .25, .12))); d.link("waist", rm.ball(.4, (0, 0, .03))); d.joint("waist_yaw", "pelvis", "waist", (0, 0, .08), rm.Z, -1, 1); d.link("trunk", rm.slab(2.5, (.15, .25, .3), (0, 0, .17))); d.joint("waist_pitch", "waist", "trunk", (0, 0, .03), rm.Y, -.6, .6)
    d.link("neck", rm.ball(.15, (0, 0, .03))); d.joint("neck_yaw", "trunk", "neck", (0, 0, .34), rm.Z, -1.2, 1.2); d.link("head", rm.ball(.5, (0, 0, .1), .08)); d.joint("neck_pitch", "neck", "head", (0, 0, .06), rm.Y, -.7, .7)
    for s, y in (("left", 1), ("right", -1)): rm.leg(d, s, "pelvis", (0, .09 * y, -.06), ml=.5)
    for s, y in (("left", 1), ("right", -1)):
        rm.arm(d, s, y, "trunk", (0, .16 * y, .27))
        for k in range(5): rm.finger(d, s, k, f"{s}_hand", (.01 if k else -.02, (-.03 + .02 * (k - 1)) if k else 0, -.12))
    return d.text()


def files():
    x = text(); t = "# Written by fast/make.py. As demo/robots, with 48 joints.\nschema = 1\n"
    for i, j in enumerate(ET.fromstring(x).findall("joint")): l = j.find("limit"); t += JOINT.format(name=j.get("name"), bus=i // 4, id=i % 4 + 1, q0=0., lo=float(l.get("lower")), hi=float(l.get("upper"))) + (SOFT.format(name=j.get("name")) if "_f" in j.get("name")[4:8] else "")
    out = {"robot48/robot.urdf": x, "robot48/joints.toml": t}; d = dm.files(); head = "# Written by fast/make.py from demo/robots/{}. {}\n"
    for a, b in (("knee1", "strong1"), ("stand24", "strongstand24")):
        t = d[f"{a}/joints.toml"].replace('motor = "mj5208"', 'motor = "H"').replace("torque_nm = 6.0", "torque_nm = 40.0").replace("velocity_rad_s = 8.0", "velocity_rad_s = 12.0"); out |= {f"{b}/robot.urdf": d[f"{a}/robot.urdf"], f"{b}/joints.toml": head.format(a, "The heavy motor H of bench/motors.json in every joint" + (". The drives turn returned energy into heat from 37 V and give up at 40 V, not 53 and 56." if b in LOWER else ".")) + (t.replace(MARK, MARK + LOWER[b]) if b in LOWER else t)}
    return out | {"stand24/robot.urdf": d["stand24/robot.urdf"], "stand24/joints.toml": head.format("stand24", "Each drive holds its joint, not only damps it, when it loses contact.") + d["stand24/joints.toml"].replace(MARK, MARK + HOLD)}


if __name__ == "__main__":
    for p, t in files().items(): (OUT / p).parent.mkdir(parents=True, exist_ok=True); (OUT / p).write_text(t); print(OUT / p)
