"""One wrong bit anywhere in the program's memory or in its readings: can it open a brake, or hide a stop? SPDX-License-Identifier: MIT

    bin/light python3 -B -m independent.commercial.studies.boardfirmware.flips      -> results/flips.json

Every bit of the state (all but the address of the limits) is turned once at a moment, and every bit of the readings is stuck at 0 and at 1; then the recorded readings run on. OUR SIMULATION of the compiled program, one joint, open loop: the readings do not react to the change."""
import ctypes as ct, json
from . import board, tapes
from .board import HERE, Raw


def ask(raw, joints=1):
    """The same readings with a robot computer that keeps asking for a start and for open brakes, in every step. The branch has its voltage and the run latch is set, so that nothing but the program stands in the way: a recording shows a branch that went dead after the stop."""
    x = Raw.from_buffer_copy(raw); x.branch = board.adc(37.8, 66.); x.pins |= board.RUN; k = min(x.n, board.NF - 2)
    for f, (i, d) in zip(list(x.f)[k:k + 2], (board.told(board.START), board.told(board.OPEN | (1 << joints) - 1))): f.id, f.us, f.len = i, x.now_us, len(d); f.d[:len(d)] = d
    x.n = k + 2; return bytes(x)


def tick(raw, n):
    """A new step counter in each drive's answer. Without it the board takes them for the same answer, sent again."""
    for f in raw.f[:raw.n]:
        if f.id >> 8 & 127 and not f.id & 127 and f.len > 4: f.d[f.len - 4:f.len] = list((n & 0xffffffff).to_bytes(4, 'little'))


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


def safe(o, i): return not (o.brake_hi[i] and o.brake_lo[i]), bool(o.reset[i] or not o.permit[i] or not o.stop_ok[i])      # brake closed, drive told to let go


