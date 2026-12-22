"""openstack/interface without any drive code: files, units, frames, stale data, recording, scoring. SPDX-License-Identifier: MIT
OUR SIMULATION. The maker's Python library builds and reads every frame."""
import json, math, shutil, struct, sys, tempfile, types, unittest
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
import numpy as np
from independent.commercial.openstack.interface import bot as B, checks, drive, live, load, regs, run, scene, standin, units as U, world as W
from independent.commercial.openstack.interface.core import BadFrame, Command, Frame, Limits, Mode, Spec
from independent.commercial.studies.brushed.onejoint import core as C0, moteus_drive as M0

T = 2 * math.pi; ARM = load.HERE / "robots/mj5208_arm"; TMP = None
def setUpModule():
    global TMP
    TMP = tempfile.TemporaryDirectory(); run.RUNS = Path(TMP.name) / "runs"
def tearDownModule(): TMP.cleanup()
def go(name, level="joint", **k): k.setdefault("out", False); return run.execute(name, level, **k)
def write(text, name="s.py"): p = Path(tempfile.mkdtemp(dir=TMP.name)) / name; p.write_text(text); return str(p)
def body(text): return write("import math\nfrom independent.commercial.openstack.interface.units import *\ndef script(bot, args):\n    yield from bot.start()\n    q0 = bot['knee'].position\n" + text)


def star(n, per_bus=4):
    """n copies of the arm on one stand, four to a bus."""
    d = Path(tempfile.mkdtemp(dir=TMP.name)); x, j = (ARM / "robot.urdf").read_text(), (ARM / "joints.toml").read_text(); link, joint = x[x.index('  <link name="arm">'):x.index('  <joint')], x[x.index('  <joint'):x.index('</robot>')]
    (d / "robot.urdf").write_text('<robot name="star"><link name="base"/>' + "".join((link + joint).replace('"arm"', f'"arm{i}"').replace('"knee"', f'"knee{i}"') for i in range(n)) + "</robot>")
    (d / "joints.toml").write_text("schema = 1\n" + "".join(j[j.index("[joint.knee]"):].replace("joint.knee", f"joint.knee{i}").replace("bus = 0", f"bus = {i // per_bus}").replace("id = 1\n", f"id = {1 + i % per_bus}\n").replace("sign = 1", f"sign = {1 - 2 * (i % 2)}") for i in range(n)))
    return str(d)


class Units(unittest.TestCase):
    def test_conversions(self):
        self.assertAlmostEqual(U.si(U.deg(180), "rad"), math.pi); self.assertAlmostEqual(U.si(U.rpm(60), "rad_s"), T); self.assertAlmostEqual(U.si(U.rad(1) / U.seconds(.5), "rad_s"), 2)
        self.assertAlmostEqual(U.si(.5 + U.deg(90), "rad"), .5 + math.pi / 2); self.assertAlmostEqual(math.sin(U.deg(30)), .5)
    def test_mixing_is_refused(self):
        for f in (lambda: U.rad(1) + U.rpm(1), lambda: U.si(U.rpm(3), "rad"), lambda: U.si(U.nm(1), "rad_s"), lambda: math.sin(U.rpm(1)), lambda: U.si("30", "rad"), lambda: U.si(True, "rad"), lambda: U.rad(1) < U.nm(1)): self.assertRaises(U.UnitError, f)
        self.assertRaises(ValueError, U.si, math.nan, "rad")
    def test_script_sends_speed_as_angle(self):
        r, _ = go(dict(load.scenario("hello"), script=body("    bot.command('knee', position=rpm(3))\n    yield\n"))); self.assertEqual((r["status"], r["verdict"]), ("error", "fail")); self.assertIn("needs rad", r["why"])
    def test_degrees_as_radians(self):
        r, _ = go(dict(load.scenario("hello"), script=body("    bot.command('knee', position=q0 + 20)\n    yield\n"))); self.assertEqual(r["status"], "refused"); self.assertRegex(r["why"], r"rad is 11\d\d degrees.*write deg\(")


