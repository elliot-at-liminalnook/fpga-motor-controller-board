"""The viewer shows what was recorded and nothing else. SPDX-License-Identifier: MIT

    independent/commercial/bin/light python3 -B -m unittest independent.commercial.tests.test_viewer        about 40 s

The page's whole script runs here in WebKit's JavaScript engine on a small stand-in for a page (viewer/standin.js). viewer/look.js reads the stand-in's screen, and `faults_on_screen` compares every reading with the recording: texts, lamps, marks, arms, brake pads, curves, story, banner.
A real browser has made the same tour. viewer/seen.json holds the hash of what it showed, and the stand-in must give the same, letter by letter.
This test decodes the recordings by itself, with fractions, and does not use the viewer's own decoder for the expected values."""
import atexit, contextlib, copy, functools, gzip, hashlib, io, json, math, os, random, re, subprocess, sys, tempfile, unittest
from bisect import bisect
from decimal import ROUND_HALF_UP, Decimal
from fractions import Fraction
from html.parser import HTMLParser
from pathlib import Path
from independent.commercial.openstack.viewer import __main__ as cli, bring, form, page, tell
HERE = Path(__file__).resolve().parents[1]; V = HERE / 'openstack/viewer'; FILES = sorted((V / 'recordings').glob('*.json.gz'))
CHILD = """import json, sys, gi
gi.require_version('JavaScriptCore', '4.1')
from gi.repository import JavaScriptCore as J
c = J.Context(); print('ready', flush=True)
for line in sys.stdin:
    code = json.loads(line)
    if code is None: c = J.Context(); print('{"value": ""}', flush=True); continue
    v = c.evaluate(code, -1); e = c.get_exception(); c.clear_exception(); print(json.dumps(dict(error=e.get_message()) if e else dict(value=v.to_string())), flush=True)"""


def start():
    """WebKit's JavaScript engine in a process of its own. It takes over 2 GB of address space, and inside this process that broke the 3 GB limit of bin/light now and then."""
    p = subprocess.Popen([sys.executable, '-I', '-c', CHILD], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True, env={**os.environ, 'GIGACAGE_ENABLED': '0', 'JSC_useJIT': '0'}); atexit.register(lambda: (p.stdin.close(), p.wait(10), p.stdout.close()))
    return p if p.stdout.readline() == 'ready\n' else None


ENGINE = start()
raw = lambda f: json.loads(gzip.decompress(Path(f).read_bytes())); raw_once = functools.cache(raw); tail = lambda k: k if k.startswith('branch.') else k.split('.', 1)[1]


def stored(rec, run, key, t, _kept={}):
    """The last stored value at or before t (a Fraction, ms), as a Fraction. None: no value. 'absent': no such channel."""
    if key not in run['data']: return 'absent'
    k = id(run['data'][key]), sum(x or 0 for x in run['data'][key])
    if k not in _kept:
        step = Fraction(str(rec['channels'][tail(key)]['step'])); now = v = Fraction(0); times, values = [], []
        for dt, dv in zip(run['t'], run['data'][key]): now += Fraction(dt, 10000); v += dv or 0; times.append(now); values.append(None if dv is None else v * step)
        _kept[k] = run, times, values                              # the run is kept too, so that its id stays its own
    _, times, values = _kept[k]; i = bisect(times, t); return None if not i or t > times[-1] else values[i - 1]


def stale(run, t):
    """A hole in the rows: more than five times the distance that nine of ten rows keep."""
    gaps = sorted(run['t'][1:]); now = max((x for x in rows_of(run) if x <= t * 10000), default=None); return now is not None and t * 10000 <= sum(run['t']) and t * 10000 - now > 5 * gaps[int(.9 * (len(gaps) - 1))]


def rows_of(run, _kept={}):
    k = id(run['t'])
    if k not in _kept:
        now, out = 0, []
        for d in run['t']: now += d; out.append(now)
        _kept[k] = run, out
    return _kept[k][1]


def words(rec, key, v, old=False):
    if v == 'absent': return 'not recorded'
    if v is None: return 'no value'
    c = rec['channels'][tail(key)]; d = Decimal(float(v)); s = abs(d).quantize(Decimal(1).scaleb(-c['digits']), ROUND_HALF_UP); return ('−' if d < 0 and s != 0 else '') + str(s) + ' ' + c['unit'] + (' (old)' if old else '')


def state(run, key, t):
    """0, 1, None: nobody knows. 'absent': no such lamp."""
    if key not in run['lamps']: return 'absent'
    return ([None] + [v for a, v in run['lamps'][key] if Fraction(str(a)) <= t])[-1]


def lamp(rec, run, key, t):
    """(text, mark, class) of a lamp."""
    L = rec['lamps'][tail(key)]; v = state(run, key, t); quiet = lambda text: (text, '', 'lamp none')
    if v == 'absent': return quiet('not recorded')
    if t > Fraction(sum(run['t']), 10000): return quiet('film has ended')
    if v is None: return quiet('no value')
    text = L['on' if v else 'off']
    if stale(run, t): return quiet(text + ' (old)')
    if L['good'] is None: return text, '■', 'lamp none'
    good = v == L['good']
    if 'follows' in L: w = state(run, key.split('.')[0] + '.' + L['follows'], t); good = good and (w not in (0, 1) or w == rec['lamps'][L['follows']]['good'])
    return (text, '●', 'lamp ok') if good else (text, '▲', 'lamp off')


def compare(rec, seen):
    """seen: [{run, t, values {key: text}, lamps {key: text}}] -> every place where screen and recording differ."""
    bad = []
    for s in seen:
        run = rec['runs'][s['run']]; t = Fraction(str(s['t']))
        bad += [(s['t'], k, x, w) for k, x in s['values'].items() if x != (w := words(rec, k, stored(rec, run, k, t), stale(run, t)))]; bad += [(s['t'], k, x, w) for k, x in s['lamps'].items() if x != (w := lamp(rec, run, k, t)[0])]
    return bad


