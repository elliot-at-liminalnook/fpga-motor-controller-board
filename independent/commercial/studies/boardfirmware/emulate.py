"""Runs the board's machine code in the maker's processor model and compares it with the same source on this computer. SPDX-License-Identifier: MIT

    python3 -B -m independent.commercial.studies.boardfirmware.emulate prepare       (once, about a minute, no network)

Processor and its clock-by-clock times: moteus fw/emulator (Apache-2.0), used unchanged; the folder build/faultwire/emu only lends its Cargo files. Peripherals: emu/src/soc.rs, OUR MODEL."""
import ctypes as ct, json, os, re, shutil, struct, subprocess as sp, sys, tempfile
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


def crowd(kind, steps=120, joints=4):
    """A made-up tape: four joints running and as many frames as a step will look at, 12 of 64 bytes. For the longest step and the deepest stack only."""
    import math, random
    R = random.Random(kind); t = []; p = board.Program(board.config(joints=joints, settle=0), tape=t); B = {'answers': [0x2c, 4, 1] + [0] * 16, 'one register at a time': [0x21, 0, 10], 'padding': [0x50], 'full': [0x2f, 1] + [0] * 60, 'half words': [0x25, 1, 0, 0], 'words': [0x29, 1, 0, 0, 0, 0], 'orders': None, 'anything': None}
    for k in range(700 + 400 + steps):
        r = board.Raw(); us = r.now_us = 1000 + 500 * k; loop = not 40 <= k < 300; r.branch = board.adc(37.8 if k > 420 else 0, 66.); r.amps = board.adc(165., 330.); r.v24, r.v12 = board.adc(24, 40), board.adc(12, 20); r.pins = 6 + 8 * loop + (k > 362); f = []
        for i in range(joints):
            j = r.j[i]; j.edge_new = 1; j.edge_us = us - 100; j.ang_new = k % 2; j.ang_period = 42500; j.ang_high = round((2000 + 16) * 42500 / 4119); j.brake = board.adc(.84, 6.6) if k > 1000 else 0; j.reset = j.logic = board.adc(3.3, 6.6) if k > 420 else 0
        if k == 360: f = [board.told(board.START)]
        if 700 < k <= 1100 and k % 2 == 0:
            import types
            for i in range(joints): q = (2000 / 4096) * math.tau; a = types.SimpleNamespace(pos_rad=q * p.cfg.ratio[i], vel_rad_s=0., torque_nm=0., iq_a=.1, bus_v=37.8, mode=10, fault=0, count=k); f += [board.order(p.cfg.drive_id[i], dict(pos_rad=q * p.cfg.ratio[i], vel_rad_s=0., ff_nm=0.)), board.answer(p.cfg.drive_id[i], a)]
            if k == 1012: f.append(board.told(board.OPEN | 15))
        if k > 1100:
            for q in range(12):
                b = B[kind]; i = p.cfg.drive_id[q % joints]; d = bytes(R.randrange(256) for _ in range(64)) if kind == 'anything' else board.order(i, dict(pos_rad=1., vel_rad_s=0., ff_nm=0.))[1].ljust(64, b'\x50') if kind == 'orders' else bytes((b * 64)[:64]); f.append((0x8000 | i if kind == 'orders' else i << 8, d))
        r.n = min(len(f), 12); r.lost = max(0, len(f) - 12)
        for g, x in zip(r.f, f): g.id, g.us, g.len = x[0], us, len(x[1]); g.d[:len(x[1])] = x[1]
        p.step(r)
        if k == 1100: ran = [p.stage(i) for i in range(joints)]
    return t, p.cfg, ran


KINDS = ('answers', 'one register at a time', 'padding', 'full', 'half words', 'words', 'orders', 'anything')
def main():
    from . import tapes
    elf, made = build.main(); r = dict(what='the compiled machine code of the stop board in the maker\'s processor model, against the same source compiled for this computer', label='our program executed; processor and its times: the maker\'s model (fitted by its maker to an STM32G474); peripherals: our model', build=made, clock_hz=170_000_000, tapes=[], longest=[])
    for n, clock in (('healthy', 0), ('planned stop', 0), ('drive program stops', 2 ** 32 - 1_150_000), ('motor angle jumps', 0)):      # the third: the microsecond counter goes round 3.7 ms before the stop
        t = []; a, b = tapes.run(n, tape=t, clock0=clock); r['tapes'].append(dict(tape=n, clock_starts_at_us=clock, brake_ms=[round(1e3 * x, 1) for x, _, w in a.log if w != 'started'][:1], **replay(t, elf, cfg=b.p.cfg))); print(json.dumps(r['tapes'][-1])[:400], flush=True)
    for k in KINDS: t, c, ran = crowd(k); r['longest'].append(dict(frames=k, joints_running=ran.count('run'), **replay(t, elf, cfg=c))); print(json.dumps(r['longest'][-1])[:400], flush=True)
    t = crowd('answers', 20)[0]; r['hang'] = replay(t, elf, ('hang', 1090), cfg=crowd('answers', 20)[1]); r['hang']['hand_ms'] = 41 * 4 / 32.; r['blank'] = replay(t[:200], elf, ('blank',)); print(r['hang'], r['blank'])
    s = r['build']['stack_frames']; r['worst_step_us'] = max(x['worst_cycles'] for x in r['tapes'] + r['longest']) / 170; r['stack_bytes'] = max(x['stack_bytes'] for x in r['tapes'] + r['longest'])
    (HERE / 'results/emulator.json').write_text(json.dumps(r, indent=1) + '\n'); return r


if __name__ == '__main__': prepare() if sys.argv[1:] == ['prepare'] else main()
