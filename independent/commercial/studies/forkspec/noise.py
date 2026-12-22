"""Does a finger still hold its force when the new amplifier's own noise is added? SPDX-License-Identifier: MIT

From the repository root, with PYTHONPATH=. :
    independent/commercial/bin/light python3 -B -m independent.commercial.studies.forkspec.noise NAME ...     (one case, 75 s each)
    independent/commercial/bin/light python3 -B -m independent.commercial.studies.forkspec.noise work         (QUIETHW's deciding test on this copy; repeat, or run three, until "nothing left")
    independent/commercial/bin/light python3 -B -m independent.commercial.studies.forkspec.noise save         (both write noise.json)

VENDOR CODE EXECUTED (moteus c1 control code) on OUR simulated finger, with the copied board's 20 mohm and gain 20. It repeats the `shunt20` case of studies/quiethw/robust.py,
imported and not changed: same 12 units at each of four object stiffnesses, same gains, only more noise per reading. FAST NOISE ONLY, like that case. No slow noise, no noise that repeats in a cycle.
The amplifier: INA296A2, SBOSA04D p. 4 to 7: gain 20, 49 nV per root Hz, 1.1 MHz. Whether the old amplifier's share leaves the 2.1 codes is unknown, so it is added on top: the pessimistic way."""
import json, math, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; FILE = HERE / 'noise.json'
def amplifier_A(shunt=.02, density=49e-9, hz=1.1e6): return density * math.sqrt(hz * math.pi / 2) / shunt          # one-pole amplifier: its noise bandwidth is pi/2 times its -3 dB point
def codes(shunt=.02, gain=20): return amplifier_A(shunt) / (3.3 / 4096 / (shunt * gain))
def total(base, k=1.): return math.hypot(base, k * codes())
CASES = {'as in QUIETHW': lambda: 2.1, 'with the amplifier': lambda: total(2.1), 'with twice the amplifier noise': lambda: total(2.1, 2.), 'noisy board, 4.5 codes, with the amplifier': lambda: total(4.5)}
def score(name):
    from independent.commercial.studies.quiethw import robust as R
    c = CASES[name](); R.CASES['shunt20'] = ('shunt10', R.A / 10, c); r = R.rows('shunt20', True)
    return dict(case=name, codes=round(c, 3), n=sum(x['n'] for x in r), ok=sum(x['ok'] for x in r), by_object={f"{x['object_n_per_m']:g} N/m": x['ok'] for x in r}, swing50_mN=[x['swing50_mn'] for x in r])
KINDS = {'repeats in a cycle': ('middle', 'cycle'), 'new at every reading': ('middle', 'conversion')}; COPY = 'c1 copy, 20 mOhm, INA296A2'
def deciding():
    """studies/quietfw/equal.py with one more board in its list: same search, same fresh units, same middle noise with its slow and repeating parts. Its files are not touched and its runs are kept apart."""
    from independent.commercial.studies.quietfw import equal as E
    old = E.N.model; E.N.BOARDS['copy'] = (.02, 3.3, 1.1e6); E.DRIVES[COPY] = ('c1', 'copy', 20, 1, .02); E.RUNS = Path(__file__).resolve().parents[2] / 'build/forkspec/equal'; E.CELLS.clear()
    def model(board, *a, **k): m = old(board, *a, **k); return {**m, 'amp': m['amp'] * 49 / 40, 'lf': m['lf'] * 49 / 40} if board == 'copy' else m      # equal.py assumes 40 nV per root Hz
    E.N.model = model
    for n, z in KINDS.items(): E.cell(n, 'force', 'cable', z, (COPY,), range(430, 442), E.HARD)
    return E
def save(rows=None, tests=None):
    d = json.loads(FILE.read_text()) if FILE.exists() else dict(rows=[], deciding=[])
    d.update(label='vendor code executed on our simulated finger', amplifier_mA_per_reading=round(1e3 * amplifier_A(), 3), amplifier_codes=round(codes(), 3)); new = {r['case'] for r in rows or []}
    d['rows'] = sorted([r for r in d['rows'] if r['case'] not in new] + (rows or []), key=lambda r: r['codes']); d['deciding'] = tests or d.get('deciding', []); FILE.write_text(json.dumps(d, indent=1) + '\n')
def main():
    if sys.argv[1:] == ['work']: return deciding().work([])
    if sys.argv[1:] == ['save']: r = deciding().gather(); save(tests=[{k: v for k, v in x.items() if k != 'err'} for x in r]); return print([(x['cell'], x['object_n_per_m'], x['ok'], x['n']) for x in r])
    for name in sys.argv[1:] or CASES: x = score(name); save([x]); print(x, flush=True)
if __name__ == '__main__': main()
