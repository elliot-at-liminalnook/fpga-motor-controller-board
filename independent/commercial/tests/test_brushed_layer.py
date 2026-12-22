# SPDX-License-Identifier: GPL-3.0-or-later
"""One joint interface over four drives: byte vectors from the makers, then one mission run over all four."""
import json, math, shutil, sys, unittest
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from studies.brushed.onejoint.core import *
from studies.brushed.onejoint import dynamixel_drive as dx, feetech_drive as ft, vesc_drive as vx, moteus_drive as mt
from studies.brushed import fakes, vesc_vectors

H = bytes.fromhex
VEC = json.loads((Path(vesc_vectors.HERE) / "vectors_vesc.json").read_text())["vectors"]
def frames(name): return [Frame("can", H(d), i) for i, d in VEC[name]]
def same(fs): return [(f.id, f.data) for f in fs]


SOFT = ("velocity limit", "joint limit", "torque accuracy")      # gaps a builder may accept by name
def rig(k, timeout=0.1, accept=SOFT, velocity=2.0):
    L, A = Limits(0.3, velocity, -1.0, 1.0, timeout), frozenset(accept)
    if k == "moteus": return mt.Moteus(Spec(5, L, 0.1, gear=2.0, sign=-1, accept=A)), fakes.FakeMoteus(5)
    if k == "vesc": return vx.Vesc(Spec(5, L, 0.1, gear=2.0, zero=1.5, accept=A | {"timeout set"}, extra=dict(pole_pairs=7))), fakes.FakeVesc(5, 7, 0.05, timeout)
    if k == "dynamixel": return dx.Dynamixel(Spec(5, L, 0.354, accept=A)), fakes.FakeDynamixel(5, 0.354)
    return ft.Feetech(Spec(5, L, 1.0, accept=A, extra=dict(stall_torque=2.94))), fakes.FakeFeetech(5)
ALL = ("moteus", "vesc", "dynamixel", "feetech")


def talk(j, d, fs, now):
    s = None
    for f in fs:
        for r in d.feed(f): s = j.receive(r, now) or s
    return s

def ready(k, **kw):
    j, d = rig(k, **kw)
    if k == "vesc": d.q = 3.0                     # joint zero in the middle of the one turn it can report
    if hasattr(j, "identify"): talk(j, d, j.identify(), 0)
    talk(j, d, j.poll(), 0); return j, d

def go(j, d, c, seconds, dt=0.01, link=True):
    s = None
    for _ in range(round(seconds / dt)):
        if link: s = talk(j, d, j.command(c, d.t) + j.poll(), d.t) or s
        d.step(dt)
    return s