class Engine:
    """The page's script, the part between CORE and END CORE."""
    def __init__(self): self.run(None); self.run(re.search(r'/\*CORE.*?/\*END CORE\*/', (V / 'page.html').read_text(), re.S)[0].replace('const ', 'var '))
    def run(self, code):
        ENGINE.stdin.write(json.dumps(code) + '\n'); ENGINE.stdin.flush(); r = json.loads(ENGINE.stdout.readline())
        if 'error' in r: raise RuntimeError(r['error'])
        return r['value']
    def __call__(self, code): return json.loads(self.run(f'JSON.stringify({code})'))
    def open(self, rec): self.run(f'var rec = open_({json.dumps(rec)}); 0'); return self
    def read(self, run, times, joint=0): return self(f"{json.dumps(times)}.map(t => ({{run: {run}, t, values: Object.fromEntries(keysOf(rec, 'channels', {joint}).map(k => [k, show(rec, rec.runs[{run}], k, t)])), lamps: Object.fromEntries(keysOf(rec, 'lamps', {joint}).map(k => [k, lampText(rec, rec.runs[{run}], k, t).text]))}}))")


PLOTS = {'Arm angle': dict(a=(0, 'angle'), b=(1, 'angle'), soft=(0, 'plan')), 'Motor current': dict(a=(0, 'amps'), c=(0, 'said_amps'), b=(1, 'amps')), 'Voltage': dict(a=(0, 'volts'), c=(0, 'branch.volts'), b=(1, 'volts')), 'Torque on the arm': dict(a=(0, 'gear'), b=(1, 'gear')), 'Friction of the brake, on the motor shaft': dict(a=(0, 'brake'), b=(1, 'brake')), 'Current from the battery': dict(a=(0, 'branch.amps'), b=(1, 'branch.amps'))}
SIM = ('SIMULATION', 'Nothing here was measured on hardware.'); REAL = ('MEASURED', 'The person who made this file says it was recorded on real hardware. This page cannot check that.')
text2 = lambda x, unit, digits: words({'channels': {'n': dict(digits=digits, unit=unit)}}, 'j0.n', x)
clock = lambda t: ('+' if t > 0 else '') + text2(t, '', 2).strip()
number = lambda s: float(s.replace('−', '-').replace(' ms', ''))


