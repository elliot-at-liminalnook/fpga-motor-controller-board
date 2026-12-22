"""How much current each open moteus board holds at a standstill, and for a 200 ms burst, before it cuts itself back. SPDX-License-Identifier: Apache-2.0

    bin/light python3 -B -m studies.package.heat BOARD        (from independent/commercial, 20 to 60 s each) -> heat.json
    boards: c1 r4 r5 n1 x1 and x1real

VENDOR CODE EXECUTED: the junction estimator. DOCUMENTED BY VENDOR: heat table, cooling table, limits. OUR SIMULATION: the closed loop.
One temperature sensor reading is assumed for the whole board, as the project does. studies/thermal showed that this cuts too early on the x1,
so `x1real` uses that study's board model instead, with its expected and its pessimistic heat. No such model exists for the arm drives.
"""
import ctypes as ct, functools, json, math, re, subprocess as sp, sys, time
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent; TOP = HERE.parents[1]; OUT = TOP / 'build/package'; FW = TOP / 'vendor/moteus/fw'
FAMILY = {'r4': 0, 'n1': 1, 'c1': 2, 'x1': 3, 'r5': 4}
PATH_OHM = {'c1': .365, 'r4': .052, 'r5': .052, 'n1': .052, 'x1': .032}     # winding + switch, only sets the duty at a standstill
VOLTS = tuple(round(4.2 * n, 1) for n in range(6, 13)); AIR = 40.
# largest current, current at the end of derating, sensor fault and band, junction fault: bldc_servo_structs.h:539-559 and :673-686
LIMITS = {'r4': (100, -20, 75, 25, 165), 'n1': (100, -20, 75, 25, 165), 'c1': (20, -3, 75, 25, 165), 'x1': (120, -20, 105, 15, 140), 'r5': (100, -20, 85, 15, 165)}
JS = {'c1': 'MoteusC1', 'r4': 'MoteusR4', 'r5': 'MoteusR5', 'n1': 'MoteusN1', 'x1': 'MoteusX1'}


@functools.lru_cache
def tables(board):
    """Heat table, cooling table, power limits and gate currents from the maker's calculator (docs/mpat.html)."""
    t = (TOP / 'vendor/moteus/docs/mpat.html').read_text(); t = t[t.index(f'class {JS[board]} extends'):]; t = t[:t.index('\nclass ')] if '\nclass ' in t else t
    t = re.sub(r'//.*', '', t); num = lambda s: json.loads(re.sub(r'(?<!\d)\.(?=\d)', '0.', re.sub(r',\s*]', ']', s)))
    grid = {k: num(re.search(rf"'{k}'\s*:\s*(\[.*?\])\s*,\s*(?:'|\}})", t, re.S).group(1)) for k in ('voltages', 'pwms', 'k0', 'k1', 'k2')}
    cool = {m[0]: (float(m[1]), float(m[2])) for m in re.findall(r"'(none|fan_5v|fan_12v|heatspreader|4030sink|max)'\s*:\s*\{R:\s*([\d.]+),\s*C:\s*([\d.]+)", t)}
    one = lambda k: float(re.search(rf'\b{k}:\s*([\d.]+)', t).group(1))
    return dict(grid=grid, cool=cool, power=[one(k) for k in ('P_l_W', 'V_l', 'P_h_W', 'V_h')], pwm=one('defaultPwm'), gate=[one(k) for k in ('hs_source_A', 'hs_sink_A', 'ls_source_A', 'ls_sink_A')], shunt=one('shunt_ohm'), v=one('maxVoltage'))


def table_W(board, V, hz, amps):
    """Board heat with the motor turning, from the maker's table. Straight lines between its voltages and switching rates."""
    g = tables(board)['grid']; at = lambda k: float(np.interp(hz, g['pwms'], [np.interp(V, g['voltages'], row) for row in g[k]]))
    return max(0., at('k0') + at('k1') * amps + at('k2') * amps * amps)


def params():
    """Copy each board's constants out of the firmware source as C++. Nothing is typed by hand."""
    t = (FW / 'moteus_hw.cc').read_text(); parts = {}
    at = {0: t.index('// moteus-r4\n'), 1: t.index('// moteus-n1\n'), 2: t.index('// moteus-c1\n'), 3: t.index('// moteus-x1\n'), 4: t.index('// moteus-r5\n')}
    for f, i in at.items():
        end = min([j for j in at.values() if j > i] + [len(t)]); s = re.findall(r'result\.fet_thermal\.(\w+)\s*=\s*([^;]+);', t[i:end]); board = next(k for k, v in FAMILY.items() if v == f)
        a = LIMITS[board]; T = tables(board); w = [f'q.{k} = {re.sub(chr(10), " ", v)};' for k, v in s]
        w += ['b.imax = %g; b.iend = %g; b.board_fault = %g; b.board_band = %g; b.fet_fault = %g;' % a, 'b.hs_src = %g; b.hs_snk = %g; b.ls_src = %g; b.ls_snk = %g;' % tuple(T['gate']), f"b.shunt = {T['shunt']};"]
        parts[f] = f'  if (family == {f}) {{ ' + ' '.join(w) + ' }'
    return '\n'.join(parts.values()) + '\n'