class Vectors(unittest.TestCase):
    def test_moteus_published(self):                              # vendor lib/python/moteus/test/moteus_test.py:70-85, 131-160
        m = mt.library(); c = m.Controller()
        self.assertEqual(c.make_position(position=math.nan, velocity=1, maximum_torque=0.0, stop_position=0.15).data,
                         H("01000a0e200000c07f0000803f0e25000000009a99193e"))
        j = mt.Moteus(Spec(1, Limits(1, 1), 1.0))
        s = j.receive(Frame("canfd", H("2404000a00100200fe2000230d203040"), 0x0100), 0)
        self.assertAlmostEqual(s.position, 0.0528 * 2 * math.pi, 9); self.assertAlmostEqual(s.torque, 0.32, 9); self.assertAlmostEqual(s.volts, 16, 9)

    def test_moteus_torque_frame_by_hand(self):                   # docs/protocol/can.md layout, worked by hand
        j, _ = ready("moteus"); j.start(Mode.TORQUE); f = j.command(Command(Mode.TORQUE, torque=0.2), 0)[0]
        self.assertEqual(f.id, 0x8005)
        # mode 10; 6 floats from 0x20: nan, 0, -0.1, 0, 0, 0.15; then 0x27 timeout 0.1 s; 0x2b integral scale 0
        self.assertTrue(f.data.startswith(H("01000a 0c0620 0000c07f 00000000 cdccccbd 00000000 00000000 9a99193e")), f.data.hex())
        self.assertIn(H("0d27cdcccc3d"), f.data); self.assertIn(H("0d2b00000000"), f.data)

    def test_vesc_document_example(self):                         # comm_can.md: 51 A to id 23
        self.assertEqual((vx.can(23, 1, vx.i32(51, 1e3)).id, vx.i32(51, 1e3)), (0x117, H("0000C738")))

    def test_vesc_against_vendor_code(self):
        j = vx.Vesc(Spec(5, Limits(12.5, 1e4), 1.0, accept=frozenset({"timeout set", "velocity limit"}), extra=dict(pole_pairs=1, host=200)))
        j.last = State(0, position=math.radians(90.5000001), velocity=0.0)
        self.assertEqual(same(j.start(Mode.TORQUE))[0], same(frames("limits_-12.5_12.5_id5"))[0])
        self.assertEqual(same(j.command(Command(Mode.TORQUE, torque=-0.0123), 0)), same(frames("current_-0.0123A_id5")))
        self.assertEqual(same(j.command(Command(Mode.VELOCITY, velocity=-1500.0001 * math.pi / 30), 0)), same(frames("rpm_-1500_id5")))
        self.assertEqual(same(j.command(Command(Mode.POSITION, position=math.radians(90.5000001)), 0)), same(frames("pos_90.5deg_id5")))
        self.assertEqual(same(vx.pack(5, 200, 0, H("3200008000"))), same(frames("short_id5")))
        self.assertEqual(vx.status1(frames("status1_id5")[0].data), (-1234, 0.3, -0.125))    # 0.38 A arrives as 0.3 A

    def test_vesc_long_reply(self):
        fs = frames("reply_to_200_from_200")
        for brushed, amps in ((False, -1.25), (True, -2.0)):      # brushed: 2.0 A driving at negative duty
            j = vx.Vesc(Spec(200, Limits(1, 1), 1.0, accept=frozenset({"timeout set"}), extra=dict(pole_pairs=7, host=200, brushed=brushed)))
            s = [j.receive(f, 1.0) for f in fs][-1]
            self.assertAlmostEqual(s.current, amps, 6); self.assertAlmostEqual(math.degrees(s.position), 90.5, 5)
            self.assertAlmostEqual(s.velocity, -300 * math.pi / 30, 6); self.assertEqual((s.fault, s.volts, s.temp), (Fault.OVERTEMP, 24.1, 31.5))
        with self.assertRaises(BadFrame): [j.receive(f, 1.0) for f in fs[1:]]        # a lost piece

    @unittest.skipUnless(shutil.which("gcc"), "needs gcc")
    def test_vesc_vectors_reproduce(self): self.assertEqual(vesc_vectors.run(), VEC)

    def test_dynamixel_published(self):                           # ROBOTIS Protocol 2.0 page: ping, read, write, replies
        self.assertEqual(dx.packet(1, 1), H("FFFFFD00010300 01 194E"))
        self.assertEqual(dx.packet(254, 1), H("FFFFFD00FE0300 01 3142"))
        self.assertEqual(dx.read(1, 132, 4), H("FFFFFD00010700 02 84000400 1D15"))
        self.assertEqual(dx.write(1, 116, H("00020000")), H("FFFFFD00010900 03 740000020000 CA89"))
        self.assertEqual(dx.unpack(H("FFFFFD00010800 55 00 A6000000 8CC0")), (1, 0x55, H("00A6000000")))
        with self.assertRaises(BadFrame): dx.unpack(H("FFFFFD00010800 55 00 A7000000 8CC0"))

    def test_dynamixel_stuffing(self):
        b = H("AAFFFFFD01"); self.assertEqual(dx.unpack(dx.packet(1, 3, b))[2], b); self.assertIn(H("FFFFFDFD01"), dx.packet(1, 3, b))

    def test_feetech_published(self):                             # Waveshare Servo Communication Protocol page, examples 1-4, 8
        self.assertEqual(ft.packet(1, 1), H("FFFF010201FB")); self.assertEqual(ft.packet(1, 2, H("3802")), H("FFFF0104023802BE"))
        self.assertEqual(ft.packet(1, 3, H("2A000800 00E803")), H("FFFF0109032A00080000E803D5"))
        self.assertEqual(ft.packet(0xFE, 3, H("0501")), H("FFFFFE04030501F4")); self.assertEqual(ft.packet(0xFE, 0x82, H("38080102")), H("FFFFFE06823808010236"))
        self.assertEqual(int.from_bytes(ft.unpack(H("FFFF0104001805DD"))[2], "little"), 1304)
        with self.assertRaises(BadFrame): ft.unpack(H("FFFF0104001905DD"))

    def test_feetech_sign_is_not_twos_complement(self):           # maker's scs_tohost and scs_toscs
        self.assertEqual((ft.tosign(-5, 15), ft.signed(0x8005, 15), ft.signed(0x0005, 15)), (0x8005, -5, 5))

    def test_units_by_hand(self):
        """The stand-ins share the adapters' unit constants, so these are worked out from the makers' tables instead."""
        j, d = ready("dynamixel"); j.start(Mode.VELOCITY)
        self.assertEqual(j.command(Command(Mode.VELOCITY, velocity=1.0), 0)[0].data, dx.write(5, 104, H("2A000000")))     # 9.549 rpm / 0.229 = 42
        j, d = ready("dynamixel"); j.start(Mode.POSITION); j.command(Command(Mode.POSITION, position=math.pi / 4), 0); j.receive(d.feed(j.poll()[2])[0], 0.1); f = j.command(Command(Mode.POSITION, position=math.pi / 4), 0.1)[0]
        self.assertEqual(f.data, dx.write(5, 102, H("4F03 00000000 00000000 53000000 82080000")))   # 0.3/0.354 A = 847 mA; 2 rad/s = 83; 0.1 s x 2 rad/s = 130 ticks on from 2048
        self.assertIn(dx.write(5, 100, H("BA01")), [f.data for f in j.start(Mode.VELOCITY)])      # 0.3 of 0.60 N.m stall: 885 / 2 = 442
        j, d = ready("feetech"); j.start(Mode.VELOCITY)
        self.assertEqual(j.command(Command(Mode.VELOCITY, velocity=-1.0), 0)[0].data, ft.packet(5, 3, H("29 00 0000 0000 8E82")))   # 9.549 / 0.0146 = 654, bit 15 set
        j, d = ready("moteus"); j.start(Mode.POSITION); f = j.command(Command(Mode.POSITION, position=math.pi / 4, torque=0.2), 0)[0]
        self.assertTrue(f.data.startswith(H("01000a 0c0620 000080be 00000080 cdccccbd 0000803f 0000803f 9a99193e")), f.data.hex())  # gear 2, sign -1: -0.25 turn, -0.1 N.m
        self.assertIn(H("0e27 cdcccc3d 83f9223f"), f.data)         # 0.1 s, then speed limit 2 rad/s x gear 2 / 2 pi = 0.63662 turn/s


