"""Noise budget for the phase-current reading of moteus boards and of Revision E's planned small-motor board.
    bin/light python3 -B -m studies.quietfw.budget        (from independent/commercial) writes budget.json
SPDX-License-Identifier: MIT.  ESTIMATE built from data sheets and drawings; the maker's n1 and x1 figures are the only measurements.

Sources (sha256 starts, files in data/raw/schematics): DRV8323 SLVSDJ3D 1f0e4231 p. 16-17 (gain, 10 MHz unity-gain bandwidth, offset drift
10 uV/K; NO noise figure); DRV8353 SLVSDY6A 8bb3a1d2, used on n1, x1, r5 (same); STM32G474 DS12288 Rev 6 b018e20d table 71 (67.3 dB typical SNR
with several converters), table 68 (65 dB minimum), table 66 (52 MHz limit with all converters running); INA240 docs/datasheets (40 nV/rtHz);
INA241A3 39 nV/rtHz, 1.1 MHz from docs/rev-e/READOUT.md and reve/lab/instrument.py at e77d0b5. Boards: vendor/moteus/hw/*/current_sense,
22 ohm and 1000 pF per output on all four; shunts 2 mohm (c1) and 0.5 mohm (n1, r5, x1)."""
import json, math
from pathlib import Path

HERE = Path(__file__).resolve().parent
UGB = 10e6                                   # DRV8323 and DRV8353 unity-gain bandwidth, typical
# Typical time to settle within 1% after a 0.5 V step, s: DRV8323 SLVSDJ3D p. 16; DRV8353 SLVSDY6A p. 14. For one pole that is ln(100) time
# constants. It gives about 2.4 times (DRV8323) or 1.5 times (DRV8353) the bandwidth that UGB / gain gives. Both figures are typical and both are
# on the same sheet, so the truth is unknown; the wider one (more noise) is the default since the review of 2026-12-22.
SETTLE = {'DRV8323': {20: 600e-9, 40: 1200e-9}, 'DRV8353': {20: 1000e-9, 40: 2000e-9}}; CHIP = {'c1': 'DRV8323', 'r4.11': 'DRV8353', 'n1': 'DRV8353', 'r5': 'DRV8353', 'x1': 'DRV8353'}
RC = 22 * 1000e-12                           # output filter
SNR = 67.3                                   # dB
ADC = 4096 / 2 / math.sqrt(2) / 10 ** (SNR / 20)      # RMS codes; includes rounding (0.29)
BOARDS = {'c1': (.002, 3.3, None), 'c1 20 mOhm': (.02, 3.3, None), 'r4.11': (.0005, 3.3, None), 'n1': (.0005, 3.3, None), 'r5': (.0005, 3.3, None), 'x1': (.0005, 3.3, None), 'reve': (.005, 5., 1.1e6)}   # shunt, converter span, amplifier bandwidth if fixed
# density nV/rtHz of the amplifier, 1/f corner Hz, total RMS codes at gain 20 that the board shows (None: only what the parts explain)
LEVELS = {'low': (40, 100, None), 'middle': (40, 1e3, 2.06), 'high': (40, 1e4, 4.5)}


def bandwidth(board, gain, rule='settling'):
    if rule == 'unity': return UGB / gain
    return math.log(100) / (2 * math.pi * SETTLE[CHIP[board.split()[0]]][gain])


def parts(board, gain=20, density=40., corner=1e3, rule='settling'):
    """Codes RMS from the converter, from the amplifier's wide noise, and per decade of its 1/f noise; and the amplifier's memory time."""
    shunt, span, bw = BOARDS[board]; code = span / 4096; bw = bw or bandwidth(board, gain, rule); g = density * 1e-9 * gain / code
    return dict(ma_per_code=1e3 * code / shunt / gain, adc=ADC, amp=g * math.sqrt(math.pi / 2 * bw), lf=g * math.sqrt(corner * math.log(10)), dec=round(math.log10(corner)), tau=1 / (2 * math.pi * bw) + (0 if board == 'reve' else RC))


def excess(level, rule='settling'):
    """What the parts do not explain, in codes, at the gain of 20 where the maker measured."""
    d, c, total = LEVELS[level]
    if total is None: return 0.
    p = parts('n1', 20, d, c, rule); return math.sqrt(max(0., total**2 - p['adc']**2 - p['amp']**2))


