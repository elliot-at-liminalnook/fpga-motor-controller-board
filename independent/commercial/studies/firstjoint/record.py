"""Records the three raw phase currents of a moteus c1 with NO MOTOR on it. SPDX-License-Identifier: MIT

  bin/light python3 -B -m studies.firstjoint.record rehearse FOLDER [kind]        the maker's real firmware in our processor model, fed a made-up board
  python3 -B -m studies.firstjoint.record plan                                    prints what the real recording would send, and opens nothing
  from studies.firstjoint import record; record.hardware(...)                     the real thing, for the owner alone. NEVER RUN: nobody here has a drive

Two cables: CAN carries the commands, the drive's second connector (aux2, set to 'debug') sends every reading as serial bytes.
Settings go into working memory only and vanish at power-off. Nothing here can save them in the drive."""
import datetime, hashlib, json, os, select, subprocess as sp, sys, time
from pathlib import Path
from . import noise as N
TOP = Path(__file__).resolve().parents[2]; EXE, ELF = TOP / 'build/firstjoint/target/release/firstjoint_probe', TOP / 'build/firmware/moteus.elf'
NEEDS = ('This longer rehearsal needs the maker\'s firmware in a processor model, which the one-time set-up does not build (about 6 GB, independent/commercial/emulator/README.md).\n'
         'You do not need it. Rehearse with  independent/commercial/studies/starter/try c1  instead. If you have the model, run studies/firstjoint/probe/build.sh first.')
BAUD = 3_000_000; HZ = 30000; PWM = 5            # 921600, the factory speed, loses over half the bytes (topics/TELEMETRY.md). 5: the drive switches at a fixed 50 %
SET = {'aux2.uart.mode': 3, 'aux2.uart.baud_rate': BAUD, 'servo.emit_debug': 112}      # 3: debug. 112 = bits 4, 5 and 6: the three raw readings
LOOK = {'servo.pwm_rate_hz': HZ, 'servo.current_sense_ohm': None}
now = lambda: datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds')

# What the owner must type, word for word, and what it says about the supply. A battery has no current limit, so its words name the fuse instead.
WORDS = {'no motor, terminals insulated, 12 V, current limit set': 'bench supply', 'no motor, terminals insulated, sealed 12 V battery, 5 A fuse at plus': 'sealed battery'}


class Stop(Exception): "Switch the supply off and find out why before going on."


class Emulated:
    """The maker's compiled c1 firmware. source(gain, run) gives the current readings the converters will see."""
    made_by = "the maker's firmware in our processor model, fed made-up currents"
    def __init__(self, source):
        if not (EXE.exists() and ELF.exists()): raise SystemExit(NEEDS)
        self.source = source; self.p = sp.Popen([str(EXE), str(ELF), 'c1'], stdin=sp.PIPE, stdout=sp.PIPE, text=True); assert self.p.stdout.readline() == 'ready\n'
    def _do(self, line):
        self.p.stdin.write(line + '\n'); self.p.stdin.flush(); a = self.p.stdout.readline().strip()
        if not a.startswith('ok'): raise Stop(f'{line}: {a}')
        return a[3:]
    def say(self, line): return self._do('say ' + line)
    def stat(self): return json.loads(self._do('stat'))
    def stream(self, gain, run, seconds):
        c = self.source(gain, run)[:round(seconds * HZ)]; a, b = (TOP / f'build/firstjoint/{os.getpid()}-{x}.bin' for x in 'in out'.split()); c.astype('<u2').tofile(a)
        try: self.wire = json.loads(self._do(f'play {a} {len(c)} {b}')); return b.read_bytes()
        finally: a.unlink(); b.unlink(missing_ok=True)
    def close(self): self.p.stdin.close(); self.p.wait(10); self.p.stdout.close()


class Drive:
    """A drive behind any link of openstack/interface, plus an open serial port as a file number."""
    made_by = 'hardware'
    def __init__(self, link, fd, id=1, port=0):
        sys.path[:0] = [str(TOP.parents[1])] * (str(TOP.parents[1]) not in sys.path)
        from independent.commercial.openstack.path import conf; self.t, self.l, self.fd = conf.Text(link, id, port), link, fd
    def say(self, line): return self.t.say(line)
    def stat(self):
        m = self.t.m; R = m.Register; self.t._send(self.t.c.make_query(), True); end = self.l.now() + .2
        while self.l.now() < end:
            self.l.wait_until(self.l.now() + .001)
            for _, f in self.l.poll():
                if f.port == self.t.port and f.id >> 8 & 0x7f == self.t.id:
                    v = m.moteus.parse_reply(f.data)
                    if R.MODE in v: return dict(mode=int(v[R.MODE]), fault=int(v[R.FAULT]), bus_v=float(v[R.VOLTAGE]))
        raise Stop('the drive does not answer')
    def stream(self, gain, run, seconds):
        out, t0 = [], None; self._flush()
        while t0 is None or time.monotonic() - t0 < seconds:
            if not select.select([self.fd], [], [], .5)[0]: raise Stop('no serial bytes. Check that the adapter reads the drive\'s transmit wire (aux2 pin C) and shares its ground')
            b = os.read(self.fd, 65536); t0 = t0 or time.monotonic(); out.append(b)
        return b''.join(out)
    def _flush(self):
        import termios
        try: termios.tcflush(self.fd, termios.TCIFLUSH)
        except termios.error: pass


