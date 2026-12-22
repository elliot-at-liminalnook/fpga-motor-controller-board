"""Stop order: does any timing of reset, supply cut and clamp push the limb's supply past what the drives stand? SPDX-License-Identifier: MIT

    PART=i/n bin/light python3 -B -m independent.commercial.studies.watcher.order [rail|short|neighbour|timers]      -> results/order_*.json

OUR SIMULATION in ngspice: one three-phase bridge stuck on a fixed output, its motor winding, the limb's capacitors, the supply switch and the
battery. Component values: heavy joint of studies/faults/joints.py; board ceramics 36 x 4.7 uF at 40 % (studies/resetstop/motor.py, an estimate).
"""
import json, math, subprocess as sp, sys, tempfile
from pathlib import Path
import numpy as np
from independent.commercial.studies.watcher import sim as S, study as Y
R, L, KT, PP = .039, 16e-6, .08, 7; RDS = .005; RB, LB = .03, 1e-6; CER = 36 * 4.7e-6 * .4; BULK = 1e-3; OFF = 61e-6; HZ = 30e3
LIMIT = {'x1, n1': 54., 'c1': 51., 'r4.11': 44.}       # makers' absolute limits as quoted in RESETSTOP.md, REGEN.md and ARCHITECTURE.md


def deck(v, cut, reset, *, volts=None, amp=.95, angle=.3, speed=0., clamp=False, diode=False, bulk=True, tvs=None, end=None, battery=True):
    """amp: share of the full output voltage the stuck bridge applies. speed: motor rad/s. cut, reset: seconds. diode: across the supply switch, lets returned energy back into the battery."""
    end = end or max(cut, reset) + 1.5e-3; we = PP * speed; e = KT / 1.5 / PP * we; legs = []
    p = [amp / math.sqrt(3) * math.cos(angle - k * 2 * math.pi / 3) for k in range(3)]; z = .5 * (max(p) + min(p)); T = 1 / HZ
    for k, n in enumerate('abc'):
        d = min(.95, .5 + p[k] - z); a = d * T
        legs.append(f"""Vp{n} p{n} 0 PULSE(0 1 {(T - a) / 2:.9g} 50n 50n {max(a - 5e-8, 1e-8):.9g} {T:.9g})
Bh{n} h{n} 0 V=v(p{n})*v(on)
Bl{n} l{n} 0 V=(1-v(p{n}))*v(on)
Sh{n} rail {n} h{n} 0 FET
Sl{n} {n} 0 l{n} 0 FET
Dh{n} {n} rail BODY
Dl{n} 0 {n} BODY
L{n} {n} x{n} {L} IC=0
R{n} x{n} y{n} {R}
Be{n} y{n} star V={-e if e else 0:.9g}*sin({we:.9g}*time+{angle - math.pi / 2:.9g}-{2 * math.pi / 3 * k:.9g})""")
    extra = ''
    if clamp: extra += f"\nSc rail cl rail 0 CLAMP\nRclamp cl 0 1.5\n.model CLAMP SW(Ron=5m Roff=1e6 Vt={v + 4} Vh=1)"
    if diode: extra += '\nDs rail bat BODY'
    if tvs: extra += f"\nBt rail 0 I={tvs[2] / tvs[1]:.9g}*max(0,v(rail)-{tvs[0]})"
    return f"""* stuck bridge, winding, limb supply
Vb b0 0 {v}
Rbat b0 b1 {RB}
Lbat b1 {'bat' if battery else 'open'} {LB} IC=0
{'' if battery else 'Ropen open 0 1e6'}
Cb bat bs 2u IC={v}
Rs bs 0 .5
Von on 0 PWL(0 1 {reset + OFF:.9g} 1 {reset + OFF + 1e-7:.9g} 0)
Vcut sg 0 PWL(0 1 {cut:.9g} 1 {cut + 2e-6:.9g} 0)
Ss bat rail sg 0 FET
Cc rail 0 {CER} IC={v}
Ce rail ce {BULK if bulk else 1e-9} IC={v}
Re ce 0 .02
{chr(10).join(legs)}{extra}
.model FET SW(Ron={RDS} Roff=1e6 Vt=.5 Vh=.05)
.model BODY D(Is=1e-9 N=1.2 Rs=2m)
.options reltol=2e-3 abstol=1e-6 vntol=1e-4 method=gear itl4=60
.tran 1u {end:.9g} 0 2u UIC
.meas tran peak MAX v(rail)
.meas tran low MIN v(rail)
.meas tran imax MAX i(La)
.meas tran imin MIN i(La)
.meas tran iback MAX i(Lbat)
.meas tran iforth MIN i(Lbat)
.end
"""


