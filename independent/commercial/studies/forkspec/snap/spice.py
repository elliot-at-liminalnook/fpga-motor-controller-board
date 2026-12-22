"""Hard shorts on a moteus c1, a moteus x1 and Revision E's small stage, in ngspice. SPDX-License-Identifier: MIT

OUR SIMULATION of data-sheet limits and stated estimates. Nothing was built or measured. Values, pages and guesses: facts.py.
Each case is run twice. Pass one has no trip: Python then applies the driver chip's rule (a level passed without a break for the whole
deglitch time) to the pin voltages and works out when the gates are told to open. Pass two repeats the case with that gate-off time.
"""
import json, math, os, subprocess as sp, tempfile
from pathlib import Path
import numpy as np
from .facts import BOARD, FET, LEAD_R, T0
HERE = Path(__file__).resolve().parent; WORK = HERE.parents[1] / 'build/short'
FAULTS = dict(pp='two motor leads touch', pg='motor lead touches ground', pv='motor lead touches battery plus',
              fh='upper transistor failed short, lower one turns on', fl='lower transistor failed short, upper one turns on')


def gate(name, g, ref, on, isrc, isink, ihold, toff):
    """Constant-current driver: source isrc up to 11 V above ref, after toff sink isink for 1 us, then ihold. on: 'steady' or a turn-on time."""
    c = f"PWL(0 1 {toff:.6g} 1 {toff + 2e-8:.6g} 0)" if on == 'steady' else f"PWL(0 0 {on:.6g} 0 {on + 2e-8:.6g} 1 {max(toff, on + 3e-8):.6g} 1 {max(toff, on + 3e-8) + 2e-8:.6g} 0)"
    return f"""Vc{name} c{name} 0 {c}
Vs{name} s{name} 0 PWL(0 {isink} {toff + 1e-6:.6g} {isink} {toff + 1.05e-6:.6g} {ihold})
Bg{name} {ref} {g} I = v(c{name})*{isrc}*tanh((11-v({g},{ref}))/.3) - (1-v(c{name}))*v(s{name})*tanh(v({g},{ref})/.3)
Rs{name} s{name} 0 1k
"""


