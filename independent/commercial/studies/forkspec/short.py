"""Which way of fitting larger sense resistors survives a shorted motor lead on a c1 copy? SPDX-License-Identifier: MIT

    bin/light python3 -B -m studies.forkspec.short grid        (from independent/commercial; about a minute; writes short_grid.json)
    bin/light python3 -B -m studies.forkspec.short draws SHARE (0, 1, 2; writes short_draws_SHARE.json)
    bin/light python3 -B -m studies.forkspec.short supply SHARE (0, 1, 2; the supply at the capacitors in the same shorts, as built and with a stronger supply diode; writes short_supply_SHARE.json)
OUR SIMULATION, with the short study's circuit copied unchanged into snap/ (hashes in snap/version.json). New here: the resistor moved into the motor lead of a c1, read by an INA296,
with only the driver chip's own transistor-voltage trip left (the chip's sense pins are tied to ground, so its second trip is gone), and 5 mohm in the old place under random guesses."""
import json, sys
from pathlib import Path
from .snap import draws as D, facts as F, spice as S
S.WORK = Path(__file__).resolve().parents[2] / 'build/forkspec/spice'
HERE = Path(__file__).resolve().parent; LEADS = (5e-8, 1e-7, 2e-7, 5e-7, 1e-6, 2e-6)
IN = dict(inline=True, pin_s=30., pin_t=30.)           # INA296: +-30 V across its inputs, SBOSA04D p. 4
F.BOARD['c1in'] = dict(F.BOARD['c1'], **IN)
VDS = {n: {k: v for k, v in s.items() if k != 'sen'} for n, s in (('typical', F.SET['c1_best']), ('late', F.late('c1_best')))}
BOTH = dict(typical=F.SET['c1_best'], late=F.late('c1_best'))
TRY = [('c1in', 5., 'none'), ('c1in', 20., 'none'), ('c1in', 40., 'none'), ('c1', 5., 'rc diode'), ('c1', 20., 'rc diode + phase power diode')]
def tidy(r): return {k: (float(f'{v:.4g}') if isinstance(v, float) else v) for k, v in r.items() if k not in ('sense_J', 'fet_J', 'breakdown_J')}
SUPPLY, CHIP = 51., 65.                                # most the c1's supply may reach, moteus docs/reference/hardware.md:17; most the driver chip's supply and drain pins may see, SLVSDJ3D p. 12
SMCJ28A = dict(tvs_v=34.4 * (1 + .00098 * 60), tvs_r=(45.4 - 34.4) / 33.)      # Vishay SMCJ p. 2: highest breakdown 34.4 V, 45.4 V at 33 A, 0.098 % per C; here at 85 C. It conducts from 31.1 V, so only for a 24 V finger supply
def at_capacitors(share):
    """Two places have two limits. rail_max in the other files is at the transistors, past 2 to 10 nH of board, where a turn-off spike of some nanoseconds sits. Here the same shorts are run once more and read at the capacitors, the board's own supply.
    The copied circuit file stays unchanged: its deck text is altered on the way to ngspice."""
    deck, keep, out = S.deck, F.FET['c1'], []; swap = lambda *a, **k: deck(*a, **k).replace('v(sb) v(rail) v(a)', 'v(sb) v(vb) v(a)')
    stored = {(r['draw'], r['board'], r['r_mohm'], r['protect']): r for r in json.loads((HERE / f'short_draws_{share}.json').read_text())['rows']}
    try:
        for k in range(D.N):
            d, F.FET['c1'], over, trip = D.draw(share, k)
            for (b, r, p), extra in ((TRY[1], None), (TRY[4], None), (TRY[1], SMCJ28A)):
                a = (b, d['fault'], d['lead'], r / 1e3); o = {**over, **(extra or {})}; S.deck = deck
                x = stored[k, b, r, p] if not extra else S.case(*a, {n: v for n, v in trip.items() if n != 'sen'}, p, window=24e-6, tail=10e-6, **o)[0]
                S.deck = swap; off = F.T0 + x['off_us'] * 1e-6; w = S.run(*a, off, off + 10e-6, p, **o)
                out.append(dict(draw=k, share=share, board=b, r_mohm=r, protect=p, diode='SMCJ28A' if extra else 'as built', battery_V=round(o['v'], 2), at_transistors_V=round(x['rail_max'], 2), at_capacitors_V=round(float(w['rail'][w['t'] > F.T0].max()), 2)))
    finally: F.FET['c1'], S.deck = keep, deck
    (HERE / f'short_supply_{share}.json').write_text(json.dumps(dict(label='our simulation', rows=out), separators=(',', ':')).replace('},{', '},\n{') + '\n'); print(share, supply_count(out))