class Files(unittest.TestCase):
    def bad(self, change, words, file="joints.toml"):
        d = Path(tempfile.mkdtemp(dir=TMP.name)); [shutil.copy(p, d) for p in ARM.iterdir()]; s = (d / file).read_text(); a, b = change; self.assertIn(a, s); (d / file).write_text(s.replace(a, b, 1))
        with self.assertRaises(load.FileError) as e: load.robot(d)
        self.assertIn(words, str(e.exception))
    def test_good(self):
        j, = load.robot(ARM); self.assertEqual(j["gear"]["ratio"], 9); self.assertEqual(j["motor"]["kt_nm_a"], load.bm.MOTORS["mj5208"]["kt_nm_a"])
        for k in "name bus id drive level sign motor gear limits conf encoder sense bridge bus_supply q0_rad ambient_c basis".split(): self.assertIn(k, j)      # SPEC 4.6
    def test_planted_mistakes(self):
        for change, words in ((("sign = 1", "sgin = 1"), "Did you mean 'sign'"), (("lo_rad = -1.4", "lo_deg = -80"), "write it as ..._rad"), (("torque_nm = 4.0", "torque_nm = 40.0"), "more than the motor"), (("hi_rad = 1.4", "hi_rad = 90"), "Degrees by mistake"),
                              (("timeout_s = 0.1", ""), "missing timeout_s"), (("sign = 1", "sign = 0"), "sign 1 or -1"), (("id = 1", "id = true"), "must be int"), (("[joint.knee]", "[joint.elbow]"), "different joints"), (("schema = 1", "schema = 2"), "schema"), (('"mj5208"', '"mj9999"'), "not in bench")): self.bad(change, words)
        self.bad(("[joint.knee.conf]", "[joint.knee.set]\nratio = 6\n[joint.knee.conf]"), "say where the number comes from"); self.bad(("[joint.knee.conf]", "[joint.knee.set]\nratio = 6\n[joint.knee.basis]\nratio = 'a friend'\n[joint.knee.conf]"), "say where the number comes from")
    def test_two_drives_one_address(self):
        d = Path(star(2)); s = (d / "joints.toml").read_text(); (d / "joints.toml").write_text(s.replace("id = 2", "id = 1"))
        with self.assertRaisesRegex(load.FileError, "already used by knee0"): load.robot(d)
    def test_scenarios(self):
        s = (load.HERE / "scenarios/hold.toml").read_text(); load.scenario(write(s, "ok.toml"))
        for a, b, words in (("duration_s", "duration_ms", "write it as ..._s"), ('"max_abs"', '"maximum"', "measure"), ('"push"', '"shove"', "a type from"), ("control_hz = 500", "control_hz = '500'", "must be float"), ('why = "hand: 1', 'because = "hand: 1', "unknown key"), ("force_n", "value = 1 #", "needs force_n")):
            with self.assertRaisesRegex(load.FileError, words.replace(".", r"\.").replace(r"\.\.\.", r"\.\.\.")): load.scenario(write(s.replace(a, b, 1), "bad.toml"))
        self.assertRaises(load.FileError, load.scenario, "nothing_like_this"); self.assertRaisesRegex(load.FileError, "opened once", load.robot, ARM, unit="confirmation:0")
        self.assertRaises(KeyError, go, dict(load.scenario("hold"), fault=[dict(t=.1, target="knee", type="phase_sensor_dead")]))      # a fault this level cannot do stops the run
    def test_every_scenario_file_reads(self):
        for p in (load.HERE / "scenarios").glob("*.toml"): load.robot(load.scenario(p)["robot"])


