"""Turn results.json, walk.json, bridge.json and margin.json into the tables in SHOWDOWN.md. SPDX-License-Identifier: MIT
python3 -B -m independent.commercial.studies.showdown.report [write]   from the repository root, PYTHONPATH=."""
import json, re, sys
import numpy as np
from independent.commercial.studies.showdown import extra as X, final as F, show as S, tune as U

DOC = S.TOP.parents[1] / 'docs/independent-commercial/topics/SHOWDOWN.md'
NAME = {'perfect': 'perfect source', 'moteus': 'moteus', 'reve': 'Revision E'}; KIND = {'fast': 'fast', 'slow': 'slow'}
mA = lambda d, c: 1e3 * S.APC[d] * c
pct = lambda v: f'{100 * np.nanmean(v):.0f}'
def md(head, rows): return '\n'.join(['| ' + ' | '.join(map(str, r)) + ' |' for r in [head, ['---'] * len(head), *rows]])
def load(): r = json.loads(F.OUT.read_text())['rows']; return {b: F.table(r, b) for b in (False, True)}


def cross(xs, ys, level):
    """First place where a line through the points falls below level; the first point is allowed to be there already."""
    if ys[0] <= level: return -xs[0]
    for a, b, p, q in zip(xs, xs[1:], ys, ys[1:]):
        if q <= level: return a + (p - level) / (p - q) * (b - a)
    return None


def curve(t, kind, loop, jobs=slice(None), fingers=slice(None), ref=.6):
    """moteus at each noise level against Revision E at `ref` codes of the same kind"""
    ref = t[('reve', (kind, ref), loop, '')][fingers][:, jobs]; codes = sorted(k[1][1] for k in t if k[0] == 'moteus' and k[1][0] == kind and k[2] == loop and not k[3]); return [(mA('moteus', c), *F.paired(t[('moteus', (kind, c), loop, '')][fingers][:, jobs], ref)) for c in codes]


def flips(c): x = [p[0] for p in c]; return cross(x, [p[2] for p in c], -5), cross(x, [p[1] for p in c], -5)
def say(v, last): return f'above {last:.0f}' if v is None else f'below {-v:.0f}' if v < 0 else f'{v:.0f}'


