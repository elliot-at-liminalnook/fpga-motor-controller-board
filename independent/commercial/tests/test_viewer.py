"""The viewer shows what was recorded and nothing else. SPDX-License-Identifier: MIT

    independent/commercial/bin/light python3 -B -m unittest independent.commercial.tests.test_viewer        about 10 s

The page's own script runs here in WebKit's JavaScript engine, without a page. What a real browser put on the screen is in viewer/seen.json and is compared too.
This test decodes the recordings by itself, with fractions, and does not use the viewer's own decoder for the expected values."""
import atexit, copy, gzip, json, math, os, random, re, subprocess, sys, tempfile, unittest
from bisect import bisect
from decimal import ROUND_HALF_UP, Decimal
from fractions import Fraction
from pathlib import Path
from independent.commercial.openstack.viewer import __main__ as cli, bring, form, page, tell
HERE = Path(__file__).resolve().parents[1]; V = HERE / 'openstack/viewer'; FILES = sorted((V / 'recordings').glob('*.json.gz'))
CHILD = """import json, sys, gi
gi.require_version('JavaScriptCore', '4.1')
from gi.repository import JavaScriptCore as J
c = J.Context(); print('ready', flush=True)
for line in sys.stdin:
    v = c.evaluate(json.loads(line), -1); e = c.get_exception(); c.clear_exception(); print(json.dumps(dict(error=e.get_message()) if e else dict(value=v.to_string())), flush=True)"""


def start():
    """WebKit's JavaScript engine in a process of its own. It takes over 2 GB of address space, and inside this process that broke the 3 GB limit of bin/light now and then."""
    p = subprocess.Popen([sys.executable, '-I', '-c', CHILD], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True, env={**os.environ, 'GIGACAGE_ENABLED': '0', 'JSC_useJIT': '0'}); atexit.register(lambda: (p.stdin.close(), p.wait(10), p.stdout.close()))
    return p if p.stdout.readline() == 'ready\n' else None


ENGINE = start()
raw = lambda f: json.loads(gzip.decompress(Path(f).read_bytes())); tail = lambda k: k if k.startswith('branch.') else k.split('.', 1)[1]


def stored(rec, run, key, t, _kept={}):
    """The last stored value at or before t (a Fraction, ms), as a Fraction. None: no value. 'absent': no such channel."""
    if key not in run['data']: return 'absent'
    k = id(run['data'][key]), sum(x or 0 for x in run['data'][key])
    if k not in _kept:
        step = Fraction(str(rec['channels'][tail(key)]['step'])); now = v = Fraction(0); times, values = [], []
        for dt, dv in zip(run['t'], run['data'][key]): now += Fraction(dt, 10000); v += dv or 0; times.append(now); values.append(None if dv is None else v * step)
        _kept[k] = run, times, values                              # the run is kept too, so that its id stays its own
    _, times, values = _kept[k]; i = bisect(times, t); return None if not i or t > times[-1] else values[i - 1]


def words(rec, key, v):
    if v == 'absent': return 'not recorded'
    if v is None: return 'no value'
    c = rec['channels'][tail(key)]; d = Decimal(float(v)); s = abs(d).quantize(Decimal(1).scaleb(-c['digits']), ROUND_HALF_UP); return ('−' if d < 0 and s != 0 else '') + str(s) + ' ' + c['unit']


def lamp(rec, run, key, t):
    if key not in run['lamps']: return 'not recorded'
    if t > Fraction(sum(run['t']), 10000): return 'film has ended'
    s = [v for a, v in run['lamps'][key] if Fraction(str(a)) <= t][-1]; return rec['lamps'][tail(key)]['on' if s else 'off']


def compare(rec, seen):
    """seen: [{run, t, values {key: text}, lamps {key: text}}] -> every place where screen and recording differ."""
    bad = []
    for s in seen:
        run = rec['runs'][s['run']]; t = Fraction(str(s['t']))
        bad += [(s['t'], k, x, w) for k, x in s['values'].items() if x != (w := words(rec, k, stored(rec, run, k, t)))]; bad += [(s['t'], k, x, w) for k, x in s['lamps'].items() if x != (w := lamp(rec, run, k, t))]
    return bad


