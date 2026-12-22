#!/usr/bin/env python3
"""From an outside switch closing to six gates off, and what motor noise does to the reset wire. SPDX-License-Identifier: MIT

    bin/light python3 -B -m studies.resetstop.electrical      (from independent/commercial, about 30 s, writes electrical.json)

OUR SIMULATION (ngspice) of data-sheet limits and stated estimates, each beside a hand calculation. Nothing was measured.
Pages: STM32G474 DS12288 Rev 6 p. 128 (leakage), 133 (reset pin); DRV8323 SLVSDJ3D p. 14, 16, 51; DRV8353 SLVSDY6A p. 12, 14, 30.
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


# r_sw: switch plus series resistor. trip: fraction of 3.3 V at which reset is taken; the data sheet promises only 0.3 to 0.7.
# r_pd: driver input pull-down, 100 k typical, NO published limits. c_line: trace and pins (30 pF from the layout, see trace length).
# leak: current pushed into the released line. q/i_sink: gate charge and the firmware's sink setting (fw/drv8323.h:246-292).
CORNER = {
    'typical': dict(vdd=3.3, r_sw=100, c_rst=1e-7, r_pu=40e3, trip=.3, filt=200e-9, r_pd=1e5, c_line=30e-12, leak=0., low=.8, t_drv=200e-9, q=195e-9, i_sink=.2),
    'fast': dict(vdd=3.0, r_sw=90, c_rst=.8e-7, r_pu=55e3, trip=.7, filt=70e-9, r_pd=71e3, c_line=15e-12, leak=0., low=1.5, t_drv=150e-9, q=16e-9, i_sink=.1),
    'slow': dict(vdd=3.6, r_sw=110, c_rst=1.2e-7, r_pu=25e3, trip=.3, filt=350e-9, r_pd=1.5e5, c_line=2e-10, leak=.45e-6, low=.8, t_drv=400e-9, q=273e-9, i_sink=.1),
}
# The first 'slow' corner left out the driver's own input current, up to 5 uA per input (SLVSDY6A p. 12, SLVSDJ3D p. 14). This one has it,
# three inputs plus 0.15 uA from the processor pin, all pushing the wrong way at once.
CORNER['slow, with data-sheet leakage'] = CORNER['slow'] | dict(leak=3 * 5e-6 + .15e-6)


def rc(r, c, v0, vinf, v1): return r * c * math.log((v0 - vinf) / (v1 - vinf))


def hand(p):
    k = p['r_sw'] / (p['r_sw'] + p['r_pu']); a = rc(p['r_sw'] * p['r_pu'] / (p['r_sw'] + p['r_pu']), p['c_rst'], p['vdd'], k * p['vdd'], p['trip'] * p['vdd'])
    r = p['r_pd'] / 3; b = rc(r, p['c_line'], p['vdd'], r * p['leak'], p['low']); g = p['q'] / p['i_sink']
    e = rc(p['r_pd'], p['c_line'] / 2, p['vdd'], p['r_pd'] * p['leak'] / 3, p['low'])
    return dict(reset_seen_s=a + p['filt'], all_off_low_s=a + p['filt'] + b, enable_low_s=a + p['filt'] + e, gates_off_s=a + p['filt'] + b + p['t_drv'] + g)


def chain(p):
    """Reset pin, processor letting go, the all-off line, the enable line, and one gate."""
    d = f"""stop chain