def faults_on_screen(rec, r):
    """One reading of look.js against the recording -> list of everything that is wrong. Written from form.py, not from the page's script."""
    bad = []; same = lambda what, shown, want: shown == want or bad.append((r['did'], what, shown, want)); near = lambda what, shown, want, by: abs(shown - want) <= by or bad.append((r['did'], what, shown, want)); main = rec['runs'][0]; other = rec['runs'][r['beside']] if r['beside'] else None; runs = [main, other]; j = max(0, r['arm'])
    first = min(rows_of(x)[0] for x in rec['runs']); end = max(rows_of(x)[-1] for x in rec['runs']); marks = {k for x in rec['runs'] for k in rows_of(x)} | {round(a * 10000) for x in rec['runs'] for v in x['lamps'].values() for a, _ in v} | {round(e['t'] * 10000) for x in rec['runs'] for e in x['events'] if e['t'] is not None}; marks = sorted(k for k in marks if first <= k <= end); t = Fraction(marks[r['slider']], 10000)
    lo, hi = {'close': (-10000, 50000), 'view': [round(x * 10000) for x in rec['view'] or (first / 10000, end / 10000)], 'all': (first, end)}[r['window']]; lo, hi = max(lo, first), min(hi, end); same('part of the film', r['of'], [max(0, bisect(marks, x) - 1) for x in (lo, hi)]); same('clock', r['clock'], clock(t) + ' ms')
    if r['did'] == 'open': same('the run beside at the start', other and other['role'], rec['beside'] or (rec['runs'][1]['role'] if len(rec['runs']) > 1 else None)); same('the arm at the start', j, rec['made'].get('joint') or 0); same('part at the start', r['window'], 'view' if rec['view'] else 'all')
    if r['did'].startswith('event'): e = main['events'][int(r['did'].split()[1])]['t']; same('time of the event', t, Fraction(hi, 10000) if e is None else Fraction(str(e)))
    # the head
    h, say = r['head'], [f"{text2(x['value'], x['unit'], x['digits'])} {x['name']}. " for x in main['numbers']]; same('banner', (h['kind'], h['kindtext']), SIM if rec['kind'] == 'simulation' else REAL); same('tab', h['tab'], rec['title'] + (' (simulation)' if rec['kind'] == 'simulation' else ' (measured)'))
    for k, want in dict(title=rec['title'], look=rec['look'], end=f"Outcome: {main['end']}." if main['end'] else '', first=''.join(say[:1]), more=''.join(say[1:]) or None, note=main.get('note') or '', typical=rec.get('typical') or '', zero=rec['zero_is'], evidence=[[e['what'], e['label']] for e in rec['evidence']]).items(): same(k, h[k], want)
    # numbers and lamps
    for k, x in r['values'].items(): n, key = k.split('|'); u = runs[int(n)]; same(k, x, words(rec, key, stored(rec, u, key, t), stale(u, t)))
    for k, x in r['lamps'].items(): n, key = k.split('|'); same(k, tuple(x), lamp(rec, runs[int(n)], key, t))
    same('columns of the lamps', r['columns'], ['', main['name']] + ([other['name']] if other else [])); full = lambda k: k if k.startswith('branch.') else f'j{j}.{k}'; same('lamps shown', set(r['lamps']), {f'{n}|{full(k)}' for k in rec['lamps'] for n in range(1 + bool(other)) if any(full(k) in u['lamps'] for u in runs if u)})
    # the drawn arms
    for u, S in zip(runs, r['stages']):
        if u is None: same('second picture', S, None); continue
        same('name of the picture', S['name'], u['name']); over = t * 10000 > rows_of(u)[-1]; v = lambda k: None if over else state(u, f'j{j}.{k}', t); angle, plan = (words(rec, f'j{j}.{k}', stored(rec, u, f'j{j}.{k}', t), stale(u, t)) for k in ('angle', 'plan'))
        bits = [{1: 'motor on', 0: 'motor off'}[v('motor')]] if v('motor') in (0, 1) else []
        if v('grips') == 1: bits.append('brake grips')
        elif v('grips') == 0: bits.append({1: 'brake open', 0: 'brake coil off, brake does not grip'}.get(v('coil'), 'brake does not grip'))
        if bits and stale(u, t): bits.append('all old')
        same('words under the arm', S['say'], ['This film has ended.' if over else f'Arm at {angle}. Plan: {plan}.' if f'j{j}.angle' in u['data'] else 'No angle was recorded, so no arm is drawn.', ', '.join(bits) or (over and u.get('note') or '')])
        for what, key in (('arm', 'angle'), ('ghost', 'plan')):
            tips, sums = [], []
            for i, J in enumerate(rec['joints']):
                a = stored(rec, u, f'j{i}.{key}', t); L = S['arms'][i][what]; b = J['joined_to']
                if a in (None, 'absent') or b is not None and tips[b] is None: same(f'{what} {i} is not drawn', L, None); tips.append(None); sums.append(0); continue
                if L is None: bad.append((r['did'], f'{what} {i} is missing')); tips.append(None); sums.append(0); continue
                x1, y1, x2, y2 = map(float, L); g = math.radians(float(a)) + (sums[b] if b is not None and J['angle_from'] != 'level' else 0); base = tips[b] if b is not None else (0, 0) if len(rec['joints']) == 1 or i == 0 else (x1, y1); near(f'{what} {i} starts at x', x1, base[0], 3e-4); near(f'{what} {i} starts at y', y1, base[1], 3e-4); near(f'{what} {i} tip x', x2, x1 + J['hand_m'] * math.cos(g), 3e-4); near(f'{what} {i} tip y', y2, y1 - J['hand_m'] * math.sin(g), 3e-4); tips.append((x2, y2)); sums.append(g)      # down the screen is plus
                if what == 'arm': same('hand', S['arms'][i]['hand'], L[2:]); t >= 0 and not over and same('end of the trail', S['arms'][i]['trail'], L[2:])
        for i, A in enumerate(S['arms']):
            m, g = (None if over else state(u, f'j{i}.{k}', t) for k in ('motor', 'grips')); drawn = A['arm'] is not None; same(f'motor lamp on arm {i}', A['motor'], {1: 'var(--good)', 0: 'var(--line)'}.get(m) if drawn else None); same(f'brake pads on arm {i}', A['pads'], [] if not drawn or g not in (0, 1) else [[f'{k * (8.6 if g else 12) / 7:.3f}', 'var(--b)' if g else 'var(--soft)'] for k in (-1, 1)])      # pressed on the hub or away from it
    # the curves
    same('curves shown', [p['title'] for p in r['plots']], list(PLOTS))
    for p in r['plots']:
        want = {ink: (n, full(k)) for ink, (n, k) in PLOTS[p['title']].items() if runs[n] and full(k) in runs[n]['data']}
        if not any(n == 0 for n, _ in want.values()): same(p['title'], p.get('says'), 'not recorded'); continue
        own = lambda ink, n, k: rec['channels'][tail(k)]['name'] + (', ' + runs[n]['name'].lower() if other and ink in 'ab' else ''); same('legend of ' + p['title'], p['legend'], [[f'border-color:var(--{ink})', own(ink, n, k), f'{n}|{k}'] for ink, (n, k) in want.items()]); same('lines of ' + p['title'], sorted(c['ink'] for c in p['curves']), sorted(f'var(--{ink})' for ink in want))
        ys = [(number(a), y - 4) for a, x, y, how in p['axes'] if x == 38]; xs = [(number(a), x) for a, x, y, how in p['axes'] if x != 38]; line = lambda q: (lambda v: q[0][1] + (v - q[0][0]) * (q[-1][1] - q[0][1]) / (q[-1][0] - q[0][0])); assert len(xs) > 1 and len(ys) > 1, p['title']; X, Y = line(xs), line(ys)
        if lo <= t * 10000 <= hi: near('cursor of ' + p['title'], float(p['cursor'] or 'nan'), X(float(t)), .01)
        for c in p['curves']:
            n, k = want.get(c['ink'][6:-1], (0, None))
            if k is None: continue
            T = rows_of(runs[n]); V = values_of(rec, runs[n], k); a, b = max(0, bisect(T, lo) - 1), min(len(T) - 1, bisect(T, hi)); P = [(T[i] / 10000, V[i]) for i in range(a, b + 1) if V[i] is not None]; same('points of ' + k, c['n'], len(P))
            for i, m in c['points']:
                if i < len(P): x, y = map(float, m[1:].split(' ')); near(f'{k} of run {n}, point {i}, time', x, X(P[i][0]), .06); near(f'{k} of run {n}, point {i}, value', y, Y(float(P[i][1])), .06)
    # the story
    for u, shown in ((main, r['story']), (other, r['other'])):
        if u: same('story', [x[:2] for x in shown], [['never' if e['t'] is None else clock(Fraction(str(e['t']))), (rec['joints'][e['joint']]['name'] + ': ' if e['joint'] is not None else '') + e['text']] for e in u['events']])
    past = [e['t'] is not None and Fraction(str(e['t'])) <= t for e in main['events']]; same('events marked as past', ['done' in x[2] for x in r['story']], past); same('event marked as now', [i for i, x in enumerate(r['story']) if 'now' in x[2]], [sum(past) - 1] if any(past) else [])
    return bad


def values_of(rec, run, key, _kept={}):
    k = id(run['data'][key])
    if k not in _kept:
        v, out, step = 0, [], Fraction(str(rec['channels'][tail(key)]['step']))
        for d in run['data'][key]: v += d or 0; out.append(None if d is None else v * step)
        _kept[k] = run, out
    return _kept[k][1]


class Tree(HTMLParser):
    """page.html as nested lists, for the stand-in."""
    def __init__(self, text): super().__init__(); self.top = ['#', {}, []]; self.open = [self.top]; self.feed(text)
    def handle_starttag(self, tag, attrs):
        e = [tag, {k: v or '' for k, v in attrs}, []]; self.open[-1][2].append(e)
        if tag not in ('meta', 'input', 'link', 'br', 'img'): self.open.append(e)
    def handle_endtag(self, tag):
        while self.open.pop()[0] != tag: pass
    def handle_data(self, x):
        if x.strip() and self.open[-1][0] not in ('style', 'script'): self.open[-1][2].append(x)
    def html(self): return next(e for e in self.top[2] if e[0] == 'html')