class Mission(unittest.TestCase):
    """The same calls for every drive."""
    def test_move(self):
        for k in ALL:
            j, d = ready(k); talk(j, d, j.start(Mode.POSITION), 0); s = go(j, d, Command(Mode.POSITION, position=0.3), 1.0)
            self.assertAlmostEqual(s.position, 0.3, delta=0.0016, msg=k); self.assertIs(s.fault, Fault.NONE, k); self.assertIs(j.health(d.t), Fault.NONE, k)

    def test_position_limit(self):
        for k in ALL:
            j, d = ready(k); talk(j, d, j.start(Mode.POSITION), 0)
            self.assertAlmostEqual(go(j, d, Command(Mode.POSITION, position=9.0), 2.0).position, 1.0, delta=0.0016, msg=k)

    def test_velocity_direction_and_size(self):
        for k in ALL:
            j, d = ready(k); talk(j, d, j.start(Mode.VELOCITY), 0); s = go(j, d, Command(Mode.VELOCITY, velocity=-0.5), 0.3)
            self.assertAlmostEqual(s.velocity, -0.5, delta=0.03, msg=k); self.assertLess(s.position, -0.1, k)

    def test_torque_is_clamped_or_refused(self):
        for k in ALL:
            j, d = ready(k)
            if k == "feetech":
                with self.assertRaises(Unsupported): j.start(Mode.TORQUE)
                continue
            talk(j, d, j.start(Mode.TORQUE), 0); s = go(j, d, Command(Mode.TORQUE, torque=5.0), 0.05)
            if k == "dynamixel": self.assertIsNone(s.torque); self.assertAlmostEqual(s.current, 0.3 / 0.354, delta=0.001)      # supply-side current is not a torque
            else: self.assertAlmostEqual(s.torque, 0.3, delta=0.002, msg=k)
            self.assertGreater(s.velocity, 0, k)

    def test_lost_link(self):
        """The host sees silence as a fault on all four. Only three drives stop by themselves, as their makers document."""
        stopped = {}
        for k in ALL:
            j, d = ready(k); talk(j, d, j.start(Mode.VELOCITY), 0); go(j, d, Command(Mode.VELOCITY, velocity=0.5), 0.2)
            go(j, d, None, 1.0, link=False); stopped[k] = d.mode == "off"; self.assertIs(j.health(d.t), Fault.TIMEOUT, k)
        self.assertEqual(stopped, dict(moteus=True, vesc=True, dynamixel=True, feetech=False))

    def test_dynamixel_reports_and_needs_restart_after_timeout(self):
        j, d = ready("dynamixel"); talk(j, d, j.start(Mode.VELOCITY), 0); go(j, d, Command(Mode.VELOCITY, velocity=0.5), 0.2); go(j, d, None, 1.0, link=False)
        self.assertIs(talk(j, d, j.poll(), d.t).fault, Fault.TIMEOUT)
        with self.assertRaises(BadFrame): talk(j, d, j.command(Command(Mode.VELOCITY, velocity=0.5), d.t), d.t)
        talk(j, d, j.start(Mode.VELOCITY), d.t); self.assertAlmostEqual(go(j, d, Command(Mode.VELOCITY, velocity=0.5), 0.3).velocity, 0.5, delta=0.03)

    def test_overheat_reads_the_same(self):
        for k in ALL:
            j, d = ready(k); talk(j, d, j.start(Mode.VELOCITY), 0); d.hot = True
            s = go(j, d, Command(Mode.VELOCITY, velocity=0.5), 0.1); self.assertIs(s.fault, Fault.OVERTEMP, k); self.assertNotEqual(s.raw_fault, 0, k)

    def test_stop(self):
        for k in ALL:
            j, d = ready(k); talk(j, d, j.start(Mode.VELOCITY), 0); go(j, d, Command(Mode.VELOCITY, velocity=0.5), 0.1); talk(j, d, j.stop(), d.t)
            self.assertEqual(d.mode, "off", k)
            with self.assertRaises(Unsupported): j.command(Command(Mode.VELOCITY), d.t)


