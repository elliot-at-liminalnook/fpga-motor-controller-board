"""Runs the board's machine code in the maker's processor model and compares it with the same source on this computer. SPDX-License-Identifier: MIT

    python3 -B -m independent.commercial.studies.boardfirmware.emulate prepare       (once, about a minute, no network)
    ... emulate part NAME       one of TAPES, KINDS, hang, blank, dirty
    ... emulate                 puts the parts together -> results/emulator.json

Processor and its clock-by-clock times: moteus fw/emulator (Apache-2.0), used unchanged; the folder build/faultwire/emu only lends its Cargo files. Peripherals: emu/src/soc.rs, OUR MODEL."""
import ctypes as ct, hashlib, json, os, re, shutil, struct, subprocess as sp, sys, tempfile
from pathlib import Path
from . import board, build
from .board import HERE, WORK, Frame, Out, Raw, bm
EXE = WORK / 'emu-target/release/board'; COPY = WORK / 'emu'; LIGHT = [str(bm.TOP / 'bin/light')]


def prepare():
    src = bm.TOP / 'build/faultwire/emu'
    if not src.exists(): raise SystemExit('build/faultwire/emu is missing: run studies/faultwire/cargo.sh build --release --locked first')
    if COPY.is_symlink(): raise SystemExit('a link')
    shutil.copytree(src, COPY, dirs_exist_ok=True)
    for f in ('elf.rs', 'lib.rs', 'machine.rs', 'motor.rs', 'timing.rs'): shutil.copy(bm.TOP / 'vendor/moteus/fw/emulator/src' / f, COPY / 'src' / f)      # the maker's own files, byte for byte
    for f in (COPY / 'src/bin').glob('*.rs'): f.unlink()                 # in our copy only
    shutil.copy(HERE / 'emu/src/soc.rs', COPY / 'src/soc.rs'); shutil.copy(HERE / 'emu/src/bin/board.rs', COPY / 'src/bin/board.rs')
    env = dict(os.environ, CARGO_HOME=str(bm.TOP / 'build/cargo-home'), CARGO_TARGET_DIR=str(WORK / 'emu-target'), CARGO_BUILD_JOBS='1', MOTEUS_VENDOR=str(bm.TOP / 'vendor/moteus'), RTIMEOUT='900')
    sp.run([*LIGHT, 'cargo', 'build', '--release', '--locked', '--offline', '--bin', 'board'], cwd=COPY, env=env, check=True)


def symbols(elf):
    g, _ = build.tools(); t = sp.run([str(g / 'arm-none-eabi-nm'), '-S', str(elf)], capture_output=True, text=True, check=True).stdout
    return {n: (int(a, 16), int(s, 16)) for a, s, n in re.findall(r'(\w{8}) (\w{8}) \w (\S+)', t)}


def patched(elf, cfg):
    """The same machine code with this joint's limits in flash, as they would be set for a real robot."""
    d = bytearray(Path(elf).read_bytes()); a, n = symbols(elf)['sb_default']; ph, size, count = struct.unpack_from('<I', d, 28)[0], *struct.unpack_from('<HH', d, 42); assert n == ct.sizeof(cfg)
    for k in range(count):
        kind, off, va, _, filled = struct.unpack_from('<5I', d, ph + k * size)
        if kind == 1 and va <= a < va + filled: d[off + a - va:off + a - va + n] = bytes(cfg); return bytes(d)
    raise ValueError('limits not found')


