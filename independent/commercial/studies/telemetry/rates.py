"""How fast each drive can report over its bus or serial port.  python3 -B -m studies.telemetry.rates
Joins the emulator's drive limits (VENDOR CODE EXECUTED, results/rates.jsonl) to worst-case frame lengths (our calculation).
"""
import json, math
from pathlib import Path
from studies.fleet.frames import time_us, bits, dlc
HERE = Path(__file__).resolve().parent
MAKER = {1: 1600, 3: 1000, 4: 870}   # maker's published full command-and-reply rates, mjcanfd-usb: see studies/fleet/bus.py MEASURED
TURN = 100.                          # one exposed wait for the first reply, us: emulator median, c1


def rows(): return [json.loads(x) for x in (HERE / 'results/rates.jsonl').read_text().splitlines()]


def drive_limit(board, query):
    """Fastest tested query rate at which every query was answered and no more than 3 frames ever waited (the chip holds 3)."""
    r = [x for x in rows() if x['kind'] == 'poll' and x['board'] == board and x['query'] == query]; ok = 0
    for x in sorted(r, key=lambda x: x['hz']):
        if x['answered'] != x['sent'] or x['deepest_unread'] > 3: break
        ok = x['hz']
    return ok


def bus_limit(n, request, reply, shared):
    """Rounds per second if the wire is never idle except one turnaround. shared: one broadcast request serves all drives."""
    ask = time_us(request) * (1 if shared else n); return 1e6 / (ask + n * time_us(reply) + TURN)


def report():
    r = rows(); out = dict(label='vendor code in the emulator, plus our worst-case frame lengths; no hardware', drive_limit_hz={b: {q: drive_limit(b, q) for q in ('default', 'record', 'rich')} for b in ('c1', 'n1', 'x1')})
    fr = {k: round(time_us(k), 1) for k in (8, 16, 24, 32, 48, 64)}; out['frame_us'] = fr; t = []
    for name, req, rep, q in (('15 values, 64 B reply', 16, 64, 'rich'), ('8 values, 24 B reply', 8, 24, 'record')):
        for n in (1, 3, 4):
            for shared in (False, True):
                wire = bus_limit(n, req, rep, shared); hz = min(wire, out['drive_limit_hz']['c1'][q])
                t.append(dict(reply=name, drives=n, one_request_for_all=shared, wire_hz=round(wire), per_drive_hz=round(hz), with_20pct_spare_hz=round(.8 * hz), kB_s_per_drive=round(hz * rep / 1e3, 1)))
    # the control traffic itself: float command with the 64 byte report asked for in the same frame
    for name, rep, q in (('command (32 B) and 64 B report', 64, 'rich'), ('command (32 B) and 24 B report', 24, 'record')):
        for n in (1, 3, 4): w = bus_limit(n, 32, rep, False); hz = min(w, out['drive_limit_hz']['c1'][q]); t.append(dict(reply=name, drives=n, one_request_for_all=False, wire_hz=round(w), per_drive_hz=round(hz), with_20pct_spare_hz=round(.8 * hz), kB_s_per_drive=round(hz * rep / 1e3, 1)))
    out['can_fd'] = t; out['maker_published_hz'] = MAKER
    out['recorder_16B_2kHz'] = dict(bytes=200 * 16, frames=math.ceil(3200 / 59), ms_on_can_fd=round(math.ceil(3200 / 59) * (time_us(8) + time_us(64)) / 1e3, 1))
    out['stream'] = [x for x in r if x['kind'] in ('stream', 'get')]
    out['serial'] = [{k: v for k, v in x.items() if k != 'first'} for x in r if x['kind'] == 'uart']
    c = time_us(8, fd=False); out['vesc'] = dict(frame_us=round(c, 1), three_frames_hz={n: round(1e6 / (3 * n * c)) for n in (1, 3, 4)}, one_frame_hz={n: round(1e6 / (n * c)) for n in (1, 3, 4)}, default_hz=50, note='frame 1 speed, current, duty; 4 temperatures, supply current, position; 5 count, voltage. 1 Mbit/s; default is 500 kbit/s')
    c = time_us(8, fd=False, extended=False); out['odrive_056'] = dict(frame_us=round(c, 1), fastest_period_ms=1, three_messages_wire_hz={n: round(1e6 / (3 * n * c)) for n in (1, 3, 4)}, note='position and speed, current, supply; period is a whole number of milliseconds')
    return out


if __name__ == '__main__':
    d = report(); (HERE / 'results/rates.json').write_text(json.dumps(d, indent=1) + '\n')
    for k in ('drive_limit_hz', 'frame_us', 'recorder_16B_2kHz', 'vesc', 'odrive_056'): print(k, d[k])
    for x in d['can_fd']: print(x)
