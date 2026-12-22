"""Three more questions Revision E's supply commits raise about our own package. SPDX-License-Identifier: MIT

    bin/light python3 -B -m studies.latest.near          (from independent/commercial, about 20 s) -> near.json

1. SAG.md: a moving motor feeds a collapsed supply. What does a healthy joint do when its branch neighbour shorts?      our simulation + hand
2. QUARTET.md: 2 milliohm of shared wire decided pass or fail. How much may our battery and main wires have?              our calculation
3. INTERRUPT.md: the branch switch's driver chip allows 60 V/us on its supply-side pins. Does our switch keep to that?    our simulation (ngspice)
"""
import json, re, subprocess as sp, tempfile
from math import pi, sin, sqrt, tanh
from pathlib import Path
from studies.package import supply, sweep
from studies.short import branch as sh
HERE = Path(__file__).resolve().parent; POLES = 20                      # M8325s pole pairs, studies/gearing/catalog.py


def shorted(w0=168., i0=0., drop=.8, bus=0., tend=.03, slows=True, scale=1., dt=1e-6):
    """Motor windings into a drive whose supply sits at `bus` volts through its transistors' built-in diodes (0.8 V each: ESTIMATE). All three wires conduct, so each sits at + or - (drop + bus / 2) and only the sum matters."""
    h = supply.brake('heavy'); kt, r, l, j = .083 * scale, h['r'], h['l'], h['j']; lam = kt / (1.5 * POLES); w, a, i = w0, 0., [i0 * sin(-k * 2 * pi / 3) for k in range(3)]; peak = most = 0.; heat = 0.; t100 = 0.
    for s in range(int(tend / dt)):
        sn = [sin(a - k * 2 * pi / 3) for k in range(3)]; v = [lam * POLES * w * q - (drop + bus / 2) * tanh(x / .5) - r * x for q, x in zip(sn, i)]; m = sum(v) / 3
        i = [x + dt / l * (y - m) for x, y in zip(i, v)]; torque = lam * POLES * sum(q * x for q, x in zip(sn, i)); a += POLES * w * dt; p = max(map(abs, i)); peak = max(peak, p); most = max(most, torque); heat += r * sum(x * x for x in i) * dt
        if p > 120: t100 = s * dt
        if slows: w = max(0., w - torque / j * dt)
    return dict(peak_A=peak, motor_Nm=most, joint_Nm=most * h['gear'], last_over_120_A_ms=t100 * 1e3, heat_J=heat, speed_after=w)


def hand_shorted(w0=168., drop=.8):
    """Steady: induced volts less a square-wave diode drop (its fundamental is 4/pi of it), over the winding impedance. Right after the short the current can swing to nearly twice that."""
    h = supply.brake('heavy'); e = .083 / (1.5 * POLES) * POLES * w0; we = POLES * w0; return (e - 4 / pi * drop) / sqrt(h['r']**2 + (we * h['l'])**2)


def wire():
    """How many milliohm the battery and shared wires may have when `n` heavy joints peak together, before the last one runs short of volts for its speed."""
    m = next(x for x in sweep.POOL['heavy'] if x['name'] == 'M8325s'); d = ('x1', 'fan_12v', 20000, sweep.FAN12); out = {}                # 20 kHz: the package's rate
    empty_rest = supply.EMPTY_REST if hasattr(supply, 'EMPTY_REST') else 2.9 * 9
    for name, c, amps in (('expected', sweep.NOMINAL, None), ('bad day', sweep.BAD, 56.9)):
        q = sweep.joint('heavy', m, 14., 9, d, c); low = sh.EMPTY; need = low / (1 + q['margins']['battery voltage for speed']); one = sh.draw('heavy', need, amps or max(q['burst_A'], q['move_A'])) / 2
        out[name] = dict(needs_V=need, margin=q['margins']['battery voltage for speed'], one_joint_A=one, budget_V=empty_rest - need, shared_mohm={str(n): 1e3 * (empty_rest - need) / (n * one) for n in (1, 2, 4, 8)})
    return dict(cells_resting_empty_V=empty_rest, cases=out)


