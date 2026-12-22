"""Does the short-circuit trip fire in normal finger use, and does it see the short bursts a standing finger makes? SPDX-License-Identifier: MIT

    bin/light python3 -B -m studies.short.normal      writes normal.json. OUR SIMULATION, c1 values from facts.py"""
import json, math, subprocess as sp, tempfile
from pathlib import Path
import numpy as np
from . import spice as S
from .facts import BOARD, FET, LEAD_R, SET, T0, late
HERE = Path(__file__).resolve().parent


def leg(current, r_sense, hot=1., dead=.1e-6):
    """One leg switching a steady motor current: low off at 1 us, high on for 6 us, low on again. The driver waits for the other gate to fall (SLVSDJ3D p. 35-37), here 0.9 us plus dead time."""
    b, f = BOARD['c1'], FET['c1']; v = b['v']; t1, t2, t3, t4 = 1e-6, 1.9e-6 + dead, 8e-6, 8.9e-6 + dead; e = 2e-8
    low = f"PWL(0 1 {t1} 1 {t1+e} 0 {t4} 0 {t4+e} 1)"; high = f"PWL(0 0 {t2} 0 {t2+e} 1 {t3} 1 {t3+e} 0)"
    g = lambda n, ref, c, on, off: f"Vc{n} c{n} 0 {c}\nBg{n} {ref} g{n} I = v(c{n})*{b['isrc']}*tanh((11-v(g{n},{ref}))/.3) - (1-v(c{n}))*{b['isoft_l']}*tanh(v(g{n},{ref})/.3)\n"
    deck = f"""normal switching
Vbat bat 0 {v}
Rbat bat b1 {b['r_src']}
Lbat b1 vb {b['l_src']} IC=0
Cb vb c1 {b['c']} IC={v}
Rc c1 c2 {b['esr']}
Lc c2 0 {b['c_esl']}
Lp vb rail {b['l_loop']}
Mh rail gh a fet
Ml a gl q fet
Ls q t {b['esl']}
Rs t 0 {r_sense}
Rp q pin 1
Cp pin 0 5p
Im a 0 {current}
{g('h', 'a', high, 0, 0)}{g('l', '0', low, 0, 0)}.model fet VDMOS(Vto={f['vth']} Kp={f['kp']/hot} Rd={f['rd']*hot} Rs={f['rs']} Rg={f['rg']} Cgs={f['cgs']} Cgdmax={f['cgdmax']} Cgdmin={f['cgdmin']} Cjo={f['cjo']} Is=1e-9 Rb={f['rb']} TT=20n BV={f['bv']})
.ic v(gl)=11 v(gh)=0 v(a)=0 v(rail)={v} v(vb)={v}
.options reltol=2e-3 method=gear rshunt=1e9
.control
set wr_singlescale
tran 2n 14u 0 2n
wrdata o.txt v(pin) v(rail,a) v(a,pin) v(ch) v(cl)
.endc
.end
"""
    with tempfile.TemporaryDirectory() as d:
        (Path(d) / 'a.cir').write_text(deck); r = sp.run(['ngspice', '-b', 'a.cir'], cwd=d, capture_output=True, text=True, timeout=60); x = np.loadtxt(Path(d) / 'o.txt')
    if x[-1, 0] < 13.9e-6: raise RuntimeError(r.stderr[-500:])
    t, pin, uh, ul, ch, cl = x.T; ok = t > .2e-6; s = SET['c1_best']; lo = 1 / 1.2                       # level 20 % low: OUR GUESS
    return dict(A=current, r_mohm=r_sense * 1e3, hot=hot, pin_peak_V=float(pin[ok].max()), sense_over_s=S.longest(t, (pin > s['sen'] * lo) & ok),
                upper_over_s=S.longest(t, (uh > s['vds'] * lo) & (ch > .5)), lower_over_s=S.longest(t, (ul > s['vds'] * lo) & (cl > .5) & ok), shortest_delay_s=s['deg'] * .7)


