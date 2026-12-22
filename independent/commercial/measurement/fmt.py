"""The bench CSV format: reading, writing and refusing bad recordings. SPDX-License-Identifier: MIT

One file is one test session on one drive. Lines that start with '#' are 'key: value' notes. Then one line
of column names, then numbers. Every column name ends in its unit, and only the listed units are accepted.
A recording that breaks a rule is INVALID. It is never scored as a pass or a fail.
"""
from dataclasses import dataclass, field
import io, math
import numpy as np

G = 9.80665
ALWAYS = ('bench_csv', 'test', 'date_utc', 'drive', 'unit_id', 'synthetic', 'bus_v', 'look')

# column: (lowest, highest believable value). Text columns have None.
LOAD = {'seg': None, 'force_n': (-500, 500), 'known_n': (0, 500)}     # seg: zero, known, run, zero_end, and pair_zero in touch
SPEC = {
    'noise': dict(cols={'t_s': (0, 1e5), 'rep': (0, 999), 'id_a': (-30, 30), 'iq_a': (-30, 30), 'temp_c': (0, 120)},
                  head=('rates_hz', 'control_hz', 'joint', 'motor'), signal=('id_a', 'iq_a')),
    'friction': dict(cols={'t_s': (0, 1e5), 'rep': (0, 999), 'mass_kg': (0, 10), 'angle_rad': (-1.6, 1.6), 'i_a': (-100, 100)},
                     head=('rate_hz', 'arm_m', 'kt_out_nm_a', 'i_err_a', 'i_drift_a', 'i_limit_a'), signal=('i_a', 'angle_rad')),
    'torque': dict(cols={'t_s': (0, 1e5), 'rep': (0, 999), **LOAD, 'i_a': (-100, 100)},
                   head=('rate_hz', 'arm_m', 'kt_out_nm_a', 'i_limit_a', 'force_range_n'), signal=('i_a', 'force_n')),
    'steps': dict(cols={'t_s': (0, 1e5), 'rep': (0, 999), **LOAD, 'by': None, 'state': None, 'sign': (-1, 1), 'i_a': (-100, 100)},
                  head=('rate_hz', 'arm_m', 'kt_out_nm_a', 'step_a', 'weight_n', 'force_range_n'), signal=('force_n',)),
    'touch': dict(cols={'t_s': (0, 1e5), 'rep': (0, 999), **LOAD, 'arm': None, 'i_loop_a': (-30, 30), 'i_sent_a': (-30, 30), 'i_a': (-30, 30)},
                  head=('rate_hz', 'own_error_a', 'friction_nm', 'arm_m', 'weight_err_n', 'force_range_n'), signal=('force_n', 'i_a')),
    'latency': dict(cols={'rep': (0, 999), 'kind': None, 'sent_s': (0, 1e6), 'seen_s': (0, 1e6), 'step_a': (-30, 30), 'i_seen_a': (-60, 60)},
                    head=('period_s', 'computer_load'), signal=()),
    'cut': dict(cols={'t_s': (0, 1e5), 'rep': (0, 999), 'kind': None, 'open': (0, 1), 'bus_v': (-1, 100), 'supply_a': (-20, 60), 'i_a': (-100, 100)},
                head=('rate_hz', 'supply_v', 'bus_c_f', 'energy_j', 'safe_v', 'dead_v', 'range_v'), signal=('bus_v', 'i_a')),
    'freeze': dict(cols={'t_s': (0, 1e5), 'rep': (0, 999), 'kind': None, 'open': (0, 1), 'i_a': (-100, 100)},
                   head=('rate_hz', 'halted_by'), signal=('i_a',)),
    'heat': dict(cols={'t_s': (0, 1e5), 'rep': (0, 999), 'i_a': (-100, 100), 'temp_c': (0, 200)},
                 head=('rate_hz', 'hold_a', 'ambient_c'), signal=('temp_c',)),
}
TEXT = ('seg', 'by', 'state', 'arm', 'kind')
NUMERIC = {h for s in SPEC.values() for h in s['head']} - {'joint', 'motor', 'rates_hz', 'computer_load', 'halted_by'} | {'bus_v', 'look'}


@dataclass
class Rec:
    head: dict
    col: dict
    problems: list = field(default_factory=list)

    @property
    def test(self): return self.head.get('test')

    def num(self, k): return float(self.head[k])

    def pick(self, mask): return Rec(self.head, {k: v[mask] for k, v in self.col.items()})