def deck(board, fault, lead, r_sense, toff, stop, protect='none', out='o.txt', step=4e-9, lead_r=LEAD_R, burst=None, **over):
    b = {**BOARD[board], **over}; f = FET[b['fet']]; v = b['v']; k = 1 / f['parallel']
    model = (f".model fet VDMOS(Vto={f['vth']} Kp={f['kp']} Rd={f['rd']} Rs={f['rs']} Rg={f['rg']} Cgs={f['cgs']} Cgdmax={f['cgdmax']} Cgdmin={f['cgdmin']} "
             f"Cjo={f['cjo']} Is=1e-9 Rb={f['rb']} BV={f['bv']} IBV=1m)")
    inline = b.get('inline', False); rs_low = 1e-6 if inline else r_sense; esl = 1e-12 if inline else b['esl']
    pin = f"Rpin sa pa 1\nRpinb sb pb 1\nCpin pa 0 5p\nCpinb pb 0 5p\n"
    if protect.startswith('rc diode'):           # 10 ohm between resistor and pin, two small Schottky diodes from pin to ground
        pin = "Rpin sa pa 10\nRpinb sb pb 10\n" + ''.join(f"Dp{n} p{n} 0 dp\nDn{n} 0 p{n} dp\n" for n in 'ab') + ".model dp D(Is=1e-6 N=1.85 Rs=0.1 Cjo=150p)\n"
    if protect == 'power diode':                 # 10 A Schottky pair straight across the sense resistor
        pin += ''.join(f"Dp{n} s{n} 0 dp\nDn{n} 0 s{n} dp\n" for n in 'ab') + ".model dp D(Is=3e-7 N=1.05 Rs=16m Cjo=1.7n)\n"
    shp = (lambda n: 'phase' + n) if protect.endswith('phase pin clamp') else (lambda n: n)      # which node the chip's phase pin (SHx) sits on
    if protect.endswith('phase pin clamp'):      # 10 ohm in the phase-pin wire and one small Schottky from ground to the pin. The upper gate driver returns to this pin, not to the transistor
        pin += ''.join(f"Rph{n} {n} phase{n} 10\nCph{n} phase{n} 0 5p\nDpin{n} 0 phase{n} dp\n" for n in 'ab')
    if protect.endswith('phase power diode'):    # a 10 A Schottky pair from ground to the motor terminal, past the resistor. 3 nH of trace: ESTIMATE
        pin += ''.join(f"Lph{n} 0 k{n} 3n\nDph{n} k{n} {n} dph\n" for n in 'ab') + ".model dph D(Is=3e-7 N=1.05 Rs=16m Cjo=1.7n)\n"
    vb = b['iso']; steady = 'steady'
    on = dict(pp=dict(ha=1, lb=1), pg=dict(ha=1), pv=dict(la=1), fh=dict(la=0), fl=dict(ha=0))[fault]     # 1: already on, 0: turns on at T0
    if burst: on['la'] = 0                      # only with 'pp': the upper transistor lets go after `burst` seconds and the lower one takes over
    legs = ''
    for n, use in (('a', True), ('b', fault == 'pp')):
        if not use: continue
        legs += f"Vih{n} rail dh{n} 0\nMh{n} dh{n} gh{n} {n} fet\nVil{n} {n} dl{n} 0\nMl{n} dl{n} gl{n} q{n} fet\nVis{n} q{n} s{n} 0\nLs{n} s{n} t{n} {esl}\nRs{n} t{n} 0 {rs_low}\n"
        for s in 'hl':
            key = s + n; ref = shp(n) if s == 'h' else '0'
            if key in on: legs += gate(key, 'g' + key, ref, steady if on[key] else T0 + (burst + .7e-6 if burst else 0), b['isrc'], b['isoft_' + s], b['ihold'], min(toff, T0 + burst) if burst and key == 'ha' else toff)
            else: legs += f"Rg{key} g{key} {ref} 1\n"
    if fault != 'pp': legs += "Rsb sb 0 1\n" + ("Rbb b 0 1\n" if 'phase' in protect else '')
    sense = f"Rin z a2 {r_sense}\n" if inline else "Rin z a2 10u\n"
    short = {'pp': f"Lx a x {lead}\nRx x y {lead_r}\nSx y z k 0 sw\n{sense}Rj a2 b 10u\n", 'pg': f"Lx a x {lead}\nRx x y {lead_r}\nSx y z k 0 sw\n{sense}Rj a2 0 10u\n",
             'pv': f"Lx vb x {lead}\nRx x y {lead_r}\nSx y z k 0 sw\n{sense}Rj a2 a 10u\n"}.get(fault, f"Rfail {'rail a' if fault == 'fh' else 'a qa'} {b['fail_r']}\nVdummy z 0 0\n")
    ic = {'a': v if 'ha' in on and on['ha'] else (v if fault == 'fh' else 0), 'b': 0}
    init = f".ic v(vb)={v} v(rail)={v} v(a)={ic['a']} v(cc)={v}" + (' v(b)=0' if fault == 'pp' else '')
    if protect.endswith('phase pin clamp'): init += f" v(phasea)={ic['a']} v(phaseb)=0"
    for key, st in on.items():
        base = ic[key[1]] if key[0] == 'h' else 0
        init += f" v(g{key})={base + (11 if st else 0)}"
    return f"""hard short
Vbat bat 0 {v}
Rbat bat b1 {b['r_src']}
Lbat b1 vb {b['l_src']}
Cb vb c1 {b['c']}
Rc c1 c2 {b['esr']}
Lc c2 0 {b['c_esl']}
Vcc cc 0 {v}
Dtvs 0 tv dt\nVtv tv0 0 0\nRtv vb tv {b['tvs_r']}\n.model dt D(BV={b['tvs_v']} IBV=1m Is=1e-9 Rs=1m)
Lp vb rail {b['l_loop']}
{legs}{short}{pin}Vk k 0 PWL(0 0 {T0:.6g} 0 {T0 + 2e-8:.6g} 1)
.model sw SW(vt=.5 vh=.01 ron=.1m roff=1meg)
{model}
{init}
.options reltol=2e-3 abstol=1e-6 vntol=1e-4 method=gear itl4=80 rshunt=1e9
.control
set wr_singlescale
tran {step:.3g} {stop:.6g} 0 {step:.3g}
wrdata {out} v(pa) v(pb) v(sa) v(sb) v(rail) v(a) {'v(b)' if fault == 'pp' else 'v(z)'} i(Viha) i(Vila) {'i(Vihb) i(Vilb)' if fault == 'pp' else 'v(z) v(z)'} i(Visa) {'i(Visb)' if fault == 'pp' else 'v(z)'} i(Lbat) v(gha) v(gla) {'i(Lx)' if fault in ('pp','pg','pv') else 'v(z)'} v({shp('a')}) {f"v({shp('b')}) v(glb)" if fault == 'pp' else 'v(z) v(z)'}
.endc
.end
"""