class Frames(unittest.TestCase):
    def spec(self, core): return core.Spec(5, core.Limits(2., 3., -1., 1., .1), torque_per_amp=.25, gear=9., sign=-1, zero=.2, accept=frozenset(("velocity limit", "joint limit")))
    def test_position_frame_by_hand(self):
        j = drive.Moteus(self.spec(sys.modules[Spec.__module__])); j.mode = Mode.POSITION; f, = j.command(Command(Mode.POSITION, .5, 1., .9, .5, .25), 0.); w, ask = regs.decode(f.data)
        want = dict(mode=10, pos=-(.5 + .2) * 9 / T, vel=-9 / T, ff=-.1, kp=.5, kd=.25, max=2 / 9, timeout=.1, vlim=-1, alim=-1); self.assertEqual(set(w), set(want)); [self.assertAlmostEqual(w[k], v, 6, k) for k, v in want.items()]; self.assertEqual((f.id, len(f.data)), (0x8005, 64))
    def test_same_as_the_tested_original(self):                    # studies/brushed: same bytes up to the watchdog, then our two -1 limits
        a, b = drive.Moteus(self.spec(sys.modules[Spec.__module__])), M0.Moteus(self.spec(C0)); a.mode, b.mode = Mode.POSITION, C0.Mode.POSITION
        x, _ = regs.decode(a.command(Command(Mode.POSITION, .3, .5, .2, .7), 0.)[0].data); y, _ = regs.decode(b.command(C0.Command(C0.Mode.POSITION, .3, .5, .2, .7), 0.)[0].data); self.assertAlmostEqual(y.pop("vlim"), 3 * 9 / T, 5); self.assertEqual({k: v for k, v in x.items() if k not in ("vlim", "alim")}, y)
    def test_reply_bytes_of_real_firmware(self):
        """Recorded from the maker's firmware in the maker's emulator on 2026-12-22 (query with each of the four tags). Our encoder must match."""
        real = {0: "2100002c0401000000000000000000000000000000002e0d0bf6bf4188f3ef41210f0050505050505050505050505050", 1: "2100002c040100000000000000000000000000000000210b002e0d0bf6bf4188f3ef41210f0050505050505050505050",
                2: "2100002c040100000000000000000000000000000000210c012e0d0bf6bf4188f3ef41210f0050505050505050505050", 3: "2100002c040100000000000000000000000000000000220b00012e0d0bf6bf4188f3ef41210f00505050505050505050"}
        volts, temp = struct.unpack("<ff", bytes.fromhex("0bf6bf4188f3ef41")); j = drive.Moteus(Spec(1, Limits(1., 1.), 1.))
        for tag, h in real.items():
            j.tag = tag; _, ask = regs.decode(j.poll()[0].data); v = dict(mode=0, pos=0, vel=0, torque=0, iq=0, done=0, home=1, volts=volts, temp=temp, fault=0); self.assertEqual(regs.encode(ask, v).hex(), h); s = j.receive(Frame("canfd", bytes.fromhex(h), 0x100), 1.); self.assertEqual((s.tag, s.mode, s.position), (tag, 0, 0.)); self.assertAlmostEqual(s.volts, volts)
    def test_refuses_what_it_does_not_know(self):
        for h in ("1101", "110119", "0c0140", "0d3000000000", "0c06200000", "ff"): self.assertRaises(BadFrame, regs.decode, bytes.fromhex(h))
        c = drive.library().Controller(id=1); r = regs.Regs(types.SimpleNamespace(fault=0, truth=0, close=0, command=None), [dict(id=1, limits=dict(timeout_s=.1))], [0.], [0.])
        for x in (c.make_position(position=0.), c.make_current(q_A=1., d_A=0.), c.make_brake()): self.assertRaises(BadFrame, r.push, 0, 0., 1, x.data)      # the drive's own limits left on; modes without a time-out


class Echo:
    """A link whose drive answers with the number of the request as its angle, late or never, as told."""
    def __init__(self, delay, lose): self.t, self.delay, self.lose, self.k, self.q = 0., delay, lose, 0, []
    def now(self): return self.t
    def send(self, fs):
        for f in fs:
            _, ask = regs.decode(f.data)
            if not self.lose(self.k): self.q.append((self.t + self.delay(self.k), Frame("canfd", regs.encode(ask, dict(mode=0, pos=float(self.k), vel=0, torque=0, iq=0, done=0, home=1, volts=24, temp=25, fault=0)), 0x100)))
            self.k += 1
    def poll(self):
        out, self.q = [x for x in self.q if x[0] <= self.t + 1e-9], [x for x in self.q if x[0] > self.t + 1e-9]; return out