def spice(text, names=('peak', 'low', 'imax', 'imin', 'iback', 'iforth')):
    S.WORK.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=S.WORK) as d:
        f = Path(d) / 'a.cir'; f.write_text(text); t = sp.run(['ngspice', '-b', str(f)], capture_output=True, text=True, timeout=300).stdout
    out = {}
    for line in t.splitlines():
        a = line.replace('=', ' ').split()
        if len(a) > 1 and a[0].lower() in names:
            try: out[a[0].lower()] = float(a[1])
            except ValueError: pass
    if set(names) - set(out): raise RuntimeError(t[-1500:])
    return out


def hand(v, i, c):
    """All winding energy, 3/4 L I^2 (I: peak of a balanced set), into c, nothing back to the battery."""
    return math.sqrt(v * v + 1.5 * L * i * i / c)


def stuck_amps(v, amp=.95): return amp * v / math.sqrt(3) / (R + RDS)


DELAYS = (-5e-3, -3e-3, -1e-3, -2e-4, 0., 1e-4, 3e-4, 1e-3, 3e-3, 5e-3, 1e-2, 2e-2)     # supply cut after reset, s
KITS = {'nothing added': dict(bulk=False), 'clamp resistor': dict(bulk=False, clamp=True), '1 mF beside the drives': {}, 'diode across the supply switch': dict(bulk=False, diode=True), 'diode and 1 mF': dict(diode=True), 'diode, 1 mF, battery gone': dict(diode=True, battery=False)}


def rail():
    """The delay sweep, worst of three rotor angles and of standing still and lowering."""
    jobs = [(dict(volts=v, load=n, kit=k, delay_ms=1e3 * d), d, a, dict(v=v, amp=amp, **kit)) for v in (33.6, 42.) for n, amp in (('stuck at full voltage', .95), ('working at 60 A', 60 * (R + RDS) * math.sqrt(3) / v)) for k, kit in KITS.items() for d in DELAYS for a in (.3, .8)]
    rows = []
    for tag, d, a, kw in jobs[Y.PART[0]::Y.PART[1]]:
        lead = 1.6e-3; r = lead + max(0., -d); w = spice(deck(kw.pop('v'), r + d, r, angle=a, speed=0. if a < .5 else 50., **kw)); rows.append(dict(tag, angle=a, **w))
    rows = Y.keep('order_rail', rows)
    if not rows: return
    g = {}
    for x in rows: k = (x['volts'], x['load'], x['kit'], x['delay_ms']); y = g.setdefault(k, dict(peak=0., amps=0.)); y['peak'] = max(y['peak'], x['peak']); y['amps'] = max(y['amps'], x['imax'], -x['imin'])
    out = [dict(volts=k[0], load=k[1], kit=k[2], delay_ms=k[3], **y) for k, y in g.items()]; S.save('order_rail', dict(rows=out, hand={str(v): dict(stuck_a=stuck_amps(v), ceramics_alone_v=hand(v, stuck_amps(v), CER), ceramics_alone_60a_v=hand(v, 60., CER), with_1mf_v=hand(v, stuck_amps(v), CER + BULK)) for v in (33.6, 42.)}))
    out.sort(key=lambda x: x['delay_ms'])
    for v in (33.6, 42.):
        for n in ('stuck at full voltage', 'working at 60 A'):
            for k in KITS: print(v, n, k, [round(x['peak'], 1) for x in out if (x['volts'], x['load'], x['kit']) == (v, n, k)])


def short():
    """One drive has already failed short across the supply. Its reset does nothing. How long may the battery feed it?"""
    out = {}
    for v in (33.6, 42.):
        for t in (1e-5, 1e-4, 1e-3, 4e-3, 2.8e-2):
            r = spice(f"""* two transistors on in one leg, 1 uH of cable, supply switch opens after {t}
Vb b0 0 {v}
Rbat b0 b1 {RB}
Lbat b1 bat {LB} IC=0
Dz 0 bat ZEN
Vcut sg 0 PWL(0 1 {t} 1 {t + 2e-6} 0)
Ss bat rail sg 0 FET
Cc rail 0 {CER} IC={v}
Ce rail ce {BULK} IC={v}
Re ce 0 .02
Vx xg 0 PWL(0 0 1u 1 {t + 1e-3} 1 {t + 1e-3 + 1e-6} 0)
Sx rail m xg 0 FET
Rx m 0 {RDS}
.model FET SW(Ron={RDS} Roff=1e6 Vt=.5 Vh=.05)
.model ZEN D(Is=1e-9 BV=80 Rs=5m)
.options reltol=1e-3 method=gear
.tran .5u {t + 2e-3} 0 {max(5e-7, min(5e-6, t / 50))} UIC
.meas tran imax MAX i(Lbat)
Bq 0 q I=i(Lbat)*i(Lbat)
Cq q 0 1 IC=0
.meas tran heat MAX v(q)
.meas tran after MAX v(rail) FROM={t + 1e-4} TO={t + 2e-3}
.end
""", ('imax', 'heat', 'after')); final = v / (RB + 3 * RDS); tau = LB / (RB + 3 * RDS)
            out[f'{v} V, cut after {1e3 * t:g} ms'] = dict(peak_a=r['imax'], i2t_a2s=r['heat'], rail_after_v=r['after'], hand_final_a=final, hand_i2t=final**2 * (t - 2 * tau * (1 - math.exp(-t / tau)) + tau / 2 * (1 - math.exp(-2 * t / tau))))
    S.save('order_short', dict(rows=out)); print(json.dumps(out, indent=0))