def level(r_sense):
    """Lowest and highest current that trips, by hand. Resistance 14.7 mohm typical to 19 max, times 1.73 at 125 C (0.0073 per C, moteus_hw.cc). Level +-20 %: OUR GUESS."""
    s = SET['c1_best']; return dict(r_mohm=r_sense * 1e3, transistor_low_A=s['vds'] / 1.2 / (.019 * 1.73), transistor_high_A=s['vds'] * 1.2 / .0147, sense_low_A=s['sen'] / 1.2 / r_sense, sense_high_A=s['sen'] * 1.2 / r_sense)


def pulse(lead, r_sense, width, protect='none'):
    """Two leads touch while the finger stands still: each half switching period holds only a short pulse of supply voltage. Does the chip ever see it?"""
    w = S.run('c1', 'pp', lead, r_sense, 1., T0 + 12e-6, protect, burst=width); s = SET['c1_best']; hits = []
    for name, ok in (('sense', np.maximum(w['pa'], w['pb']) > s['sen']), ('lower transistor voltage', w['b'] - w['pb'] > s['vds'])):
        x = S.first(w['t'], ok & (w['t'] > T0), s['deg']); hits += [(x, name)] if x else []
    out = dict(lead_uH=lead * 1e6, r_mohm=r_sense * 1e3, width_s=width, protect=protect, trips_by=min(hits)[1] if hits else None, trip_after_s=min(hits)[0] - T0 if hits else None)
    return out | {k: v for k, v in S.score(w, 'c1', r_sense).items() if k in ('pin_max', 'pin_min', 'over_1V_s', 'over_08V_s', 'lead_A', 'fet_J')}


def compare():
    """Hand calculation beside ngspice. Slow shorts: a coil and its resistances. Fastest short: the lower transistor sets the current, because the resistor eats its gate drive."""
    out = []
    for l in (5e-7, 1e-6, 2e-6):
        w = S.run('c1', 'pp', l, .02, 1., T0 + 3e-6); out.append(dict(case=f'c1, leads touch, {l * 1e6:g} uH, after 2.7 us', hand_A=S.hand('c1', 'pp', l, .02, 2.7e-6), sim_A=float(np.interp(T0 + 2.7e-6, w['t'], w['ilead']))))
    f = FET['c1']; r = .02 + f['rs']; a, b, c = r * r, -(2 * (11 - f['vth']) * r + 2 / f['kp']), (11 - f['vth'])**2
    w = S.run('c1', 'pp', 5e-8, .02, 1., T0 + 2e-6); out.append(dict(case='c1, leads touch, 0.05 uH, peak', hand_A=(-b - math.sqrt(b * b - 4 * a * c)) / 2 / a, sim_A=float(w['ilead'].max())))
    return out


def main():
    legs = [leg(i, r, h) for r in (2e-3, 5e-3, .01, .02) for i in (1.75, 3.5, 5., -5.) for h in (1., 2.24)]          # 2.24: 19 x 1.73 over 14.7
    width = .35 * 1.75 / 24 / 3e4 / 2                                                                               # 0.35 ohm between leads, 1.75 A, 24 V, 30 kHz, two pulses a period
    out = dict(label='our simulation', hand=compare(), width_at_rest_s=width, legs=legs, levels=[level(r) for r in (2e-3, 5e-3, .01, .02)],
               pulses=[pulse(l, r, w, p) for l in (5e-8, 2e-7, 5e-7, 2e-6) for r in (2e-3, .02) for w in (width,) for p in ('none', 'rc diode')])
    (HERE / 'normal.json').write_text(json.dumps(out, indent=1, default=float) + '\n')
    for r in out['hand'] + out['levels'] + out['pulses']: print({k: (round(v, 9) if isinstance(v, float) else v) for k, v in r.items()})
if __name__ == '__main__': main()