class Stale(unittest.TestCase):
    J = load.robot(ARM)
    def ages(self, delay, lose, n=400):
        l = Echo(delay, lose); b = B.Bot(self.J, l, 500); out = []
        for i in range(n):
            l.t = i / 500; b._tick(); s = b._d["knee"].last
            if s: out.append((b.age("knee"), l.t - round(s.position * 9 / T) / 500))
            b._flush()
        return np.array(out), b
    def test_age_counts_from_the_request(self):
        a, b = self.ages(lambda k: .0055, lambda k: False); self.assertTrue(np.allclose(a[:, 0], a[:, 1])); self.assertAlmostEqual(a[-1, 0], .006)       # by hand: 5.5 ms late, seen at the next 2 ms cycle. The arrival time alone would say 0
    def test_age_is_never_understated(self):
        """Failed on 2026-12-22: after four losses in a row the age stayed 8 ms too high for good, and grew until a healthy link was refused."""
        a, b = self.ages(lambda k: 0., lambda k: 100 <= k < 104); self.assertTrue(np.allclose(a[110:, 0], a[110:, 1]))
        a, b = self.ages(lambda k: 0., lambda k: k % 40 < 13); d = a[:, 0] - a[:, 1]; self.assertGreaterEqual(d.min(), -1e-9); self.assertLess(d[-20:].max(), .003)
        g = np.random.default_rng(5); d = np.maximum.accumulate(np.arange(500) / 500 + g.uniform(0, .02, 500)) - np.arange(500) / 500; lost = g.random(500) < .3; a, b = self.ages(lambda k: d[k], lambda k: lost[k]); self.assertGreaterEqual((a[:, 0] - a[:, 1]).min(), -1e-9); self.assertGreater(b.lost["knee"], 50)
    def test_late_answers_are_refused(self):
        class Late:
            def __init__(s, l): s.l, s.now, s.send, s.wait_until, s.held = l, l.now, l.send, l.wait_until, []
            def poll(s): s.held += s.l.poll(); lag = .12 if s.now() > .3 else 0.; out = [x for x in s.held if x[0] + lag <= s.now()]; s.held = [x for x in s.held if x[0] + lag > s.now()]; return out
        s = load.scenario("swing"); js = load.robot(s["robot"]); w = W.World(js, ARM / "robot.urdf"); r, _ = run.execute(dict(s, args=dict(s["args"], guard_rad=1.), check=[], expect="stale"), link=Late(live.SimLink(w)), out=False); self.assertEqual((r["status"], r["verdict"]), ("stale", "pass"))
    def test_old_numbers_cannot_be_read(self):
        l = Echo(lambda k: 0., lambda k: False); b = B.Bot(self.J, l, 500); b._tick(); b._flush(); b._tick(); self.assertIsNotNone(b["knee"].position); l.t = .2; b.t = .2; self.assertIs(b["knee"].fault, B.Fault.TIMEOUT); self.assertRaisesRegex(B.Stale, "too old to read its position", lambda: b["knee"].position)
    def test_no_drive(self):
        l = Echo(lambda k: 0., lambda k: True); s = dict(load.scenario("hello"), duration_s=.7, check=[]); l.wait_until = lambda t: setattr(l, "t", t); r, _ = run.execute(s, link=l, out=False); self.assertEqual(r["status"], "stale"); self.assertIn("no reply from knee", r["why"])
    def test_drive_that_never_switches_on(self):
        l = Echo(lambda k: 0., lambda k: False); l.wait_until = lambda t: setattr(l, "t", t); l.k = 0; send = l.send; l.send = lambda fs: (send(fs), setattr(l, "k", 0)); r, _ = run.execute(dict(load.scenario("hello"), duration_s=.7, check=[]), link=l, out=False); self.assertEqual(r["status"], "fault"); self.assertIn("did not switch on", r["why"])


