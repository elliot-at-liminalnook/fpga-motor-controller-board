"""Print the report's tables, or refresh them in docs/independent-commercial/topics/QUIETHW.md with `write`. SPDX-License-Identifier: MIT
From the repository root, PYTHONPATH=. : independent/commercial/bin/light python3 -B -m independent.commercial.studies.quiethw.report [write]"""
import csv, json, re, sys
from pathlib import Path
from independent.commercial.studies.quiethw import hand as H

HERE = Path(__file__).resolve().parent; DOC = HERE.parents[3] / 'docs/independent-commercial/topics/QUIETHW.md'
rows = lambda n: json.loads((HERE / n).read_text())['rows']
NAMES = {'stock': 'c1 as sold', 'gain40': 'Amplifier setting 40', 'gain40 avg8': 'Setting 40, 8 readings averaged', 'law': '**Stronger force loop, nothing else**', 'law gain40': '**Stronger loop, setting 40**', 'law host': 'Stronger loop, run at 1 kHz on a computer',
         'wind4': 'Motor with 4 times the current', 'shunt10': '10 mΩ sense resistors', 'shunt10 gain40': '10 mΩ, setting 40', 'shunt20 gain40': '**20 mΩ, setting 40**', 'bar1': '1 kg sensor and helper, stronger loop', 'bar1 gain40': '1 kg sensor and helper, setting 40',
         'bar1 host': '1 kg sensor, 1 kHz computer', 'bar1 shunt20 gain40': '1 kg sensor and helper, 20 mΩ, setting 40', 'button': 'Fast fingertip sensor and helper', 'button gain40': 'Fast sensor and helper, setting 40', 'button shunt20 gain40': '**Fast sensor and helper, 20 mΩ, setting 40**', 'button host gain40': 'Fast sensor, 1 kHz computer, setting 40',
         'button wind4': 'Fast sensor and helper, 4 times the current', 'reve': 'Revision E', 'reve button': 'Revision E, fast sensor'}


def options():
    d = {(r['option'], r['task'], r['joint'], r['codes']): r for r in rows('options.json')}; cols = [('force', 'cable', 2.1), ('force', 'tendon', 2.1), ('nudge', 'cable', 2.1), ('force', 'cable', 4.5), ('force', 'tendon', 4.5)]
    out = ['| Change | Cable force | Tendon force | 1 gf steps, cable | Total of 36 | Cable, 4.5 codes | Tendon, 4.5 codes |', '|---|---:|---:|---:|---:|---:|---:|']
    for k, n in NAMES.items():
        v = [d.get((k, *c)) for c in cols]; s = [str(r['ok']) if r else 'not run' for r in v]; tot = str(sum(r['ok'] for r in v[:3])) if all(v[:3]) else '–'; out.append(f'| {n} | {s[0]} | {s[1]} | {s[2]} | {tot} | {s[3]} | {s[4]} |')
    return out


def need():
    d = rows('need.json'); out = ['| Finger and sensor | Perfect current | Slow wander, RMS | Random error per reading, RMS | Size of one code | Steady error |', '|---|---:|---:|---:|---:|---:|']
    for t, j, l, n in (('force', 'bare', 'none', 'No friction or cogging, no force sensor'), ('force', 'direct', 'none', 'Gearless, no force sensor'), ('force', 'cable', 'bar', 'Cable, slow sensor'), ('force', 'cable', 'law', 'Cable, slow sensor, stronger loop'), ('force', 'cable', 'button', 'Cable, fast sensor'),
                       ('force', 'tendon', 'bar', 'Tendon, slow sensor'), ('force', 'tendon', 'button', 'Tendon, fast sensor'), ('nudge', 'cable', 'bar', 'Cable, 1 gf steps, slow sensor'), ('nudge', 'cable', 'button', 'Cable, 1 gf steps, fast sensor')):
        r = [x for x in d if (x['task'], x['joint'], x['loop']) == (t, j, l)]; top = next(x['ok'] for x in r if x['kind'] == 'perfect'); s = []
        for k in ('slow', 'white', 'rounded', 'steady'): s.append(allowed([x for x in r if x['kind'] == k], top))
        out.append(f"| {n} | {top} of 24 | {' | '.join(s)} |")
    return out


def allowed(r, top):
    """Largest level tried that still passed within 4 of the perfect source."""
    good = [x['level_a'] for x in r if x['ok'] >= top - 4]; f = lambda v: f'{v * 1e3:g} mA'
    return 'below ' + f(min(x['level_a'] for x in r)) if not good else ('over ' if max(good) == max(x['level_a'] for x in r) else '') + f(max(good))