def limits(defines=()):
    """One wrong bit in the stored limits while FOUR joints run and everything else is healthy: how long until every brake is closed, and until every drive is told to let go? The first version asked only for the brake, and only with one joint."""
    from .emulate import crowd
    t, cfg0, _ = crowd('calm', 200); k = 1100; raws = [Raw.from_buffer_copy(raw) for raw, _, _ in t]; n = ct.sizeof(board.Cfg); cfg = board.Cfg.from_buffer_copy(cfg0); q = board.Program(cfg, defines)
    for x in raws[:k]: q.step(x)
    keep, good = bytes(q.s), bytes(cfg); late = [[], []]; missed = [0, 0]; bits = []
    for b in range(8 * n):
        ct.memmove(q.s, keep, len(keep)); d = bytearray(good); d[b // 8] ^= 1 << b % 8; ct.memmove(ct.byref(cfg), bytes(d), n); at = [None, None]
        for i, x in enumerate(raws[k:]):
            o = q.step(x); s = [safe(o, v) for v in range(4)]
            for m in (0, 1):
                if not all(y[m] for y in s): at[m] = None                       # it must also stay so
                elif at[m] is None: at[m] = i
        for m in (0, 1): missed[m] += at[m] is None; late[m].append(.5 * (at[m] or 0))
        if None in at: bits.append(f'{next(f for f, _ in reversed(board.Cfg._fields_) if getattr(board.Cfg, f).offset <= b // 8)} bit {b - 8 * next(getattr(board.Cfg, f).offset for f, _ in reversed(board.Cfg._fields_) if getattr(board.Cfg, f).offset <= b // 8)}')
    hand = .5 * (2 * ((n + 3) // 4)); return dict(bits=8 * n, joints=4, brake_missed=missed[0], drive_missed=missed[1], which=bits[:12], brake_closed_ms=max(late[0]), hand_ms=hand, drive_let_go_ms=max(late[1]), hand_let_go_ms=hand + 45.5, bytes=n)


def loose(defines=(), joints=4, length=5000):
    """A planned stop, then ONE wire on the readback pins or the start button gives way and comes back, once, for 1 ms to 2 s, while the robot computer asks for a start in every step. The run latch follows the program and the loop as the chip would. Nobody is at the button, so no drive may wake.
    `late`: the same at power-up, where one supply comes later than the processor."""
    from .emulate import crowd
    t, cfg, _ = crowd('calm', 8); base = 1106; good = [Raw.from_buffer_copy(flips) for flips in (ask(t[base][0], joints), ask(t[base + 1][0], joints))]; stop = Raw.from_buffer_copy(t[base][0]); i, d = board.told(board.STOP); stop.n = 1; stop.f[0].id, stop.f[0].len = i, 8; stop.f[0].d[:8] = d
    names = {1: 'run latch', 2: 'first delay', 4: 'second delay', 8: 'stop button loop', 16: 'clamp gate', board.NO: 'start button, pressed contact', board.NC: 'start button, released contact', board.NO | board.NC: 'start button, common wire'}; rows = []
    def go(pins_at, power=True):
        p = board.Program(cfg, defines); latch = power; woke = opened = None
        if power:
            for raw, _, _ in t[:base]: p.step(Raw.from_buffer_copy(raw))
            p.step(stop)
        for k in range(length):
            x = good[k % 2]; x.now_us = 1000 + 500 * (base + 1 + k)
            for q in x.j: q.edge_us = x.now_us - 100
            tick(x, base + 1 + k)
            pins = pins_at(k, 6 | 8 | board.NC); latch = (latch or bool(p.out.start)) and bool(pins & 8); x.pins = pins & 254 | (0 if pins & 256 else 1 if pins & 512 else latch); o = p.step(x)
            if k > 300 or not power:
                if woke is None and any(not o.reset[v] and o.stop_ok[v] for v in range(joints)): woke = .5 * k
                if opened is None and any(o.brake_hi[v] and o.brake_lo[v] for v in range(joints)): opened = .5 * k
        return woke, opened
    for bit, name in names.items():
        for ms in (1, 20, 50, 90, 105, 150, 500, 2000):
            for level in (0, 1):
                f = lambda k, pins: ((pins & ~bit if level == 0 else pins | bit) | (256 << level if bit == 1 else 0)) if 400 <= k < 400 + 2 * ms else pins
                w, o = go(f); rows.append(dict(wire=name, level=level, ms=ms, drive_woke=w is not None, brake_opened=o is not None))
    late = [dict(supply=n, ms=ms, drive_woke=(r := go(lambda k, pins: pins & ~b if k < 2 * ms else pins, False))[0] is not None, brake_opened=r[1] is not None) for n, b in (('stop button loop', 8), ('start button', board.NC), ('both', 8 | board.NC)) for ms in (5, 50, 115, 500)]
    press = go(lambda k, pins: pins & ~board.NC | board.NO if 400 <= k < 800 else pins)                                       # a real press must work, else "never starts" would pass
    return dict(tried=len(rows), woke=[f'{x["wire"]} at {x["level"]} for {x["ms"]} ms' for x in rows if x['drive_woke']], opened=sum(x['brake_opened'] for x in rows), late=len(late), late_woke=[f'{x["supply"]} {x["ms"]} ms late' for x in late if x['drive_woke']], a_real_press_starts=press[0] is not None and press[1] is not None)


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
    if not defines: r['limits'] = limits(); print(r['limits'])
    return r


def restarts(every=5, n=700):
    """The processor starts again, memory cleared, at any moment after the person's press (step 340 on), with the run latch as recorded and a robot computer that keeps asking. The drive must stay in reset."""
    t = []; _, b = tapes.run('drive program stops', tape=t); L = b.p.L; L.sbh_flip.argtypes = [ct.c_void_p, ct.c_void_p, ct.c_int, ct.c_int, ct.c_uint32, ct.POINTER(ct.c_int)]; at = (ct.c_int * 4)(); woke = opened = 0
    raws = (Raw * (len(t) - 340)).from_buffer_copy(b''.join(ask(raw) for raw, _, _ in t[340:])); ks = range(0, len(raws) - n, every)
    for k in ks: q = board.Program(b.p.cfg); L.sbh_flip(q.s, ct.byref(raws, k * ct.sizeof(Raw)), n, 3, 0, at); woke += at[3] >= 0; opened += at[1] >= 0
    return dict(moments=len(ks), steps=n, drive_let_go=woke, brake_ordered_open=opened)


def main():
    r = one(); r['program_sha256'] = board.source(); r['restarts'] = restarts(); print(r['restarts']); r['before_the_repair'] = one(('SB_OLD_GO',))['sets']; r['loose'] = loose(); r['loose_before_the_repair'] = loose(('SB_OLD_LOOP',)); r['limits_before_the_repair'] = limits(('SB_OLD_COUNT',)); [print(k, r[k]) for k in ('loose', 'loose_before_the_repair', 'limits_before_the_repair')]; (HERE / 'results/flips.json').write_text(json.dumps(r, indent=1) + '\n'); return r


if __name__ == '__main__': main()
