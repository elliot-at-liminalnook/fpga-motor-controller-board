"""The three new circuits of the stop board in ngspice, each beside a hand calculation. SPDX-License-Identifier: MIT

    bin/light python3 -B -m studies.stopspec.circuits      (from independent/commercial, about 20 s, writes circuits.json)

1. Reset lead: transistor on the stop board, two wires, the 0.1 uF capacitor and pull-up already inside the drive.
2. Health wire receiver: what a motor lead does to it when the wire is broken, and what is left of a healthy pulse.
3. Brake coil: how much longer the brake takes to close with a diode, a 36 V clamp or the chosen clamp.
4. The two chained delays, with loose and tight parts.
OUR SIMULATION. Nothing was measured. Pages of every data sheet are in parts.tsv. Cable, coupling and coil inductance are ESTIMATES.
"""
import json, math, re, subprocess, tempfile
from pathlib import Path
HERE = Path(__file__).resolve().parent


def spice(deck, names):
    with tempfile.TemporaryDirectory() as d:
        p = Path(d) / 'a.cir'; p.write_text(deck); r = subprocess.run(['ngspice', '-b', str(p)], capture_output=True, text=True, cwd=d, timeout=100)
    out = {}
    for n in names:
        h = re.findall(rf'^{n}\s*=\s*([-+0-9.eE]+)', r.stdout, re.M | re.I); out[n] = float(h[-1]) if h else None
    if all(v is None for v in out.values()): raise RuntimeError(r.stdout[-1500:] + r.stderr[-1500:])
    return out


# ---------------- 1. reset lead ----------------
# BSS138, onsemi p. 2: threshold 0.8 to 1.5 V, gain at 0.22 A 0.12 S least, 0.5 typical. Square law: K = gain^2 / (2 x 0.22 A)
WEAK, TYP = dict(vto=1.5, k=.12 ** 2 / .44), dict(vto=1.3, k=.5 ** 2 / .44)
CASES = {'typical': dict(fet=TYP, vdd=3.3, c=1e-7, rpu=40e3, rs=100., filt=200e-9), 'slow parts': dict(fet=WEAK, vdd=3.6, c=1.2e-7, rpu=25e3, rs=101., filt=350e-9)}
R_GATE, C_GATE, R_DOWN = 10e3, 1e-9, 330e3


def reset(p, shift=0., default_path=False):
    """Fall of the drive's reset pin. shift: board ground above the drive's ground, volts. default_path: Q2 lets go and the drive's own 3.3 V turns Q1 on."""
    f, v = p['fet'], p['vdd']
    gate = f'Rg v3 g {R_GATE}\nCg g gb {C_GATE}\nSq2 g gb off 0 sw\nVoff off 0 PULSE(1 0 10u 10n 10n 1 2)' if default_path else f'Vg ga gb PULSE(0 {v} 10u 10n 10n 1 2)\nRg ga g 100\nCg g gb {C_GATE}'
    lim = .3 * v
    d = f"""reset lead
Vdd v3 0 {v}
Vgnd gb 0 {shift}
Rpu v3 n {p['rpu']}
Cn n 0 {p['c']} IC={v * R_DOWN / (R_DOWN + p['rpu'])}
Lw n w 2u
Rw w b {p['rs']}
Rdn b gb {R_DOWN}
{gate}
M1 b g gb gb m
.model m NMOS(level=1 vto={f['vto']} kp={f['k']} lambda=0.01)
.model sw SW(vt=.5 vh=.1 ron=5 roff=1g)
.tran 20n 400u 0 50n uic
.meas tran t WHEN v(n)={lim} FALL=1
.meas tran low FIND v(n) AT=390u
.end
"""
    m = spice(d, ['t', 'low']); v0 = v * R_DOWN / (R_DOWN + p['rpu'])
    rds = 1 / (f['k'] * (v - shift * default_path - f['vto'])); final = shift + v * (p['rs'] + rds) / p['rpu']
    t = (p['rs'] + rds) * p['c'] * math.log((v0 - final) / (lim - final)) if final < lim else None
    if default_path and t: t += R_GATE * C_GATE * math.log((v - shift) / (v - shift - f['vto']))
    s = None if m['t'] is None else m['t'] - 10e-6
    return dict(hand_us=None if t is None else 1e6 * (t + p['filt']), sim_us=None if s is None else 1e6 * (s + p['filt']), hand_low_V=final, sim_low_V=m['low'], counts_as_low_below_V=lim)