def shunts():
    out = ['| c1 sense resistor and amplifier setting | One code | Range each way | Usable supply | Zero drift per 10 °C, typical | Lowest built-in trip | Heat in all three at 5 A peak |', '|---|---:|---:|---:|---:|---:|---:|']
    for r, g in ((.002, 20), (.002, 40), (.01, 20), (.01, 40), (.02, 20), (.02, 40)): out.append(f'| {r * 1e3:g} mΩ, {g} | {1e3 * H.code(r, g):.1f} mA | {H.span(r, g):.3g} A | {100 * H.usable(g):.0f}% | {1e4 * H.drift(r):.0f} mA | {H.trip(r):.1f} A | {H.heat(r, 5):.2f} W |')
    return out


def extra():
    d = {(r['option'], r['task'], r['joint'], r['codes']): r for r in rows('extra.json')}; out = ['| Fast simulator only, 24 units | Cable force | Tendon force | 1 gf steps | Cable, 4.5 codes | Tendon 4 times stiffer |', '|---|---:|---:|---:|---:|---:|']
    for n in dict.fromkeys(r['option'] for r in rows('extra.json')): out.append(f"| {n} | " + ' | '.join(str(d[(n, *c)]['ok']) if (n, *c) in d else 'not run' for c in (('force', 'cable', 2.1), ('force', 'tendon', 2.1), ('nudge', 'cable', 2.1), ('force', 'cable', 4.5), ('force', 'tendon_x4', 2.1))) + ' |')
    return out


def robust():
    d = rows('robust.json'); out = ['| Cable finger, one set of gains for all objects | 0.8 N/mm, soft | 2.5 N/mm | 8 N/mm | 20 N/mm, hard |', '|---|---:|---:|---:|---:|']
    names = {'stock': 'c1 as sold', 'gain40': 'Setting 40', 'gain40 avg8': 'Setting 40, 8 readings averaged', 'gain40 avg8, 4.5 codes': 'Setting 40, 8 readings averaged, noise 4.5 codes', 'button': 'c1 as sold, fast sensor and helper', 'shunt20': '20 mΩ, setting 20', 'shunt10 gain40': '10 mΩ, setting 40', 'shunt20 gain40': '**20 mΩ, setting 40**', 'shunt20 gain40, 4.5 codes': '20 mΩ, setting 40, noise 4.5 codes', 'button shunt20 gain40': '20 mΩ, setting 40, fast sensor and helper', 'Revision E sensing': 'Revision E noise as assumed (1.2 mA), not its code', 'perfect current': 'Perfect current'}
    for code, n in (('fast simulator', 24), ('vendor code', 12)):
        for k, v in names.items():
            r = {x['object_n_per_m']: x['ok'] for x in d if x['option'] == k and x['code'] == code}
            if r: out.append(f"| {v}{', maker code' if n == 12 else ''} | " + ' | '.join(f'{r[z]} of {n}' for z in (800., 2500., 8000., 20000.)) + ' |')
    return out


def rank():
    """Extra passes over the stock c1 at 2.1 codes, per $10 for one joint and per 10 owner hours."""
    d = {(r['option'], r['task'], r['joint']): r['ok'] for r in rows('options.json') if r['codes'] == 2.1}; tot = lambda k: sum(d[(k, *j)] for j in (('force', 'cable'), ('force', 'tendon'), ('nudge', 'cable')))
    c = {r['option']: r for r in csv.DictReader((HERE / 'costs.csv').read_text().splitlines())}; r = [(tot(k) - tot('stock'), float(c[k]['usd_per_joint']), float(c[k]['owner_hours_once']), k) for k in NAMES if k in c and all((k, *j) in d for j in (('force', 'cable'), ('force', 'tendon'), ('nudge', 'cable'))) and k != 'stock']
    v = lambda z: z[0] / (z[1] + 10 * z[2])                                       # one joint, time at $10 an hour of value: only used to sort
    out = ['| Change | Extra passes of 36, fast noise only | Added cost per joint | Your hours, once | Passes per $10 | Passes per 10 h |', '|---|---:|---:|---:|---:|---:|']
    return out + [f"| {NAMES[z[3]].strip('*')} | {z[0]:+d} | ${z[1]:.0f} | {z[2]:g} | {'free' if not z[1] else f'{10 * z[0] / z[1]:.1f}'} | {10 * z[0] / z[2]:.1f} |" for z in sorted(r, key=v, reverse=True)]


TABLES = dict(need=need, options=options, robust=robust, shunts=shunts, extra=extra, rank=rank)


def fill(text):
    for k, f in TABLES.items(): text = re.sub(rf'(<!-- table {k} -->\n).*?(<!-- end -->)', lambda m: m[1] + '\n'.join(f()) + '\n' + m[2], text, flags=re.S)
    return text


if __name__ == '__main__':
    if sys.argv[1:] == ['write']: DOC.write_text(fill(DOC.read_text()))
    else:
        for k, f in TABLES.items(): print(k, *f(), sep='\n'); print()