def neighbour(watts=250.):
    """A healthy drive on the same supply is braking its joint and returns power (250 W: the heavy joint, NEEDS.md R04). It stops when it is reset.
    By hand, with the supply cut and nothing else: V = sqrt(V0^2 + 2 P t / C), t from the cut until the reset has acted."""
    rows = []
    for v in (33.6, 42.):
        for name, bulk, diode, battery in (('nothing added', 0, 0, 1), ('1 mF beside the drives', 1, 0, 1), ('diode across the supply switch', 0, 1, 1), ('diode and 1 mF', 1, 1, 1), ('diode, 1 mF, battery gone', 1, 1, 0)):
            for d in DELAYS:
                r = 1e-3 + max(0., -d); cut = r + d; c = CER + (BULK if bulk else 1e-9)
                w = spice(f"""* {watts} W returned to the limb supply
Vb b0 0 {v}
Rbat b0 b1 {RB}
Lbat b1 {'bat' if battery else 'open'} {LB} IC=0
{'' if battery else 'Ropen open 0 1e6'}
Cb bat bs 2u IC={v}
Rs bs 0 .5
Vcut sg 0 PWL(0 1 {cut:.9g} 1 {cut + 2e-6:.9g} 0)
Ss bat rail sg 0 FET
Von on 0 PWL(0 1 {r + OFF:.9g} 1 {r + OFF + 1e-7:.9g} 0)
Bp 0 rail I={watts}/max(10,v(rail))*v(on)
Rleak rail 0 1e5
Cc rail 0 {CER} IC={v}
Ce rail ce {BULK if bulk else 1e-9} IC={v}
Re ce 0 .02
{'Ds rail bat BODY' if diode else ''}
.model FET SW(Ron={RDS} Roff=1e6 Vt=.5 Vh=.05)
.model BODY D(Is=1e-9 N=1.2 Rs=2m)
.options reltol=1e-3 method=gear
.tran 2u {max(cut, r) + 5e-4:.9g} 0 5u UIC
.meas tran peak MAX v(rail)
.end
""", ('peak',)); alone = max(0., r + OFF - (cut if battery else 0.))
                rows.append(dict(volts=v, kit=name, delay_ms=1e3 * d, peak=w['peak'], hand=None if diode and battery else math.sqrt(v * v + 2 * watts * alone / c)))
    S.save('order_neighbour', dict(watts=watts, rows=rows))
    for v in (33.6, 42.):
        for k in dict.fromkeys(r['kit'] for r in rows): print(v, k, [(round(x['peak'], 1), x['hand'] and round(x['hand'], 1)) for x in rows if (x['volts'], x['kit']) == (v, k)])


def timers(n=200000):
    """The hardware timers that finish the stop when the supervisor dies. RC delays with spread parts. together: both timers start when the supervisor
    dies. chain: the supply timer starts from the reset line itself, once it has really fallen."""
    g = np.random.default_rng(5); u = lambda s: 1 + g.uniform(-s, s, n)
    def rc(nominal, vth=.5): return nominal * u(.20) * u(.01) * np.log(1 / (1 - np.clip(vth * u(.05), 0, .99))) / math.log(1 / (1 - vth))       # 20 % capacitor, 1 % resistor, 5 % threshold. OUR CHOICE of parts
    lapse, grip, gap = rc(6e-3), rc(36e-3), rc(5e-3); fall = g.uniform(15e-6, 61e-6, n)
    together = rc(41e-3) - (grip + fall); chain = gap - 0 * fall
    out = dict(lapse_ms=[1e3 * lapse.min(), 1e3 * lapse.max()], brake_to_reset_ms=[1e3 * grip.min(), 1e3 * grip.max()], cut_after_reset_ms=dict(together=[1e3 * together.min(), 1e3 * together.max()], chain=[1e3 * chain.min(), 1e3 * chain.max()]), share_cut_before_1ms=dict(together=float((together < 1e-3).mean()), chain=float((chain < 1e-3).mean())), hand_chain_min_ms=1e3 * 5e-3 * .8 * .99 * math.log(1 / (1 - .475)) / math.log(2))
    S.save('order_timers', out); print(json.dumps(out))


if __name__ == '__main__':
    for p in sys.argv[1:] or ('rail', 'short', 'neighbour', 'timers'): globals()[p]()