def model(board, gain, level, kind='cycle', enters='after', rule='settling'):
    """Front-end options for front.cpp. kind: does the unexplained part change with every conversion or only every switching cycle?
    enters: after the amplifier (same codes at any gain) or before it (the same volts at the resistor on every board, so codes double
    from gain 20 to 40, and are 1.65 times higher on Revision E at gain 50 and a 5 V converter)."""
    d, c, _ = LEVELS[level]; p = parts(board, gain, d, c, rule); e = excess(level, rule) * (gain / 20 * 3.3 / BOARDS[board][1] if enters == 'before' else 1)
    return dict(adc=math.hypot(p['adc'], e if kind == 'conversion' else 0), amp=p['amp'], tau=p['tau'], cyc=e if kind == 'cycle' else 0, lf=p['lf'], dec=p['dec'], ma_per_code=p['ma_per_code'])


def averaged(m, n, dt, percyc=None):
    """RMS codes left after averaging n conversions dt apart. Amplifier noise has memory tau, so close readings repeat it."""
    r = math.exp(-dt / m['tau']); same = sum((n - abs(k)) * r ** abs(k) for k in range(-n + 1, n)) / n**2
    cycles = n / percyc if percyc else 1
    return math.sqrt(m['adc']**2 / n + m['amp']**2 * same + m['cyc']**2 / cycles)


def true_current(phase_ma, hz, rate):
    """RMS of the real q-axis current when a loop of bandwidth hz follows readings with white noise of phase_ma per lead."""
    a = 1 - math.exp(-2 * math.pi * hz / rate); return math.sqrt(2 / 3) * phase_ma * math.sqrt(a / (2 - a))


def slow_current(m, hz):
    """RMS of the real q-axis current from the 1/f part: every decade below the loop bandwidth passes whole."""
    return math.sqrt(2 / 3) * m['lf'] * m['ma_per_code'] * math.sqrt(min(m['dec'], math.log10(hz)))


CONV = lambda cycles=2.5, clock=42.5e6: (cycles + 12.5) / clock
RCONV = 5e-5 / 75


def main():
    out = dict(label='estimate', adc_codes=ADC, adc_codes_minimum_spec=ADC * 10 ** ((SNR - 65) / 20), check={}, **{'c1': {}, 'unity-gain rule': {}}, oversample=[])
    for b in ('n1', 'x1', 'r4.11'):
        for rule in ('settling', 'unity'): out['check'][f'{b}, {rule}'] = {str(d): math.hypot(ADC, parts(b, 20, d, rule=rule)['amp']) for d in (20, 40, 100)}
    out['check']['measured codes'] = {'n1 quiet channels': [1.87, 2.15], 'n1 one channel near zero current': [4.2, 4.7], 'r4.11 quiet channels': [1.64, 1.84], 'x1 maker statement, if its three leads are independent': 4.5, 'x1, if they move together': .62 / 3 / .0806}
    for rule in ('settling', 'unity'):
     for b, g in (('c1', 20), ('c1', 40), ('c1 20 mOhm', 40), ('n1', 40), ('r5', 40), ('reve', 50)):
        for lv in LEVELS:
            for kind in ('conversion', 'cycle') if lv != 'low' else ('cycle',):
                m = model(b, g, lv, kind, rule=rule); k = m['ma_per_code']; n, dt, pc = (75, RCONV, 25) if b == 'reve' else (1, 1e-6, None); one = averaged(m, 1, 1e-6)
                r = dict(codes=one, ma=one * k, slow_1_100hz_ma=m['lf'] * math.sqrt(min(2, m['dec'])) * k)
                if b == 'reve': r['per update, 75 readings'] = averaged(m, n, dt, pc) * k
                else: r.update({f'{n} conversions': averaged(m, n, CONV()) * k for n in (4, 16)})
                out['c1' if rule == 'settling' else 'unity-gain rule'][f'{b} gain {g} {lv} {kind}'] = r
    # processor time and duty: an oversampled reading finishes n conversions after a trigger 0.35 us (latest) past the centre
    for n in (1, 2, 4, 8, 16, 32):
        t = n * CONV() if n > 1 else 15 / 85e6; need = max(2.5e-6, .6e-6 + n * CONV() if n > 1 else 0)
        row = dict(n=n, us=1e6 * t, extra_cycles=round(170e6 * (t - 15 / 85e6)))
        for hz in (30000, 20000): row[f'share of step at {hz}'] = (3946 + row['extra_cycles']) / (170e6 / hz); row[f'usable voltage at {hz}'] = 2 * (.5 - need * 2 * hz)
        out['oversample'].append(row)
    (HERE / 'budget.json').write_text(json.dumps(out, indent=1, default=float) + '\n'); print(json.dumps(out, indent=1))


if __name__ == '__main__': main()
