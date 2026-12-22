"""Checks for openstack/path: the ladder, licences, actuators, adapter link, settings, fitting and comparing. No device, no network.
    independent/commercial/bin/light python3 -B -m unittest independent.commercial.tests.test_openstack_path      (from the repository root)"""
import asyncio, contextlib, copy, csv, hashlib, json, math, shutil, socket, subprocess as sp, tempfile, unittest
from pathlib import Path
from unittest import mock
import numpy as np
from independent.commercial.openstack.interface import load, run, live as ilive, world as worlds
from independent.commercial.openstack.interface.core import Frame
from independent.commercial.openstack.path import actuators, compare, conf, fit, ladder, licences, live, realtime
TOP = load.TOP; ARM = load.HERE / "robots/mj5208_arm"


def joint(): return load.robot(ARM)[0]


class Ladder(unittest.TestCase):
    def setUp(self): self.t = tempfile.TemporaryDirectory(); self.root = Path(self.t.name); self.s = ladder.read()
    def tearDown(self): self.t.cleanup()

    def passed(self, *stages, evidence="measurement", kind=None):
        out = []
        for n in stages:
            for g in self.s[n]["exit"]:
                b = g.rstrip("*"); p = self.root / f"{n}-{b}.json"; p.write_text(json.dumps(dict(evidence=evidence, gates={b: dict(verdict="pass")})))
                k = "review" if b == "owner-review" else kind or ("measurement" if g.endswith("*") else "simulation")
                out.append(dict(stage=n, gate=b, kind=k, file=p.name, sha256=hashlib.sha256(p.read_bytes()).hexdigest(), words="yes"))
        return out

    def refused(self, name, state, text):
        with self.assertRaises(ladder.Refused) as e: ladder.start(name, state, self.s, self.root)
        self.assertIn(text, str(e.exception))

    def test_every_later_stage_is_refused_at_the_start(self):
        ladder.start("simulate", {}, self.s, self.root)
        for n in list(self.s)[1:]: self.refused(n, {}, "not tested")

    def test_no_stage_can_be_skipped(self):
        """All stages passed except one: everything that needs the missing one is refused."""
        say = [dict(stage=n, words="yes") for n in self.s]
        for miss in ("simulate", "stock", "firmware", "stopboard", "fork"):
            state = dict(owner=say, passed=self.passed(*[n for n in self.s if n != miss])); hit = [n for n in self.s if miss in self.s[n]["needs"]]; self.assertTrue(hit)
            for n in hit: self.refused(n, state, f"{miss}: ")
        state["passed"] = self.passed(*self.s); [ladder.start(n, state, self.s, self.root) for n in self.s]

    def test_simulation_never_opens_a_hardware_gate(self):
        say = [dict(stage="firmware", words="yes")]
        self.refused("firmware", dict(owner=say, passed=self.passed("stock", kind="simulation")), "needs a measurement")
        self.refused("firmware", dict(owner=say, passed=self.passed("stock", evidence="simulation")), "itself says it is a simulation")

    def test_owner_and_changed_evidence(self):
        p = self.passed("stock"); self.refused("firmware", dict(passed=p), "owner has not said yes")
        (self.root / p[0]["file"]).write_text("{}"); self.refused("firmware", dict(passed=p, owner=[dict(stage="firmware", words="yes")]), "changed after")

    def test_prices_come_from_their_files(self):
        kit = json.loads((TOP / "measurement/plan.json").read_text()); k = kit["kit"]; p = {r["name"]: r for r in csv.DictReader((TOP / "studies/schedule/params.csv").read_text().splitlines(), delimiter="|")}; usd = lambda n: [float(p[n][x]) for x in ("low", "likely", "high")]; add = lambda *n: [sum(usd(x)[i] for x in n) for i in range(3)]
        self.assertEqual(self.s["stock"]["usd"], [sum(v["usd"][i] for v in k.values()) for i in range(3)]); h = sum(v["hours"] for v in k.values()) + sum(v["hours"] for v in kit["tests"].values()); self.assertAlmostEqual(self.s["stock"]["hours"][1], h)
        self.assertEqual(self.s["firmware"]["usd"], [k["drive"]["usd"][i] + k["debugger"]["usd"][i] for i in range(3)])
        for n, u, hs in (("stopboard", "usd_stop", ("h_stop", "h_stop_up", "h_stop_test")), ("fork", "usd_fork", ("h_fork", "h_fork_fw", "h_fork_up", "h_fork_test")), ("own", "usd_custom", ("h_custom", "h_custom_fw", "h_custom_up", "h_custom_test"))):
            self.assertEqual(self.s[n]["usd"], usd(u)); self.assertEqual(self.s[n]["hours"], add(*hs))