class Running(unittest.TestCase):
    def test_scenarios_match_the_baseline(self):                   # same rules, same verdicts, numbers within 5 % of their limits
        old = json.loads(run.BASE.read_text())
        for n in run.NAMES: r, _ = go(n); self.assertEqual(r["verdict"], "pass", (n, r)); self.assertEqual(checks.compare(old[n + "/joint"], r), [], n)
    def test_maker_library_adds_nothing(self):                     # same frames whether or not the maker's transport carries them
        for n in ("hello", "silent"):
            (a, x), (b, y) = go(n, out=True), go(n, "real", out=True); self.assertEqual(live.spoken(a["folder"] + "/frames.txt"), live.spoken(b["folder"] + "/frames.txt")); self.assertGreater(len(live.spoken(a["folder"] + "/frames.txt")), 400)
            self.assertFalse([k for k in y if k.startswith("truth")]); self.assertTrue([k for k in x if k.startswith("truth")])
    def test_hidden_values_stay_hidden(self):
        r, _ = go("slip", "real"); c = {x["name"]: x for x in r["checks"]}; self.assertEqual(c["stopped before the end stop"]["verdict"], "cannot tell"); self.assertEqual(r["verdict"], "cannot tell")
        w = W.World(load.robot(ARM), ARM / "robot.urdf"); b = B.Bot(w.joints, live.SimLink(w), 500); seen, todo = set(), [b]
        while todo:                                                # everything a script could reach by names, without digging into functions
            x = todo.pop()
            if id(x) in seen or isinstance(x, (types.ModuleType, type, str, bytes, int, float, types.FunctionType, types.MethodType)): continue
            seen.add(id(x)); self.assertNotIsInstance(x, (W.World, standin.Twin, standin.Stub, regs.Regs)); self.assertIsNot(x, w.robot)
            todo += list(x.values()) if isinstance(x, dict) else list(x) if isinstance(x, (list, tuple, set, frozenset)) else [getattr(x, k, None) for k in [*getattr(x, "__dict__", {}), *getattr(type(x), "__slots__", ())]]
        class Liar:                                                # a link without the mark gets no truth, even with a simulator behind it
            def __init__(s, l): s.now, s.send, s.poll, s.wait_until, s.mark = l.now, l.send, l.poll, l.wait_until, object()
        _, tr = run.execute("hello", link=Liar(live.SimLink(W.World(load.robot(ARM), ARM / "robot.urdf"))), out=False); self.assertFalse([k for k in tr if k.startswith("truth")])
    def test_faults_are_refused_on_hardware(self):
        with self.assertRaisesRegex(load.FileError, "by hand"): run.execute("slip", link=object(), out=False)
    def test_refusals_stop_the_drive(self):
        for text, status, words in (("    bot.command('knee', position=q0 + .1)\n    yield\n", "refused", "jumps"), ("    while True:\n        q0 += .01\n        bot.command('knee', position=q0)\n        yield\n", "refused", "outside"), ("    bot.command('kne', position=q0)\n    yield\n", "error", "no joint 'kne'"), ("    1 / 0\n", "error", "ZeroDivision"),
                                    ("    bot.command('knee', position=float('nan'))\n    yield\n", "error", "nan"), ("    bot.command('knee', torque=1.)\n    yield\n", "refused", "position is needed"), ("    bot.command('knee', position=q0, damping=-1)\n    yield\n", "refused", "negative")):
            r, tr = go(dict(load.scenario("hello"), script=body(text), check=[])); self.assertEqual(r["status"], status, r["why"]); self.assertIn(words, r["why"]); self.assertEqual(tr["truth/knee/enabled"][-1], 0); self.assertEqual(r["verdict"], "fail")
    def test_forgotten_command_times_out(self):                    # a script that stops commanding: the drive lets go by itself after 0.1 s
        """By hand: asked at 4 ms, on 17.8 ms later, seen at 24 ms, last command then, let go 0.1 s after it, seen within 2 cycles."""
        for level in ("joint", "switch"): r, tr = go(dict(load.scenario("hello"), script=body("    bot.command('knee', position=q0)\n    yield\n    while True: yield\n"), check=[]), level); f = tr["seen/knee/fault"]; self.assertAlmostEqual(tr["t"][np.argmax(f == 11)], .126, delta=.004)
    def test_switching_on_takes_time(self):
        """Failed on 2026-12-22: the short model switched on at once, the maker's code 17 ms later, and the two motions looked 39 mrad apart."""
        on = [tr["t"][np.argmax(tr["truth/knee/enabled"] > 0)] for tr in (go("swing", l, extra=dict(duration_s=.1, check=[]))[1] for l in ("joint", "switch"))]; self.assertLess(abs(on[0] - on[1]), .002); self.assertGreater(min(on), .018)
    def test_torque_only(self):                                    # by hand: 1.5 N.m less 0.98 weight and 0.41 + 0.0965 x 1.5 friction does not lift; 2.5 does
        for tau, up in ((1.3, False), (2.5, True)):
            r, tr = go(dict(load.scenario("hello"), duration_s=.15, script=body(f"    while True:\n        bot.command('knee', torque=nm({tau}), stiffness=0, damping=0)\n        yield\n"), check=[])); self.assertEqual(r["status"], "finished", r["why"]); self.assertEqual(tr["truth/knee/q_rad"][-1] > .02, up)
        r, _ = go(dict(load.scenario("hello"), duration_s=.1, script=body("    while True:\n        bot.command('knee', position=q0, torque=99)\n        yield\n"), check=[])); self.assertGreater(r["clamped"]["knee"], 10)
    def test_late_computer(self):                                  # wakes 11 ms late once: five cycles are skipped, not sent in a burst
        r, tr = go("hello", "real", late=lambda t: .011 if abs(t - .2) < 1e-6 else 0., out=True); self.assertEqual((r["late_cycles"], r["status"], r["checks"][1]["verdict"]), (5, "finished", "pass"), r["why"])
        late, usual = r["checks"][0]["value"], go("hello")[0]["checks"][0]["value"]; self.assertGreater(late, usual); self.assertLess(late, usual + .011 * math.radians(20) * T)      # by hand: the target stands still for 11 ms, at most 2.19 rad/s. The scenario rightly reports that error
        l = [x.split() for x in Path(r["folder"], "frames.txt").read_text().splitlines()]; n = m = 0
        for x in l[:-1]: n = 0 if x[0] == "T" else n + (x[0] == "S"); m = max(m, n)
        self.assertEqual(m, 1)
    def test_step_size(self):                                      # G8 for our stand-ins: half the step, same verdicts, numbers within 5 %
        for n in ("hello", "swing", "hold", "ring"): (a, _), (b, _) = go(n), go(n, h=25e-6); self.assertEqual([x for x in checks.compare(a, b)], [], n)
    def test_48_joints(self):                                      # one scenario file, 48 joints on 12 buses with wire delays, every other one mirrored
        s = dict(load.scenario("swing"), robot=star(48), duration_s=.4, bus="mjcanfd", check=[dict(c, signal=c["signal"].replace("knee", f"knee{k}"), name=c["name"] + str(k), **({"minus": c["minus"].replace("knee", f"knee{k}")} if "minus" in c else {})) for c in load.scenario("swing")["check"] if c["name"] != "program sees it follow" for k in (0, 47)])
        r, tr = go(s); self.assertEqual(r["verdict"], "pass", r); q = np.array([tr[f"truth/knee{k}/q_rad"] for k in range(48)]); self.assertLess(np.ptp(q, axis=0).max(), .004); self.assertAlmostEqual(tr["seen/knee0/age_s"][-1], .002, 6); self.assertEqual(sum(r["unanswered"].values()), 0)
    def test_wire_time(self):                                      # by hand: a 64-byte frame holds 512 data bits; at 5 Mbit/s that alone is 102 us, plus about 30 slow bits
        self.assertTrue(130e-6 < W.wire_s(64) < 200e-6); w = W.World(load.robot(star(4)), Path(star(4)) / "robot.urdf", bus="mjcanfd"); w.send([Frame("canfd", b"\x50" * 64, 0x8001 + i, True, 0) for i in range(4)]); t = sorted(x[0] for x in w.queue); self.assertTrue(np.all(np.diff(t) >= W.wire_s(64) - 1e-12)); self.assertGreaterEqual(t[0], 130e-6 + W.wire_s(64) - 1e-12)
    def test_lossy_bus(self):
        s = dict(load.scenario("swing"), fault=[dict(t=.1, target="bus:0", type="frame_loss", value=.3)]); r, _ = go(s); c = {x["name"]: x for x in r["checks"]}; self.assertEqual((r["status"], c["arm follows"]["verdict"], c["no fault"]["verdict"]), ("finished", "pass", "pass")); self.assertGreater(r["unanswered"]["knee"], 100)
        p = .7 * .7; age = .002 * math.sqrt(2 - p) / p; self.assertAlmostEqual(c["program sees it follow"]["value"], age * .3 * T / 2**.5 + .0035 / 2, delta=.003)      # by hand: both ways must arrive; the rms age, 5.0 ms, times the rms speed, 1.33 rad/s. The arm is fine, the program's picture of it is old