def readback():
    """Ratio of the lead's voltage to the drive's 3.3 V: pull-up 25 to 55 kohm (DS12288 p. 133), our 330 kohm 1%."""
    r = lambda pu, rd: rd / (rd + pu)
    return dict(lowest=r(55e3, .99 * R_DOWN), highest=r(25e3, 1.01 * R_DOWN), broken_wire=0., touching_3V3=1., pin_still_high_V=3. * r(55e3, .99 * R_DOWN), counts_as_high_above_V=.7 * 3.)


def largest_shift(p):
    """How far the board's ground may sit above the drive's before the pin no longer reads low. Bisection on the simulated circuit."""
    lo, hi = 0., 2.
    for _ in range(9):
        m = (lo + hi) / 2; lo, hi = (m, hi) if reset(p, m)['sim_low_V'] < .3 * p['vdd'] else (lo, m)
    return dict(sim_V=lo, hand_V=.3 * p['vdd'] - p['vdd'] * p['rs'] / p['rpu'])


# ---------------- 2. health wire ----------------
CC, CG, EDGE, VBUS = 100e-12, 100e-12, 20e-9, 37.8              # ESTIMATES: 50 pF per metre to the motor leads and to ground, 2 m; edge time
RPD, RF, CF = 1e3, 10e3, 2.2e-9                                     # ours. SN74LVC1G17 at 3 V: rises at 1.48 to 1.92 V, falls at 0.89 to 1.20 V (p. 6)
VT = (1.48, 1.20)


def coupled(rpd=RPD, rf=RF, cf=CF, leads=1, cc=None):
    cc = cc or CC
    d = f"""broken health wire beside {leads} motor lead(s) switching together
Vm m 0 PULSE(0 {VBUS} 5u {EDGE} {EDGE} 25u 50u)
Cc m w {cc * leads}
Cw w 0 {CG}
Rpd w 0 {rpd}
Rf w f {rf}
Cf f 0 {cf}
.tran 5n 400u 0 5n
.meas tran up MAX v(f)
.meas tran wire MAX v(w)
.end
"""
    m = spice(d, ['up', 'wire']); v0 = VBUS * cc * leads / (cc * leads + CG); x = rf * cf / (rpd * (cc * leads + CG))      # the edge is quicker than the wire can drain
    return dict(hand_V=v0 * x ** (-x / (x - 1)), sim_V=m['up'], wire_V=m['wire'], counted_as_pulse=m['up'] > VT[0])


def coupling_limit(leads=3, cf=CF):
    """Cable capacitance per metre at which a broken wire's noise first counts as a pulse. Bisection on the simulated circuit, 2 m of cable. Our 50 pF per metre is a guess, so this is the number to compare a real cable with."""
    lo, hi = 10e-12, 2e-9
    for _ in range(11): m = (lo * hi) ** .5; lo, hi = (lo, m) if coupled(cf=cf, leads=leads, cc=2 * m)['counted_as_pulse'] else (m, hi)
    return dict(sim_pF_per_m=1e12 * lo)