class Licences(unittest.TestCase):
    def test_marks(self):
        for text, want in ((b"Creative Commons Attribution-ShareAlike 4.0", ["CC BY-SA"]), (b"CC BY-NC 4.0", ["CC BY-NC"]), (b"nothing here", []), (b"CC BY-SA 4.0 with Design Exception 1.0", ["CC BY-SA", "design exception"]), (b"https://www.snapeda.com/parts/X", ["SnapEDA part"])): self.assertEqual(licences.marks(text), want)

    def test_stored_result_and_a_fresh_look(self):
        r = json.loads((licences.HERE / "licences.json").read_text())["files"]["moteus hw"]; self.assertEqual(licences.scan(TOP / "vendor/moteus/hw"), r)
        self.assertEqual(sorted(k for k, v in r.items() if "CC BY-SA" in v), ["n1/2002411232.lbr", "n1/SM08B-GHS-TB_LF__SN_.lbr"])
        self.assertTrue(all("design exception" in r[k] for k in ("n1/2002411232.lbr", "n1/SM08B-GHS-TB_LF__SN_.lbr")))
        kicad = {k: v for k, v in r.items() if k.split("/")[0] in ("c1", "x1", "r5")}; self.assertEqual({x for v in kicad.values() for x in v}, {"Apache-2.0 note", "SnapEDA part"})
        self.assertEqual(sum("SnapEDA part" in v for v in kicad.values()), 35)                              # missed at first: the scan had no pattern for them, and the page said "only Apache-2.0 notes"


class Actuators(unittest.TestCase):
    def test_stored_result(self):
        with tempfile.TemporaryDirectory() as d, open("/dev/null", "w") as n, contextlib.redirect_stdout(n): actuators.main(Path(d, "a.json")); self.assertEqual((actuators.HERE / "actuators.json").read_text(), Path(d, "a.json").read_text())

    def test_by_hand(self):
        rows = {a["id"]: a for a in actuators.read()}; b = actuators.scores(rows["BHL 6512"]); self.assertAlmostEqual(b["open"], (1 + 2.5 / 3) / 2); self.assertAlmostEqual(b["measured"], 5 / 6); self.assertAlmostEqual(b["sim"], 3.5 / 6)
        n = rows["Michigan 7.5"]["numbers"]; self.assertAlmostEqual(n["kt"] * n["ratio"], .79, delta=.005)                        # paper's Table 2
        self.assertAlmostEqual(actuators.hold(n), .88 * math.sqrt(70 / 2.27 / 1.4335), delta=.01)
        self.assertAlmostEqual(rows["Michigan 15"]["numbers"]["inertia"] / 15.04**2 / (n["inertia"] / 7.5**2), 1, delta=.15)      # one rotor behind both ratios
        self.assertAlmostEqual(actuators.gear(rows["COMPAct 7.2"]["numbers"])[0]["fric_load"], .4286, delta=1e-4)

    def test_no_licence_means_not_ranked(self):
        rows = actuators.read(); order, *_ = actuators.rank(rows); self.assertNotIn("Michigan 7.5", order); self.assertEqual(order[0], "BHL 6512")
        bad = copy.deepcopy(rows); next(a for a in bad if a["id"] == "BHL 6512")["reuse"] = 0; self.assertNotIn("BHL 6512", actuators.rank(bad)[0])

    def test_simulated_joints_by_hand(self):
        """The error is friction over the drive's stiffness plus twist, within 35 %. Without any fixed friction the arm drops during switch-on
        and the script's own jump check stops the run: kept as a case, because a printed gear that turns freely will do the same."""
        r = json.loads((actuators.HERE / "actuators.json").read_text())["simulated"]["rows"]; *good, drop = r.values(); self.assertEqual(len(good), 3)
        for x in good: self.assertEqual(x["ended"], "finished"); self.assertLess(abs(x["error_mrad"] / x["by_hand_mrad"] - 1), .35, x)
        self.assertEqual(drop["ended"], "refused"); self.assertIn("jumps", drop["why"])
        k, a, m = 242.7, .0205, 5.6e-5 * 7.2**2; self.assertAlmostEqual(good[1]["rings_at_hz"], math.sqrt(k * (a + m) / a / m) / 2 / math.pi, delta=.1)

    def test_missing_data_is_not_a_pass(self): self.assertEqual(actuators.fits({}, "arm"), "not known"); self.assertEqual(actuators.fits(dict(cont=1.), "arm"), "no")


