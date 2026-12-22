"""openstack/fast/example: a second drive and a second physics engine, in plain C, behind the published interface. SPDX-License-Identifier: MIT"""
import ctypes as C, sys, unittest
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
import subprocess as sp
import numpy as np
from independent.commercial.openstack import fast
from independent.commercial.openstack.interface import load, world as worlds

STEP, KNEE = "demo/scenarios/step.toml", "demo/robots/knee1"


def example():
    fast.OUT.mkdir(parents=True, exist_ok=True); so = fast.OUT / "second.so"; t = so.with_suffix(f".{__import__('os').getpid()}.tmp"); sp.run(["gcc", "-std=c11", "-D_GNU_SOURCE", "-O2", "-Wall", "-Wextra", "-Werror", "-shared", "-fPIC", str(fast.HERE / "example/second.c"), "-o", str(t), "-lm"], check=True); t.rename(so)
    L = C.CDLL(str(so)); D, P = C.c_double, C.POINTER; L.second_codec.argtypes = [C.c_int, P(fast.CodecC)]; L.second_drive.argtypes = [C.c_int, D, D, D, D, P(fast.DriveC)]; L.second_body.argtypes = [D, D, D, D, P(fast.BodyC)]; return L


class Second(unittest.TestCase):
    @classmethod
    def setUpClass(k): k.L = example()

    def body(self):
        """Inertia and weight of the knee's one swinging link, read from the other engine's inverse dynamics: J, a, b."""
        m = worlds.body(fast.STACK / KNEE / "robot.urdf", "openstack"); f = lambda q, a: m.inverse([q], [0.], [a])[0]; b = f(0., 0.); o = fast.BodyC(); self.L.second_body(f(0., 1.) - b, f(np.pi / 2, 0.), b, 0., o); return o

    def test_another_engine_same_physics(self):
        """moteus drive, pendulum formula instead of robot/. The knee's bearing has no drag, so the two must agree: 0.1 mrad."""
        a, x = fast.execute(STEP, KNEE); b, y = fast.execute(STEP, KNEE, body=self.body()); self.assertEqual((a["verdict"], b["verdict"]), ("pass", "pass")); d = np.abs(x["truth/left_knee/q_rad"] - y["truth/left_knee/q_rad"]).max(); self.assertLess(d, 1e-4); self.assertGreater(np.ptp(y["truth/left_knee/q_rad"]), .7)

    def test_another_drive_same_script_and_checks(self):
        """A drive with its own messages, in the leg between two moteus. Only the knee is swapped; the test file is untouched."""
        d, c = fast.DriveC(), fast.CodecC(); self.L.second_drive(2, 9., 40 / 6.2832, .5 / 6.2832, 0., d); self.L.second_codec(2, c)
        r, tr = fast.execute(STEP, "demo/robots/leg3", drive=dict(left_knee=d), codec=dict(left_knee=c), taped=True); self.assertEqual(r["verdict"], "pass", r["checks"]); self.assertEqual({x[3][:1] for x in r["tape"] if x[2] & 0x807f == 0x8002}, {b"S", b"A", b"C"}); self.assertEqual(sum(r["unanswered"].values()), 0)

    def test_it_can_fail(self):
        """A tenth of the stiffness and damping: the knee must miss its limit or trip the guard."""
        d, c = fast.DriveC(), fast.CodecC(); self.L.second_drive(2, 9., 1.5 / 6.2832, .01 / 6.2832, 0., d); self.L.second_codec(2, c); r, _ = fast.execute(STEP, "demo/robots/leg3", drive=dict(left_knee=d), codec=dict(left_knee=c), extra=dict(args=dict(own_weight=False, moves=load.scenario(fast.STACK / STEP)["args"]["moves"]))); self.assertEqual(r["verdict"], "fail")

    def test_an_impossible_fault_stops_the_run(self):
        d, c = fast.DriveC(), fast.CodecC(); self.L.second_drive(2, 9., 6., .08, 0., d); self.L.second_codec(2, c)
        with self.assertRaisesRegex(RuntimeError, "cannot do that fault"): fast.execute(STEP, "demo/robots/leg3", drive=dict(left_knee=d), codec=dict(left_knee=c), extra=dict(fault=[dict(t=.3, target="left_knee", type="enc_freeze")]))


if __name__ == "__main__": unittest.main()