class Stand(Engine):
    """The whole page on the stand-in, opened with these recordings."""
    def __init__(self, recs, card=568, window=1200, plant=None):
        text = (V / 'page.html').read_text()
        for a, b in plant or (): assert text.count(a) == 1, (text.count(a), a); text = text.replace(a, b)
        head, script = text.split('<script>'); nodes = ''.join(f'<script data-recording>{i}</script>' for i in range(len(recs))); tree = Tree(head.replace(page.MARK, '')).html(); body = next(e for e in tree[2] if e[0] == 'body'); body[2] += [['script', {'data-recording': ''}, [str(i)]] for i in range(len(recs))]
        self.run(None); self.run((V / 'standin.js').read_text()); self.run((V / 'look.js').read_text()); self.run(f'load({json.dumps(tree)}, {json.dumps([json.dumps(r) for r in recs])}, {json.dumps(dict(card=card, window=window))}); 0'); self.run(script.split('</script>')[0] + ';0')
        if self("document.documentElement.dataset.ready || document.getElementById('trouble').textContent") != '1': raise RuntimeError(self("document.getElementById('trouble').textContent"))
    def look(self, n=0): return json.loads(self.tour(n))
    def tour(self, n): return self.run(f'JSON.stringify(look({n}))')
    def now(self): return dict(self('screen_()'), did='now')
    def key(self, k): self.run(f"document.dispatchEvent(new Event('keydown', {{ key: {json.dumps(k)}, target: {{ tagName: 'BODY' }} }})); 0"); return self.now()


SEEN = json.loads((V / 'seen.json').read_text())


@functools.cache
def tours():
    """The tour through the whole gallery, at the size the real browser had."""
    e = Stand([raw(f) for f in FILES], card=SEEN.get('card', [568])[0], window=SEEN.get('window', 1200)); return [e.tour(i) for i in range(len(FILES))]


BUGS = {      # planted one at a time by the reviewer on 2026-12-23. All nine passed the tests of that day, which looked only at the page's inner functions
    'the lamps of the run beside show the main run': [('const x = lampText(rec, r, k, at)', 'const x = lampText(rec, main, k, at)')], 'the numbers of the run beside are those of the main run': [('show(rec, l.run, l.key, at)', 'show(rec, main, l.key, at)')], 'the arm is upside down': [("l.setAttribute('y2', -s[3])", "l.setAttribute('y2', s[3])")],
    'the brake pads are inverted': [('(grip ? 8.6 : 12)', '(grip ? 12 : 8.6)')], 'the words for the brake are inverted': [("bits.push(lamp('grips') ?", "bits.push(!lamp('grips') ?")], 'a simulation says MEASURED': [("sim ? 'SIMULATION' : 'MEASURED'", "sim ? 'MEASURED' : 'SIMULATION'")], 'every lamp but the brake is always green': [("ok ? '\\u25CF'", "ok || !L.follows ? '\\u25CF'")],
    'the curves are 10 ms late': [('X(l.run.T[i]).toFixed(1)', 'X(l.run.T[i] + 10).toFixed(1)')], 'every outcome reads stopped and held': [("'Outcome: ' + main.end + '.'", "'Outcome: stopped and held.'")], 'an event jumps 5 ms too far': [('stop(); go(e.t); });', 'stop(); go(e.t + 5); });')],
}


@unittest.skipIf(ENGINE is None, "needs WebKit's JavaScript engine for Python (packages webkit2gtk-4.1 and python-gobject)")
class Screen(unittest.TestCase):
    def test_every_run_shows_its_recording(self):
        """At 40 random moments a run, at each lamp change and just before it."""
        g = random.Random(5); n = 0
        for f in FILES:
            rec = raw(f); e = Engine().open(raw(f)); moments = e('rec.moments')
            for i, run in enumerate(rec['runs']):
                for j in range(len(rec['joints'])):
                    turns = [a for k, v in run['lamps'].items() if not k.endswith('clamp') for a, _ in v if moments[0] < a < moments[-1]]; ts = [*g.sample(moments, 25), *turns, *[round(a - 1e-4, 4) for a in turns]]; seen = e.read(i, ts, j); n += sum(len(s['values']) + len(s['lamps']) for s in seen); self.assertEqual(compare(rec, seen), [], f.name)
        self.assertGreater(n, 20000)

    def test_a_changed_digit_is_found(self):
        rec = raw(FILES[1]); e = Engine().open(raw(FILES[1])); seen = e.read(0, e('rec.moments')); broken = copy.deepcopy(rec); broken['runs'][0]['data']['j0.angle'][500] += 100; self.assertEqual(compare(rec, seen), []); self.assertGreater(len(compare(broken, seen)), 100)

    def test_the_cursor_stops_only_at_recorded_moments(self):
        for f in FILES:
            r = raw(f); own = set()
            for run in r['runs']:
                k = 0
                for d in run['t']: k += d; own.add(k)
                own |= {round(a * 10000) for v in run['lamps'].values() for a, _ in v} | {round(x['t'] * 10000) for x in run['events'] if x['t'] is not None}
            self.assertLessEqual({round(t * 10000) for t in Engine().open(r)('rec.moments')}, own)

    def test_a_leg_of_three_joints_by_hand(self):
        """0.4 m at 30 deg, then a knee of -90 deg from there with 0.3 m, then 90 deg back with 0.1 m."""
        with tempfile.TemporaryDirectory() as d:
            p = Path(d, 'leg.csv'); p.write_text('t_ms,j0.angle,j1.angle,j2.angle,j1.amps,j0.coil\n0,30,-90,90,1.25,1\n1,30,-90,90,,0\n2,0,0,0,-0.04,0\n'); r = bring.table(p, 'leg', 'Leg', 'measurement', [.4, .3, .1], source='made up for a test', joined=True)
        e = Engine().open(json.loads(json.dumps(r))); c, s = math.cos(math.pi / 6), math.sin(math.pi / 6); want = [[0, 0, .4 * c, .4 * s], [.4 * c, .4 * s, .4 * c + .3 * s, .4 * s - .3 * c], [.4 * c + .3 * s, .4 * s - .3 * c, .5 * c + .3 * s, .5 * s - .3 * c]]
        for a, b in zip(e("bones(rec, rec.runs[0], 'angle', 0)"), want):
            for x, y in zip(a, b): self.assertAlmostEqual(x, y, 12)
        self.assertAlmostEqual(e("bones(rec, rec.runs[0], 'angle', 2)")[2][2], .8, 12); self.assertEqual(e("[0, 1, 2].map(t => show(rec, rec.runs[0], 'j1.amps', t))"), ['1.3 A', 'no value', '0.0 A']); self.assertEqual(e("show(rec, rec.runs[0], 'j1.volts', 0)"), 'not recorded'); self.assertEqual(e("lampText(rec, rec.runs[0], 'j0.health', 1).text"), 'not recorded')

    def test_a_brake_that_should_hold_and_does_not_is_marked(self):
        """Seen on the first picture of film 4: 'does not grip' had the mark of normal work while the arm fell."""
        e = Engine().open(raw(FILES[3])); self.assertEqual(e("[-10, 200].map(t => lampText(rec, rec.runs[0], 'j0.grips', t))"), [dict(text='does not grip', mark='●', cls='ok'), dict(text='does not grip', mark='▲', cls='off')])

    def test_slow_motion_is_slowest_at_the_event(self):
        r = Engine()("[0, .1, 1, 10, 1000].map(d => rate(5 + d, [{t: 5}, {t: null}]))"); self.assertEqual(r, sorted(r)); self.assertAlmostEqual(r[0], .15); self.assertAlmostEqual(r[2], 6.15); self.assertEqual(r[-1], 250)