class FakeSerial:
    """pyserial's four calls on one end of a socket pair. pyserial itself is not installed here."""
    ends = {}
    def __init__(self, port=None, **k): self.s = self.ends[port]; self.s.setblocking(False)
    def fileno(self): return self.s.fileno()
    def read(self, n): return self.s.recv(n)
    def write(self, d): return self.s.send(d)
    def close(self): self.s.close()


class Adapter(unittest.TestCase):
    """The maker's FdcanusbDevice and AioSerial, unchanged, talking text to a simulated robot."""
    def hello(self, usb, **extra):
        from moteus import posix_aioserial, fdcanusb_device as fd
        s = load.scenario("hello"); js = load.robot(s["robot"], level="joint"); w = worlds.World(js, Path(s["robot"]) / "robot.urdf"); a, b = socket.socketpair(); FakeSerial.ends = {"fake0": a}; clock = live.TextClock(w); far = []
        port = mock.Mock(device="fake0", vid=0x1209, pid=0x2323, serial_number="0")
        def make(p): far.append(live.TextRobot(w, b, checksum=not usb)); clock.far[0] = far[0]; return fd.FdcanusbDevice(p)
        with mock.patch.object(posix_aioserial.serial, "Serial", FakeSerial, create=True), mock.patch.object(fd.serial.tools.list_ports, "comports", lambda **k: [port] if usb else [], create=True), tempfile.TemporaryDirectory() as d:
            st = Path(d, "state.json"); st.write_text("{}")
            with self.assertRaises(ladder.Refused): live.open_adapter(["fake0"], st, device=make, clock=clock)
            self.assertEqual(far, [])                                                       # refused before anything was made
            with mock.patch.object(ladder, "start"): link = live.open_adapter(["fake0"], st, device=make, clock=clock)
            r, tr = run.execute("hello", "real", link=link, out=False, **extra); link.close()
        w.close(); b.close(); return r, tr, far[0]

    def test_same_motion_through_the_text_protocol(self):
        want, t0 = run.execute("hello", "joint", out=False)
        for usb in (True, False):
            r, tr, far = self.hello(usb); self.assertEqual(r["status"], "finished", r["why"]); self.assertEqual(r["bad_frames"], 0); self.assertGreater(len(far.lines), 300); self.assertEqual(b"*" in far.lines[0], not usb)
            a, b = t0["seen/knee/q_rad"], tr["seen/knee/q_rad"]; i = np.clip(np.searchsorted(t0["t"], tr["t"] + 1e-9, "right") - 1, 0, len(a) - 1); np.testing.assert_allclose(b, a[i], atol=1e-9)

    def test_a_device_made_too_early_fails(self):
        """Found here: LiveLink makes its own event loop, and the maker's serial class wants one that is already running."""
        from moteus import posix_aioserial
        a, b = socket.socketpair(); FakeSerial.ends = {"x": a}
        with mock.patch.object(posix_aioserial.serial, "Serial", FakeSerial, create=True), self.assertRaisesRegex(RuntimeError, "no running event loop"): posix_aioserial.AioSerial(port="x")
        a.close(); b.close()


class RealTime(unittest.TestCase):
    def test_against_the_wall_clock(self):
        """The maker's serial code, a pseudo-terminal, the robot in another process, a real clock. By hand: the knee is told to go to 0.80 rad.
        On a crowded computer a run may go stale through no fault of the code, so one of three tries has to finish. A wrong frame fails at once."""
        for _ in range(3):
            r = realtime.go("knee1"); self.assertEqual(r["bad_frames"], 0)
            if r["ended"] == "finished": break
        self.assertEqual(r["ended"], "finished", r["why"]); self.assertAlmostEqual(r["furthest_rad"]["left_knee"], .8, delta=.02); self.assertGreater(r["cycles"], 300); self.assertLess(r["unanswered"], .05 * r["cycles"])

    def test_opens_nothing_but_a_pseudo_terminal(self):
        with self.assertRaisesRegex(PermissionError, "opens nothing else"): realtime.Port("/dev/ttyACM0")

    def test_stored_result(self):
        d = json.loads((realtime.HERE / "realtime.json").read_text()); self.assertEqual([(x["robot"], x["ended"], x["bad_frames"]) for x in d["runs"]], [("knee1", "finished", 0), ("leg3", "finished", 0)])