class Scene(unittest.TestCase):
    """A floor, pads and a free body, given to the shared runner itself. The demonstration used to lend it a replacement."""
    DEMO = load.TOP / "openstack/demo"
    def test_scenario_names_its_world(self):                       # one knee presses a pad. The same run with nothing there must fail its own check. Force by hand and floor weight: test_openstack_demo.py
        s = load.scenario(self.DEMO / "scenarios/touch.toml"); r, tr = go(s, parts="openstack"); self.assertEqual(r["verdict"], "pass"); self.assertGreater(tr["truth/body/push_x_n"].max(), 5.)
        self.assertIn("worlds/touch.toml", " ".join(r["sha256"])); self.assertEqual((set(r["drive_limits"]), r["outside_trusted_range"]), ({"left_knee"}, {}))
        x, tr = go(s, parts="openstack", scene=dict(scene.EMPTY)); self.assertEqual((x["verdict"], tr["truth/body/push_x_n"].max()), ("fail", 0.))
    def test_stand_in_robot_refuses_a_scene(self):                 # it has no contact: silence would look like "nothing was touched"
        with self.assertRaisesRegex(load.FileError, "--parts openstack"): go(self.DEMO / "scenarios/touch.toml")
    def test_planted_mistakes(self):
        for bad, said in ((dict(flor=True), "Did you mean 'floor'"), (dict(floor=1), "must be bool"), (dict(pad=[dict(centre_m=[0., 0., 0.])]), "size_m")):
            with self.assertRaisesRegex(load.FileError, said): scene.check(bad, "planted")
    def test_nothing_around_changes_nothing(self):                 # an empty scene is the old bolted-down robot, number for number
        a = W.body(ARM / "robot.urdf", "openstack"); b = W.body(ARM / "robot.urdf", "openstack", dict(scene.EMPTY)); q = np.array([.3])
        for x in (a, b): x.reset(q); [x.step(50e-6, np.array([.2])) for _ in range(400)]
        self.assertEqual((a.q[0], a.qd[0]), (b.q[0], b.qd[0]))