class Refusals(unittest.TestCase):
    def test_what_each_lacks_on_a_loaded_joint(self):
        got = {c.caps.name: gaps(c.caps, "loaded") for c in (mt.Moteus, vx.Vesc, dx.Dynamixel, ft.Feetech)}
        self.assertEqual(got, {"moteus": [], "VESC": [], "Dynamixel XL330": ["torque ceiling"], "Feetech ST3215": ["torque mode", "torque ceiling", "link timeout"]})
        with self.assertRaises(Unsupported): ft.Feetech(Spec(1, Limits(1, 1), 1.0, extra=dict(stall_torque=3)), need="loaded")

    def test_enabling_never_jumps(self):
        for k in ALL:
            j, d = ready(k); d.q += 0.2; talk(j, d, j.poll(), 0); q = d.q; talk(j, d, j.start(Mode.POSITION), 0); d.step(0.05)
            self.assertAlmostEqual(d.q, q, delta=0.0016, msg=k)
            with self.assertRaises(Unsupported): rig(k)[0].start(Mode.POSITION)

    def test_not_finite(self):
        j, d = ready("moteus"); j.start(Mode.TORQUE)
        for x in (math.nan, math.inf):
            with self.assertRaises(ValueError): j.command(Command(Mode.TORQUE, torque=x), 0)

    def test_vesc_one_turn_and_timeout(self):
        j = vx.Vesc(Spec(5, Limits(1, 1), 1.0, accept=frozenset({"timeout set"}), extra=dict(pole_pairs=7))); j.last = State(0, position=0.0, velocity=0.0); j.start(Mode.POSITION)
        with self.assertRaises(Unsupported): j.command(Command(Mode.POSITION, position=-0.1), 0)
        with self.assertRaises(Unsupported): vx.Vesc(Spec(5, Limits(1, 1, -1, 1), 1.0, accept=frozenset({"timeout set"}), extra=dict(pole_pairs=7)))
        with self.assertRaises(Unsupported): vx.Vesc(Spec(5, Limits(1, 1), 1.0, extra=dict(pole_pairs=7))).start(Mode.TORQUE)

    def test_servos_refuse_live_mode_change(self):
        for k in ("dynamixel", "feetech"):
            j, d = ready(k); j.start(Mode.VELOCITY)
            with self.assertRaises(Unsupported): j.command(Command(Mode.POSITION), 0)