def write(rec, path=None):
    out = io.StringIO()
    for k, v in rec.head.items(): out.write(f'# {k}: {v}\n')
    names = list(rec.col)
    out.write(','.join(names) + '\n')
    text = [v.astype(str) if v.dtype.kind in 'US' else np.where(np.isfinite(v.astype(float)), np.char.mod('%.7g' if k not in ('t_s', 'sent_s', 'seen_s') else '%.12g', v.astype(float)), '')
            for k, v in rec.col.items()]
    for row in zip(*text): out.write(','.join(row) + '\n')
    if path is None: return out.getvalue()
    with open(path, 'w') as f: f.write(out.getvalue())


def read(path):
    """Parse only. Every rule lives in check(), so a bad file still comes back with its list of problems."""
    head, names, rows, bad = {}, None, [], 0
    with (open(path, encoding='utf-8-sig') if not isinstance(path, io.StringIO) else path) as f:
        for line in f:
            line = line.strip()
            if not line: continue
            if line[0] == '#':
                k, _, v = line[1:].partition(':')
                head[k.strip()] = v.strip()
            elif names is None: names = [x.strip() for x in line.split(',')]
            else:
                r = line.split(',')
                if len(r) == len(names): rows.append(r)
                else: bad += 1
    rec = Rec(head, {})
    if bad: rec.problems.append(f'broken rows: {bad} lines have the wrong number of values')
    for k, v in zip(names or [], np.array(rows, dtype=str).T if rows else [[]] * len(names or [])):
        if k in TEXT: rec.col[k] = np.char.strip(np.asarray(v, dtype=str)); continue
        try: rec.col[k] = np.array([float(x) if x.strip() else math.nan for x in v])
        except ValueError: rec.problems.append(f'not a number in column {k}'); rec.col[k] = np.full(len(rows), math.nan)
    return rec


def piled_up(x):
    """True when many samples sit exactly on the highest or lowest value, as a clipped channel does. Compares the end
    value with its neighbour, so a coarse but unclipped reading passes. A flat signal with no spread is judged elsewhere."""
    v, n = np.unique(x[np.isfinite(x)], return_counts=True)
    if len(v) < 5: return False
    return any(a >= max(10, .002 * n.sum()) and a > 4 * b for a, b in ((n[-1], n[-2]), (n[0], n[1])))