Vdd vdd 0 {p['vdd']}
Rpu vdd n {p['r_pu']}
Cn n 0 {p['c_rst']} IC={p['vdd']}
Vgo go 0 PULSE(0 1 1u 1n 1n 1 2)
Ssw n x go 0 s1
.model s1 SW(vt=.5 vh=0 ron=.01 roff=1e9)
Rsw x 0 {p['r_sw']}
Bt t 0 V = v(n) < {p['trip'] * p['vdd']} ? 1 : 0
Af %v(t) %v(tf) df
.model df delay(delay={p['filt']} has_delay_cnt=FALSE)
Rtf tf 0 1k
Bh h 0 V = v(tf) > .5 ? 0 : 1
Sa vdd a h 0 s2
Se vdd e h 0 s2
.model s2 SW(vt=.5 vh=0 ron=50 roff=1e12)
Ra a 0 {p['r_pd'] / 3}
Ca a 0 {p['c_line']} IC={p['vdd']}
Ia 0 a {p['leak']}
Re e 0 {p['r_pd']}
Ce e 0 {p['c_line'] / 2} IC={p['vdd']}
Ie 0 e {p['leak'] / 3}
Bo o 0 V = v(a) < {p['low']} ? 1 : 0
Ag %v(o) %v(od) dg
.model dg delay(delay={p['t_drv']} has_delay_cnt=FALSE)
Rod od 0 1k
Cg g 0 {p['q'] / 10} IC=10
Bg g 0 I = v(od) > .5 ? {p['i_sink']} * min(1, max(0, v(g) / .05)) : 0
.tran 5n 300u 0 5n uic
.meas tran t1 WHEN v(tf)=.5 RISE=1
.meas tran t2 WHEN v(a)={p['low']} FALL=1
.meas tran t3 WHEN v(e)={p['low']} FALL=1
.meas tran t4 WHEN v(g)=.1 FALL=1
.end
"""
    m = spice(d, ['t1', 't2', 't3', 't4']); return dict(zip(('reset_seen_s', 'all_off_low_s', 'enable_low_s', 'gates_off_s'), (v - 1e-6 for v in m.values())))


# ---- noise on the wire ----
WIRE = dict(m=2., l=.7e-6, c=60e-12, r=.2)      # per metre, two 28 AWG wires side by side. ESTIMATE
AGG = dict(v=42., edge=50e-9, i_slope=42 / 16e-6)   # motor wire: supply square wave; current slope = 42 V / 16 uH, the heavy motor


def noise(where, c_couple, m_couple, ground_v=2., rc_filter=False, vto=1.):
    """2 m of wire run along a motor lead. far: open-drain switch at the hub, bare wire to the pin.
    local: transistor at the drive, the wire only carries its gate signal (10 k pull-down, 1 k in series, optional 10 nF).
    The hub ground jumps by ground_v at 5 MHz for 1 us after each motor edge. Reports the lowest reset-pin voltage in 100 us."""
    n = 4; dx = WIRE['m'] / n; k = [f"""La{i} w{i} y{i} {WIRE['l'] * dx}
Rw{i} y{i} z{i} {WIRE['r'] * dx}
Bm{i} z{i} w{i + 1} V = {m_couple * dx * AGG['i_slope']} * (v(mot) > {AGG['v'] / 2} ? 1 : -1)
Cw{i} w{i + 1} 0 {WIRE['c'] * dx}
Cm{i} w{i + 1} mot {c_couple * dx}""" for i in range(n)]
    pin = 'w0' if where == 'far' else 'gx'
    d = f"""noise