def healthy_pulse(half=33.3e-6, cf=CF):
    d = f"""healthy pulse
Vp p 0 PULSE(0 3.0 5u 10n 10n {half} {2 * half})
Rp p w 125
Cw w 0 {CC + CG}
Rpd w 0 {RPD}
Rf w f {RF}
Cf f 0 {cf}
.tran 20n 1m 0 50n
.meas tran hi MAX v(f) from=0.5m to=1m
.meas tran lo MIN v(f) from=0.5m to=1m
.end
"""
    m = spice(d, ['hi', 'lo']); top = 3. * RPD / (RPD + 125); x = math.exp(-half / (RF * cf))
    return dict(half_period_us=half * 1e6, hand_high_V=top / (1 + x), sim_high_V=m['hi'], hand_low_V=top * x / (1 + x), sim_low_V=m['lo'], must_exceed_V=1.92, must_fall_below_V=.89)


# ---------------- 3. brake coil ----------------
# mayr B.8981.EN: p. 15 power at 24 V and at the 8 V that keeps it open; p. 18 time to 90% torque and response delay, switched on the DC side
# (up to 1200 V across the coil) and on the AC side (current dies through a diode). The difference tells how slowly the coil lets go.
MAYR = {50: dict(hold_W=3.2, t90=15., t90_diode=65., fast=10., diode=50.), 80: dict(hold_W=6.7, t90=20., t90_diode=90., fast=15., diode=60.)}
VD, DROP = .8, (.3, .5, .7)                                      # diode volts; ASSUMED share of the holding current at which the brake lets go
CLAMPS = {'diode only': VD, '36 V clamp': 36., 'SMCJ58A clamp': 68., '1200 V, as mayr measures': 1200.}


def coil(size, drop):
    m = MAYR[size]; r = 64. / m['hold_W']; i = 8. / r; extra = (m['diode'] - m['fast']) * 1e-3
    tau = extra / math.log((i * r + VD) / (drop * i * r + VD))
    more = (m['t90_diode'] - m['t90']) * 1e-3                                         # the current has to fall further before 90% torque is there. How far follows from the maker's second pair of times
    return dict(r=r, i=i, l=r * tau, level=((i * r + VD) * math.exp(-more / tau) - VD) / (i * r))


def let_go(size, drop, volts, start=8.):
    """Extra time to 90% torque: from switch-off until the current reaches the level that goes with it. start: volts that were across the coil (8 holding, 24 while opening)."""
    c = coil(size, drop); i0, i1 = start / c['r'], c['level'] * c['i']; hand = c['l'] / c['r'] * math.log((i0 * c['r'] + volts) / (i1 * c['r'] + volts))
    d = f"""brake coil
L1 a b {c['l']} IC={i0}
R1 b 0 {c['r']}
Bz a 0 I = -1 * max(0, -v(a) - {volts}) * 100
.tran 10u 400m 0 20u uic
.meas tran t WHEN i(L1)={i1} FALL=1
.meas tran e INTEG v(p) from=0 to=400m
Bp p 0 V = -v(a)*i(L1)
.end
"""
    m = spice(d, ['t', 'e'])
    return dict(hand_ms=1e3 * hand, sim_ms=1e3 * m['t'], clamp_J=m['e'], coil_H=c['l'])


def brakes():
    out = {}
    for s in MAYR:
        for name, v in CLAMPS.items():
            runs = [let_go(s, d, v) for d in DROP]; opening = [let_go(s, d, v, 24.) for d in DROP]; base = MAYR[s]['t90']
            add = [r['sim_ms'] for r in runs]; add24 = [r['sim_ms'] for r in opening]
            out[f'size {s}, {name}'] = dict(added_ms=[min(add), max(add)], grips_ms=[base + min(add), 1.2 * (base + max(add))], grips_if_stopped_while_opening_ms=[base + min(add24), 1.2 * (base + max(add24))],
                                            clamp_J=max(r['clamp_J'] for r in runs), clamp_J_while_opening=max(r['clamp_J'] for r in opening), worst_hand_error=max(abs(r['sim_ms'] / r['hand_ms'] - 1) for r in runs + opening))
    for name, start, plus in (('plus switch stuck on at 24 V', 24., 24.), ('battery on the plus wire', 37.8, 37.8)):          # D6 runs from the minus wire to ground, so a live plus wire takes its volts away from the clamp
        r = [let_go(80, d, 68. - plus, start) for d in DROP]; out[f'size 80, {name}, current fully risen'] = dict(grips_ms=[20. + min(x['sim_ms'] for x in r), 1.2 * (20. + max(x['sim_ms'] for x in r))], worst_hand_error=max(abs(x['sim_ms'] / x['hand_ms'] - 1) for x in r))
    return out