def slew(esl=0., load_l=5e-7, window=(1e-9, 1e-8, 1e-7), rc=0., gate=3., ceramic=0.):
    """Our stop card's switch opening into a short: the deck of studies/short/branch.py (its hash is in near.json) with an inductance in series with the input capacitor, an optional small ceramic capacitor right at the switch (0.5 nH and 3 mohm: ESTIMATE), and v(s1), where the chip's supply-side pins sit."""
    trip = sh.TRIP_V[1] / sh.PLAN['heavy']['sense']; late = sh.T_SC
    def deck(off, stop): return f"""switch opens
Vb bat 0 {sh.FULL}
Rb bat b1 5m
Lb b1 s1 1u IC=30
Cin s1 c1 300u IC={sh.FULL}
Lc c1 c2 {max(esl, 1e-13)}
Rin c2 0 7.5m
{f'Ck s1 k1 {ceramic} IC={sh.FULL}{chr(10)}Lk k1 k2 0.5n{chr(10)}Rk k2 0 3m' if ceramic else '* no ceramic capacitor at the switch'}
Vm s1 dr 0
M1 dr g out m4
Rg g gg {gate}
Vg gg out PULSE(12 0 {off} 60n 60n 1 2)
Dfw 0 out dfw
.model dfw D(is=1e-6 n=1.05 rs=2m bv=110)
Ll out l1 {load_l} IC=30
Rl l1 x 2m
Rload x 0 1.25
S1 x 0 f 0 sw
Vf f 0 PULSE(0 1 2u 50n 50n 1 2)
Rf s1 vs {max(rc / 1e-7, 1e-3)}
Cf vs 0 {1e-7 if rc else 1e-15} IC={sh.FULL}
.model sw SW(vt=0.5 vh=0.01 ron=2m roff=1meg)
.model m4 VDMOS(Vto=2.6 Kp=800 Rd=0.6m Rs=0.3m Rg=0.3 Cgs=14.8n Cgdmax=6n Cgdmin=0.2n Cjo=6n Is=1e-9 Rb=1m BV=105 IBV=1m)
.tran 1n {stop} 0 1n uic
.control
run
wrdata out.txt v(s1) i(Ll) v(vs) v(out) i(Vm)
.endc
.end
"""
    def go(text):
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / 'a.cir').write_text(text); r = sp.run(['ngspice', '-b', 'a.cir'], cwd=d, capture_output=True, text=True, timeout=60); f = Path(d) / 'out.txt'
            if not f.exists(): raise RuntimeError(r.stdout[-600:] + r.stderr[-600:])
            return [list(map(float, x.split())) for x in f.read_text().splitlines()]
    cross = next(x[0] for x in go(deck(1, 3e-5)) if x[3] > trip and x[0] > 2e-6); off = cross + late; rows = [x for x in go(deck(off, off + 3e-6)) if x[0] > off - 1e-7]; t = [x[0] for x in rows]
    def steepest(c, h):
        best, j = 0., 0
        for k, x in enumerate(rows):
            while t[k] - t[j] > h * 1.0001: j += 1
            if k > j and t[k] - t[j] > .7 * h: best = max(best, abs(x[c] - rows[j][c]) / (t[k] - t[j]) / 1e6)
        return best
    joule = sum((b[0] - a[0]) * max(0., (b[1] - b[7]) * b[9]) for a, b in zip(rows, rows[1:]) if b[0] >= off)
    return dict(peak_A=max(x[3] for x in rows), sense_pin_V=max(x[3] for x in rows) * sh.PLAN['heavy']['sense'], transistors_mJ=joule * 1e3, pin_peak_V=max(x[1] for x in rows), pin_V_per_us={f'{h * 1e9:g} ns': steepest(1, h) for h in window}, vs_after_filter_V_per_us=steepest(5, 1e-8) if rc else None)


def x1_point():
    """The maker's moteus x1 control code at Revision E's own braking point (H motor, 192 rad/s at the rotor, -30 A). Needs adapters/moteus/build.sh once."""
    from bench import bm
    try: r = bm.run(bm.case('libmoteus_x1', 'H', speed=192, iq=-30, duration=.25, more={'windows': [{'t0': .1, 't1': .2}]}))
    except FileNotFoundError: return None
    w = r['windows'][0]; return dict(label='vendor code executed on our simulated motor', returned_W=-w['p_bridge'], current_A=w['iq'], hand_W=.08 * 30 * 192 - 1.5 * .044 * 900)


def study():
    import hashlib; top = HERE.parents[1]
    return dict(label='our simulation and calculation', used={q: hashlib.sha256((top / q).read_bytes()).hexdigest()[:16] for q in ('studies/short/branch.py', 'studies/package/sweep.py', 'studies/package/supply.py')},
        shorted_neighbour=dict(at_12_rad_s=shorted(), at_60_A_first=shorted(i0=60.), at_6_rad_s=shorted(84.), hand_steady_A=hand_shorted(), hand_6_rad_s_A=hand_shorted(84.), healthy_supply_37_8_V=shorted(bus=37.8)),
        x1_at_their_point=x1_point(), shared_wire=wire(), switch_slew=dict(allowed_V_per_us=60, source='TI TPS4811-Q1 SLUSEE5E (revised April 2026) p. 7: VS, CS+, CS-, ISCP; 4 A gate pull-down, p. 1', note='3 ohm stands for the 4 A pull-down at 12 V; more ohms is a resistor we could add',
            rows=[dict(gate_ohm=g, capacitor_nH=e * 1e9, short_uH=q * 1e6, **slew(e, q, gate=g)) for g in (3., 30., 100.) for e in (0., 5e-9) for q in (5e-7, 1e-7)], filtered=slew(5e-9, rc=1e-5),
            ceramic_10_uF_at_the_switch=[dict(gate_ohm=g, capacitor_nH=5., short_uH=q * 1e6, **slew(5e-9, q, gate=g, ceramic=1e-5)) for g in (3., 100.) for q in (5e-7, 1e-7)], capacitor_1_nH=slew(1e-9), ceramic_and_filter=slew(5e-9, 1e-7, rc=1e-5, ceramic=1e-5)))


if __name__ == '__main__':
    d = study(); (HERE / 'near.json').write_text(json.dumps(d, indent=1) + '\n'); print(json.dumps(d, indent=0))