@unittest.skipIf(ENGINE is None, "needs WebKit's JavaScript engine for Python (packages webkit2gtk-4.1 and python-gobject)")
class WholePage(unittest.TestCase):
    def test_every_reading_of_the_tour_is_the_recording(self):
        n = 0
        for f, x in zip(FILES, tours()): seen = json.loads(x); n += len(seen); self.assertEqual([b for r in seen for b in faults_on_screen(raw_once(f), r)][:5], [], f.name)
        self.assertGreater(n, 200)

    def test_each_planted_bug_is_found(self):
        rec = raw(FILES[3]); self.assertEqual([b for r in Stand([rec]).look() for b in faults_on_screen(rec, r)], [])
        for name, change in BUGS.items():
            with self.subTest(name): self.assertGreater(len([b for r in Stand([rec], plant=change).look() for b in faults_on_screen(rec, r)]), 0)

    def test_keys_and_playing(self):
        rec = raw(FILES[1]); e = Stand([rec]); seen = [e.key('0')]; self.assertEqual(seen[-1]['clock'], '0.00 ms'); seen.append(e.key('ArrowRight')); self.assertEqual(seen[-1]['slider'], seen[-2]['slider'] + 1); seen.append(e.key('n')); self.assertEqual(seen[-1]['clock'], '+0.20 ms'); seen.append(e.key('p')); self.assertEqual(seen[-1]['clock'], '0.00 ms'); e.key(' ')
        for i in range(12): e.run(f'frames({i * 1000}, 80, 12)'); seen.append(e.now())
        at = [r['slider'] for r in seen[4:]]; self.assertEqual(at, sorted(at)); self.assertGreater(at[-1], at[0]); e.key(' '); self.assertEqual(e('frames(99000, 80, 5)'), 0); self.assertEqual([b for r in seen for b in faults_on_screen(rec, r)], [])

    def test_a_real_table_with_holes(self):
        """The reviewer's table: a lamp that starts empty said 'film has ended', and one that stopped being recorded kept its green mark for 490 ms. Also: no angle, a hole in the rows, two arms, and a brake that is only half recorded."""
        with tempfile.TemporaryDirectory() as d:
            p = Path(d, 'a.csv'); p.write_text('t_ms,j0.angle,j0.coil,j0.health,j0.motor,j0.amps\n' + ''.join(f"{t},{t / 10},{'' if t < 20 else 1},{1 if t <= 20 else ''},1,{t / 100 if t % 20 else ''}\n" for t in [*range(0, 200, 10), *range(500, 700, 10)])); q = Path(d, 'b.csv'); q.write_text('t_ms,j0.amps,j0.volts,j0.grips\n0,1,20,0\n1,2,20,0\n2,3,21,1\n')
            a = json.loads(json.dumps(bring.table(p, 'a', 'A', 'measurement', [.4], source='made up for a test'))); b = json.loads(json.dumps(bring.table(q, 'b', 'B', 'measurement', [.4], source='made up for a test')))
        e = Stand([a, b]); seen = e.look(0); self.assertEqual([x for r in seen for x in faults_on_screen(a, r)], []); self.assertEqual([x for r in e.look(1) for x in faults_on_screen(b, r)], []); self.assertEqual(e.now()['stages'][0]['say'][0], 'No angle was recorded, so no arm is drawn.')
        core = Engine().open(a); lamp_ = lambda k, t: core(f"lampText(rec, rec.runs[0], '{k}', {t})"); none = lambda text: dict(text=text, mark='', cls='none'); self.assertEqual([lamp_('j0.coil', t) for t in (0, 10)], [none('no value')] * 2); self.assertEqual(lamp_('j0.coil', 20)['mark'], '●'); self.assertEqual(lamp_('j0.health', 510), none('no value')); self.assertEqual(lamp_('j0.motor', 400), none('on (old)')); self.assertEqual(lamp_('j0.motor', 691), none('film has ended')); self.assertEqual(core("[190, 200, 400, 510].map(t => show(rec, rec.runs[0], 'j0.angle', t))"), ['19.0 deg', '19.0 deg', '19.0 deg (old)', '51.0 deg'])
        self.assertEqual(core("lampText(rec, rec.runs[0], 'j0.reset', 5).text"), 'not recorded')

    def test_a_leg_on_the_screen(self):
        with tempfile.TemporaryDirectory() as d: p = Path(d, 'leg.csv'); p.write_text('t_ms,j0.angle,j1.angle,j2.angle,j1.plan,j1.motor\n' + ''.join(f'{t},{30 + t},{-90 + 2 * t},{90 - t},{-90 + t},{int(t < 9)}\n' for t in range(20))); r = json.loads(json.dumps(bring.table(p, 'leg', 'Leg', 'simulation', [.4, .3, .1], joined=True)))
        self.assertEqual([x for s in Stand([r]).look() for x in faults_on_screen(r, s)], [])