class Engine:
    """The page's script, the part between CORE and END CORE."""
    def __init__(self): self.run(re.search(r'/\*CORE.*?/\*END CORE\*/', (V / 'page.html').read_text(), re.S)[0].replace('const ', 'var '))
    def run(self, code):
        ENGINE.stdin.write(json.dumps(code) + '\n'); ENGINE.stdin.flush(); r = json.loads(ENGINE.stdout.readline())
        if 'error' in r: raise RuntimeError(r['error'])
        return r['value']
    def __call__(self, code): return json.loads(self.run(f'JSON.stringify({code})'))
    def open(self, rec): self.run(f'var rec = open_({json.dumps(rec)}); 0'); return self
    def read(self, run, times, joint=0): return self(f"{json.dumps(times)}.map(t => ({{run: {run}, t, values: Object.fromEntries(keysOf(rec, 'channels', {joint}).map(k => [k, show(rec, rec.runs[{run}], k, t)])), lamps: Object.fromEntries(keysOf(rec, 'lamps', {joint}).map(k => [k, lampText(rec, rec.runs[{run}], k, t).text]))}}))")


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
            p = Path(d, 'leg.csv'); p.write_text('t_ms,j0.angle,j1.angle,j2.angle,j1.amps,j0.coil\n0,30,-90,90,1.25,1\n1,30,-90,90,,0\n2,0,0,0,-0.04,0\n'); r = bring.table(p, 'leg', 'Leg', 'measurement', [.4, .3, .1], joined=True)
        e = Engine().open(json.loads(json.dumps(r))); c, s = math.cos(math.pi / 6), math.sin(math.pi / 6); want = [[0, 0, .4 * c, .4 * s], [.4 * c, .4 * s, .4 * c + .3 * s, .4 * s - .3 * c], [.4 * c + .3 * s, .4 * s - .3 * c, .5 * c + .3 * s, .5 * s - .3 * c]]
        for a, b in zip(e("bones(rec, rec.runs[0], 'angle', 0)"), want):
            for x, y in zip(a, b): self.assertAlmostEqual(x, y, 12)
        self.assertAlmostEqual(e("bones(rec, rec.runs[0], 'angle', 2)")[2][2], .8, 12); self.assertEqual(e("[0, 1, 2].map(t => show(rec, rec.runs[0], 'j1.amps', t))"), ['1.3 A', 'no value', '0.0 A']); self.assertEqual(e("show(rec, rec.runs[0], 'j1.volts', 0)"), 'not recorded'); self.assertEqual(e("lampText(rec, rec.runs[0], 'j0.health', 1).text"), 'not recorded')

    def test_a_brake_that_should_hold_and_does_not_is_marked(self):
        """Seen on the first picture of film 4: 'does not grip' had the mark of normal work while the arm fell."""
        e = Engine().open(raw(FILES[3])); self.assertEqual(e("[-10, 200].map(t => lampText(rec, rec.runs[0], 'j0.grips', t))"), [dict(text='does not grip', mark='●', cls='ok'), dict(text='does not grip', mark='▲', cls='off')])

    def test_slow_motion_is_slowest_at_the_event(self):
        r = Engine()("[0, .1, 1, 10, 1000].map(d => rate(5 + d, [{t: 5}, {t: null}]))"); self.assertEqual(r, sorted(r)); self.assertAlmostEqual(r[0], .15); self.assertAlmostEqual(r[2], 6.15); self.assertEqual(r[-1], 250)


class Browser(unittest.TestCase):
    def test_what_a_real_browser_showed(self):
        """viewer/seen.json: texts read from the screen elements of the gallery in a real browser (viewer/look.js)."""
        d = json.loads((V / 'seen.json').read_text()); by = {raw(f)['name']: raw(f) for f in FILES}; self.assertEqual({s['name'] for s in d['seen']}, set(by)); n = 0
        for s in d['seen']: self.assertEqual(compare(by[s['name']], [s]), [], s['name']); self.assertEqual(s['clock'], ('+' if s['t'] > 0 else '') + words({'channels': {'t': dict(digits=2, unit='ms')}}, 'j0.t', Fraction(str(s['t'])))); n += len(s['values']) + len(s['lamps'])
        self.assertGreater(n, 1000)
        for s in d['heads']: self.assertEqual(s['numbers'], [words({'channels': {'n': dict(digits=x['digits'], unit=x['unit'])}}, 'j0.n', x['value']) for x in by[s['name']]['runs'][0]['numbers']]); self.assertEqual(s['events'], [e['text'] for e in by[s['name']]['runs'][0]['events']]); self.assertEqual(s['kind'], 'SIMULATION')