@functools.lru_cache
def lib():
    OUT.mkdir(parents=True, exist_ok=True); inc = OUT / 'params.inc'; so = OUT / 'heat.so'; new = params()
    if not so.exists() or not inc.exists() or inc.read_text() != new or so.stat().st_mtime < (HERE / 'heat.cpp').stat().st_mtime:
        inc.write_text(new); sp.run(['g++', '-std=c++20', '-O2', '-shared', '-fPIC', f'-I{OUT}', f'-I{TOP}/vendor/moteus', f'-I{TOP}/vendor/mjlib', str(HERE / 'heat.cpp'), '-o', str(so)], check=True)
    f = ct.CDLL(str(so)).run; f.argtypes = [ct.c_int] + [ct.c_double] * 10 + [ct.POINTER(ct.c_double)]; return f


def stand(board, V, hz, cool, hold, peak, seconds=.2, air=AIR, angles=12):
    """Worst angle: (allowed / asked while holding, the same through the burst, hottest junction estimate)."""
    R, C = tables(board)['cool'][cool]; t = [air + R * table_W(board, V, hz, a) for a in (hold, peak)]; worst = [9., 9., 0.]
    for k in range(angles):
        o = (ct.c_double * 3)()
        if lib()(FAMILY[board], V, hz, PATH_OHM[board], 2 * math.pi * k / angles, hold, peak, t[0], t[1], R * C, seconds, o): raise ValueError(board)
        worst = [min(worst[0], o[0]), min(worst[1], o[1]), max(worst[2], o[2])]
    return worst


def capacity(board, V, hz, cool, ratio, seconds=.2, **kw):
    """Largest standing current h, for ever, that still allows ratio x h for 200 ms afterwards, all delivered in full."""
    lo, hi = .2, LIMITS[board][0] / ratio
    ok = lambda h: min(stand(board, V, hz, cool, h, ratio * h, seconds, **kw)[:2]) >= 1.
    if not ok(lo): return 0.
    for _ in range(8): m = (lo + hi) / 2; lo, hi = (m, hi) if ok(m) else (lo, m)
    return lo


COOLING = {'c1': ('none', 'heatspreader'), 'r4': ('heatspreader', 'fan_5v'), 'r5': ('heatspreader', 'fan_5v'), 'n1': ('heatspreader', 'fan_5v'), 'x1': ('heatspreader', 'fan_12v')}
RATES = {'c1': (30000,), 'r4': (15000, 30000), 'r5': (20000,), 'n1': (20000,), 'x1': (15000, 20000)}
RATIO = {'finger': 2.5, 'arm': 3., 'heavy': 2.}        # peak need over standing need, from the project's example joints


def study(board):
    out = {}
    if board == 'x1real':
        from studies.thermal import conduct, drive
        z = np.load(TOP / 'studies/thermal/fan_model.npz'); fan = drive.Case('fan', model=conduct.Small(z['A'], z['B'], z['L'])); ang = np.arange(12) * math.pi / 6
        for plant, kw, hz in ((p, k, f) for f in RATES['x1'] for p, k in (('expected', {}), ('pessimistic', dict(scale=1.42, extra_jc=1.2)))):
            c = fan.like(**kw)
            for V in VOLTS:
                for r in (2., 3.):
                    ok = lambda h: min(c.allowed(V, hz, h, t)[0] for t in ang) >= h and min(c.pulse(V, hz, h, r * h, .2, t)[-1, 1] for t in ang) >= r * h * .999
                    lo, hi = 5., 120. / r
                    for _ in range(7): m = (lo + hi) / 2; lo, hi = (m, hi) if ok(m) else (lo, m)
                    out[f'x1 {plant} | fan_12v | {hz} | {V} | {r:g}'] = round(lo, 2)
        return out
    vmax = tables(board)['v']
    for hz in RATES[board]:
        for cool in COOLING[board]:
            for V in VOLTS:
                if V > vmax: continue
                for r in {'c1': (2.5,), 'x1': (2., 3.)}.get(board, (2., 3.)): out[f'{board} | {cool} | {hz} | {V} | {r:g}'] = round(capacity(board, V, hz, cool, r), 2)
    return out


if __name__ == '__main__':
    t = time.time(); f = HERE / 'heat.json'; got = {b: study(b) for b in sys.argv[1:]}
    import fcntl
    with open(OUT / 'lock' if OUT.exists() else '/dev/null', 'w') as l:
        fcntl.flock(l, fcntl.LOCK_EX); d = json.loads(f.read_text()) if f.exists() else {'label': 'amperes peak phase, standing still at the worst of 12 angles, 40 C air, then ratio x that for 200 ms. Vendor estimator executed; loop and board are our simulation', 'rows': {}}
        for g in got.values(): d['rows'].update(g)
        f.write_text(json.dumps(d, indent=1) + '\n')
    for g in got.values(): print(*g.items(), sep='\n')
    print(f'{time.time() - t:.0f} s')