class HeldLimits(unittest.TestCase):
    """Each limit, in each mode, on each drive: held, or refused by name. Written after a review found limits silently dropped."""
    WANT = dict(moteus=dict(position=[], velocity=[], torque=["joint limit", "velocity limit"]), vesc=dict(position=[], velocity=[], torque=["joint limit", "velocity limit"]),
                dynamixel=dict(position=[], velocity=[], torque=["joint limit", "torque accuracy", "velocity limit"]), feetech=dict(position=[], velocity=["joint limit"]))

    def test_what_is_refused_by_name(self):
        for k in ALL:
            for m, names in self.WANT[k].items():
                j, d = ready(k, accept=()); self.assertEqual(j.unheld(Mode(m)), names, (k, m))
                if names:
                    with self.assertRaises(Unsupported): j.start(Mode(m))
                    j, d = ready(k, accept=names)
                j.start(Mode(m))

    def run_to_end(self, k, c, seconds, **kw):
        j, d = ready(k, velocity=0.2, **kw); talk(j, d, j.start(c.mode), 0); fast = 0.0
        for _ in range(round(seconds / 0.1)):              # speed over 0.1 s; one servo tick is 0.0015 rad, so up to 0.016 rad/s of rounding
            q = d.q; s = go(j, d, c, 0.1); fast = max(fast, abs(d.q - q) / 0.1 / j.spec.gear)
        return j, d, s.position, fast

    def test_speed_limit_in_position_mode(self):
        for k in ALL:
            _, _, end, fast = self.run_to_end(k, Command(Mode.POSITION, position=0.5), 4.0)
            self.assertLess(fast, 0.216, k); self.assertGreater(fast, 0.15, k); self.assertAlmostEqual(end, 0.5, delta=0.0016, msg=k)

    def test_joint_limit_in_velocity_mode(self):
        for k in ALL:
            for v in (0.2, -0.2):
                _, _, end, fast = self.run_to_end(k, Command(Mode.VELOCITY, velocity=v), 10.0)
                self.assertLess(abs(end), 1.0016, k); self.assertGreater(abs(end), 0.8, k); self.assertLess(fast, 0.216, k)

    def test_joint_limit_when_the_link_dies(self):
        """Cut the link through the approach. Drives with a timeout are inside the limit when it fires. A released joint then
        coasts: this stand-in loses 10 % of its speed each 10 ms, so 1 rad/s x 0.01 s x (0.9 + 0.81 + ...) = 0.09 rad."""
        fires, rest = {}, {}
        for k in ALL:
            for cut in range(80, 131, 5):
                j, d = ready(k, velocity=1.0); talk(j, d, j.start(Mode.VELOCITY), 0); go(j, d, Command(Mode.VELOCITY, velocity=1.0), cut / 100)
                go(j, d, None, 0.1, link=False); fires[k] = max(fires.get(k, 0), j.joint(d.q)); go(j, d, None, 3.0, link=False); rest[k] = max(rest.get(k, 0), j.joint(d.q))
        for k in ("moteus", "vesc", "dynamixel"): self.assertLess(fires[k], 1.012, fires); self.assertLess(rest[k], 1.11, rest)
        self.assertGreater(rest["moteus"], 1.02); self.assertGreater(rest["feetech"], 2.0, rest)      # the ST3215 has no timeout, which is why it is refused

    def test_torque_limit_if_held_still(self):
        for k in ALL:
            for m in self.WANT[k]:
                j, d = ready(k); talk(j, d, j.start(Mode(m)), 0); go(j, d, Command(Mode(m)), 0.02)
                if m == "torque": go(j, d, Command(Mode.TORQUE, torque=9), 0.01)
                self.assertLessEqual(d.most * j.spec.gear, 0.3001, (k, m)); self.assertGreater(d.most * j.spec.gear, 0.29, (k, m))

    def test_torque_mode_can_coast_past(self):
        """Torque that pushes outward is removed near a limit, but the shaft still coasts, so the limit is refused unless accepted."""
        j, d = ready("moteus"); talk(j, d, j.start(Mode.TORQUE), 0); s = go(j, d, Command(Mode.TORQUE, torque=0.3), 5.0)
        self.assertEqual(s.torque, 0.0); self.assertGreater(s.position, 1.05); self.assertLess(s.position, 2.0)

    def test_stale_reading_stops_commands(self):
        for k, m in (("moteus", Mode.VELOCITY), ("vesc", Mode.POSITION), ("dynamixel", Mode.TORQUE)):
            j, d = ready(k); j.start(m); j.command(Command(m), 0.09)
            with self.assertRaises(Unsupported): j.command(Command(m), 0.11)

    def test_extras_beside_a_position_are_refused_or_bounded(self):
        for k in ALL[1:]:
            j, d = ready(k); j.start(Mode.POSITION)
            for c in (Command(Mode.POSITION, velocity=0.5), Command(Mode.POSITION, torque=0.1)):
                with self.assertRaises(Unsupported): j.command(c, 0)
        j, d = ready("moteus"); talk(j, d, j.start(Mode.POSITION), 0); f = j.command(Command(Mode.POSITION, position=9, velocity=2), 0)[0]
        self.assertTrue(f.data.startswith(H("01000a 0c0620 83f9a2be 00000080")), f.data.hex())        # at the limit, -1 x 2 / 2 pi turns, the target may not move on

    def test_vesc_goes_the_long_way_inside_the_limits(self):
        """From -0.9 to 0.9 rad at 2:1 is 206 deg of drive turn. The drive itself would go 154 deg the other way, out through -1."""
        j, d = rig("vesc"); d.q = (1.5 - 0.9) * 2; talk(j, d, j.poll(), 0); talk(j, d, j.start(Mode.POSITION), 0); low = 9
        for _ in range(200): go(j, d, Command(Mode.POSITION, position=0.9), 0.01); low = min(low, j.joint(d.q))
        self.assertGreater(low, -0.91); self.assertAlmostEqual(j.joint(d.q), 0.9, delta=0.002)

    def test_feetech_zero_speed_can_mean_full_speed(self):
        """Waveshare memory table, register 18 bit 3."""
        j, _ = rig("feetech"); d = fakes.FakeFeetech(5, phase=12); talk(j, d, j.identify(), 0); talk(j, d, j.poll(), 0)
        with self.assertRaises(Unsupported): j.start(Mode.VELOCITY)
        d.feed(j._w(33, b"\x01")); d.feed(j._w(40, b"\x01")); d.feed(j._w(46, b"\0\0")); d.step(0.01); self.assertEqual(d.v, fakes.FAST)      # what the refusal prevents

    def test_settings_too_small_for_the_drive(self):
        with self.assertRaises(Unsupported): rig("dynamixel", timeout=0.01)
        with self.assertRaises(Unsupported): rig("dynamixel", velocity=0.02)
        j, d = rig("feetech", velocity=0.001); talk(j, d, j.identify(), 0); talk(j, d, j.poll(), 0)
        with self.assertRaises(Unsupported): j.start(Mode.POSITION)


if __name__ == "__main__": unittest.main()