def tables():
    t = load(); out = {}
    def scores(b):
        rows = []
        for (d, n, l, x), v in sorted(((k, v) for k, v in t[b].items() if not k[3]), key=lambda z: (-z[0][2], ['perfect', 'reve', 'moteus'].index(z[0][0]), z[0][1] or ('', 0))):
            best = t[b][('perfect', None, l, '')]; rows.append([f'{l:g}', NAME[d], '-' if n is None else f'{n[0]}, {n[1]:g} code', '-' if n is None else f'{mA(d, n[1]):.0f}', pct(v), *[pct(q) for q in v], f'{100 * np.nanmean(v) / np.nanmean(best):.0f}'])
        return md(['loop, ms', 'drive', 'noise per reading', 'mA RMS per phase', 'passes, %', 'GL30', 'cable', 'tendon', '% of perfect'], rows)
    out['scores mixed'], out['scores bare'] = scores(False), scores(True)
    rows = []
    for b in (False, True):
        for l in U.LOOPS[::-1]:
            for k in ('fast', 'slow'):
                for m, d, lo, hi in curve(t[b], k, l): rows.append(['bare wall' if b else 'five objects', f'{l:g}', k, f'{m:.0f}', f'{d:+.1f}', f'{lo:+.1f} to {hi:+.1f}', F.verdict(d, lo, hi)])
    out['against quiet Revision E'] = md(['test set', 'loop, ms', 'noise', 'moteus mA RMS per phase', 'moteus minus Revision E at 0.6 code, points', '95% interval', 'verdict'], rows)
    rows = []
    for b in (False, True):
        for l in U.LOOPS[::-1]:
            for n in U.NOISES:
                if ('reve', n, l, '') in t[b]: d = F.paired(t[b][('moteus', n, l, '')], t[b][('reve', n, l, '')]); rows.append(['bare wall' if b else 'five objects', f'{l:g}', f'{n[0]}, {n[1]:g} code', f'{mA("moteus", n[1]):.0f} / {mA("reve", n[1]):.0f}', f'{d[0]:+.1f}', f'{d[1]:+.1f} to {d[2]:+.1f}', F.verdict(*d)])
    out['equal codes'] = md(['test set', 'loop, ms', 'both drives at', 'mA, moteus / Revision E', 'moteus minus Revision E, points', '95% interval', 'verdict'], rows)
    rows = []
    for b in (False, True):
        for l in U.LOOPS[::-1]:
            for k, m, r in (('slow', 1., 2.1), ('slow', 2.1, 4.7), ('fast', 2.1, 4.7)): d = F.paired(t[b][('moteus', (k, m), l, '')], t[b][('reve', (k, r), l, '')]); rows.append(['bare wall' if b else 'five objects', f'{l:g}', k, f'{mA("moteus", m):.0f} / {mA("reve", r):.0f}', f'{d[0]:+.1f}', f'{d[1]:+.1f} to {d[2]:+.1f}', F.verdict(*d)])
    out['equal mA'] = md(['test set', 'loop, ms', 'noise', 'mA, moteus / Revision E', 'moteus minus Revision E, points', '95% interval', 'verdict'], rows)
    rows = []
    for b in (False, True):
        for l in U.LOOPS[::-1]:
            for k in ('fast', 'slow'): c = curve(t[b], k, l); f = flips(c); rows.append(['bare wall' if b else 'five objects', f'{l:g}', k, say(f[0], c[-1][0]), say(f[1], c[-1][0])])
    out['flip'] = md(['test set', 'loop, ms', 'noise', 'tie no longer shown above, mA', 'average loss reaches 5 points at, mA'], rows)
    rows = []
    for b in (False, True):
        for c in (.6, 2.1, 4.7): f = [abs(v) for v in flips(curve(t[b], 'slow', .25, ref=c))]; m = mA('reve', c); rows.append(['bare wall' if b else 'five objects', f'{m:.0f}', f'{f[0]:.0f}', f'{f[1]:.0f}', f'{f[0] - m:.0f} to {f[1] - m:.0f}'])
    out['reference'] = md(['test set, 0.25 ms loop', 'Revision E slow noise, mA', 'moteus: tie no longer shown above, mA', 'average loss reaches 5 points at, mA', 'so moteus may be noisier by, mA'], rows)
    rows = []; J = list(S.JOBS); sure = {b: np.where(t[b][('perfect', None, .25, '')] == 1, 1., np.nan) for b in (False, True)}
    for b in (False, True):
        for i, j in enumerate(J):
            if np.isnan(t[b][('perfect', None, .25, '')][:, i]).all(): continue
            c = [p for p in curve(t[b], 'slow', .25, jobs=[i])]; rows.append([j + (' (bare wall)' if b else ''), *[f'{p[1]:+.0f}' for p in c[:4]], say(flips(c)[1], c[-1][0]), f"{next(p[1] for p in curve(t[b], 'fast', .25, jobs=[i]) if round(p[0]) == 47):+.0f}"])
        c = [(mA('moteus', k), 100 * np.nanmean((t[b][('moteus', ('slow', k), .25, '')] - t[b][('reve', ('slow', .6), .25, '')]) * sure[b])) for k in (.6, 1., 1.5, 2.1)]; rows.append([f'all jobs, only trials the perfect source passes{" (bare wall)" if b else ""}', *[f'{p[1]:+.0f}' for p in c], say(cross([p[0] for p in c], [p[1] for p in c], -5), c[-1][0]), f"{100 * np.nanmean((t[b][('moteus', ('fast', 4.7), .25, '')] - t[b][('reve', ('fast', .6), .25, '')]) * sure[b]):+.0f}"])
    out['flip by job'] = md(['job, 0.25 ms loop, slow noise', '6 mA', '10 mA', '15 mA', '21 mA', 'loss reaches 5 points at, mA', 'fast noise, 47 mA'], rows)
    rows = []
    for b in (False, True):
        for i, j in enumerate(J):
            if np.isnan(t[b][('perfect', None, .25, '')][:, i]).all(): continue
            rows.append([j + (' (bare wall)' if b else ''), *[pct(t[b][k][:, i]) for k in [('perfect', None, .25, ''), ('reve', ('fast', .6), .25, ''), ('moteus', ('fast', .6), .25, ''), ('moteus', ('fast', 4.7), .25, ''), ('moteus', ('slow', 2.1), .25, ''), ('reve', ('slow', 4.7), .25, '')]]])
    out['jobs'] = md(['job, 0.25 ms loop', 'perfect', 'Revision E, fast 3 mA', 'moteus, fast 6 mA', 'moteus, fast 47 mA', 'moteus, slow 21 mA', 'Revision E, slow 23 mA'], rows)
    rows = []
    for b in (False, True):
        for l in U.LOOPS[::-1]:
            for us in F.LATE:
                r = []
                for c in (.6, 2.1):
                    a = t[b].get(('moteus', ('fast', c), l, json.dumps({'late': us * 1e-6}))); 
                    if a is None: continue
                    base = np.where(np.isnan(a), np.nan, t[b][('moteus', ('fast', c), l, '')]); d = F.paired(a, base); r.append(f'{d[0]:+.1f} ({d[1]:+.1f} to {d[2]:+.1f})')
                if r: rows.append(['bare wall' if b else 'five objects', f'{l:g}', f'{us:+.2f}', *r])
    out['timing'] = md(['test set', 'loop, ms', 'reading too old by, us', 'change at 6 mA, points', 'change at 21 mA, points'], rows)
    x = json.dumps({'snoise': .00686}); rows = [[NAME[d], pct(t[False][(d, n, 1., '')]), pct(t[False][(d, n, 1., x)])] for d, n in (('perfect', None), ('reve', ('fast', .6)), ('moteus', ('fast', .6)))]
    out['pad'] = md(['drive, 1 ms loop, 0.6 code', 'pad noise 2 mN, passes %', 'pad noise 6.9 mN, passes %'], rows)
    w = json.loads((S.HERE / 'walk.json').read_text()); out['tasks step by step'] = md(['force staircase, bare wall, tendon', 'passes of 40', 'median worst error, share of the limit'], [[r['name'].replace('reve', 'Revision E').replace('perfect', 'perfect source').replace('codes fast', 'code fast noise'), r['passed']['stair'][0], r['passed']['stair'][1]] for r in w['tasks'][:4] + w['swap'][2:]])
    out['fingers step by step'] = md(['GL30, FINGERS settings', *U_JOBS], [[r['name'], *[r['passed'][j][0] for j in U_JOBS]] for r in w['fingers']])
    m = json.loads((S.HERE / 'margin.json').read_text())['rows']; rows = []
    for d in dict.fromkeys(r['drive'] for r in m): q = [r['worst'] for r in m if r['drive'] == d]; rows.append([d, len(q), *[sum(v <= k for v in q) for k in (1, 1.25, 1.5)]])
    out['margin'] = md(['full switched bench, TASKS units', 'units', 'within the limit', 'within 1.25 x', 'within 1.5 x'], rows)
    b = json.loads((S.HERE / 'bridge.json').read_text())['rows']; out['bench check'] = md(['drive', 'finger', 'noise, codes', 'force, N (cheap / bench)', 'current noise, mA RMS (cheap / bench)'], [[NAME[r['drive']], r['finger'], r['codes'], '{:.3f} / {:.3f}'.format(*r['force']), '{:.1f} / {:.1f}'.format(*r['noise_ma'])] for r in b])
    q = json.loads((S.HERE / 'corner.json').read_text())['rows']; hz = list(dict.fromkeys(r['corner_hz'] for r in q)); out['corner'] = md(['moteus, mA RMS per phase', *[f'{h} Hz' for h in hz]], [[f'{m:g}', *[f"{100 * r['passed'] / r['of']:.0f}" for r in q if r['ma'] == m]] for m in dict.fromkeys(r['ma'] for r in q)])
    if X.OUT.exists(): out.update(extra_tables(t))
    return out


