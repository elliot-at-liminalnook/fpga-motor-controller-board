"""One wrong bit anywhere in the program's memory or in its readings: can it open a brake, or hide a stop? SPDX-License-Identifier: MIT

    bin/light python3 -B -m independent.commercial.studies.boardfirmware.flips      -> results/flips.json

Every bit of the state (all but the address of the limits) is turned once at a moment, and every bit of the readings is stuck at 0 and at 1; then the recorded readings run on. OUR SIMULATION of the compiled program, one joint, open loop: the readings do not react to the change."""
import ctypes as ct, json
from . import board, tapes
from .board import HERE, Raw


def sweep(p, tape, k, n, modes=(0, 1, 2)):
    """From the state before step k, n steps on. Returns {mode: [(bit, ran, closed, opened, reset)]}."""
    L = p.L; L.sbh_flip.argtypes = [ct.c_void_p, ct.c_void_p, ct.c_int, ct.c_int, ct.c_uint32, ct.POINTER(ct.c_int)]; q = board.Program(p.cfg)
    for raw, _, _ in tape[:k]: q.step(Raw.from_buffer_copy(raw))
    raws = (Raw * n).from_buffer_copy(b''.join(raw for raw, _, _ in tape[k:k + n])); at = (ct.c_int * 3)(); out = {}
    # the readings: everything but joints 1 to 3 (this board watches one) and the frames that are not there
    used = 8 * 36; bits = {0: range(8 * L.sbh_hashed()), 1: range(used), 2: range(used)}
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


def main():
    r = dict(what='one wrong bit', label='our simulation of our compiled program', steps_ms=.5, sets=[]); names = ['memory bit turned once', 'reading bit stuck at 0', 'reading bit stuck at 1']
    t = []; _, b = tapes.run('drive program stops', tape=t); p = b.p; stage = []; q = board.Program(p.cfg)
    for raw, _, _ in t: q.step(Raw.from_buffer_copy(raw)); stage.append(q.stage())
    first = lambda s: stage.index(s); fault = 700 + 1500
    for title, k, n, kind in (('before the first start', 20, 300, 'closed'), ('ready, brake closed, no order to open', first('ready') + 20, 40, 'closed'), ('after the stop, drive in reset', first('reset') + 5, 300, 'closed'), ('running, then the drive program stops 10 ms later', fault - 20, 120, 'stops')):
        for m, rows in sweep(p, t, k, n).items():
            row = dict(moment=title, step=k, steps=n, change=names[m], bits=len(rows))
            if kind == 'closed': row.update(brake_ordered_open=sum(o >= 0 for _, _, _, o, _ in rows), which=sorted({where(x[0]) if m == 0 else f'reading bit {x[0]}' for x in rows if x[3] >= 0})[:12])
            else:
                late = [x for x in rows if x[2] < 0]; row.update(false_stop=sum(0 <= x[2] < 20 for x in rows), stop_missed=len(late), latest_ms=max([(x[2] - 20) * .5 for x in rows if x[2] >= 20], default=None), usual_ms=sorted((x[2] - 20) * .5 for x in rows if x[2] >= 20)[0] if any(x[2] >= 20 for x in rows) else None, no_reset=sum(x[4] < 0 for x in rows), which=[where(x[0]) if m == 0 else f'reading bit {x[0]}' for x in late][:40])
            row['alive_pin_stopped'] = sum(not x[1] for x in rows); r['sets'].append(row); print(json.dumps(row)[:700], flush=True)
    r['limits'] = limits(p, t, fault - 200); print(r['limits']); (HERE / 'results/flips.json').write_text(json.dumps(r, indent=1) + '\n'); return r


if __name__ == '__main__': main()