Vmot mot 0 PULSE(0 {AGG['v']} 5u {AGG['edge']} {AGG['edge']} 16u 33u)
Bgnd hub 0 V = {ground_v} * sin(2*pi*5e6*time) * ((time - 33u*floor(time/33u)) > 5u && (time - 33u*floor(time/33u)) < 6u ? 1 : 0)
""" + '\n'.join(k) + f"""
Rpu vdd n 40k
Vdd vdd 0 3.3
Rn n n1 .02
Ln n1 n2 1n
Cn n2 0 .1u IC=3.3
"""
    if where == 'far': d += f"Rs n w0 47\nCoff w{n} hub 30p\nRoff w{n} hub 1e8\nDb hub w{n} dd\n.model dd D(is=1e-12 rs=.5)\n"
    else: d += f"Vhub drv hub 0\nRd drv w{n} 100\nRg w0 gx 1k\nRgd gx 0 10k\n{'Cf gx 0 10n' if rc_filter else 'Cf gx 0 30p'}\nM1 n gx 0 0 mos W=1m L=1u\n.model mos NMOS(vto={vto} kp=2e-2)\n"
    d += f".tran 5n 100u 0 5n uic\n.meas tran vmin MIN v(n)\n.meas tran vg MAX v({pin})\n.end\n"
    m = spice(d, ['vmin', 'vg']); return dict(lowest_reset_V=m['vmin'], highest_gate_V=m['vg'] if where == 'local' else None)


def filter_delay(vto, drive=3.3, c=1e-8):
    """Hand: extra time before a filtered local transistor starts to conduct. 100 ohm + 1 k in series, 10 k to ground."""
    top = 1100.; r = top * 1e4 / (top + 1e4); v = drive * 1e4 / (top + 1e4); return r * c * math.log(v / (v - vto)) if vto < v else math.inf


def filter_delay_spice(vto, drive=3.3, c=1e-8):
    d = f"filter\nV1 a 0 PULSE(0 {drive} 1u 1n 1n 1 2)\nR1 a g 1100\nR2 g 0 10k\nC1 g 0 {c}\n.tran 10n 100u 0 10n\n.meas tran t1 WHEN v(g)={vto} RISE=1\n.end\n"
    return spice(d, ['t1'])['t1'] - 1e-6


def main():
    out = {'label': 'our simulation of data-sheet values and stated estimates', 'corners': CORNER, 'chain': {}, 'noise': {}}
    for k, p in CORNER.items(): out['chain'][k] = dict(hand=hand(p), spice=chain(p))
    out['switch_resistor_us'] = {r: 1e6 * hand(CORNER['typical'] | dict(r_sw=r))['gates_off_s'] for r in (22, 47, 100, 150, 330)}
    out['held_line_V'] = {f'{r / 1e3:.0f}k': r / 3 * (3 * 5e-6 + .15e-6) for r in (71e3, 1e5, 1.5e5, 2e5)}     # 5 uA per driver input, DRV p. 12/14
    lo, hi = .7 * 3.3, .3 * 3.3
    out['trip_charge_nC'] = dict(could_trip=1e9 * 1e-7 * (3.3 - lo), sure_to_trip=1e9 * 1e-7 * (3.3 - hi), one_edge_2m_50pF_per_m=1e9 * 50e-12 * 2 * 42, esd_8kV_150pF=1e9 * 150e-12 * 8000)
    out['no_capacitor_ripple_V'] = 42 * 100e-12 / (100e-12 + 120e-12)
    out['ground_offset_that_defeats_a_far_switch_V'] = .3 * 3.3 - 3.3 / 25e3 * 147
    for w, f in (('far', 0), ('local', 0), ('local', 1)):
        for tag, c, m in (('bundled', 50e-12, 2e-7), ('apart or twisted', 5e-12, 2e-8)):
            for g in (2., 10.): out['noise'][f"{w}{' + filter' if f else ''} | {tag} | hub ground {g:.0f} V"] = noise(w, c, m, g, bool(f))
    # The transistor's switching threshold decides both noise margin and delay. First version tried only 1.0 V.
    out['threshold'] = {f'{v} V': dict(lowest_reset_V=noise('local', 50e-12, 2e-7, 2., True, v)['lowest_reset_V'], delay_hand_s=filter_delay(v), delay_spice_s=filter_delay_spice(v), delay_from_5V_hand_s=filter_delay(v, 5.)) for v in (.5, .7, 1., 1.6, 2.5)}
    out['pull_down_that_never_reaches_low_ohm'] = 3 * .8 / (3 * 5e-6 + .15e-6)
    out['restart_rise_ms'] = {k: 1e3 * r * c * math.log(1 / (1 - v)) for k, r, c, v in (('shortest', 25e3, .8e-7, .3), ('typical', 40e3, 1e-7, .5), ('longest', 55e3, 1.2e-7, .7))}
    (HERE / 'electrical.json').write_text(json.dumps(out, indent=1) + '\n'); print(json.dumps({k: v for k, v in out.items() if k != 'corners'}, indent=1))


if __name__ == '__main__': main()