def replay(tape, elf=None, mode=(), cfg=None):
    """tape: what Program(tape=[...]) kept. The state is compared from the first joint on; before that lies one address, 4 bytes there and 8 here."""
    elf = elf or build.main()[0]; at, _ = symbols(elf)['board']; size = board.lib().sbh_hashed()
    with tempfile.NamedTemporaryFile(dir=WORK, suffix='.tape') as f, tempfile.NamedTemporaryFile(dir=WORK, suffix='.elf') as e:
        e.write(patched(elf, cfg or board.config())); e.flush()
        f.write(struct.pack('<4I', len(tape), ct.sizeof(Raw), ct.sizeof(Out), ct.sizeof(Frame)) + b''.join(a + b + struct.pack('<I', h) for a, b, h in tape)); f.flush()
        r = sp.run([str(EXE), e.name, f.name, hex(at), '4', str(size), *map(str, mode)], capture_output=True, text=True)
    if r.returncode: raise RuntimeError(r.stderr[-800:])
    return json.loads(r.stdout)


def pieces(R):
    """One frame of 64 bytes that the program reads to its end, made of random pieces: a new try in every step for the longest step."""
    motif = []
    for _ in range(R.randrange(1, 4)):
        base, kind, n = R.choice([0x20, 0x20, 0x20, 0x10]), R.randrange(4), R.choice([1, 1, 1, 2, 3, 4, 8]); start = R.choice([0, 1, 7, 15, 32, 40, 47, 48, 300, 480]); long = n > 3 or R.random() < .3
        motif += [base | kind << 2 | (0 if long else n)] + ([n] if long else []) + ([start & 127 | 128, start >> 7] if start > 127 or R.random() < .3 else [start]) + ([R.choice([0, 0, 1, 255]) for _ in range(n * [1, 2, 4, 4][kind])] if base == 0x20 else [])
    d = []
    while len(d) + len(motif) <= 64: d += motif
    return bytes(d + [0x50] * (64 - len(d)))


def crowd(kind, steps=120, joints=4):
    """A made-up tape: four joints running and as many frames as a step will look at, 12 of 64 bytes. For the longest step and the deepest stack only. 'calm': the normal traffic goes on instead."""
    import math, random
    R = random.Random(kind); t = []; p = board.Program(board.config(joints=joints, settle=0), tape=t); B = {'answers': [0x2c, 4, 1] + [0] * 16, 'one register at a time': [0x21, 0, 10], 'padding': [0x50], 'full': [0x2f, 1] + [0] * 60, 'half words': [0x25, 1, 0, 0], 'words': [0x29, 1, 0, 0, 0, 0], 'orders': None, 'anything': None, 'calm': None}
    for k in range(700 + 400 + steps):
        r = board.Raw(); us = r.now_us = 1000 + 500 * k; r.branch = board.adc(37.8 if k > 420 else 0, 66.); r.amps = board.adc(165., 330.); r.v24, r.v12 = board.adc(24, 40), board.adc(12, 20); r.pins = 6 + 8 + (board.NO if 40 <= k < 300 else board.NC) + (k > 362); f = []
        for i in range(joints):
            j = r.j[i]; j.edge_new = 1; j.edge_us = us - 100; j.ang_new = k % 2; j.ang_period = 42500; j.ang_high = round((2000 + 16) * 42500 / 4119); j.brake = board.adc(.84, 6.6) if k > 1000 else 0; j.reset = board.adc(3.3 * .89, 6.6) if k > 420 else 0; j.logic = board.adc(3.3, 6.6) if k > 420 else 0
        if k == 360: f = [board.told(board.START)]
        if k > 700 and (k <= 1100 or kind == 'calm') and k % 2 == 0:
            import types
            for i in range(joints): q = (2000 / 4096) * math.tau; a = types.SimpleNamespace(pos_rad=q * p.cfg.ratio[i], vel_rad_s=0., torque_nm=0., iq_a=.1, bus_v=37.8, mode=10, fault=0, count=k); f += [board.order(p.cfg.drive_id[i], dict(pos_rad=q * p.cfg.ratio[i], vel_rad_s=0., ff_nm=0.)), board.answer(p.cfg.drive_id[i], a)]
            if k in (1012, 1040): f.append(board.told(board.OPEN | 15 if k == 1012 else board.ASK | 0x123456))
        if k > 1100 and kind != 'calm':
            made = pieces(R) if kind == 'random pieces' else None
            for q in range(12):
                b = B.get(kind); i = p.cfg.drive_id[q % joints]; d = made if made else bytes(R.randrange(256) for _ in range(64)) if kind == 'anything' else board.order(i, dict(pos_rad=1., vel_rad_s=0., ff_nm=0.))[1].ljust(64, b'\x50') if kind == 'orders' else bytes((b * 64)[:64]); f.append((0x8000 | i if kind == 'orders' else i << 8, d))
        r.n = min(len(f), 12); r.lost = max(0, len(f) - 12)
        for g, x in zip(r.f, f): g.id, g.us, g.len = x[0], us, len(x[1]); g.d[:len(x[1])] = x[1]
        p.step(r)
        if k == 1100: ran = [p.stage(i) for i in range(joints)]
    return t, p.cfg, ran


