"""openstack/interface with drive code behind it: the maker's control source, the maker's firmware, and openstack/twin + robot. SPDX-License-Identifier: MIT
VENDOR CODE EXECUTED plus OUR SIMULATION. No device is opened."""
import json, sys, tempfile, unittest
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
import numpy as np
from independent.commercial.openstack.interface import checks, drive, live, load, regs, run, standin
from independent.commercial.openstack.interface.core import Limits, Spec
from independent.commercial.tests.test_openstack_interface import star, write
from independent.commercial.tests import test_openstack_interface as first

def setUpModule(): first.setUpModule()
def tearDownModule(): first.tearDownModule()
def go(name, level, **k): k.setdefault("out", False); return run.execute(name, level, **k)
OLD = json.loads(run.BASE.read_text())


class MakersControlCode(unittest.TestCase):
    def test_scenarios_match_the_baseline(self):
        for n in run.NAMES: r, _ = go(n, "switch"); self.assertEqual(r["verdict"], "pass", (n, r["why"], r["checks"])); self.assertEqual(checks.compare(OLD[n + "/switch"], r), [], n); self.assertIn("vendor code executed", r["label"])
    def test_one_script_three_ways(self):
        """The point of this folder. The script file is the same; the commands differ only because the drives answer differently."""
        (a, x), (b, y), (c, z) = go("swing", "switch", out=True), go("swing", "joint", out=True), go("swing", "real", behind="switch", out=True)
        self.assertEqual({r["sha256"]["openstack/interface/scripts/swing.py"] for r in (a, b, c)}, {load.sha(load.HERE / "scripts/swing.py")}); fa, fc = live.spoken(a["folder"] + "/frames.txt"), live.spoken(c["folder"] + "/frames.txt"); self.assertEqual(fa, fc); self.assertGreater(len(fa), 1000)
        self.assertLess(np.abs(x["truth/knee/q_rad"] - y["truth/knee/q_rad"]).max(), .003); self.assertEqual([r["verdict"] for r in (a, b)], ["pass"] * 2)
        self.assertEqual({q["name"]: q["verdict"] for q in c["checks"]}, {"arm follows": "cannot tell", "program sees it follow": "pass", "no fault": "pass"})      # on hardware nobody knows the true angle
    def test_mirrored_joint(self):
        c = [dict(load.scenario("swing")["check"][2], signal=f"seen/knee{k}/fault") for k in (0, 1)]; r, tr = go(dict(load.scenario("swing"), robot=star(2), duration_s=.3, check=c), "switch"); self.assertEqual(r["verdict"], "pass", r["why"]); self.assertLess(np.abs(tr["truth/knee0/q_rad"] - tr["truth/knee1/q_rad"]).max(), .002)
    def test_mixed_levels(self):
        r, _ = go(dict(load.scenario("swing"), robot=star(2), duration_s=.2, levels={"knee1": "switch"}, check=[dict(load.scenario("swing")["check"][2], signal="seen/knee1/fault")]), "joint"); self.assertEqual((r["verdict"], r["levels"]), ("pass", {"knee0": "joint", "knee1": "switch"}))


@unittest.skipUnless(standin.PROBE.exists(), "the emulated drive is not built (openstack/SPEC.md, appendix)")
class MakersFirmware(unittest.TestCase):
    def test_every_reply_byte_for_byte(self):
        """0.1 s of moving arm. Each reply of the real firmware is read by the maker's library, and our encoder must write the same bytes from those values."""
        r, _ = go(dict(load.scenario("hello"), duration_s=.1, check=[]), "chip", out=True); self.assertEqual(r["status"], "finished", r["why"]); asked, n, modes = [], 0, set()
        for k, _, i, d in live.spoken(r["folder"] + "/frames.txt"):
            if k == "S": asked.append(regs.decode(bytes.fromhex(d))[1]); continue
            v = drive.library().parse_reply(bytes.fromhex(d)) if hasattr(drive.library(), "parse_reply") else None; vals = self.values(bytes.fromhex(d)); ask = next(a for a in asked if len(regs.encode(a, vals)) == len(bytes.fromhex(d)) and regs.encode(a, vals).hex() == d); n += 1; modes.add(vals["mode"])
        self.assertGreater(n, 45); self.assertIn(10, modes); self.assertIn(0, modes)
    def values(self, d):
        from moteus.moteus import parse_reply
        g = parse_reply(d); R = drive.library().Register; self.assertIsInstance(g, dict)
        import struct
        raw = {k: g.get(k) for k in g}; return dict(mode=int(raw[R.MODE]), pos=raw[R.POSITION], vel=raw[R.VELOCITY], torque=raw[R.TORQUE], iq=raw[R.Q_CURRENT], done=raw.get(R.TRAJECTORY_COMPLETE, 0), home=raw.get(R.HOME_STATE, 1), volts=raw[R.VOLTAGE], temp=raw[R.TEMPERATURE], fault=int(raw[R.FAULT]))
    def test_what_it_cannot_do_stops_the_run(self): self.assertRaises(KeyError, go, dict(load.scenario("slip"), duration_s=.4), "chip")


class SharedParts(unittest.TestCase):
    """The same scenario files with openstack/twin and openstack/robot in place of the stand-ins."""
    def test_scenarios_pass(self):
        for n, l in (("hello", "joint"), ("hold", "joint"), ("ring", "joint"), ("ring", "switch"), ("slip_small", "switch"), ("silent", "joint")): r, _ = go(n, l, parts="openstack"); self.assertEqual(r["verdict"], "pass", (n, l, r["why"], r["checks"]))
    def test_same_through_the_makers_library(self):
        a, b = (go("hello", l, parts="openstack", out=True)[0]["folder"] for l in ("joint", "real")); self.assertEqual(live.spoken(a + "/frames.txt"), live.spoken(b + "/frames.txt"))


if __name__ == "__main__": unittest.main()