class Levels(unittest.TestCase):
    def test_mixed_levels_reach_the_robot_in_memory(self):         # level "real" once dropped the per-joint levels without a word
        r, _ = go("hello", "real", parts="openstack", extra=dict(levels={"knee": "switch"})); self.assertEqual((r["levels"], r["drive_limits"]), ({"knee": "switch"}, {}))
    def test_mixed_levels_are_refused_on_hardware(self):
        with self.assertRaisesRegex(load.FileError, "no simulated joints"): go("hello", "real", link=object(), extra=dict(levels={"knee": "switch"}))
    def test_untrusted_range_is_said_aloud(self):                  # thresholds of twin/README.md
        n = dict(at_ceiling=0., heat_cutback=0., out_of_voltage=0., emf_above_supply=0); self.assertEqual(run.distrust(dict(a=n, b=n | dict(at_ceiling=.05, heat_cutback=.02))), {})
        self.assertEqual(run.distrust(dict(a=n | dict(at_ceiling=.5), b=n, c=n | dict(heat_cutback=.03), d=n | dict(emf_above_supply=3))).keys(), {"a", "c", "d"})


class Recording(unittest.TestCase):
    def test_replay(self):
        for level in ("joint", "real"):
            r, tr = go("hello", level, out=True); p, new, old = run.replay(r["folder"]); self.assertEqual(p["status"], "finished"); self.assertGreater(p["frames"], 300); i = np.searchsorted(old["t"], new["t"] + 1e-9, "right") - 1; np.testing.assert_array_equal(old["seen/knee/q_rad"][i], new["seen/knee/q_rad"])
    def test_changed_script_is_caught_at_the_first_frame(self):
        r, _ = go("hello", out=True); s = (load.HERE / "scripts/hello.py").read_text(); self.assertIn("deg(20)", s)
        with self.assertRaisesRegex(live.Differs, "recorded 0 8001"): run.replay(r["folder"], write(s.replace("deg(20)", "deg(20.01)")))
        p = Path(r["folder"]) / "frames.txt"; l = p.read_text().splitlines(); k = next(i for i, x in enumerate(l) if x[0] == "R" and i > 200); l.pop(k); p.write_text("\n".join(l) + "\n"); self.assertRaisesRegex(live.Differs, "not the recording", run.replay, r["folder"])      # one answer missing
    def test_results_file(self):
        r, tr = go("hello", out=True); d = json.loads((Path(r["folder"]) / "run.json").read_text()); z = np.load(Path(r["folder"]) / "trace.npz"); self.assertEqual(set(z.files), set(tr))
        for k in "scenario joints sha256 code_sha256 checks verdict label estimate_count ignored_settings wall_s gates_passed".split(): self.assertIn(k, d)
        self.assertEqual(d["label"], "our simulation"); self.assertEqual(len(d["sha256"]), 4); self.assertGreater(d["estimate_count"], 0)


