"""Writes the demonstration's robot folders. SPDX-License-Identifier: MIT.   python3 -m independent.commercial.openstack.demo.make

One small robot, 24 joints. The leg and the single joint are cut out of the same file by locking joints, so the left knee is the
same knee in all three and results can be compared across sizes. All masses and sizes are ESTIMATES."""
import xml.etree.ElementTree as ET
from pathlib import Path
from ..robot import make as rm
HERE = Path(__file__).resolve().parent; OUT = HERE / "robots"
PITCH = ["left_hip_pitch", "left_knee", "left_ankle_pitch"]
CROUCH = dict(hip_pitch=-.1, knee=.2, ankle_pitch=-.1)
KEEP = dict(knee1=PITCH[1:2], leg3=PITCH, robot24=None, stand24=None)      # joints that move; None: all

JOINT = """
[joint.{name}]
bus = {bus}
id = {id}
drive = "moteus_n1"
motor = "mj5208"
gear = "planetary"
q0_rad = {q0}
[joint.{name}.limits]
torque_nm = 6.0
velocity_rad_s = 8.0
lo_rad = {lo}
hi_rad = {hi}
timeout_s = 0.1
[joint.{name}.conf]
"servo.pid_position.kp" = 40.0
"servo.pid_position.kd" = 0.5
"servo.pid_position.ki" = 0.0
# The fastest the maker's set-up tool will choose on this board: 20 kHz / 30 (moteus_tool.py:2476, and :2400 for the filter).
# Its default, 200, makes these joints shake: stiffness 40 and damping 0.5 are our choice, not the maker's.
"servo.pid_dq_hz" = 667.0
"motor_position.sources.0.pll_filter_hz" = 667.0
"""


def whole():
    """Half-weight legs from robot/make.py, its arms, and a light trunk: about 16 kg."""
    d = rm.Doc("robot24"); d.link("trunk", rm.slab(4, (.15, .25, .4), (0, 0, .22)), spheres=[((0, 0, .45), .08)])
    for s, y in (("left", 1), ("right", -1)): rm.leg(d, s, "trunk", (0, .09 * y, 0), ml=.5)
    for s, y in (("left", 1), ("right", -1)): rm.arm(d, s, y, "trunk", (0, .16 * y, .38))
    return d.text()


def lock(text, name, keep):
    """Weld every joint not in `keep`, and drop what no longer hangs on a kept joint's path: the right leg and both arms."""
    root = ET.fromstring(text); root.set("name", name); js = {j.get("name"): j for j in root.findall("joint")}
    for n, j in js.items():
        if not n.startswith("left_") or "_sh_" in n or "elbow" in n or "wrist" in n:
            root.remove(j); root.remove(next(l for l in root.findall("link") if l.get("name") == j.find("child").get("link")))
        elif n not in keep:
            j.set("type", "fixed")
            for k in ("limit", "dynamics", "axis"): j.remove(j.find(k))
    return '<?xml version="1.0"?>\n<!-- Cut out of robot24 by demo/make.py. Masses and sizes are estimates. -->\n' + ET.tostring(root, encoding="unicode").strip() + "\n"


def files():
    """-> {relative path: text}"""
    out = {}; text = whole()
    for r, keep in KEEP.items():
        x = text if keep is None else lock(text, r, keep); out[f"{r}/robot.urdf"] = x; t = f"# Written by demo/make.py. Angles in rad, torque at the gear output in N.m. [conf] keeps the maker's names and units.\nschema = 1\n"
        for i, j in enumerate(j for j in ET.fromstring(x).findall("joint") if j.get("type") != "fixed"):
            n = j.get("name"); l = j.find("limit"); q0 = next((v for k, v in CROUCH.items() if n.endswith("_" + k)), 0.) if r == "stand24" else 0.
            t += JOINT.format(name=n, bus=i // 4, id=i % 4 + 1, q0=float(q0), lo=float(l.get("lower")), hi=float(l.get("upper")))
        out[f"{r}/joints.toml"] = t
    return out


if __name__ == "__main__":
    for p, t in files().items(): (OUT / p).parent.mkdir(parents=True, exist_ok=True); (OUT / p).write_text(t); print(OUT / p)