# ---------------- 4. chained delays ----------------
VT_FALL = (.89 / 3, 1.20 / 3)                                    # share of the supply, SN74LVC1G17 p. 6 at 3 V. We run it at 3.3 V
RC1, RC2, SPREAD = 45e-3, 4.3e-3, .11                         # 1% resistor and 10% capacitor


def chain(rc1, th1, rc2, th2):
    d = f"""two delays, the second starts when the first ends
Vrun run 0 PULSE(3.3 0 1m 1u 1u 1 2)
D1 run a d
R1 a 0 100k
C1 a 0 {rc1 / 1e5} IC=3.2
Bq q 0 V = v(a) > {th1 * 3.3} ? 3.3 : 0
Rq q q1 100
Cq q1 0 1n IC=3.3
D2 q1 b d
R2 b 0 100k
C2 b 0 {rc2 / 1e5} IC=3.2
.model d D(is=1e-6 n=1 rs=1)
.tran 10u 100m 0 20u uic
.meas tran t1 WHEN v(a)={th1 * 3.3} FALL=1
.meas tran t2 WHEN v(b)={th2 * 3.3} FALL=1
.end
"""
    m = spice(d, ['t1', 't2']); v0 = 3.2
    return dict(first_ms=1e3 * m['t1'] - 1, gap_ms=1e3 * (m['t2'] - m['t1']), hand_first_ms=1e3 * rc1 * math.log(v0 / (th1 * 3.3)), hand_gap_ms=1e3 * rc2 * math.log(v0 / (th2 * 3.3)))


def delays():
    lo, hi = 1 - SPREAD, 1 + SPREAD
    return {'shortest': chain(RC1 * lo, VT_FALL[1], RC2 * lo, VT_FALL[1]), 'longest': chain(RC1 * hi, VT_FALL[0], RC2 * hi, VT_FALL[0]), 'long first, short second': chain(RC1 * hi, VT_FALL[0], RC2 * lo, VT_FALL[1])}


def rounded(x):
    if isinstance(x, dict): return {str(k): rounded(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)): return [rounded(v) for v in x]
    return float(f'{x:.4g}') if isinstance(x, float) else x


def report():
    return dict(label='our simulation beside hand calculation. Nothing was measured',
                reset={k: dict(second_transistor=reset(p), default_on_path=reset(p, default_path=True), largest_ground_shift=largest_shift(p)) for k, p in CASES.items()}, readback=readback(),
                health=dict(broken_wire_one_lead=coupled(), broken_wire_three_leads_at_once=coupled(leads=3), planted_no_pull_down_no_filter=coupled(rpd=1e5, rf=100., cf=10e-12), planted_pull_down_only=coupled(rf=100., cf=10e-12),
                            healthy_30_kHz=healthy_pulse(), healthy_30_kHz_capacitor_10_percent_high=healthy_pulse(cf=1.1 * CF), limit_three_leads=coupling_limit(), limit_one_lead=coupling_limit(1), first_version_1_nF_limit_three_leads=coupling_limit(cf=1e-9), healthy_15_kHz=healthy_pulse(66.7e-6)), brake=brakes(), delays=delays())


if __name__ == '__main__':
    d = rounded(report()); (HERE / 'circuits.json').write_text(json.dumps(d, indent=1) + '\n'); print(json.dumps(d, indent=1))
