"""Do two stock current loops hold the ironless motor at up to 3,000 electrical turns a second? Writes highspeed.json.
Run: bin/light studies/ripple/build_vesc.sh          (once; about 10 s)
     bin/light python3 -m studies.ripple.highspeed   (about 20 s, one thread, from independent/commercial)
VENDOR CODE EXECUTED for the controller; motor, bridge and sensors are OUR SIMULATION. The VESC part links
GPL-3.0-or-later code. 'ideal' has a noiseless converter and no unit errors; 'units' are the first three of
'confirmation' and nothing was tuned on them. moteus's sample-to-duty delay is derived by its adapter, not
documented by the maker, and matters here.
VESC: the maker states about 25 us per calculation (adapters/vesc/README.md). At 30 kHz PWM that misses the first chance to load the
new duty at 16.7 us, so it loads at 33.3 us: latch_halves = 2. The first version of this file used 16.7 us. It is kept as a comparison."""
import cmath, json, math
from bench import bm
from . import ripple as r

M = r.MOTORS['STM51-4Y']; IQ = M['i_cont']; VESC = r.HERE.parents[1] / 'build/ripple/libvesc_ripple.so'; CHOKE = 33e-6
MOTEUS = ('libmoteus', 'moteus_c1', .002)
SETS = [('moteus c1', *MOTEUS, {'pwm_hz': 25e3, 'csa_gain': 10}), ('moteus c1', *MOTEUS, {'pwm_hz': 30e3, 'csa_gain': 10}),
        ('VESC 6', str(VESC), 'vesc6', .0005, {'f_zv': 60e3, 'latch_halves': 2}),
        ('VESC 6, delay too short', str(VESC), 'vesc6', .0005, {'f_zv': 60e3})]


def held_voltage(rpm, delay, period, l, r_=.385, amps=IQ, n=2000):
    """Hand model of what the drive cannot see. The voltage stands still for one period while the rotor turns under it, so the current
    is right at the reading and wrong on average. Returns the true mean (q, d) when the reading says (amps, 0). No switching, no dead time."""
    w = rpm * math.pi / 30 * M['pp']; e = M['kt'] / (1.5 * M['pp']) * w; a = -r_ / l; back = lambda t: -1j * e * cmath.exp(1j * w * t) / (r_ + 1j * w * l)
    flow = lambda i, v, t0, t1: (i - v / r_ - back(t0)) * cmath.exp(a * (t1 - t0)) + v / r_ + back(t1)
    d = delay % period; late = cmath.exp(-1j * w * period)
    end = lambda v: flow(flow(1j * amps, v * late, 0, d), v, d, period) - 1j * amps * cmath.exp(1j * w * period)
    v = -end(0) / (end(1) - end(0)); i, s, h = 1j * amps, 0, period / n              # the held voltage that repeats, turned by one period
    for k in range(n):
        i = flow(i, v * late if (k + .5) * h < d else v, k * h, (k + 1) * h); s += i * cmath.exp(-1j * w * (k + 1) * h) / n
    return s.imag, s.real


def heat_share(iq, id_, extra):
    """Winding heat over the maker's rated heat, and the torque left if the request is cut until that heat is met."""
    rated = 1.5 * M['r'] * M['i_cont'] ** 2; mean = 1.5 * M['r'] * (iq ** 2 + id_ ** 2)
    return (mean + extra) / rated, M['kt'] * iq * math.sqrt(max(0., rated - extra) / mean)


def one(lib, stage, shunt, opt, ext, rpm, unit=None, dead=None):
    bm.MOTORS['A4Y'] = dict(pole_pairs=M['pp'], r_ohm=M['r'], path_ohm=.005, l_h=M['l'] + ext, kt_nm_a=M['kt'], vbus=48,
                            i_max_a=20, abs_a=.02, band_a=.01, rotor_j=M['j'])
    dev = {'sense': {'noise_codes': 0}, 'encoder': {'cpr': 1 << 20}} if unit is None else bm.device('confirmation', unit, 3.3 / shunt / opt.get('csa_gain', 20))
    more = bm.merge(bm.merge(dev, bm.stage(stage)), {**({'board': {'deadtime_s': dead}} if dead is not None else {}), 'options': opt, 'windows': [{'t0': .12, 't1': .19}],
        'commands': [{'t': 0, 'mode': 'current', 'iq_a': 0}, {'t': .05, 'mode': 'current', 'iq_a': IQ}]})
    x = bm.run(bm.case(lib, 'A4Y', speed=rpm * math.pi / 30, duration=.2, more=more))
    if not x.ok: return dict(ok=False, why=x.err or 'refused')
    w = x.win(); live = bool(x['enabled_end']) and x['disabled_t'] is None
    extra = 1.5 * M['r'] * (w['i2'] - w['iq']**2 - w['id']**2)
    return dict(ok=True, live=live, fault=x['tele_fault'], stopped_at_s=x['disabled_t'], iq=w['iq'], id=w['id'], told_iq=w['tele_iq'], extra_heat_w=extra if live else None,
                **(dict(zip(('heat_over_rated', 'torque_at_rated_heat_nm'), heat_share(w['iq'], w['id'], extra))) if live and ext else {}))


def main():
    rows = []
    for n, lib, st, sh, opt in SETS:
        f = opt.get('pwm_hz') or opt['f_zv'] / 2
        for rpm in (4000, 6000, 8000, 10000):
            for ext in (0., CHOKE):
                for u in (None, 0, 1, 2) if ext and rpm in (4000, 10000) else (None,):
                    rows.append(dict(drive=n, carrier_hz=f, rpm=rpm, choke=bool(ext), unit='ideal' if u is None else u, asked_iq=IQ,
                                     open_loop_ripple_w=r.cycle({**M, 'l': M['l'] + ext}, f, rpm, IQ, 48.)['ripple_w'], **one(lib, st, sh, opt, ext, rpm, u)))
    edge = one(*SETS[2][1:], CHOKE, 10000, dead=0.)
    held = {str(n): dict(delay_16_7us=held_voltage(n, .5 / 30e3, 1 / 30e3, M['l'] + CHOKE), delay_33_3us=held_voltage(n, 1 / 30e3, 1 / 30e3, M['l'] + CHOKE)) for n in (4000, 10000)}
    hand = {f'{f/1e3:.0f} kHz, new voltage after {h} half-periods, {1e6*e:.0f} uH added': r.unstable_rpm(M, f, h, e) for f, h in ((25e3, 1), (30e3, 2)) for e in (0., CHOKE)}
    (r.HERE / 'highspeed.json').write_text(json.dumps(dict(label='vendor code executed on our simulated bench', command='bin/light python3 -m studies.ripple.highspeed',
        faults='moteus 51 = estimated transistor over-temperature (fw/error.h:55); VESC 4 = absolute over-current', hand_model_runs_away_from_rpm=hand, hand_model_true_mean_q_d_a=held, vesc_10000_rpm_with_inductors_and_no_dead_time=edge, rows=rows), indent=1) + '\n')
    for x in rows: print({k: (round(v, 2) if isinstance(v, float) else v) for k, v in x.items()})
    print(hand, held, edge)


if __name__ == '__main__': main()