class Browser(unittest.TestCase):
    """viewer/seen.json: a tour with viewer/look.js through gallery.html in a real browser. Any change of page or recordings makes it old, and this fails until somebody looks again."""
    def test_the_page_that_was_looked_at_is_this_page(self):
        sha = lambda x: hashlib.sha256(x.encode()).hexdigest(); t = (V / 'gallery.html').read_text(); self.assertEqual(SEEN['script'], sha(t.split('<script>')[1].split('</script>')[0]), 'page.html changed since a real browser was looked at: look.js'); self.assertEqual(SEEN['recordings'], sha('\n'.join(x.split('</script>')[0] for x in t.split('data-recording>')[1:])), 'the recordings changed since a real browser was looked at: look.js'); self.assertRegex(SEEN['browser'], r'^(Chrome|Firefox|Version)/\d')

    @unittest.skipIf(ENGINE is None, "needs WebKit's JavaScript engine for Python")
    def test_the_real_browser_showed_the_same_to_the_letter(self): self.assertEqual(SEEN['films'], [hashlib.sha256(x.encode()).hexdigest() for x in tours()]); self.assertEqual(SEEN['readings'], sum(len(json.loads(x)) for x in tours()))


class Page(unittest.TestCase):
    def test_the_page_holds_the_files_unchanged(self): t = (V / 'gallery.html').read_text(); self.assertEqual(page.inside(t), [f.read_bytes() for f in FILES]); self.assertEqual(t, page.html([f.read_bytes() for f in FILES])); self.assertTrue(8 <= len(FILES) <= 12)

    def test_nothing_from_outside_and_nothing_private(self):
        t = (V / 'page.html').read_text(); self.assertEqual(set(re.findall(r'https?://[^\s\'"]+', t)), {'http://www.w3.org/2000/svg'}); self.assertIn("default-src 'none'", t); self.assertIsNone(re.search(r'\bfetch\(|XMLHttp|innerHTML|@import|<link|src=', t))
        for f in [*FILES, *V.glob('*.py'), *V.glob('*.js'), *V.glob('*.json'), V / 'page.html']: s = gzip.decompress(f.read_bytes()).decode() if f.suffix == '.gz' else f.read_text(); self.assertIsNone(re.search('/ho' + r'me/|/Users/|@[a-z]+\.[a-z]', s), f.name)

    def test_a_page_says_what_kind_of_data_it_is(self):
        r = raw(FILES[0]); self.assertEqual(r['kind'], 'simulation')
        for spoil, why in ((dict(kind=None), 'kind'), (dict(format='x'), 'format'), (dict(joints=[]), 'joint')):
            with self.assertRaisesRegex(ValueError, why): form.check({**r, **spoil})
        a = copy.deepcopy(r); a['runs'][0]['data']['j0.amps'].pop(); b = copy.deepcopy(r); b['runs'][0]['data']['j0.wish'] = b['runs'][0]['data']['j0.amps']
        for x in (a, b):
            with self.assertRaises(ValueError): form.check(x)
        with self.assertRaises(ValueError): page.html([FILES[0].read_bytes()] * 2)

    def test_command_line(self):
        """A good table gives a page. A bad one gives one plain sentence, no page and no Python traceback."""
        with tempfile.TemporaryDirectory() as d:
            a, out = Path(d, 'a.csv'), Path(d, 'a.html'); go = lambda *more: cli.main(['table', str(a), '--kind', 'measurement', '--hand', '.4', '--out', str(out), *more]); say = io.StringIO()
            for text, why in (('t_ms,j0.angel\n0,1\n1,1\n', 'unknown column'), ('t_ms,j0.angle\n0,1\n1,x\n', "line 3, column j0.angle: 'x' is not a number"), ('t_ms,j0.angle\n1,1\n0,2\n', 'must rise'), ('t_ms,j0.angle\n0,1\n,2\n', 'needs a time'), ('t_ms,j0.angle\n0,1\n1\n', 'line 3 has 1 cells'), ('t_ms,j0.coil\n0,1\n1,2\n', 'only 0, 1 or nothing'), ('t_ms,j3.angle\n0,1\n1,2\n', 'unknown channel j3.angle'), ('time,x\n0,1\n', 't_ms'), ('t_ms,j0.angle\n0,1\n', 'two rows'), ('', 't_ms'), ('t_ms,j0.amps,j0.amps\n0,1,1\n1,1,1\n', 'same name')):
                a.write_text(text); say = io.StringIO()
                with contextlib.redirect_stderr(say): self.assertEqual(go('--source', 'x'), 2, text)
                self.assertIn(why, say.getvalue()); self.assertEqual(say.getvalue().count('\n'), 1); self.assertFalse(out.exists())
            a.write_text('\ufefft_ms,j0.angle\n0,1\n1,2\n')
            with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                with self.assertRaises(SystemExit): go()      # no --source
                self.assertEqual(go('--source', ' '), 2); self.assertEqual(go('--source', 'made up, with nothing, today'), 0); self.assertEqual(cli.main(['table', f'{d}/none.csv', '--kind', 'simulation', '--source', 'x', '--hand', '.4', '--out', f'{d}/b.html']), 2)
            r = form.loads(page.inside(out.read_text())[0]); self.assertEqual((r['kind'], r['evidence']), ('measurement', [dict(what='What was recorded, with what and when', label='made up, with nothing, today')]))


BEYOND, OFF, MOVED = 'further than a healthy stop of the same machine', 'away from the same run with nothing broken', 'moved after the zero moment, planned movement included'


