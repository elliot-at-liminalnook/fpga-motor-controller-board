# SPDX-License-Identifier: MIT
"""Plant one mistake at a time in a copy of the shared layer and record which tests fail. Writes mutations.json.
A mistake that no test notices is a hole in the tests. Files in place are never changed."""
import hashlib, json, os, re, shutil, subprocess, sys, tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]
PLANTED = [   # name, file, text, replacement
    ("gear divided instead of multiplied", "core", "return self.spec.sign * (q + self.spec.zero) * self.spec.gear", "return self.spec.sign * (q + self.spec.zero) / self.spec.gear"),
    ("direction ignored for speed", "core", "def rate(self, v): return self.spec.sign * v", "def rate(self, v): return v"),
    ("silence not treated as a fault", "core", "now - self.last.time > self.spec.limits.timeout: return Fault.TIMEOUT", "False: return Fault.TIMEOUT"),
    ("torque not clamped", "core", "clip(c.torque, -l.torque, l.torque)", "c.torque"),
    ("position not clamped", "core", "q, v, tau = clip(c.position, l.lo, l.hi)", "q, v, tau = c.position"),
    ("joint limit ignored in velocity mode", "core", "if c.mode is Mode.VELOCITY: v = clip(v, -down, up)", "if c.mode is Mode.VELOCITY: pass"),
    ("outward torque kept at the limit", "core", "self.last.velocity <= -down: tau = 0.0", "self.last.velocity <= -down: pass"),
    ("unheld limits not refused", "core", "        if miss: raise Unsupported(f\"{self.caps.name} in", "        if False: raise Unsupported(f\"{self.caps.name} in"),
    ("old position reading trusted", "core", " or now - s.time > l.timeout: raise", ": raise"),
    ("moteus speed limit not sent", "moteus_drive", "velocity_limit=l.velocity * g / T)", "velocity_limit=None)"),
    ("moteus radians sent as turns", "moteus_drive", "position=self.shaft(c.position) / T", "position=self.shaft(c.position)"),
    ("moteus torque ceiling not geared", "moteus_drive", "maximum_torque=l.torque / g", "maximum_torque=l.torque"),
    ("VESC target sent in one jump", "vesc_drive", "self.shaft(self.ramp(c.position, now))", "self.shaft(c.position)"),
    ("VESC current limit in amperes, not milliamperes", "vesc_drive", "i32(-a, 1e3) + i32(a, 1e3)", "i32(-a, 1) + i32(a, 1)"),
    ("VESC pole pairs forgotten in the reading", "vesc_drive", "v[\"erpm\"] / self.poles", "v[\"erpm\"]"),
    ("VESC brushed sign lost", "vesc_drive", "else -v[\"imotor\"]) if", "else v[\"imotor\"]) if"),
    ("Dynamixel speed unit wrong", "dynamixel_drive", "0.229 * math.pi / 30", "0.114 * math.pi / 30"),
    ("Dynamixel link timeout not set", "dynamixel_drive", "self._w(WATCHDOG, bytes((t,)))", "self._w(WATCHDOG, b\"\\0\")"),
    ("Dynamixel enabled before its target is set", "dynamixel_drive", "*(self._encode(self.here(), self.last.time) if mode is Mode.POSITION else ()), ", ""),
    ("Dynamixel torque mode claims a true torque", "dynamixel_drive", "unheld=((Mode.TORQUE, \"torque accuracy\"),)", "unheld=()"),
    ("Dynamixel torque share not sent", "dynamixel_drive", "self._w(PWM, struct.pack(\"<h\", self.share)),", ""),
    ("Dynamixel target sent in one jump", "dynamixel_drive", "self.shaft(self.ramp(c.position, now))", "self.shaft(c.position)"),
    ("Feetech negative numbers as two's complement", "feetech_drive", "return -x | 1 << bit if x < 0 else x", "return x & 0xffff"),
    ("Feetech speed unit bit ignored", "feetech_drive", "(0.0146 if d[0] & 4 else 0.732)", "0.732"),
    ("Feetech speed 0 assumed to mean stop", "feetech_drive", "bool(d[0] & 8)", "False"),
    ("Feetech checksum ignored", "feetech_drive", "if p[-1] != ~sum(p[2:-1]) & 0xff", "if False"),
]
def digest(): return hashlib.sha256(b"".join(p.read_bytes() for p in (*sorted((HERE / "onejoint").glob("*.py")), HERE / "fakes.py", ROOT / "tests/test_brushed_layer.py", Path(__file__)))).hexdigest()

def trial(edit=None):
    with tempfile.TemporaryDirectory() as t:
        t = Path(t); shutil.copytree(HERE, t / "studies/brushed", ignore=shutil.ignore_patterns("__pycache__")); (t / "tests").mkdir()
        shutil.copy(ROOT / "tests/test_brushed_layer.py", t / "tests"); os.symlink(ROOT / "vendor", t / "vendor")
        if edit:
            p = t / "studies/brushed/onejoint" / f"{edit[1]}.py"; s = p.read_text(); assert s.count(edit[2]) == 1, edit[0]; p.write_text(s.replace(edit[2], edit[3]))
        r = subprocess.run([sys.executable, "-B", "-m", "unittest", "tests.test_brushed_layer"], cwd=t, capture_output=True, text=True, timeout=60)
        return sorted(set(re.findall(r"^(?:FAIL|ERROR): (\w+)", r.stderr, re.M)))

if __name__ == "__main__":
    assert trial() == [], "the unchanged copy must pass"
    out = {e[0]: trial(e) for e in PLANTED}
    (HERE / "mutations.json").write_text(json.dumps(dict(source_sha256=digest(), planted=len(out), caught=sum(map(bool, out.values())), failing_tests=out), indent=1) + "\n")
    for k, v in out.items(): print("caught" if v else "MISSED", k, v)
