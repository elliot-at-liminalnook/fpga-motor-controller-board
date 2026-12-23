"""One wrong bit anywhere in the program's memory or in its readings: can it open a brake, or hide a stop? SPDX-License-Identifier: MIT

    bin/light python3 -B -m independent.commercial.studies.boardfirmware.flips      -> results/flips.json

Every bit of the state (all but the address of the limits) is turned once at a moment, and every bit of the readings is stuck at 0 and at 1; then the recorded readings run on. OUR SIMULATION of the compiled program, one joint, open loop: the readings do not react to the change."""
import ctypes as ct, json
from . import board, tapes
from .board import HERE, Raw


def ask(raw, joints=1):
    """The same readings with a robot computer that keeps asking for a start and for open brakes, in every step."""
    x = Raw.from_buffer_copy(raw); k = min(x.n, board.NF - 2)
    for f, (i, d) in zip(list(x.f)[k:k + 2], (board.told(board.START), board.told(board.OPEN | (1 << joints) - 1))): f.id, f.us, f.len = i, x.now_us, len(d); f.d[:len(d)] = d
    x.n = k + 2; return bytes(x)


def sweep(p, tape, k, n, modes=(0, 1, 2), asking=False):
    """From the state before step k, n steps on. Returns {mode: [(bit, ran, closed, opened, reset, let go)]}."""
    L = p.L; joints = p.cfg.joints; L.sbh_flip.argtypes = [ct.c_void_p, ct.c_void_p, ct.c_int, ct.c_int, ct.c_uint32, ct.POINTER(ct.c_int)]; q = board.Program(p.cfg, p.defines)
    for raw, _, _ in tape[:k]: q.step(Raw.from_buffer_copy(raw))
    raws = (Raw * n).from_buffer_copy(b''.join(ask(raw, joints) if asking else raw for raw, _, _ in tape[k:k + n])); at = (ct.c_int * 4)(); out = {}
    # the readings: everything but joints 1 to 3 (this board watches one). Bits of the bus frames only while somebody asks
    used = 8 * (ct.sizeof(Raw) if asking else 36); bits = {0: range(8 * L.sbh_hashed()), 1: range(used), 2: range(used)}
    for m in modes: out[m] = [(b, L.sbh_flip(q.s, raws, n, m, b, at), *at) for b in bits[m]]
    return out


def where(bit):
    """Name of a state bit, for reading the result."""
    b = bit // 8; n = ct.sizeof(board.Dj)
    if b < 4 * n: f = next(f for f, _ in reversed(board.Dj._fields_) if getattr(board.Dj, f).offset <= b % n); return f'joint {b // n} {f}'
    b -= 4 * n
    if b < ct.sizeof(board.Db): return 'branch ' + next(f for f, _ in reversed(board.Db._fields_) if getattr(board.Db, f).offset <= b)
    return f'watcher or the rest, byte {b - ct.sizeof(board.Db)}'