def check(rec):
    """All reasons this recording cannot be scored. Empty means it may be scored."""
    p, h, c = list(rec.problems), rec.head, rec.col
    if h.get('bench_csv') != '1': return p + ['not a bench_csv version 1 file']
    if h.get('test') not in SPEC: return p + [f"unknown test name {h.get('test')!r}"]
    s = SPEC[h['test']]
    miss = [k for k in ALWAYS + s['head'] if not h.get(k)]
    if miss: p.append('missing note: ' + ', '.join(miss))
    if h.get('synthetic') not in ('yes', 'no'): p.append("missing note: synthetic must be yes or no")
    for k in ('bus_v', 'look') + s['head']:
        if k in NUMERIC and h.get(k):
            try:
                if not math.isfinite(float(h[k])): raise ValueError
            except ValueError: p.append(f'note {k} is not a number')
    if str(h.get('look')) not in ('1', '2'): p.append('look: only a first look and one extension are allowed. More looks break the 95% promise')
    if str(h.get('look')) == '2' and not h.get('first_look_sha256'): p.append('look: an extension must hold all the data of the first look and name its file code in first_look_sha256')
    gone, extra = [k for k in s['cols'] if k not in c], [k for k in c if k not in s['cols']]
    if gone or extra: p.append(f'columns: missing {gone}, not recognised {extra}. Names carry units, so i_ma is not i_a')
    if p: return p
    if not len(c['rep']): return ['no data']
    for k, lim in s['cols'].items():
        if lim is None: continue
        x = c[k]; seen = np.isfinite(x)
        if k not in ('known_n', 'seen_s', 'i_seen_a') and not seen.all(): p.append(f'blank values in {k}')
        if seen.any() and (x[seen].min() < lim[0] or x[seen].max() > lim[1]):
            p.append(f'units: {k} runs from {x[seen].min():.4g} to {x[seen].max():.4g}, outside {lim[0]} to {lim[1]}')
    if 't_s' in c:
        dt = np.diff(c['t_s'])
        if (dt <= 0).any(): p.append('time goes backwards or repeats')
        else:
            same = np.diff(c['rep']) == 0
            for k in ('mass_kg', 'seg', 'kind', 'arm', 'state', 'by'):
                if k in c: same &= c[k][1:] == c[k][:-1]
            m = np.full(len(dt), float(np.median(dt)))
            if h['test'] == 'noise':                              # runs may use different rates, so each is judged by its own
                try: want = np.array([1 / float(x) for x in h['rates_hz'].split()])
                except (ValueError, ZeroDivisionError): return p + ['note rates_hz must list numbers, such as 20000 500']
                for r in np.unique(c['rep']): k = (c['rep'][1:] == r) & same; m[k] = np.median(dt[k]) if k.any() else m[0]
                near = np.min(np.abs(m[same][:, None] / want - 1), 1)
                if (near > .1).any(): p.append(f'units: a run has time steps of {m[same][np.argmax(near)]:.3g} s, which is no rate listed in rates_hz')
            elif not .5 < m[0] * rec.num('rate_hz') < 2: p.append(f"units: time steps are {m[0]:.3g}, but rate_hz means {1 / rec.num('rate_hz'):.3g} s")
            hole = same & (dt > 5 * m)
            if hole.any(): p.append(f'gap: {int(hole.sum())} breaks inside a run, longest {dt[hole].max():.3g} s')
    reps = np.unique(c['rep'])
    for k in s['signal']:
        parts = [c[k][c['rep'] == r] for r in reps]
        for r, x in zip(reps, parts):
            if len(np.unique(x)) < 3: p.append(f'stuck: {k} hardly changes in run {r:g}'); break
            tail = x[-max(20, len(x) // 5):]
            if len(np.unique(tail)) == 1 and h['test'] not in ('cut', 'freeze'): p.append(f'stuck: {k} stops changing near the end of run {r:g}'); break
        if len({x.tobytes() for x in parts}) < len(parts): p.append(f'copied: two runs have identical {k}')
        if h['test'] not in ('cut', 'heat', 'freeze') and piled_up(c[k]): p.append(f'clipped: many {k} samples sit exactly on one end value')
    for k, lim in (('i_a', 'i_limit_a'), ('force_n', 'force_range_n'), ('bus_v', 'range_v')):
        if k in c and lim in s['head'] and np.nanmax(np.abs(c[k])) >= .98 * rec.num(lim): p.append(f'clipped: {k} reaches {lim}')
    if 'force_n' in c and np.isfinite(c['force_n']).all(): p += known_weight(rec)
    if h['test'] == 'cut' and np.median(c['bus_v']) < 0: p.append('sign: the bus voltage is negative, so the probe is reversed')
    return p


def known_weight(rec):
    """The force reading must agree with weights the person knows, and return to zero. This is what catches grams, a
    swapped sign and a wrong scale factor."""
    c = rec.col; seg = c['seg']
    if not all((seg == k).any() for k in ('zero', 'known', 'zero_end')): return ['missing segment: needs zero, known and zero_end']
    z = c['force_n'][seg == 'zero'].mean(); kn = c['known_n'][seg == 'known']; f = c['force_n'][seg == 'known'] - z
    if not np.isfinite(kn).all() or (kn <= 0).any(): return ['known_n is blank in a known segment']
    out = []
    for w in np.unique(kn):
        r = f[kn == w].mean() / w
        if r < 0: out.append(f'sign: a {w:.3g} N weight reads {r * w:.3g} N')
        elif abs(r - 1) > .02: out.append(f'units: a {w:.3g} N weight reads {r:.4g} times too much' if r > 1 else f'units: a {w:.3g} N weight reads only {r:.4g} of its value')
    end = c['force_n'][seg == 'zero_end'].mean() - z
    if rec.test != 'touch' and abs(end) > .02 * kn.max(): out.append(f'drift: zero moved by {end:.3g} N')
    if rec.test == 'torque':
        if len(np.unique(kn)) < 2: out.append('missing segment: torque needs two different known weights to show the cell is linear')
        if kn.max() < .5 * np.abs(c['force_n'][seg == 'run'] - z).max(): out.append('range: the largest known weight is under half the largest force')
    return out
