"""The recorder against the maker's real firmware in our processor model, and its serial side against a pseudo-terminal. No hardware. SPDX-License-Identifier: MIT"""
import io, os, subprocess as sp, sys, tempfile, threading, time, tty, unittest
from pathlib import Path
import numpy as np
TOP = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(TOP))
from studies.firstjoint import fake as K, noise as N, record as R
NODE = TOP / 'build/openstack/probe/target/release/fwnode'


@unittest.skipUnless(R.EXE.exists() and R.ELF.exists(), 'run studies/firstjoint/probe/build.sh first')
class Firmware(unittest.TestCase):
    def test_a_whole_session(self):
        """Every reading we feed the converters comes out of the serial port, in the right step, at both gains; then the usual verdict."""
        with tempfile.TemporaryDirectory() as t:
            h, c = R.rehearse(Path(t) / 's', seconds=.12, slow=0, fast=9); _, got = N.load(Path(t) / 's'); self.assertEqual([r['gain_read_back'] for r in h['runs']], [20.] * 3 + [40.] * 3); self.assertIsNone(h['fault_after'])
            for g in (20, 40):
                for a, b in zip(got[g], c[g]): np.testing.assert_array_equal(a, b[:, [0, 2, 1]][:len(a)]); self.assertEqual(len(a), 3600)      # the firmware sends its second and third reading in the other order than our probe feeds them
            self.assertEqual(N.score(got)['verdict'], 'FINE AS IS')
            with self.assertRaises(FileExistsError): R.rehearse(Path(t) / 's', seconds=.01)                                                       # never overwrites a recording
    def test_the_factory_speed_is_caught(self):
        """At 921600 baud over half the bytes are lost. The analysis must refuse, not average what is left."""
        c = K.make(1, fast=9, runs=1, seconds=.1, gains=(40,))[40][0]; d = R.Emulated(lambda g, r: c); self.addCleanup(d.close)
        for k, v in (R.SET | {'aux2.uart.baud_rate': 921600}).items(): R.put(d, k, v)
        R.on(d); raw = d.stream(40, 0, .1); self.assertGreater(d.wire['lost'], .5 * d.wire['bytes']); x, lost = N.unpack(raw); self.assertTrue(N.bad(x, lost, dict(control_hz=R.HZ), .1))
    def test_wrong_names_stop_it(self):
        d = R.Emulated(None); self.addCleanup(d.close)
        with self.assertRaisesRegex(R.Stop, 'ERR'): R.put(d, 'servo.emit_debugg', 112)


class Pretend(R.Emulated):
    """Answers like a drive, with one planted trouble."""
    def __init__(self, trouble=None): self.v = {'servo.pwm_rate_hz': 30000, 'servo.current_sense_ohm': .002, 'aux2.uart.mode': 5, 'aux2.uart.baud_rate': 921600, 'servo.emit_debug': 0, 'drv8323_conf.csa_gain': 20}; self.old = dict(self.v); self.x, self.lines, self.on, self.n = trouble, [], False, 0
    def say(self, line):
        self.lines.append(line); w = line.split()
        if w[0] == 'd': self.on = w[1] == 'raw'; return 'OK'
        if w[1] == 'set': self.v[w[2]] = 20 if self.x == 'gain sticks' and 'csa' in w[2] else float(w[3]); return 'OK'
        return str(self.v[w[2]])
    def stat(self): return dict(mode=5 if self.on else 0, fault=33 if self.x == 'fault' and self.n else 0, bus_v=30. if self.x == 'volts' else 12.)
    def stream(self, g, r, s): self.n += 1; return b'Z' * 7
    def close(self): pass


class Troubles(unittest.TestCase):
    def test_always_ends_off_and_restored(self):
        for x, word in ((None, None), ('volts', 'supply'), ('fault', 'fault 33'), ('gain sticks', 'holds 20')):
            with tempfile.TemporaryDirectory() as t:
                d = Pretend(x)
                if word:
                    with self.assertRaisesRegex(R.Stop, word): R.record(d, Path(t) / 's', 'a')
                else: self.assertEqual(len(R.record(d, Path(t) / 's', 'a')['runs']), 10)
                self.assertFalse(d.on); self.assertEqual(d.v, d.old); self.assertTrue((Path(t) / 's/session.json').exists()); self.assertFalse([l for l in d.lines if 'write' in l])
    def test_hardware_needs_the_words(self):
        with self.assertRaisesRegex(R.Stop, 'only if it is true'): R.hardware('/nowhere', 'a', '/nowhere', '/nowhere', 'yes')


@unittest.skipUnless(NODE.exists() and R.ELF.exists(), "openstack's firmware node is not built")
class Cable(unittest.TestCase):
    def test_commands_as_can_frames_and_bytes_from_a_serial_port(self):
        """The hardware side of the recorder: settings go through real CAN frames to the maker's firmware, bytes come through a pseudo-terminal.
        The firmware node is an n1, so this checks the plumbing and not the c1."""
        sys.path.insert(0, str(TOP.parents[1]))
        from independent.commercial.openstack.interface.core import Frame
        class Node:
            def __init__(s): s.p = sp.Popen([str(NODE), str(R.ELF), 'n1'], stdin=sp.PIPE, stdout=sp.PIPE, text=True); s.p.stdout.readline(); s.t, s.q, s.box = 0., [], []
            def now(s): return s.t
            def send(s, f): s.q += f
            def poll(s): r, s.box = s.box, []; return r
            def wait_until(s, t):
                s.p.stdin.write(' '.join([f'run {t * 1e6:.3f} 0', *(f'{f.id:x}:{f.data.hex()}' for f in s.q)]) + '\n'); s.p.stdin.flush(); s.q = []; s.t = t
                s.box += [(float(a) * 1e-6, Frame('canfd', bytes.fromhex(d), int(i, 16), False, 0)) for a, i, d in (x.split(':') for x in s.p.stdout.readline().split()[4:])]
        n = Node(); self.addCleanup(lambda: (n.p.kill(), n.p.wait(), n.p.stdin.close(), n.p.stdout.close())); n.wait_until(.001)
        far, near = os.openpty(); tty.setraw(near); self.addCleanup(os.close, far); fd = R.serial_port(os.ttyname(near)); self.addCleanup(os.close, fd); os.close(near)
        d = R.Drive(n, fd); self.assertEqual(d.say('d stop'), 'OK'); R.put(d, 'servo.emit_debug', 112); R.put(d, 'drv8323_conf.csa_gain', 40); s = d.stat(); self.assertEqual((s['mode'], s['fault']), (0, 0)); self.assertGreater(s['bus_v'], 10); self.assertEqual(R.on(d)['mode'], R.PWM); self.assertEqual(d.say('d stop'), 'OK')
        c = np.random.default_rng(1).normal(2048, 3, (3000, 3)).round(); out = N.pack(c)
        def feed():
            time.sleep(.1); i = 0
            while i < len(out): i += os.write(far, out[i:i + 700])
            time.sleep(.5); os.write(far, b'Z')
        for last in (False, False, True):              # on a very busy computer our own feeding thread can start more than 0.5 s late, which the recorder rightly calls silence
            w = threading.Thread(target=feed); w.start()
            try: raw = d.stream(40, 0, .4); w.join(); break
            except R.Stop:
                w.join()
                if last: raise
        x, lost = N.unpack(raw); np.testing.assert_array_equal(x, c); self.assertLess(lost, 7)
        with self.assertRaisesRegex(R.Stop, 'no serial bytes'): d.stream(40, 0, 1.)


if __name__ == '__main__': unittest.main()
