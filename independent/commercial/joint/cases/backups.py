"""The protections that changed nothing in the table of layers.py, each against a fault that the protection in front of it can no longer stop. SPDX-License-Identifier: MIT

    RTIMEOUT=600 independent/commercial/bin/light python3 -B -m independent.commercial.joint.cases.backups      -> results/backups.json and .md

One nominal machine, lowering at top speed, no statistic: it shows what a layer is FOR, not how often it is needed. Level 1, the maker's control source with our additions, EXECUTED. Everything around it is OUR SIMULATION."""
import json, time
from ..outside import data
from ..parts import Fault
from . import level1, play, scoring, work
from .report import OUT, state_of, tidy
AT = .75
IGNORES, NO_RESET, NO_STOP, NO_GUARD = ('drive', 'stage_ignores_off', 1.), ('drive', 'reset_broken', 0.), ('drive', 'stop_stuck', 0.), ('drive', 'guard_dead', 0.)
# layer: (what is broken already, faults, planned stop asked, faults or board settings that take the layer away)
PLAN = {'supply cut': ('weak wrong voltage, output stage ignores off, reset lead broken', [('drive', 'wrong_volts', .15), IGNORES, NO_RESET], False, [], dict(off=('cut',))),
        'reset lead': ('weak wrong voltage, output stage ignores off', [('drive', 'wrong_volts', .15), IGNORES], False, [NO_RESET], {}),
        'stop wire': ('planned stop, reset lead broken', [NO_RESET], True, [NO_STOP], {}),
        "drive's own watchdog": ('program frozen, health wire stuck healthy', [('drive', 'hang', 0.), ('drive', 'health_stuck', 0.)], False, [NO_GUARD], {})}


def one(layer, taken):
    text, faults, asked, away, board = PLAN[layer]; m = data.heavy()
    if taken: m['board'] = dict(board)
    r = play.run(work.JOBS['lower'], [m], drive=level1.image, faults=[Fault(k, AT, p, k, value=v) for p, k, v in faults + (away if taken else [])], stop_at=AT if asked else None, end=AT + .45); T = r.trace; z = scoring.score(r, t0=AT); k = T['t'] > AT; late = (T['t'] > AT + .2) & (T['t'] < AT + .4)
    return dict(layer=layer, broken=text, taken=taken, push_ended_ms=z['push_ended_ms'], moved_mm=z['moved_mm'], held=bool(z['held']), peak_a=float(T['j0.peak_a'][k].max()), late_a=float((T['j0.iq_a'][late] ** 2).mean() ** .5), log=[[round(1e3 * (q[0] - AT), 2), q[2]] for q in r.log if q[2] != 'started'])


def table(d):
    n = lambda x: '-' if x is None else f'{x:.0f}' if abs(x) >= 10 else f'{x:.1f}'; L = ['# What the quiet layers are for', '', __doc__.split('\n\n')[2], '', f"Made {d['made_utc']} with joint/ files `{d['files']}`.", '', '| Layer | Already broken | With it: motor lets go after, ms | Without it | With it: current 0.2 to 0.4 s later, A | Without it | Hand moved with / without, mm |', '|---|---|---:|---:|---:|---:|---:|']
    for l in PLAN:
        a, b = (next(r for r in d['rows'] if r['layer'] == l and r['taken'] == t) for t in (False, True)); w = lambda r: n(r['push_ended_ms']) if r['push_ended_ms'] is not None else '**never**'; L.append(f"| {l} | {a['broken']} | {w(a)} | {w(b)} | {n(a['late_a'])} | {n(b['late_a'])} | {n(a['moved_mm'])} / {n(b['moved_mm'])} |")
    return '\n'.join(L) + '\n'


def main():
    d = tidy(json.loads(json.dumps(dict(files=state_of(), made_utc=time.strftime('%Y-%m-%d %H:%M', time.gmtime()), rows=[one(l, t) for l in PLAN for t in (False, True)]), default=float))); (OUT / 'backups.json').write_text(json.dumps(d, indent=0) + '\n'); (OUT / 'backups.md').write_text(table(d)); print(table(d)); [print(r['layer'], r['taken'], r['log']) for r in d['rows']]


if __name__ == '__main__': main()