class Pretend:
    """A link to a drive that keeps settings in a dictionary. `wrong` changes one on the way in."""
    def __init__(self, wrong=None): self.t, self.c, self.out, self.box, self.wrong, self.lines = 0., {"servo.a": 1., "servo.b": 2.}, b"", [], wrong or {}, []
    def now(self): return self.t
    def wait_until(self, t): self.t = t
    def poll(self): r, self.box = self.box, []; return r
    def send(self, frames):
        for f in frames:
            if f.data[0] == 0x40:
                l = f.data[3:3 + f.data[2]].decode().split(); self.lines.append(l)
                if l[1] == "stop": a = "OK"
                elif l[2] not in self.c: a = "ERR unknown name"
                elif l[1] == "set": self.c[l[2]] = self.wrong.get(l[2], float(l[3])); a = "OK"
                else: a = f"{self.c[l[2]]:f}"
                self.out += a.encode() + b"\r\n"
            else: d, self.out = self.out[:48], self.out[48:]; self.box.append((self.t, Frame("canfd", bytes([0x41, 1, len(d)]) + d, 0x100, False, 0)))


class Settings(unittest.TestCase):
    j = dict(id=1, bus=0, conf={"servo.a": 40., "servo.b": .15})
    def test_write_and_read_back(self): l = Pretend(); self.assertEqual(conf.apply(l, self.j), self.j["conf"]); self.assertEqual(l.lines[0], ["d", "stop"])
    def test_mismatch_unknown_and_silence(self):
        with self.assertRaisesRegex(conf.Mismatch, "asked 0.15, drive holds 0.6"): conf.apply(Pretend({"servo.b": .6}), self.j)
        with self.assertRaisesRegex(conf.Mismatch, "unknown name"): conf.apply(Pretend(), dict(self.j, conf={"servo.typo": 1.}))
        q = Pretend(); q.send = lambda f: None
        with self.assertRaisesRegex(conf.Mismatch, "no answer"): conf.apply(q, self.j)
        with self.assertRaisesRegex(conf.Mismatch, "not a setting"): conf.apply(Pretend(), dict(self.j, conf={"servo.a": math.nan}))

    NODE = TOP / "build/openstack/probe/target/release/fwnode"
    @unittest.skipUnless(NODE.exists(), "the firmware node of SPEC's appendix is not built")
    def test_against_the_makers_firmware(self):
        """The maker's compiled firmware in our processor model takes the arm's settings and reads them back; a wrong name is refused."""
        class Node:
            def __init__(s): s.p = sp.Popen([str(self.NODE), str(TOP / "build/firmware/moteus.elf"), "n1"], stdin=sp.PIPE, stdout=sp.PIPE, text=True); s.ok = s.p.stdout.readline(); s.t, s.q, s.box = 0., [], []
            def now(s): return s.t
            def send(s, f): s.q += f
            def poll(s): r, s.box = s.box, []; return r
            def wait_until(s, t):
                s.p.stdin.write(" ".join([f"run {t * 1e6:.3f} 0", *(f"{f.id:x}:{f.data.hex()}" for f in s.q)]) + "\n"); s.p.stdin.flush(); s.q = []; s.t = t; w = s.p.stdout.readline().split()
                s.box += [(float(a) * 1e-6, Frame("canfd", bytes.fromhex(d), int(i, 16), False, 0)) for a, i, d in (x.split(":") for x in w[4:])]
        n = Node(); self.addCleanup(lambda: (n.p.kill(), n.p.wait(), n.p.stdin.close(), n.p.stdout.close())); self.assertEqual(n.ok, "ready\n"); j = joint(); n.wait_until(.001)
        got = conf.apply(n, j); self.assertEqual(set(got), set(j["conf"])); self.assertAlmostEqual(got["servo.pid_position.kp"], 40.)
        with self.assertRaisesRegex(conf.Mismatch, "ERR"): conf.apply(n, dict(j, conf={"servo.pid_position.kq": 1.}))