NAMES = 't pa pb sa sb rail a b iha ila ihb ilb isa isb ibat gha gla ilead sha shb glb'.split()


def run(*a, **k):
    WORK.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=WORK) as d:
        (Path(d) / 'a.cir').write_text(deck(*a, **k)); r = sp.run(['ngspice', '-b', 'a.cir'], cwd=d, capture_output=True, text=True, timeout=110)
        f = Path(d) / 'o.txt'
        if not f.exists(): raise RuntimeError(r.stdout[-1500:] + r.stderr[-1500:])
        x = np.loadtxt(f)
    w = dict(zip(NAMES, x.T))
    if w['t'][-1] < .98 * a[5]: raise RuntimeError(f"stopped at {w['t'][-1]}: {r.stderr[-600:]}")
    if a[1] != 'pp':
        for n in ('b', 'ihb', 'ilb', 'isb', 'pb', 'sb', 'shb', 'glb'): w[n] = 0 * w['t']
    if a[1] in ('fh', 'fl'): w['ilead'] = w['isa']
    return w


def first(t, ok, hold):
    """End of the first stretch where ok stays true for `hold` seconds, else None."""
    start = None
    for ti, o in zip(t, ok):
        if not o: start = None
        elif start is None: start = ti
        elif ti - start >= hold: return ti
    return None


def longest(t, ok):
    best = 0.; start = None
    for ti, o in zip(t, ok):
        if not o: start = None
        else:
            start = ti if start is None else start; best = max(best, ti - start)
    return best


def tripped(w, fault, s):
    """When the chip commands the gates off. s: vds, sen (V), deg (s), prop (s). Pins, not the resistor, are what the chip sees."""
    c = []
    if s.get('sen'): c += [('sense', np.maximum(w['pa'], w['pb']) > s['sen'])]
    if s.get('vds'):
        on = dict(pp=('ha', 'lb'), pg=('ha',), pv=('la',), fh=('la',), fl=('ha',))[fault]
        for key in on:
            x = w['rail'] - w['sh' + key[1]] if key[0] == 'h' else w['sh' + key[1]] - w['p' + key[1]]
            c += [(f'{"upper" if key[0] == "h" else "lower"} transistor voltage', (x > s['vds']) & (w['t'] > T0))]
    if s.get('amps'): c += [('fast comparator', np.abs(w['ilead']) > s['amps'])]
    hit = [(first(w['t'], ok & (w['t'] > T0 - 1e-9), s['deg']), n) for n, ok in c]; hit = [h for h in hit if h[0]]
    return (min(hit)[0] + s['prop'], min(hit)[1]) if hit else (None, None)


def score(w, board, r_sense):
    """Pins, transistor heat, breakdown."""
    b = BOARD[board]; f = FET[b['fet']]; t = w['t']; trap = lambda y: float(np.sum((y[1:] + y[:-1]) / 2 * np.diff(t)))
    pins = np.vstack([w['pa'], w['pb']]); on = t > T0 - 1e-9; heat = {}; av = {}
    for n in 'ab':
        for s in 'hl':
            i = w[f'i{s}{n}']; u = w['rail'] - w[n] if s == 'h' else w[n] - w['s' + n]
            p = np.where(on, i * u, 0); heat[s + n] = trap(np.where(p > 0, p, 0)); av[s + n] = trap(np.where(u > .97 * f['bv'], p, 0))
    hot = max(heat, key=heat.get); s, n = hot; u = w['rail'] - w[n] if s == 'h' else w[n] - w['s' + n]; p = np.where(on, np.maximum(u * w[f'i{s}{n}'], 0), 0)
    big = longest(t, p > .1 * p.max()); big = max(big, heat[hot] / p.max())
    ph = [w['sha'], w['shb']]; gl = [w['gla'], w['glb']]
    return dict(sh_min=float(min(x[on].min() for x in ph)), sh_low_s=max(longest(t, (x < -b['sh_s']) & on) for x in ph), sh_low08_s=max(longest(t, (x < -.8 * b['sh_s']) & on) for x in ph), sh_over_rail=float(max((x - w['rail'])[on].max() for x in ph)), rail_min=float(w['rail'][on].min()), gl_min=float(min(x[on].min() for x in gl)),
                gl_low_s=max(longest(t, (x < -b['gl_s']) & on) for x in gl), pin_max=float(pins[:, on].max()), pin_min=float(pins[:, on].min()), over_1V_s=max(longest(t, (np.abs(x) > 1.) & on) for x in pins), over_08V_s=max(longest(t, (np.abs(x) > .8) & on) for x in pins),
                fet_A=float(max(np.abs(w[k][on]).max() for k in ('iha', 'ila', 'ihb', 'ilb'))), sense_A=float(np.abs(np.vstack([w['isa'], w['isb']])[:, on]).max()), lead_A=float(np.abs(w['ilead'][on]).max()),
                fet_J=heat[hot], fet=hot, breakdown_J=max(av.values()), rise_K=rise(heat[hot], big, f['r_jc']), rail_max=float(w['rail'][on].max()), battery_A=float(np.abs(w['ibat']).max()),
                sense_J=trap(np.where(on, w['isa']**2 * r_sense, 0)) if n == 'a' else trap(np.where(on, w['isb']**2 * r_sense, 0)))