KINDS = ('answers', 'one register at a time', 'padding', 'full', 'half words', 'words', 'orders', 'anything', 'random pieces')
TAPES = {'healthy': 0, 'planned stop': 0, 'drive program stops': 2 ** 32 - 1_150_000, 'motor angle jumps': 0}      # clock at the start, us. The third goes round 3.7 ms before the stop
PARTS = WORK / 'emu-parts'; KEY = lambda elf, made: made['elf_sha256'] + '-' + hashlib.sha256(EXE.read_bytes()).hexdigest()[:12]


def part(name):
    """One recording or one kind of crowd, under a minute each. Kept with the hash of the machine code and of the emulator, so that no old part gets into the result."""
    from . import tapes
    elf, made = build.main(); t = []
    if name in TAPES: a, b = tapes.run(name, tape=t, clock0=TAPES[name]); r = dict(tape=name, clock_starts_at_us=TAPES[name], brake_ms=[round(1e3 * x, 1) for x, _, w in a.log if w != 'started'][:1], **replay(t, elf, cfg=b.p.cfg))
    elif name in KINDS: t, c, ran = crowd(name, 1500 if name == 'random pieces' else 120); r = dict(frames=name, joints_running=ran.count('run'), **replay(t, elf, cfg=c))
    elif name == 'hang': t, c, _ = crowd('answers', 20); r = dict(replay(t, elf, ('hang', 1090), cfg=c), hand_ms=41 * 4 / 32.)
    elif name == 'blank': t, c, _ = crowd('answers', 20); r = replay(t[:200], elf, ('blank',), cfg=c)
    elif name == 'dirty': t, c, _ = crowd('answers', 20); r = [replay(t, elf, ('dirty', k), cfg=c) for k in (1, 2, 3)]
    PARTS.mkdir(parents=True, exist_ok=True); (PARTS / f'{name}.json').write_text(json.dumps(dict(key=KEY(elf, made), row=r))); print(name, json.dumps(r)[:600]); return r


def main():
    elf, made = build.main(); r = dict(what='the compiled machine code of the stop board in the maker\'s processor model, against the same source compiled for this computer', label='our program executed; processor and its times: the maker\'s model (fitted by its maker to an STM32G474); peripherals: our model', build=made, program_sha256=board.source(), clock_hz=170_000_000)
    def got(n): x = json.loads((PARTS / f'{n}.json').read_text()); assert x['key'] == KEY(elf, made), f'{n} was run with other machine code'; return x['row']
    r['tapes'], r['longest'] = [got(n) for n in TAPES], [got(n) for n in KINDS]; r.update({n: got(n) for n in ('hang', 'blank', 'dirty')})
    r['worst_step_us'] = max(x['worst_cycles'] for x in r['tapes'] + r['longest']) / 170; r['stack_bytes'] = max(x['stack_bytes'] for x in r['tapes'] + r['longest'])
    (HERE / 'results/emulator.json').write_text(json.dumps(r, indent=1) + '\n'); return r


if __name__ == '__main__':
    a = sys.argv[1:]
    if a == ['prepare']: prepare()
    elif a[:1] == ['part']: part(a[1])
    else: main()