class Fit(unittest.TestCase):
    def go(self, true=None, **k):
        with tempfile.TemporaryDirectory() as d: p = Path(d, "r.csv"); fit.write(p, *fit.rehearse(joint(), true=true, **k)); h, x = fit.read(p); f = fit.fit(h, x); return h, x, f, fit.check(f, joint())

    def test_known_answer(self):
        *_, f, c = self.go(); g = joint()["gear"]; self.assertEqual([k for k in c if c[k][0] == "fail"], [])
        for k in ("ratio", "backlash_rad", "k_nm_rad"): self.assertTrue(f[k][1] <= g[k] <= f[k][2], (k, f[k]))
        self.assertAlmostEqual(f["_parts"][0], .4057, delta=.06); self.assertAlmostEqual(f["_parts"][1], .0965, delta=.03)

    def test_planted_errors_are_caught_and_named(self):
        for true, bad in ((dict(ratio=6.), "ratio"), (dict(ratio=9.1), "ratio"), (dict(backlash_rad=.012), "backlash_rad"), (dict(fric_fixed_nm=.8, fric_load=.19), "fric_nm"), (dict(k_nm_rad=500.), "k_nm_rad")):
            for seed in (1, 2, 3):
                with self.subTest(true=true, seed=seed): c = self.go(true, seed=seed)[3]; self.assertEqual([k for k in c if c[k][0] == "fail"], [bad])

    def test_a_stiff_gear_needs_more_torque(self):
        """By hand: the sensor's 0.5 mrad on both sides over 2.4 N.m blurs 1/k by 0.42 mrad per N.m, and 1/1614 is 0.62. So 35 % is out of reach; at 12 N.m it is not."""
        self.assertAlmostEqual(2 * .5e-3 / 2.4 * 1e3, .417, delta=.001); self.assertEqual(self.go()[3]["k_nm_rad"][0], "cannot tell"); w = lambda r: r[2]["k_nm_rad"][1]
        self.assertGreater(w(self.go(load=6.)), w(self.go()))

    def test_bad_recordings_are_refused(self):
        h, x, *_ = self.go()
        for change, text in ((lambda: x.update(ref_rad=x["drive_rad"]), None), (lambda: x["drive_rad"].__iadd__((x["seg"] == "turn") * (x["t_s"] > 1.2) * .05), "slipping"), (lambda: x["torque_nm"].__iadd__((x["seg"] == "push") * 9.), "both ways")):
            y = {k: v.copy() for k, v in x.items()}; h2 = dict(h); keep, x = x, y; change()
            if text:
                with self.assertRaisesRegex(fit.BadRecording, text): fit.fit(h2, x)
            else:
                with tempfile.TemporaryDirectory() as d, self.assertRaisesRegex(fit.BadRecording, "copy"): p = Path(d, "r.csv"); fit.write(p, h2, list(zip(*(x[k] for k in fit.COLS)))); fit.read(p)
            x = keep

    def test_output_loads_and_never_claims_a_measurement(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d, "r.csv"); fit.write(p, *fit.rehearse(joint())); h, x = fit.read(p); text = fit.toml("knee", fit.fit(h, x), p, h); self.assertIn("SIMULATED", text); self.assertNotIn('"measured', text)
            r = Path(d, "robot"); shutil.copytree(ARM, r); (r / "joints.toml").write_text((ARM / "joints.toml").read_text() + "\n" + text); self.assertAlmostEqual(load.robot(r)[0]["gear"]["ratio"], 9, delta=.02)
            self.assertIn('"measured: ', fit.toml("knee", fit.fit(h, x), p, dict(h, synthetic="no")))