def serial_port(path, baud=BAUD):
    """8 data bits, no parity, 1 stop bit, raw. Python's own library, because pyserial is not installed here."""
    import termios, tty
    fd = os.open(path, os.O_RDWR | os.O_NOCTTY); tty.setraw(fd); a = termios.tcgetattr(fd); a[4] = a[5] = getattr(termios, f'B{baud}'); a[2] |= termios.CLOCAL | termios.CREAD; termios.tcsetattr(fd, termios.TCSANOW, a)
    if termios.tcgetattr(fd)[4] != getattr(termios, f'B{baud}'): os.close(fd); raise Stop(f'{path} refuses {baud} baud. Use an adapter that is specified for it')
    return fd


def put(d, k, v):
    a = d.say(f'conf set {k} {v:g}' if v < 1e5 else f'conf set {k} {v:.0f}')
    if a != 'OK': raise Stop(f"{k}: the drive answered '{a}'")
    b = float(d.say(f'conf get {k}'))
    if b != v: raise Stop(f'{k}: asked {v:g}, the drive holds {b:g}')


def on(d):
    if (a := d.say('d raw 0.5 0.5 0.5')) != 'OK': raise Stop(f"switching on: '{a}'")
    for _ in range(50):                                 # it first averages its own zero, then switches
        s = d.stat()
        if s['fault']: raise Stop(f"fault {s['fault']} while switching on")
        if s['mode'] == PWM: return s
    raise Stop(f"the drive stays in mode {s['mode']}")


def record(d, folder, unit_id, runs=5, seconds=20., rest=lambda: None, supply=None):
    """Both gains, `runs` times each. Every run is a fresh switch-on. Puts the changed settings back and ends switched off, whatever happens."""
    f = Path(folder); f.mkdir(parents=True, exist_ok=False); real = isinstance(d, Drive); h = dict(board='c1', unit_id=unit_id, made_utc=now(), made_by=d.made_by, motor='none', control_hz=HZ, rehearsal=not real, runs=[], fault_after=None, supply=supply); old = {}
    if (a := d.say('d stop')) != 'OK': raise Stop(f"stop: '{a}'")
    try:
        got = {k: float(d.say(f'conf get {k}')) for k in LOOK}; h['shunt_ohm'] = round(got['servo.current_sense_ohm'], 6)
        if got['servo.pwm_rate_hz'] != HZ: raise Stop(f"the drive runs at {got['servo.pwm_rate_hz']:g} Hz, a stock c1 at {HZ}")
        old = {k: float(d.say(f'conf get {k}')) for k in (*SET, 'drv8323_conf.csa_gain')}
        for k, v in SET.items(): put(d, k, v)
        for gain in (20, 40):
            put(d, 'drv8323_conf.csa_gain', gain)
            for r in range(runs):
                s = on(d); h['bus_v'] = round(s['bus_v'], 2)
                if not 10.5 <= s['bus_v'] <= 25.: raise Stop(f"supply reads {s['bus_v']:.1f} V, wanted 12 V and never above 25 V")
                raw = d.stream(gain, r, seconds); e = d.stat(); name = f'g{gain}-{r}.bin'; (f / name).write_bytes(raw); h['fault_after'] = e['fault'] or None
                h['runs'].append(dict(file=name, gain=gain, gain_read_back=float(d.say('conf get drv8323_conf.csa_gain')), seconds=seconds, bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest()))
                if e['fault'] or e['mode'] != PWM: raise Stop(f"after {name}: mode {e['mode']}, fault {e['fault']}")
                if (a := d.say('d stop')) != 'OK': raise Stop(f"stop: '{a}'")
                rest()
    finally:
        try:
            d.say('d stop')
            for k, v in old.items(): put(d, k, v)
        finally: (f / 'session.json').write_text(json.dumps(h, indent=1) + '\n')
    return h


def rehearse(folder, runs=3, seconds=.2, seed=1, **board):
    from . import fake
    c = fake.make(seed, runs=runs, seconds=seconds, **board); d = Emulated(lambda g, r: c[g][r])
    try: return record(d, folder, 'made up', runs, seconds), c
    finally: d.close()


def hardware(folder, unit_id, can_path, serial_path, words):
    """For the owner, by hand, at the bench. words must state that no motor is connected, and what feeds the drive. This function has never been run."""
    if words not in WORDS: raise Stop('write exactly one of these, and only if it is true: ' + ' OR '.join(f"'{w}'" for w in WORDS))
    sys.path[:0] = [str(TOP.parents[1])]
    from independent.commercial.openstack.interface.live import WallClock
    from independent.commercial.openstack.path import live
    from moteus.fdcanusb_device import FdcanusbDevice
    fd = serial_port(serial_path); link = live.AdapterLink([lambda: FdcanusbDevice(can_path)], WallClock())
    try: return record(Drive(link, fd), folder, unit_id, supply=WORDS[words])
    finally: link.close(); os.close(fd)


if __name__ == '__main__':
    kinds = dict(quiet=dict(slow=2, fast=6), noisy=dict(slow=15, fast=20), shared=dict(slow=2, fast=6, shared=25, white_shared=20), dead=dict(dead=1), clipped=dict(fast=20, clip=2045))
    if sys.argv[1:] == ['plan']:
        print('d stop'); [print(f'conf set {k} {v}') for k, v in SET.items()]; print('for gain 20, then 40, five times each:\n  conf set drv8323_conf.csa_gain GAIN\n  d raw 0.5 0.5 0.5\n  (20 s of serial bytes)\n  d stop'); print('then the old settings, read back')
    elif sys.argv[1:2] == ['rehearse']: h, _ = rehearse(sys.argv[2], **kinds[sys.argv[3] if len(sys.argv) > 3 else 'quiet']); print(f"{len(h['runs'])} runs, {sum(r['bytes'] for r in h['runs'])} bytes: now  python3 -B -m studies.firstjoint.noise {sys.argv[2]}")
    else: sys.exit(__doc__)