class Scoring(unittest.TestCase):
    def test_measures_by_hand(self):
        t = np.arange(4000) / 4000; x = 3 + 2 * np.sin(T * 162 * t); m = lambda k, **a: checks.measure(dict(measure=k, **a), t, x)
        self.assertAlmostEqual(m("mean"), 3, 9); self.assertAlmostEqual(m("std"), 2**.5, 6); self.assertAlmostEqual(m("rms"), 11**.5, 6); self.assertAlmostEqual(m("travel"), 4, 3); self.assertEqual(m("tone_hz"), 162); self.assertAlmostEqual(m("first_time_above", above=4), math.asin(.5) / T / 162, delta=.00026); self.assertEqual(m("first_time_above", above=9), math.inf)
    def test_missing_data_never_passes(self):
        t = np.arange(10.); c = dict(name="a", signal="x", measure="max_abs", limit=9, why=""); y = t.copy(); y[4] = np.nan
        for tr, k in ((dict(t=t), {}), (dict(t=t, x=y), {}), (dict(t=t, x=t), dict(from_s=99.))): self.assertEqual(checks.score(c | k, tr)["verdict"], "cannot tell")
        self.assertEqual(checks.score(c, dict(t=t, x=t))["verdict"], "pass"); self.assertEqual(checks.score(c | dict(limit=8), dict(t=t, x=t))["verdict"], "fail"); self.assertEqual(checks.worst(["pass", "fail", "cannot tell"]), "fail"); self.assertEqual(checks.worst([]), "cannot tell")
    def test_regressions(self):
        c = dict(name="a", measure="rms", limit=1., at_least=None, value=.5, verdict="pass"); r = dict(status="finished", expect="finished", verdict="pass", checks=[c]); k = lambda **x: [a for a, _ in checks.compare(r, r | dict(checks=[c | x]))]
        self.assertEqual(k(), []); self.assertEqual(k(value=.54), []); self.assertEqual(k(value=.56), ["moved"]); self.assertEqual(k(value=2., verdict="fail"), ["worse"]); self.assertEqual(k(limit=2.), ["rule"]); self.assertEqual(k(name="b"), ["rule", "rule"]); self.assertEqual([a for a, _ in checks.compare(r, r | dict(status="stale", verdict="fail"))], ["worse"])


class Standins(unittest.TestCase):
    def test_arm_against_formulas(self):                           # 0.5 kg at 0.2 m: J = 0.0005 + 0.02, weight torque 0.981 N.m
        r = standin.Robot(ARM / "robot.urdf"); self.assertAlmostEqual(r.J[0], .0205); self.assertAlmostEqual(r.gravity(np.zeros(1))[0], -.981); self.assertAlmostEqual(r.gravity(np.array([math.pi / 2]))[0], 0, 9); r.lo[0], r.hi[0] = -9, 9; r.reset(np.array([-math.pi / 2 + .02])); e, t, last, cross = r.energy(), 0., .02, []
        while len(cross) < 3:
            r.step(50e-6, np.zeros(1)); t += 50e-6; x = r.q[0] + math.pi / 2
            if last * x < 0: cross.append(t - 50e-6 * x / (x - last))
            last = x
        self.assertAlmostEqual(cross[2] - cross[0], T * math.sqrt(.0205 / .981), 3); self.assertLess(abs(r.energy() - e), 1e-5); r.push("arm", [0, 0, 2.5], [.4, 0, 0]); self.assertAlmostEqual(r.Pa[0], 1.); self.assertAlmostEqual(r.Pb[0], 0.)
        self.assertRaises(ValueError, standin.Robot, load.HERE.parent / "robot/robots/arm3.urdf") if (load.HERE.parent / "robot/robots/arm3.urdf").exists() else None
    def test_short_drive_against_formulas(self):
        """Rotor made too heavy to turn. The current loop, solved by hand: poles at a = 2 pi x 100 Hz and b = R / L, zero at ab / (a + b)."""
        j, = load.robot(load.HERE / "robots/mj5208_arm_quiet"); p = standin.Stub([j], np.zeros(1), np.zeros(1), 1); p.s[0].J = 1e6; tau, z, y = np.zeros(1), np.zeros(1), []; a, b = T * 100, .052 / 28.6e-6
        p.command(0, 0., dict(mode="position", pos_rad=math.nan, vel_rad_s=0., ff_nm=.2, kp_scale=0., kd_scale=0., max_torque_nm=9., timeout_s=9.)); self.assertAlmostEqual(p.wake[0], .0178, 4); late = math.ceil(p.wake[0] / 25e-6 - 1e-6); [p.advance((k + 1) * 25e-6, z, z, tau) for k in range(late)]; self.assertEqual((p.s[0].motor, p.s[0].mode), (0., 3.))
        for k in range(late, late + 400): p.advance((k + 1) * 25e-6, z, z, tau); y.append(p.s[0].motor / .2)
        want = lambda t: 1 + sum((a + b) * (a * b / (a + b) - p) / (q - p) / -p * math.exp(-p * t) for p, q in ((a, b), (b, a)))
        for k in (10, 40, 120, 399): self.assertAlmostEqual(y[k], want((k + 1) * 25e-6 - 75e-6), delta=.03)
        self.assertGreater(max(y), 1.02)                           # it overshoots, which one simple 100 Hz lag never does