class Compare(unittest.TestCase):
    P = dict(reply_us=[100.] * 990 + [200.] * 10, noise_a=.03, torque_per_amp=.25, ring_kd=.4, ring_hz=500., period_s=1.4, hold_nm=.98)
    def test_limits_by_hand(self):
        ok = dict(self.P, swing_rms_rad=.0019); self.assertEqual({g: v["verdict"] for g, v in compare.gates(self.P, ok).items()}, dict(R1="pass", R2="pass", R3="pass", R4="pass"))
        for k, v, g in (("reply_us", [111.] * 1000, "R1"), ("noise_a", .046, "R2"), ("noise_a", .0195, "R2"), ("torque_per_amp", .263, "R2"), ("swing_rms_rad", .0021, "R3"), ("ring_kd", .51, "R3"), ("ring_hz", 580., "R3"), ("period_s", 1.43, "R4"), ("hold_nm", 1.03, "R4")):
            r = compare.gates(self.P, dict(ok, **{k: v})); self.assertEqual([x for x in r if r[x]["verdict"] != "pass"], [g], k); self.assertEqual(r[g]["verdict"], "fail")
        r = compare.gates(self.P, dict(ok, reply_us=[100.] * 999, noise_a=math.nan)); self.assertEqual((r["R1"]["verdict"], r["R2"]["verdict"]), ("cannot tell", "cannot tell"))

    def test_order_files_and_evidence(self):
        p = compare.predict("swing", ("joint",)); r, tr = run.execute("swing", "switch", out=False); p = json.loads(json.dumps(p)); late = "2099-01-01T00:00:00+00:00"
        s = compare.score(p, r, tr, dict(self.P), late); self.assertEqual(s["evidence"], "simulation"); self.assertEqual(s["gates"]["R3"]["parts"]["angle"]["verdict"], "pass"); self.assertEqual(s["gates"]["R4"]["verdict"], "cannot tell")
        with self.assertRaisesRegex(compare.Refused, "after the recording"): compare.score(p, r, tr, {}, "2020-01-01T00:00:00+00:00")
        with self.assertRaisesRegex(compare.Refused, "changed since"): compare.score(p, dict(r, sha256={"x": "y"}), tr, {}, late)
        late_tr = {k: v if k == "t" else np.concatenate([np.full(20, v[0]), v[:-20]]) for k, v in tr.items()}; q = np.array(p["runs"]["joint"]["seen"]["seen/knee/q_rad"], float)      # planted: the same run begins 20 ms later
        self.assertGreater(np.sqrt(np.nanmean((q - late_tr["seen/knee/q_rad"])[100:]**2)), .01); self.assertEqual(compare.score(p, r, late_tr, {}, late)["gates"]["R3"]["parts"]["angle"]["verdict"], "pass")      # far apart by the clock, the same once lined up
        off = {k: v + .004 if k.endswith("q_rad") else v for k, v in tr.items()}; self.assertEqual(compare.score(p, r, off, {}, late)["gates"]["R3"]["verdict"], "fail")
        self.assertEqual(compare.score(p, dict(r, level="real", label="measurement"), tr, {}, late)["evidence"], "measurement")


class Patches(unittest.TestCase):
    def test_each_firmware_patch_applies_alone(self):
        """Gate 'patch-applies', first half: checked against the pinned maker's tree, nothing is written."""
        ps = [TOP / "studies/watchdog/patch/0001-watchdog.patch", *sorted((TOP / "firmware/patches").glob("*.patch"))]; self.assertEqual(len(ps), 8)
        for p in ps: r = sp.run(["git", "apply", "--check", str(p)], cwd=TOP / "vendor/moteus", capture_output=True, text=True); self.assertEqual(r.returncode, 0, (p.name, r.stderr))
        for p in ps[1:]: self.assertNotIn("\n-", p.read_text().replace("\n---", ""), p.name)           # the feature patches only add lines


class Report(unittest.TestCase):
    T = (TOP.parents[1] / "docs/independent-commercial/OPEN-HARDWARE.md").read_text()
    def test_tables_match_the_files(self):
        for x in ladder.read().values():
            if x["usd"][1]: u = x["usd"]; self.assertIn(f"| ${u[1]:,} ({u[0]:,}–{u[2]:,}) | {round(x['hours'][1] + 1e-9):,} ({x['hours'][0]:,}–{x['hours'][2]:,}) |", self.T, x["id"])
        r = json.loads((actuators.HERE / "actuators.json").read_text())
        for name, k in (("Berkeley Humanoid Lite, large", "BHL 6512"), ("COMPAct 7.2:1", "COMPAct 7.2"), ("COMPAct 14:1", "COMPAct 14"), ("Anti-backlash cycloidal", "Anti-backlash cycloidal"), ("ODRI / Solo belt drive", "ODRI / Solo"), ("**No licence:** Michigan 7.5:1", "Michigan 7.5"), ("**No licence:** Michigan 15:1", "Michigan 15"), ("**Files not found:** C-QDD", "C-QDD")):
            x = r["rows"][k]; self.assertIn(f"| {name} | {x['open']:.2f} | {x['measured']:.2f} | {x['sim']:.2f} |", self.T)
        self.assertIn(f"{r['rows']['Michigan 15']['hold_40c_nm']:.1f} N·m", self.T); self.assertIn(f"{r['rows']['Michigan 7.5']['hold_40c_nm']:.1f} N·m", self.T); self.assertIn(f"in {100 * r['first_in_share_of_weights']['BHL 6512']:.0f}% of the weightings", self.T)

    def test_links_exist(self):
        import re
        for l in re.findall(r"\]\((?!http)([^)]+)\)", self.T): self.assertTrue((TOP.parents[1] / "docs/independent-commercial" / l.split("#")[0]).exists(), l)


if __name__ == "__main__": unittest.main()