def rise(joules, seconds, r_jc):
    """ESTIMATE. FDMT80080DC allows 18 kW for 10 us at R_jc 0.8 (its page 5, figure 12, read by eye): 0.0069 K/W. Scaled by R_jc and by the square root of time."""
    return joules / seconds * 125 / 18000 * r_jc / .8 * math.sqrt(seconds / 1e-5)


def verdict(row, k=1., pins='all'):
    """Do the chip's pins stay inside the data sheet? k=1: the printed limit. k=.8: with 20 % margin. More than 200 ns counts as continuous.
    pins: 'amplifier' (SPx, SNx), 'phase' (SHx, and GLx on the lower gate), or 'all'. The first version of this study asked about the amplifier only."""
    b = BOARD[row['board']]; ok = True
    if pins != 'phase':
        if b['pin_s'] > 20: ok = max(row['pin_max'], -row['pin_min']) <= k * b['pin_s']
        else: ok = (row['over_1V_s'] if k == 1 else row['over_08V_s']) <= 200e-9 and max(row['pin_max'], -row['pin_min']) <= k * b['pin_t']
    if pins != 'amplifier': ok = ok and (row['sh_low_s'] if k == 1 else row['sh_low08_s']) <= 200e-9 and -row['sh_min'] <= k * b['sh_t'] and row['sh_over_rail'] <= k * 5. and row['gl_low_s'] <= 200e-9 and -row['gl_min'] <= b['gl_t']
    return bool(ok)


def case(board, fault, lead, r_sense, setting, protect='none', window=14e-6, tail=8e-6, first_pass=None, **over):
    w = first_pass or run(board, fault, lead, r_sense, 1., T0 + window, protect, **over)
    off, why = tripped(w, fault, setting); row = dict(board=board, fault=fault, lead_uH=lead * 1e6, r_mohm=r_sense * 1e3, protect=protect)
    if off is None: return row | dict(off_us=None, by=None) | score(w, board, r_sense), w
    return row | dict(off_us=(off - T0) * 1e6, by=why) | score(run(board, fault, lead, r_sense, off, off + tail, protect, **over), board, r_sense), w


def hand_phase(board, amps, r_sense):
    """Phase voltage while a lead's current comes back up from ground, by hand: sense resistor, source resistance, body diode (0.9 V and its own resistance Rb)."""
    f = FET[BOARD[board]['fet']]; return -(amps * (r_sense + f['rs'] + f['rb']) + .9)


def hand(board, fault, lead, r_sense, off_s, lead_r=LEAD_R):
    """Lead current when the gates are told to open: exponential rise through a coil. Capacitors stiff, gates fully on."""
    b = BOARD[board]; f = FET[b['fet']]; ron = f['rd'] + f['rs'] + 1 / f['kp'] / (11 - f['vth']); n = 2 if fault == 'pp' else 1
    r = n * ron + lead_r + b['esr'] + (r_sense if fault != 'pg' or b.get('inline') else 0); l = lead + b['l_loop'] + b['c_esl'] + (0 if b.get('inline') else b['esl'])
    return b['v'] / r * (1 - math.exp(-off_s * r / l))