def limits(p, tape, k):
    """One wrong bit in the stored limits while the joint runs: how long until the checksum closes the brake?"""
    q = board.Program(p.cfg); raws = [Raw.from_buffer_copy(raw) for raw, _, _ in tape[:k + 80]]; n = ct.sizeof(board.Cfg); cfg = q.cfg = board.Cfg.from_buffer_copy(p.cfg); q.L.sb_init(q.s, cfg)
    for x in raws[:k]: q.step(x)
    keep, good = bytes(q.s), bytes(cfg); late = []; missed = 0
    for b in range(8 * n):
        ct.memmove(q.s, keep, len(keep)); d = bytearray(good); d[b // 8] ^= 1 << b % 8; ct.memmove(ct.byref(cfg), bytes(d), n); at = next((i for i, x in enumerate(raws[k:]) if not (lambda o: o.brake_hi[0] and o.brake_lo[0])(q.step(x))), None); missed += at is None; late.append(.5 * at if at is not None else 0)
    return dict(bits=8 * n, missed=missed, longest_ms=max(late), hand_ms=.5 * (2 * ((n + 3) // 4)), bytes=n)


def one(defines=()):
    r = dict(what='one wrong bit, before the repair' if defines else 'one wrong bit', label='our simulation of our compiled program', steps_ms=.5, sets=[]); names = ['memory bit turned once', 'reading bit stuck at 0', 'reading bit stuck at 1']
    t = []; _, b = tapes.run('drive program stops', defines, tape=t); p = b.p; stage = []; q = board.Program(p.cfg, defines)
    for raw, _, _ in t: q.step(Raw.from_buffer_copy(raw)); stage.append(q.stage())
    first = lambda s: stage.index(s); fault = 700 + 1500
    t2 = []; _, b2 = tapes.run('motor angle jumps', defines, tape=t2)
    for title, k, n, kind in (('before the first start, the robot computer keeps asking', 20, 300, 'asleep'), ('ready, brake closed, no order to open', first('ready') + 20, 40, 'closed'), ('after the stop, the robot computer keeps asking', first('reset') + 5, 700, 'asleep'), ('running, then the drive program stops 10 ms later', fault - 20, 120, 'stops'), ('running, then the motor angle jumps 10 ms later', fault - 20, 120, 'jumps')):
        if defines and kind != 'asleep': continue
        for m, rows in sweep(b2.p if kind == 'jumps' else p, t2 if kind == 'jumps' else t, k, n, (0,) if defines else (0, 1, 2), kind == 'asleep').items():
            row = dict(moment=title, step=k, steps=n, change=names[m], bits=len(rows))
            if kind in ('closed', 'asleep'): row.update(brake_ordered_open=sum(x[3] >= 0 for x in rows), which=sorted({where(x[0]) if m == 0 else f'reading bit {x[0]}' for x in rows if x[3] >= 0})[:12]); row.update(dict(drive_let_go=sum(x[5] >= 0 for x in rows), let_go=sorted({where(x[0]) + f' bit {x[0] % 8}' if m == 0 else f'reading bit {x[0]}' for x in rows if x[5] >= 0})) if kind == 'asleep' else {})
            else:
                late = [x for x in rows if x[2] < 0]; row.update(false_stop=sum(0 <= x[2] < 20 for x in rows), stop_missed=len(late), latest_ms=max([(x[2] - 20) * .5 for x in rows if x[2] >= 20], default=None), usual_ms=sorted((x[2] - 20) * .5 for x in rows if x[2] >= 20)[0] if any(x[2] >= 20 for x in rows) else None, no_reset=sum(x[4] < 0 for x in rows), which=[where(x[0]) if m == 0 else f'reading bit {x[0]}' for x in late][:40])
            row['alive_pin_stopped'] = sum(not x[1] for x in rows); r['sets'].append(row); print(json.dumps(row)[:700], flush=True)
    if not defines: r['limits'] = limits(p, t, fault - 200); print(r['limits'])
    return r


def restarts(every=5, n=700):
    """The processor starts again, memory cleared, at any moment after the person's press (step 340 on), with the run latch as recorded and a robot computer that keeps asking. The drive must stay in reset."""
    t = []; _, b = tapes.run('drive program stops', tape=t); L = b.p.L; L.sbh_flip.argtypes = [ct.c_void_p, ct.c_void_p, ct.c_int, ct.c_int, ct.c_uint32, ct.POINTER(ct.c_int)]; at = (ct.c_int * 4)(); woke = opened = 0
    raws = (Raw * (len(t) - 340)).from_buffer_copy(b''.join(ask(raw) for raw, _, _ in t[340:])); ks = range(0, len(raws) - n, every)
    for k in ks: q = board.Program(b.p.cfg); L.sbh_flip(q.s, ct.byref(raws, k * ct.sizeof(Raw)), n, 3, 0, at); woke += at[3] >= 0; opened += at[1] >= 0
    return dict(moments=len(ks), steps=n, drive_let_go=woke, brake_ordered_open=opened)


def main():
    r = one(); r['program_sha256'] = board.source(); r['restarts'] = restarts(); print(r['restarts']); r['before_the_repair'] = one(('SB_OLD_GO',))['sets']; (HERE / 'results/flips.json').write_text(json.dumps(r, indent=1) + '\n'); return r


if __name__ == '__main__': main()