def supply_count(rows):
    out = {}
    for r in rows: out.setdefault(f"{r['board']} {r['r_mohm']:g} {r['protect']}, {r['diode']}", []).append(r)
    return {k: dict(cases=len(v), most_at_capacitors_V=max(r['at_capacitors_V'] for r in v), over_51_V=sum(r['at_capacitors_V'] > SUPPLY for r in v), over_80_pct_of_51_V=sum(r['at_capacitors_V'] > .8 * SUPPLY for r in v),
                    most_at_transistors_V=max(r['at_transistors_V'] for r in v), at_transistors_over_65_V=sum(r['at_transistors_V'] > CHIP for r in v), at_transistors_over_80_pct_of_65_V=sum(r['at_transistors_V'] > .8 * CHIP for r in v)) for k, v in out.items()}
def grid():
    out = []
    for f in ('pp', 'pg', 'pv'):
        for l in LEADS:
            for r in (5e-3, 20e-3, 40e-3):
                first = None
                for c in VDS:
                    row, first = S.case('c1in', f, l, r, VDS[c], first_pass=first, window=24e-6, tail=10e-6); out.append(tidy(dict(corner=c) | row))
    (HERE / 'short_grid.json').write_text(json.dumps(dict(label='our simulation', rows=out), separators=(',', ':')).replace('},{', '},\n{') + '\n'); say(out)
def draws(share):
    keep = F.FET['c1']; out = []
    try:
        for k in range(D.N):
            d, F.FET['c1'], over, trip = D.draw(share, k)
            for b, r, p in TRY:
                t = {a: v for a, v in trip.items() if a != 'sen' or b == 'c1'}
                x, _ = S.case(b, d['fault'], d['lead'], r / 1e3, t, p, window=24e-6, tail=10e-6, **over); out.append(tidy(dict(draw=k, share=share) | x))
    finally: F.FET['c1'] = keep
    (HERE / f'short_draws_{share}.json').write_text(json.dumps(dict(label='our simulation', rows=out), separators=(',', ':')).replace('},{', '},\n{') + '\n'); say(out)
def count(rows):
    """Per board: cases, never tripped, over a printed limit, without 20 % margin on the driver chip's pins (the supply is in supply_count), and the worst figures."""
    out = {}
    for r in rows: out.setdefault(f"{r['board']} {r['r_mohm']:g} {r['protect']}", []).append(r)
    return {k: dict(cases=len(v), untripped=sum(x['off_us'] is None for x in v), fail=sum(not S.verdict(x) for x in v), thin=sum(not S.verdict(x, .8) for x in v), sh_min=min(x['sh_min'] for x in v), pin=max(max(x['pin_max'], -x['pin_min']) for x in v),
                    fet_A=max(x['fet_A'] for x in v), rail_max=max(x['rail_max'] for x in v), rail_min=min(x['rail_min'] for x in v)) for k, v in out.items()}
def say(rows):
    for k, v in count(rows).items(): print(k, v)
def main(): grid() if sys.argv[1] == 'grid' else dict(draws=draws, supply=at_capacitors)[sys.argv[1]](int(sys.argv[2]))
if __name__ == '__main__': main()