class Page(unittest.TestCase):
    def test_the_page_holds_the_files_unchanged(self): t = (V / 'gallery.html').read_text(); self.assertEqual(page.inside(t), [f.read_bytes() for f in FILES]); self.assertEqual(t, page.html([f.read_bytes() for f in FILES])); self.assertTrue(8 <= len(FILES) <= 12)

    def test_nothing_from_outside_and_nothing_private(self):
        t = (V / 'page.html').read_text(); self.assertEqual(set(re.findall(r'https?://[^\s\'"]+', t)), {'http://www.w3.org/2000/svg'}); self.assertIn("default-src 'none'", t); self.assertIsNone(re.search(r'\bfetch\(|XMLHttp|innerHTML|@import|<link|src=', t))
        for f in [*FILES, *V.glob('*.py'), V / 'page.html', V / 'seen.json']: s = gzip.decompress(f.read_bytes()).decode() if f.suffix == '.gz' else f.read_text(); self.assertIsNone(re.search('/ho' + r'me/|/Users/|@[a-z]+\.[a-z]', s), f.name)

    def test_a_page_says_what_kind_of_data_it_is(self):
        r = raw(FILES[0]); self.assertEqual(r['kind'], 'simulation')
        for spoil, why in ((dict(kind=None), 'kind'), (dict(format='x'), 'format'), (dict(joints=[]), 'joint')):
            with self.assertRaisesRegex(ValueError, why): form.check({**r, **spoil})
        a = copy.deepcopy(r); a['runs'][0]['data']['j0.amps'].pop(); b = copy.deepcopy(r); b['runs'][0]['data']['j0.wish'] = b['runs'][0]['data']['j0.amps']
        for x in (a, b):
            with self.assertRaises(ValueError): form.check(x)
        with self.assertRaises(ValueError): page.html([FILES[0].read_bytes()] * 2)

    def test_command_line(self):
        with tempfile.TemporaryDirectory() as d: Path(d, 'a.csv').write_text('t_ms,j0.angle\n0,1\n1,2\n'); self.assertEqual(cli.main(['table', f'{d}/a.csv', '--kind', 'measurement', '--hand', '.4', '--out', f'{d}/a.html']), 0); r = form.loads(page.inside(Path(d, 'a.html').read_text())[0]); self.assertEqual(r['kind'], 'measurement'); Path(d, 'b.csv').write_text('t_ms,j0.angel\n0,1\n'); self.assertRaisesRegex(ValueError, 'unknown column', bring.table, f'{d}/b.csv', 'b', 'b', 'measurement', [.4])


class Story(unittest.TestCase):
    TABLE = json.loads((HERE / 'joint/cases/results/level1-confirmation.json').read_text())

    def test_every_known_note_has_a_sentence(self):
        said = {a[2] for r in self.TABLE['faults'] for a in r.get('acts', [])}; self.assertEqual({s for s in said if s not in tell.LOG and not s.startswith('error ') and s not in ('outputs off', 'short circuit trip')}, set()); self.assertEqual({s for s in said if s.startswith('error ') and tell.code(int(s[6:])).startswith('error')}, set())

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
            row = next(x for x in self.TABLE['faults'] if x['case'] == w['case'] and x['machine'] == w['machine'] and x['off'] == 'nothing'); self.assertAlmostEqual(num['hand moved after the zero moment'], row['moved_mm'], delta=.01, msg=f.name); self.assertEqual({'stopped': 'stopped and held', 'not stopped': 'NOT stopped', 'missed': 'nobody stopped it'}[row['outcome']], main['end'])
            if r['name'] != '11-stop-board-loses-power': self.assertAlmostEqual(num['furthest from the same run with nothing broken'], row['off_path_mm'], delta=.01, msg=f.name)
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
        """If this fails, joint/ has changed since the gallery was filmed: `viewer film`, then `viewer page`, then read viewer/seen.json again."""
        from independent.commercial.joint.cases import play, work
        from independent.commercial.joint.outside import data
        from independent.commercial.openstack.viewer import film
        r = raw(FILES[1]); a = play.run(work.JOBS['lower'], [data.heavy()], faults=[play.replace(film.CASES['drive program frozen'].faults[0][0], t=.75)]); self.assertAlmostEqual(film.scoring.score(a)['moved_mm'], r['runs'][0]['numbers'][0]['value'], delta=.01)


if __name__ == '__main__': unittest.main()