class Story(unittest.TestCase):
    TABLE = json.loads((HERE / 'joint/cases/results/level1-confirmation.json').read_text())

    def test_every_known_note_has_a_sentence(self):
        said = {a[2] for r in self.TABLE['faults'] for a in r.get('acts', [])}; self.assertEqual({s for s in said if s not in tell.LOG and not s.startswith('error ') and s not in ('outputs off', 'short circuit trip')}, set()); self.assertEqual({s for s in said if s.startswith('error ') and tell.code(int(s[6:])).startswith('error')}, set())

    def test_the_board_gets_the_credit_when_it_ordered_the_stop(self):
        """Film 10 said that the drive switched itself off with error 75. The board had put it in reset 0.05 ms before, and the code only shows that the model lets the program of a drive in reset run on."""
        _, run = form.load(FILES[9]), form.load(FILES[9])['runs'][0]; off = next(t for t, s in run['lamps']['j0.motor'] if not s and t > 0); told = next(t for t, s in run['lamps']['j0.reset'] if s and t > 0); self.assertTrue(0 < off - told < .3); self.assertEqual([e['text'] for e in run['events'] if e['who'] == 'drive' and e['t'] == off], ['The motor output goes off, because the board ordered it.']); self.assertFalse([e for e in run['events'] if 'error' in e['text']])
        tell_ = lambda reset, code: [e['text'] for e in tell.story({'j0.motor': [[0, 1], [5.05, 0]], 'j0.reset': [[0, 0], [reset, 1]]}, {'j0.code': [[0, 0], [code, 75]]}, [(1., 0, 'reset')]) if e['who'] == 'drive']; self.assertEqual(tell_(5., 5.05), ['The motor output goes off, because the board ordered it.'])
        for reset, code in ((6., 5.05), (5.04, 5.), (3., 5.05)): self.assertIn('error 75', tell_(reset, code)[0])      # ordered later, found before the order, or ordered long before

    def test_a_film_that_ends_in_a_fall_says_so(self):
        from independent.commercial.openstack.viewer import film
        for f in FILES:
            r = raw(f); u = r['runs'][0]; j = r['made'].get('joint') or 0; T = [x / 10000 for x in rows_of(u)]; q = [float(x) for x, t in zip(values_of(r, u, f'j{j}.angle'), T) if t >= T[-1] - film.LAST]; mm = 1e3 * r['joints'][j]['hand_m'] * math.radians(max(q) - min(q)); self.assertEqual('still moving when the film ends' in u.get('note', ''), u['end'] == 'NOT stopped', f.name)
            if 'note' in u: self.assertAlmostEqual(int(re.search(r'(\d+) mm in the last 50 ms', u['note'])[1]), mm, delta=.6 + .05 * mm, msg=f.name)
        for i in (3, 4): r = raw(FILES[i]); self.assertGreaterEqual(r['view'][1], rows_of(r['runs'][0])[-1] / 10000 - .1)      # the fall can be seen to the end of the film at once

    def test_how_usual_a_run_is(self):
        """Place, middle and worst again from the published table. Film 11 leaves out the planned stop of its row and has its own 16 machines, one of which must be the film."""
        own = json.loads((V / 'neighbours.json').read_text())
        for f in FILES:
            r = raw(f); said = r['typical']; case = (r['made'].get('row') or {}).get('case') or r['made'].get('case'); nums = [float(x) for x in re.findall(r'\d+\.\d', said)]
            if case is None or r['made']['job'].startswith('three'): self.assertEqual(nums, []); continue
            rows = own[case] if case in own else [x for x in self.TABLE['faults'] if x['case'] == case and x['off'] == 'nothing']; self.assertEqual(sorted(x['machine'] for x in rows), list(range(16))); here = r['runs'][0]['numbers'][0]; quiet = here['name'] == OFF; v = sorted((x['off_path_mm'] if quiet else x['beyond_healthy_mm'] for x in rows if (x['outcome'] in ('missed', 'no effect')) == quiet), reverse=True); mid = (v[(len(v) - 1) // 2] + v[len(v) // 2]) / 2; self.assertEqual(nums, [float(f'{mid:.1f}'), float(f'{v[0]:.1f}')], f.name); self.assertIn(f'{len(v)} machines', said)
            if r['made'].get('row'): place = [abs(x - here['value']) < .01 for x in v].index(True) + 1; self.assertTrue(said.startswith('The worst of' if place == 1 else f'Place {place} of'), said)
            else: self.assertEqual('goes further than all' in said, here['value'] > v[0])
        healthy = [x for x in self.TABLE['healthy'] if x['off'] == 'nothing']; self.assertIn(f'of {len(healthy)} healthy runs of the study, {sum(x["stopped"] for x in healthy)} was', raw(FILES[7])['typical'])

    def test_an_unknown_note_is_shown_as_it_is(self): self.assertIn('The board notes: something new.', [e['text'] for e in tell.story({}, {}, [(1., 0, 'something new')])])

    def test_times_of_the_story_are_times_of_the_recording(self):
        """Each entry is the moment of a lamp change, of the fault or stop, or of the board's log. The page adds no number to a sentence but the drive's own error code."""
        for f in FILES:
            for run in raw(f)['runs']:
                turns = {a for v in run['lamps'].values() for a, _ in v}; own = [e for e in run['events'] if e['who'] in ('drive', 'brake') and e['t'] is not None]; self.assertLessEqual({e['t'] for e in own}, turns, f.name); self.assertEqual([re.sub(r'\(error \d+\)', '', e['text']) for e in run['events'] if re.search(r'\d', re.sub(r'\(error \d+\)', '', e['text']))], []); t = [e['t'] for e in run['events'] if e['t'] is not None]; self.assertEqual(t, sorted(t))

    def test_same_numbers_as_the_published_table(self):
        """Seven gallery runs repeat a fault row, one a healthy row of level1-confirmation.json."""
        n = 0
        for f in FILES:
            r = raw(f); w = r['made'].get('row'); main = r['runs'][0]; num = {x['name']: x['value'] for x in main['numbers']}
            if not w: continue
            n += 1
            if w['case'] is None: h = next(x for x in self.TABLE['healthy'] if x['machine'] == w['machine'] and x['job'] == r['made']['job'] and x['off'] == 'nothing'); self.assertTrue(h['stopped']); self.assertAlmostEqual(h['at_s'], r['made']['at_s'], 6); self.assertIn(h['why'].split(': ')[1], [k for k, v in tell.LOG.items() if v[1] == main['events'][0]['text']]); continue
            row = next(x for x in self.TABLE['faults'] if x['case'] == w['case'] and x['machine'] == w['machine'] and x['off'] == 'nothing'); self.assertAlmostEqual(num[MOVED], row['moved_mm'], delta=.01, msg=f.name); self.assertEqual({'stopped': 'stopped and held', 'not stopped': 'NOT stopped', 'missed': 'nobody stopped it'}[row['outcome']], main['end'])
            if row['outcome'] == 'missed': self.assertAlmostEqual(num[OFF], row['off_path_mm'], delta=.01, msg=f.name)
            elif r['name'] != '11-stop-board-loses-power': self.assertAlmostEqual(num[BEYOND], row['beyond_healthy_mm'], delta=.01, msg=f.name)
            if row['outcome'] == 'missed': self.assertEqual([e['who'] for e in main['events']], ['we broke', 'nobody']); self.assertTrue(all(len([a for a, _ in v if a > 0]) == 0 for k, v in main['lamps'].items() if k != 'branch.clamp'))
        self.assertEqual(n, 8)


class ByHand(unittest.TestCase):
    """What the films show against sums on paper."""
    def film(self, n): r = form.load(FILES[n - 1]); return r, r['runs'][0]
    def turn(self, run, key, state, after=-2.): return next(t for t, s in run['lamps'][key] if s == state and t > after)

    def test_frozen_program_to_grip(self):
        """Last pulse + the timer's 0.2 ms, seen at the next 0.05 ms step. Then the brake's 28 ms (nominal, joint/outside/data.py) to 90 %."""
        from independent.commercial.joint.outside.boards import T
        _, run = self.film(2); quiet, off, grip = self.turn(run, 'j0.health', 0), self.turn(run, 'j0.coil', 0), self.turn(run, 'j0.grips', 1); self.assertTrue(0 <= off - quiet - T['health_lapse_ms'] <= .1001, (quiet, off)); self.assertAlmostEqual(grip - off, 28., delta=.1)

    def test_fall_when_the_brake_does_not_grip(self):
        """Nothing but gravity, less the friction of the gear, moves arm and rotor: angle = a t^2 / 2 for the first 60 ms after the motor goes off. Within 10 %."""
        from independent.commercial.joint.cases import play
        r, run = self.film(4); w = r['made']['row']; m = play.machine(w['stream'], w['machine'], r['made']['state']); j, G = m['joint'], m['load']['gravity_nm']; off = self.turn(run, 'j0.motor', 0); at = lambda t: math.radians(form.at(run, 'j0.angle', t, r['channels'])); q0 = at(off); N = j['gear']['ratio']; J = m['load']['j'] + j['motor']['rotor_j'] * N * N
        pull = G * math.cos(q0); share = j['motor']['rotor_j'] * N * N / J; f = j['gear']['fric_fixed_nm'] + j['gear']['fric_load'] * share * pull; a = (pull - f) / J; T = .06; self.assertAlmostEqual((q0 - at(off + 1e3 * T)) / (.5 * a * T * T), 1., delta=.10)

    def test_current_that_holds_the_arm(self):
        """Before the stop the arm of film 4 stands still: gravity / (gear x torque per ampere), give or take the friction, which may help or hinder."""
        from independent.commercial.joint.cases import play
        r, run = self.film(4); w = r['made']['row']; m = play.machine(w['stream'], w['machine'], r['made']['state']); g, o = m['joint']['gear'], m['joint']['motor']; q = math.radians(form.at(run, 'j0.angle', -10, r['channels'])); pull = m['load']['gravity_nm'] * math.cos(q); amps = form.at(run, 'j0.amps', -10, r['channels']); f = g['fric_fixed_nm'] + g['fric_load'] * pull; k = g['ratio'] * o['kt_nm_a']; self.assertTrue((pull - f) / k * .98 <= amps <= (pull + f) / k * 1.02, ((pull - f) / k, amps, (pull + f) / k))

    def test_bad_reading_shows_the_true_current_beside_the_told_one(self):
        """Film 7: the readings are multiplied by the drawn factor, so told / true is that factor. Mean over 50 ms, 5 %."""
        from independent.commercial.joint.cases import play
        from independent.commercial.joint.cases.faults import CASES
        r, run = self.film(7); w = r['made']['row']; s = play.strikes(w['stream'], 16)[w['machine']]; k = play.aim(CASES[w['case']], s, w['stream'])[0].value; ts = [10 + i for i in range(50)]; mean = lambda c: sum(form.at(run, c, t, r['channels']) for t in ts); self.assertAlmostEqual(mean('j0.said_amps') / mean('j0.amps') / k, 1., delta=.05)


class Camera(unittest.TestCase):
    def test_the_camera_changes_nothing(self):
        """The same short run with and without the camera, bit for bit. And its times are the joint's own."""
        from independent.commercial.joint.cases import play, work
        from independent.commercial.joint.cases.faults import CASES
        from independent.commercial.joint.outside import data
        from independent.commercial.openstack.viewer import film
        f = [play.replace(CASES['drive program frozen'].faults[0][0], t=.2)]; a = play.run(work.JOBS['short'], [data.heavy()], faults=f, end=.26); b, c, _ = film.shoot(work.JOBS['short'], [data.heavy()], .2, faults=f, end=.26)
        for k in a.trace: self.assertTrue(play.np.array_equal(a.trace[k], b.trace[k], equal_nan=True), k)
        self.assertEqual(a.log, b.log); run = film.develop('main', 'x', (b, c, None), .2, f); quiet = next(e['t'] for e in run['events'] if 'misses' in e['text']); self.assertAlmostEqual(quiet, 1e3 * (next(t for t, _, w in b.log if 'quiet' in w) - .2), 3)
        t = form.unpack(run['t'], form.T_STEP); self.assertIn(0., t); close = [y - x for x, y in zip(t, t[1:]) if -1 <= x < 4.9]; self.assertLessEqual(max(close), .0501)      # every step around the fault
        with tempfile.TemporaryDirectory() as d:      # the stop board's own memory of the same run
            p = Path(d, 'm.npz'); b.recorder.save(p, b.log); r = bring.board(p, 'm', 'Memory', 'simulation', [.4]); m = r['runs'][0]; self.assertNotIn('j0.amps', m['data']); self.assertAlmostEqual(form.at(m, 'j0.angle', 0., r['channels']), form.at(run, 'j0.angle', quiet, form.CHANNELS), delta=.5); self.assertEqual(form.lamp_at(m, 'j0.coil', 5.), 0); self.assertEqual(form.lamp_at(m, 'j0.coil', -5.), 1)

    def test_film_two_is_still_what_the_joint_does(self):
        """If this fails, joint/ has changed since the gallery was filmed: `viewer film`, then `viewer page`, then a tour with viewer/look.js in a real browser again."""
        from independent.commercial.joint.cases import play, work
        from independent.commercial.joint.outside import data
        from independent.commercial.openstack.viewer import film
        r = raw(FILES[1]); a = play.run(work.JOBS['lower'], [data.heavy()], faults=[play.replace(film.CASES['drive program frozen'].faults[0][0], t=.75)]); self.assertAlmostEqual(film.scoring.score(a)['moved_mm'], {x['name']: x['value'] for x in r['runs'][0]['numbers']}[MOVED], delta=.01)


if __name__ == '__main__': unittest.main()
