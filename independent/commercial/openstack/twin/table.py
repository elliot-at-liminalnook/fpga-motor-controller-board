"""Prints the validity table of README.md from validity.json. SPDX-License-Identifier: MIT.   python3 -B -m independent.commercial.openstack.twin.table"""
import json
from . import HERE


def rows():
    d = json.loads((HERE / 'validity.json').read_text())['confirmation']; out = []
    for n, s in d.items():
        u = [x for x in s['units'] if 'angle_mrad' in x]
        if not u: out.append((s['group'], n, s, None)); continue
        w = lambda k: max(x[k] for x in u if k in x) if any(k in x for x in u) else None; out.append((s['group'], n, s, dict(ok=sum(x['passed'] for x in u), of=len(u), angle=w('angle_mrad'), peak=w('peak'), impulse=w('impulse'), iq=max(x['iq_a'] / max(x['iq1_rms_a'], 1e-9) for x in u), top=max(x['warned']['at_ceiling'] for x in u), hot=max(x['warned']['heat_cutback'] for x in u), travel=w('travel'), event=all(x.get('same_event', True) for x in u), fault='event1' in u[0])))
    order = 'motion settings gear board load temperature contact bus fault small'.split(); return sorted(out, key=lambda r: order.index(r[0]))


def table():
    t = ['| Group | Scenario | New | Units passed | Worst angle error, mrad RMS | Worst peak gear torque error | Other |', '|---|---|---|---:|---:|---:|---|']
    for g, n, s, r in rows():      # angle and peak torque of fault rows are scored before the fault, travel after it
        new = 'yes' if s['held_out'] else ''
        if r is None: t.append(f"| {g} | `{n}`: {s['why']} | {new} | none | – | – | the vendor-code bench stopped with an error, so there is nothing to compare with |"); continue
        o = [] if r['impulse'] is None else [f"contact impulse {100 * r['impulse']:.1f}%"]
        if r['fault']: o.append('same event, code and end state' if r['event'] else '**different event**'); b = '**' if r['travel'] > .1 else ''; o.append(f"{b}travel after it differs by {100 * r['travel']:.1f}%{b}")
        if r['top'] > .02: o.append(f"at the torque ceiling {100 * r['top']:.0f}% of the time")
        if r['hot'] > .02: o.append(f"cutting current for heat {100 * r['hot']:.0f}% of the time")
        if g == 'small': o.append(f"current error {100 * r['iq']:.0f}% of the RMS current")
        b = '' if r['ok'] == r['of'] else '**'; t.append(f"| {g} | `{n}`: {s['why']} | {new} | {b}{r['ok']}/{r['of']}{b} | {r['angle']:.2f} | {100 * r['peak']:.1f}% | {'; '.join(o)} |")
    return '\n'.join(t)


if __name__ == '__main__': print(table())