S_WAVE = list(S.JOBS).index('wave')
def extra_tables(t):
    """Runs of extra.py: new units, other kinds of noise, late commands, one set of settings, a force loop on the custom board."""
    e = X.table(json.loads(X.OUT.read_text())['runs']); out = {}; name = {'five': 'five objects', 'bare': 'bare wall'}; span = lambda d: f'{d[0]:+.1f} ({d[1]:+.1f} to {d[2]:+.1f})'
    def pair(a, b): return F.paired(e[a], e[b])
    fine = [list(S.JOBS).index(j) for j in ('gram', 'stair')]
    rows = []
    for b in name:
        c = [(mA('moteus', k), *pair(f'{b} moteus slow {k:g}', f'{b} reve slow 0.6')) for k in X.LEVELS]; old = [p for p in curve(t[b == 'bare'], 'slow', .25) if p[0] < 16]; rows.append([name[b], 'slow', *[say(v, c[-1][0]) for v in flips(old) + flips(c)]])
    out['new units'] = md(['test set', 'noise', 'first units: tie lost, mA', 'first units: mean loss of 5 points, mA', 'new units: tie lost, mA', 'new units: mean loss of 5 points, mA'], rows)
    rows = []
    for b in name:
        for c in (.6, 2.1, 4.7):
            k = b == 'bare'; old = [t[k][('moteus', ('fast', c), .25, '')], t[k][('reve', ('fast', .6), .25, '')]]; new = [e[f'{b} moteus fast {c:g}'], e[f'{b} reve fast 0.6']]; d = F.paired(*[np.concatenate(z, 2) for z in zip(old, new)]); rows.append([name[b], f'{mA("moteus", c):.0f}', span(F.paired(*old)), span(F.paired(*new)), span(d), F.verdict(*d)])
        d = pair(f'{b} moteus fast 9.4 new settings', f'{b} reve fast 0.6'); rows.append([name[b], f'{mA("moteus", 9.4):.0f}', 'not run', span(d), span(d), F.verdict(*d)])
    out['fast pooled'] = md(['test set', 'moteus fast noise, mA', 'first units', 'new units', 'both, points', 'verdict'], rows)
    rows = []; cell = lambda n, r: f'{pct(e[n])} ({pair(n, r)[0]:+.0f})'
    for label, tag, ref in [(f'wanders below {h} Hz', f'slow {{}} at {h} Hz' if h != 100 else 'slow {}', f'bare reve slow 0.6 at {h} Hz' if h != 100 else 'bare reve slow 0.6') for h in X.HZ] + [('equal in every octave, 1 to 3,000 Hz', 'pink {}', 'bare reve pink 0.6')]:
        lv = X.LEVELS[:2] if 'pink' in tag else X.LEVELS; old = [f'bare moteus {tag.format(f"{c:g}")}' for c in lv]; new = [f'bare moteus {("slow {} at 100 Hz" if tag == "slow {}" else tag).format(f"{c:g}")} new settings' for c in lv]; rows.append([label, pct(e[ref]), *[f'{cell(a, ref)} / {cell(b, ref)}' for a, b in zip(old, new)], *['not run'] * (3 - len(lv))])
    out['kinds'] = md(['slow noise, bare wall, 0.25 ms', 'Revision E, 3 mA, %', *[f'moteus, {mA("moteus", c):.0f} mA: old / new settings' for c in X.LEVELS]], rows)
    rows = []
    for b in name:
        for label, tag, share in (('independent', '', 0), ('half the power shared', ' half shared', .5), ('all shared', ' all shared', 1.)):
            for c in (.6, 1., 1.5, 2.1):
                n = f'{b} moteus slow {c:g}{tag}'
                if n in e: d = pair(n, f'{b} reve slow 0.6'); rows.append([name[b], label, f'{mA("moteus", c):.0f}', f'{mA("moteus", c) * np.sqrt(2 / 3 * (1 - share)):.1f}', span(d), F.verdict(*d)])
    out['shared'] = md(['test set', 'noise in the three phases', 'mA per phase', 'mA on the torque axis', 'moteus minus Revision E at 3 mA, points', 'verdict'], rows)
    rows = []
    for b in name:
        n = [f'{b} same settings {d} damping {w}' for d in ('moteus', 'reve') for w in ('in drive', 'in helper')]; rows.append([name[b], *[pct(e[k]) for k in n], span(pair(n[0], n[3])), span(pair(n[0], n[2])), span(pair(n[1], n[3]))])
    out['same settings'] = md(['test set, both at 10 mA slow, same settings', 'moteus, damping in drive, %', 'moteus, in helper', 'Revision E, in drive', 'Revision E, in helper', 'as first run, points', 'both in drive', 'both in helper'], rows)
    lists = json.loads(X.LAGS.read_text())['lists']; rows = []
    for k, v in lists.items(): rows.append([k, f'{sum(np.array(v) > 0) / len(v) * 100:.0f}%', f'{.25 + max(v) / 1e3:.2f}', *[span(F.paired(e[f'{b} moteus late {k}'], e[f'{b} moteus fast 0.6'])) for b in name], span(F.paired(e[f'bare moteus late {k} new settings'], e['bare moteus fast 0.6'])) if f'bare moteus late {k} new settings' in e else 'not run', *[pct(e[n][2:, S_WAVE]) if n in e else 'not run' for n in (f'bare moteus late {k}', f'bare moteus late {k} new settings')]])
    out['late'] = md(['moteus c1 firmware', 'commands later than 0.25 ms', 'latest, ms', 'five objects, points', 'bare wall, points', 'bare wall, settings searched for it', 'tendon wave alone, %', 'tendon wave, searched, %'], rows)
    rows = []
    for b in name: rows.append([name[b], *[span(pair(f'{b} moteus at 20 kHz {k}', f'{b} moteus {k}')) for k in ('fast 0.6', 'slow 1')], span(pair(f'{b} moteus at 20 kHz slow 1 new settings', f'{b} moteus slow 1 at 100 Hz new settings')) if b == 'bare' else 'not run', *[span(pair(f'{b} moteus at 20 kHz late {k}', f'{b} reve fast 0.6')) for k in ('stock, 20 kHz', 'full image, 20 kHz')], *[span(pair(n, f'{b} reve fast 0.6')) if n in e else 'not run' for k in ('stock, 20 kHz', 'full image, 20 kHz') for n in [f'{b} moteus at 20 kHz late {k} new settings']]])
    out['20 kHz'] = md(['test set', '20 against 30 kHz, fast 6 mA, points', '20 against 30 kHz, slow 10 mA', 'the same, both with new settings', 'stock at 20 kHz with its late commands, against Revision E on time', 'full image, the same', 'stock, settings searched for it', 'full image, settings searched for it'], rows)
    rows = []
    for b in name:
        n = [f'{b} perfect loop 0.25', f'{b} perfect loop 0.1', f'{b} moteus loop 0.25', f'{b} reve loop 0.25', f'{b} reve loop 0.1']; rows.append([name[b], *[pct(e[k]) for k in n], span(pair(n[4], n[3])), span(pair(n[4], n[2]))])
    out['on board'] = md(['test set', 'perfect, 0.25 ms', 'perfect, 0.1 ms', 'moteus, 0.25 ms', 'Revision E, 0.25 ms', 'Revision E, 0.1 ms', 'gain for Revision E, points', 'Revision E at 0.1 over moteus at 0.25'], rows)
    return out


U_JOBS = ('touch', 'fragile', 'gram', 'hold', 'squeeze', 'wave')
if __name__ == '__main__':
    T = tables()
    if sys.argv[1:] == ['write']:
        s = DOC.read_text()
        for k, v in T.items(): s = re.sub(rf'<!-- {re.escape(k)} -->\n.*?<!-- end -->', lambda m: f'<!-- {k} -->\n{v}\n<!-- end -->', s, flags=re.S)
        DOC.write_text(s); print([k for k in T if f'<!-- {k} -->' not in s])
    else:
        for k, v in T.items(): print('##', k); print(v)
