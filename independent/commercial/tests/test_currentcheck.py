"""The current check: hand calculations, planted faults, and each failure found while writing it.  SPDX-License-Identifier: MIT

What it covers: the rule itself, compiled for this computer; that the recorded results belong to the patch in the tree; times and currents against a
hand calculation; one planted fault in the emulator and on a falling joint. Not covered: real transistors, real noise, wiring.

    bin/light python3 -B -m unittest tests.test_currentcheck -v
"""
import hashlib, json, math, os, pathlib, re, subprocess, sys, tempfile, unittest
BASE = pathlib.Path(__file__).resolve().parents[1]; sys.path.insert(0, str(BASE.parents[1])); HERE = BASE / 'studies/currentcheck'; WORK = BASE / 'build/currentcheck-r2'; RES = HERE / 'results'
PATCH = HERE / 'patches/0004-current-check.patch'; DOC = BASE.parents[1] / 'docs/independent-commercial/topics/CURRENTCHECK.md'
load = lambda n: json.loads((RES / f'{n}.json').read_text()); sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
rows = lambda n, **k: [r for r in load(n)['rows'] if all(str(r.get(a)) == str(b) for a, b in k.items())]
PROBE = WORK / 'emu-target/release/current'; built = unittest.skipUnless(PROBE.exists() and (WORK / 'cc_x1.so').exists(), 'run studies/currentcheck/build.py and cargo.sh build --release --locked')
R, L, VBUS, SHARE = .047, 28.6e-6, 24., .95      # vendor/moteus fw/test/spmsm_motor_simulator.h:28-58; current.rs plants 0.95 of the bus

HARNESS = r'''
#define private public
#include "ext_current.h"
#undef private
#include <cstdio>
#include <cstddef>
#include <cmath>
using moteus::ExtCurrent;
static int bad = 0;
#define CHECK(x) do { if (!(x)) { std::printf("FAILED %s\n", #x); bad = 1; } } while (0)
int main() {
  const float scale = 3.3f / 4096 / (.0005f * 20);           // x1: 0.0806 A per code
  { ExtCurrent c; for (int i = 0; i < 9; i++) CHECK(!c.ISR_MustStop(0, 4095, 0)); c.Update(60, scale); for (int i = 0; i < 9; i++) CHECK(!c.ISR_MustStop(0, 4095, 0)); }   // ratio 0: off
  ExtCurrent c; c.config.ratio = 1.5f; c.ISR_SetZero(2050, 2040, 2048); c.Update(60, scale); CHECK(c.limit_ == 1117);      // 90 A / 0.08057 A
  for (int s = 0; s < 6; s++) { uint32_t v[3] = {2050, 2040, 2048}; const int up = s % 2 ? -1 : 1;       // each phase, each direction
    v[s / 2] += up * 1117; CHECK(!c.ISR_MustStop(v[0], v[1], v[2])); CHECK(!c.ISR_MustStop(v[0], v[1], v[2]));         // at the limit: allowed
    v[s / 2] += up; CHECK(!c.ISR_MustStop(v[0], v[1], v[2])); CHECK(c.ISR_MustStop(v[0], v[1], v[2])); CHECK(!c.ISR_MustStop(2050, 2040, 2048)); }
  CHECK(!c.ISR_MustStop(4000, 2040, 2048)); CHECK(!c.ISR_MustStop(2050, 2040, 2048)); CHECK(!c.ISR_MustStop(4000, 2040, 2048));          // single spikes are forgiven
  c.ISR_MustStop(2050, 2040, 2048); c.Update(120, scale); CHECK(c.limit_ == 1737);                      // the maker's own limit: 180 A lies outside the converter
  c.config.steps = 1; c.Update(60, scale); CHECK(c.ISR_MustStop(4095, 2040, 2048));
  // Any one damaged bit of any number the check keeps. The first version did not cover steps_, limit_ and zero_: damage to steps_ blinded it, and a damaged limit_ was sealed in as correct at the next motor start.
  c.config.steps = 2; c.Update(60, scale); for (uint32_t *w : {&c.zero_[0], &c.zero_[1], &c.zero_[2], &c.limit_, &c.steps_, &c.seal_}) for (int b = 0; b < 32; b++) {
    *w ^= 1u << b; CHECK(c.ISR_MustStop(2050, 2040, 2048)); *w ^= 1u << b; CHECK(!c.ISR_MustStop(2050, 2040, 2048));
    ExtCurrent d = c; uint32_t *v = reinterpret_cast<uint32_t *>(reinterpret_cast<char *>(&d) + (reinterpret_cast<char *>(w) - reinterpret_cast<char *>(&c)));
    *v ^= 1u << b; d.ISR_SetZero(2050, 2040, 2048); CHECK(d.ISR_MustStop(2050, 2040, 2048)); d.Update(60, scale); CHECK(d.ISR_MustStop(2050, 2040, 2048)); }     // neither a new start nor a new setting hides it
  for (int b = 0; b < 32; b++) { ExtCurrent d = c; d.ISR_MustStop(4000, 2040, 2048); d.count_ ^= 1u << b; int n = 1; while (n < 9 && !d.ISR_MustStop(4000, 2040, 2048)) n++; CHECK(n <= 2); CHECK(!d.ISR_MustStop(2050, 2040, 2048)); }     // the running count: one step late at most, and no false stop
  static_assert(sizeof(ExtCurrent) - offsetof(ExtCurrent, zero_) == 7 * 4, "a new number: cover it above");
  c.config.ratio = NAN; c.Update(60, scale); CHECK(!c.ISR_MustStop(4095, 0, 0) && !c.ISR_MustStop(4095, 0, 0));                                             // not a number: off, as documented
  return bad;
}'''


def near(a, b, rel=1e-6, abs_=0): return abs(a - b) <= max(rel * abs(b), abs_)


def rule(change=None):
    with tempfile.TemporaryDirectory() as d: return rule_in(pathlib.Path(d), change)


def rule_in(tmp_path, change):
    (tmp_path / 'fw').mkdir(); body = PATCH.read_text().split('+++ b/fw/ext_current.h\n', 1)[1].splitlines()[1:]; assert all(l.startswith('+') for l in body); text = '\n'.join(l[1:] for l in body) + '\n'      # from the patch, so an old build cannot answer for it
    if change: assert text.count(change[0]) == 1, change; text = text.replace(*change)
    (tmp_path / 'ext_current.h').write_text(text); (tmp_path / 'mbed.h').write_text('inline void __disable_irq() {}\ninline void __enable_irq() {}\n'); (tmp_path / 't.cc').write_text(HARNESS)
    boost = re.search(r'/\S*arch-build/usr/include', (BASE / 'adapters/moteus/build.sh').read_text())[0]
    subprocess.run(['g++', '-std=c++20', '-O1', '-w', '-I', tmp_path, '-I', BASE / 'vendor/mjlib', '-isystem', boost, tmp_path / 't.cc', '-o', tmp_path / 't'], check=True)
    return subprocess.run([tmp_path / 't'], capture_output=True, text=True)


def test_the_rule(): r = rule(); assert r.returncode == 0, r.stdout


def test_a_broken_rule_is_noticed():
    for change in [('count_ >= steps;', 'count_ > steps;'), ('      count_ = 0;\n', ''), ('c - zc + limit <= span', 'true'), ('za + zb + zc + limit + steps != seal_', 'false'), ('za + zb + zc + limit + steps != seal_', 'za + zb + zc + limit + steps_ - steps_ + 2 != seal_'), ('std::min(codes, kLargestCodes)', 'codes'), ('a - za + limit', 'a - 2048 + limit'),
                   ('    seal_ += value - *word;\n    *word = value;', '    *word = value;\n    seal_ = zero_[0] + zero_[1] + zero_[2] + limit_ + steps_;')]:      # the last one makes old damage good, as the first version did
        assert rule(change).returncode != 0, change


def test_results_belong_to_this_patch():
    b = load('build'); assert b['patch']['sha256'] == sha(PATCH); mine = f'currentcheck/{PATCH.name} {sha(PATCH)[:12]}'
    for n in ('alone', 'wire+check', 'image+check', 'image+wire+check'): assert mine in b[n]['patches'], n
    for n in ('alone', 'wire+check', 'image+check', 'image+wire+check', 'first+check', 'motor+check'):
        assert b[n]['fast_memory_left'] >= 0
        if n != 'alone': assert b[n]['control_interrupt_reaches_bank2'] == [], n
    for n in ('first', 'motor'): p = BASE / f'studies/patchreview/combined/{n}-and-check.patch'; assert b[f'{n}+check']['patches'] == [f'patchreview/{p.name} {sha(p)[:12]}'], 'run ../patchreview/hosts.py, then build and measure again'
    image = [f'image/{p.name} {sha(p)[:12]}' for p in sorted((BASE / 'studies/image/patches').glob('*.patch'))]; assert b['image+wire+check']['patches'][:len(image)] == image, 'studies/image changed: build and measure again'
    for part in ('combined', 'notice', 'full', 'stock', 'range', 'timing', 'timing_full', 'healthy2', 'blind', 'seen', 'healthy', 'nuisance'):
        d = load(part); assert not [r for r in d['rows'] if r['kind'] == 'error'], part
        for i, h in d.get('images', {}).items(): assert b[i]['sha256'] == h, (part, i)


def test_the_repair_changed_nothing_else():
    """The falling joints at full voltage and the first false-stop counts ran the first version. The repaired one gives back the same numbers, bit for bit, in 252 runs of which many stop."""
    z = load('same_rule'); assert z['differ'] == [] and z['runs']['bench'] == 240 and z['runs']['joint'] == 12 and z['runs']['stopped'] > 40; assert z['repaired'] == load('build')['libraries'] and z['first'] == load('build_first')['libraries']


def test_fault_numbers_are_used_once():
    """Found by a review: this check and fix 0102 of ../patchreview both used 67, so a runaway output and a late computer looked the same. Every patch of ours in the tree is read."""
    def clash(texts):
        who = {}
        for t in texts:
            for name, n in re.findall(r'^[+ ]\s*(kExt\w+) = (\d+),', t, re.M): who.setdefault(int(n), set()).add(name)
        return who, {n: w for n, w in who.items() if len(w) > 1}
    texts = [p.read_text() for d in sorted((BASE / 'studies').iterdir()) if d.is_dir() for p in d.rglob('*.patch') if 'build' not in p.parts]; who, bad = clash(texts)
    assert not bad, bad; assert who[68] == {'kExtOverCurrent'} and who[67] == {'kExtNoPermission'} and len(who) >= 9
    assert clash([*texts, PATCH.read_text().replace('kExtOverCurrent = 68', 'kExtOverCurrent = 67')])[1] == {67: {'kExtNoPermission', 'kExtOverCurrent'}}
    up = json.loads((BASE / 'studies/patchreview/results/upstream.json').read_text()); assert all(up['highest_hard_fault'] < n < up['limit_codes_from'] for n in who)


def test_the_files_an_owner_would_load():
    """../patchreview/combined/*-and-check.patch on all three boards, at 2 times."""
    for image in ('first+check', 'motor+check'):
        for board, low, high in (('c1', 90, 200), ('n1', 200, 400), ('x1', 330, 560)):
            z = rows('combined', image=image, board=f'moteus-{board}', kind='fault'); assert len(z) == 20
            assert all(r['fault'] == 68 and low < r['off_us'] < high and r['on_again_us'] is None for r in z), (image, board, min(r['off_us'] for r in z), max(r['off_us'] for r in z))


def reach(amps, volts=SHARE * VBUS / math.sqrt(3)): return -L / R * math.log(1 - amps * R / volts)


def test_what_a_control_step_costs():
    """65 cycles of the processor's 170 million a second are 0.38 us, 1.1 % of c1's step."""
    z = {(r['image'], r['board'], r['mode_name']): r for r in rows('timing', kind='timing') if r['image'] in ('wire', 'wire+check')}; more = sorted(r['isr_cycles']['p50'] - z['wire', b, m]['isr_cycles']['p50'] for (i, b, m), r in z.items() if i == 'wire+check')
    assert len(more) == 24 and (more[0], more[-1]) == (40, 77) and near(sum(more[11:13]) / 2, 65, abs_=.5) and near(65 / 170e6, .38e-6, rel=.01) and near(65 * 30e3 / 170e6, .0115, rel=.01)
    assert '65 processor cycles' in DOC.read_text() and all(r['isr_cycles']['max'] < r['period_cycles'] for r in z.values())


def test_time_to_off_by_hand():
    for board, period in (('c1', 1 / 30e3), ('n1', 1 / 20e3), ('x1', 1 / 15e3)): time_to_off(board, period)


def time_to_off(board, period):
    """Current grows as V/R (1 - e^(-tR/L)). One of three phases carries 87 to 100 % of it. Then at most one step until it is sampled, one more to confirm, and the program's own time.
    The emulator moves the motor a whole step at a time, so a planted output can act up to one step early: the lower bound has no step in it."""
    z = rows('notice', image='wire+check', board=f'moteus-{board}', RATIO=1.5, kind='fault'); assert len(z) == 40
    first, last = reach(z[0]['limit_A']), reach(z[0]['limit_A'] / math.cos(math.pi / 6))
    for r in z:
        assert r['fault'] == 68 and r['on_again_us'] is None
        assert first - 5e-6 < r['off_us'] * 1e-6 < last + 2 * period + 25e-6, r
        true = lambda s: SHARE * VBUS / math.sqrt(3) / R * (1 - math.exp(-s * R / L)); assert .86 * true(r['off_us'] * 1e-6) < r['peak_A'] < 1.02 * true(r['off_us'] * 1e-6 + period), r


def test_without_the_check_nothing_stops_it():
    z = [r for r in rows('stock', image='wire') if 'LIMITS' not in r]; assert len(z) == 36 and all(r['off_us'] is None and r['peak_A'] > 200 for r in z)      # V/R is 280 A; lowering servo.max_current_A changes nothing


def test_the_maker_s_limit_lies_outside_the_converter():
    """1.5 x 120 A = 180 A, but the reading ends at 165 A and is straight only to 140 A."""
    full = 1.65 / (.0005 * 20); assert 1.5 * 120 > full and near(full, 165)
    z = rows('range', board='moteus-x1'); assert all(near(r['limit_A'], 1737 * full / 2048, abs_=.1) and r['fault'] == 68 for r in z)


def test_seventeen_settings_groups():
    """Found here: with everything in one image the program stopped at start-up, because the maker's library holds 16 groups."""
    fw = WORK / 'moteus/image+wire+check'
    if not fw.exists(): raise unittest.SkipTest('not built')
    text = ''.join(p.read_text() for p in sorted((fw / 'fw').glob('*')) if p.suffix in ('.h', '.cc')); n = len(re.findall(r'(?:persistent_config|config)(?:\.|->)Register\(', text)) + 1      # aux_port.h registers two
    assert 16 < n <= 20, n; assert '+constexpr int kMaxSize = 20;' in (HERE / 'patches/0005-one-more-settings-group.patch').read_text()
    assert len(rows('full', kind='latch')) == 3


@built
def test_planted_fault_in_the_emulator():
    b = load('build'); env = {**os.environ, 'MAX_A': '20', 'WIRES': '0'}
    def go(ratio): return json.loads(subprocess.run([PROBE, WORK / 'alone.elf', 'c1', '30000', '0', 'fault', 'full voltage reversed', '0.5', '0', '0.004', '77', '1'], env={**env, 'RATIO': ratio}, capture_output=True, text=True, check=True).stdout)
    on, off = go('1.5'), go('0'); assert on['fault'] == 68 and on['off_us'] < 160 and on['peak_A'] < 60; assert off['off_us'] is None and off['peak_A'] > 150


@built
def test_planted_fault_on_a_falling_joint():
    from independent.commercial.studies.currentcheck import joint as J
    J.L.build(); g = dict(unit=2, motion='hold', t=.5, joint=0, fault='full voltage reversed'); z = {w: J.one('heavy', dict(g, way=w)) for w in ('as sold', 'current check 1.5')}
    assert z['current check 1.5']['i_peak'] < 190 < z['as sold']['i_peak']; assert z['current check 1.5']['hand_mm'] < .6 * z['as sold']['hand_mm']


def test_joint_table_counts_machines():
    o = load('joint')
    for kind in ('heavy', 'arm'):
        assert not o[kind]['errors']
        for f, g in o[kind]['faults'].items():
            for w, x in g.items(): assert x['runs'] == x['machines'] * (3 if kind == 'arm' else 1), (kind, f, w)


def test_peak_on_the_joint_by_hand():
    """x1 at 42 V: 90 A, then two steps of 1/15 ms, then off. Travel cannot exceed what the rotor alone, free of its load, would do in the 20 ms before the brake holds, by much."""
    r, l, v = .039 + .005, 16e-6, .95 * 42 / math.sqrt(3); amps = lambda s: v / r * (1 - math.exp(-s * r / l)); at = -l / r * math.log(1 - 90 * r / v); top = amps(at + 2 / 15e3)
    g = load('joint')['heavy']['faults']; assert near(top, 223, rel=.01); assert all(abs(g[f]['current check 1.5']['peak_a'] / top - 1) < .1 for f in g)
    for f in g: assert g[f]['as sold']['worst_extra_mm'] > 3 * g[f]['current check 1.5']['worst_extra_mm'] and g[f]['as sold']['machines'] == 60


def test_a_weak_wrong_output_by_hand():
    """Found by a review: the check was tried at full voltage only. Below limit x resistance / full voltage it can never act on a motor at rest, and the joint then falls further than at full voltage."""
    p = load('partial'); full = .95 * 42 / math.sqrt(3); r = .039 + .005; assert not p['errors']
    for name, amps in (('check at 1.5, 90 A', 90), ('check at 2, 120 A', 120), ('Revision E, 100 A', 100)): assert near(p['blind_below'][name], amps * r / full, abs_=6e-4)
    hold = [q for q in p['rows'] if q['gear'] == '8:1' and q['motion'] == 'hold' and q['share']]
    for q in hold:      # the current of a joint at rest is what the resistance allows, less a little for the speed it picks up; motors differ by some per cent
        if q['way'] == 'as sold' and q['share'] in (.2, .25): assert .75 < q['i_peak'] / (q['share'] * full / r) < 1.05, q
    own = lambda way, share: sum(q['why'] in ('drive reported a fault', 'fault wire') for q in hold if q['way'] == way and q['share'] == share); n = len({q['unit'] for q in hold}); assert n == 20
    for way, blind in (('current check 1.5', .172), ('current check 2', .229), ('Revision E', .191)):
        for share in (.12, .2, .25, .3, .4, .5, .7, 1.):
            if share < .95 * blind: assert own(way, share) == 0, (way, share)
            if share > 1.2 * blind: assert own(way, share) == n, (way, share)


def test_the_hole_is_there_and_is_not_the_check_s_alone():
    g = load('partial')['gears']; x = lambda gear, way, share: g[gear][way][share]['worst_extra_mm']
    for gear in g: assert x(gear, 'current check 2', '0.3') > 100 and x(gear, 'Revision E', '0.3') > 100 and x(gear, 'current check 2', '1') < 11 and x(gear, 'as sold', '1') > 50
    assert x('8:1', 'current check 2', '0.7') < 11 and x('8:1', 'current check 2', '0.25') > x('8:1', 'as sold', '1'); assert {c['machines'] for w in g['8:1'].values() for c in w.values()} == {60} and {c['machines'] for w in g['15:1'].values() for c in w.values()} == {30}


@built
def test_a_quarter_of_full_voltage_passes_the_check():
    """The known answer in one run: at 0.25 the check at 2 keeps silent on a joint at rest and the watcher has to act; at full voltage the check acts first."""
    code = "from independent.commercial.studies.currentcheck import partial as P, joint as J; import json; J.L.build(); print(json.dumps([P.one('8:1', 5, 'current check 2', s) for s in (.2, 1.)]))"      # its own process: partial.py changes the shared joint
    weak, hard = json.loads(subprocess.run([sys.executable, '-B', '-c', code], cwd=BASE.parents[1], capture_output=True, text=True, check=True).stdout); assert weak['motion'] == 'hold'
    assert weak['why'] not in ('drive reported a fault', 'fault wire') and weak['i_peak'] < 120; assert hard['why'] in ('drive reported a fault', 'fault wire') and hard['notice_ms'] < weak['notice_ms'] / 3; assert weak['hand_mm'] > 2 * hard['hand_mm']


def test_motors_and_boards_exchanged():
    """Found by a review: board and motor had been changed together, runs in which the simulator gave up were counted as healthy, and M83 never came near its top speed."""
    s = load('stops'); m = s['more']; assert m['x1, own motors']['any'] == 0 and m['x1, own motors']['of'] == 200 and s['chosen']['ratio'] == 2
    assert m['x1, small motors']['crashed_or_stopped'] == m['n1, small motors']['crashed_or_stopped'] == 60 and m['x1, heavy motors']['any'] == 0 and m['n1, heavy motors']['any'] <= 3 and set(m['n1, heavy motors']['by_work']) == {'eased, factory current loop', 'steps, factory current loop'}
    assert sum(s['score']['crashed_runs']['n1'].values()) == 22 and s['score']['crashed_runs']['n1']['0'] == 0
    top = lambda v, kt: v / math.sqrt(3) / (kt / 1.5); assert near(2e3 * math.pi / 20 / top(42, .083), .717, rel=2e-3)      # the cap, as a share of M83's top speed
    for hz, share in ((1100, .79), (1200, .86)): assert near(2 * math.pi * hz / 20 / top(42, .083), share, rel=5e-3)
    assert m['x1, M83 held to 1100.0 electrical turns a second']['crashed_or_stopped'] == 0 and m['x1, M83 at 85-98 %']['crashed_or_stopped'] == 50


def test_healthy_work_on_the_emulator():
    stopped = lambda part, work, ratio: sum(r['fault'] == 68 for r in rows(part, case=work, RATIO=ratio)); text = DOC.read_text()
    for work, row in (('field weakening, there and back', 'Speeding past'), ('supply jumps between 10 and 40 V at full torque', 'Supply jumping'), ('full torque up to the highest speed', 'Full torque to top speed')):
        cells = next(l for l in text.splitlines() if l.startswith('| ' + row)).split('|'); a, b = stopped('healthy', work, 1.5), stopped('healthy2', work, 2); assert f'{a} of 12' in cells[3].replace('All 12 runs', '12 of 12') and f'{b} of 12' in cells[4], (work, a, b); assert stopped('healthy2', work, 0) == 0
    assert not [r for r in load('nuisance')['rows'] if r.get('fault') == 68]


def test_the_page_says_what_the_results_say():
    text = DOC.read_text(); g = load('joint')['heavy']['faults']['full voltage reversed']; s = load('stops'); assert '@@' not in text
    for way, row in (('as sold', 'moteus, our usual settings'), ('current check 1.5', '**Current check at 1.5**'), ('current check 2', '**Current check at 2**'), ('Revision E', 'Revision E, its own check')):
        cells = [c.strip(' *') for c in next(l for l in text.splitlines() if l.startswith('| ' + row)).split('|')]; assert cells[3] == f"{g[way]['worst_extra_mm']:.0f} mm", (way, cells, g[way])
    b = s['score']['boards']; assert b['x1']['1.5 x, 2']['any'] == 99 and b['x1']['2 x, 2']['any'] == 1 and s['revision_e']['abrupt'] == 77 and s['revision_e']['of'] == 200
    p = load('partial')['gears']; cell = lambda w, k: f"{p['8:1'][w][k]['worst_extra_mm']:.0f} / {p['8:1'][w][k]['typical_extra_mm']:.0f} mm"; part = text[text.index('| Share of full voltage'):].splitlines()[2:10]
    for k, line in zip(('0.12', '0.2', '0.25', '0.3', '0.4', '0.5', '0.7', '1'), part): assert [c.strip(' *') for c in line.split('|')[1:-1]] == [f'{round(100 * float(k))}%', *(cell(w, k) for w in ('as sold', 'current check 1.5', 'current check 2', 'Revision E')), f"{p['8:1']['current check 2'][k]['ended_by_the_drive']} and {p['8:1']['Revision E'][k]['ended_by_the_drive']} of 60"], line
    for k, line in zip(('0.2', '0.3', '0.5', '1'), text[text.index('| Share | Our usual'):].splitlines()[2:6]): assert [c.strip() for c in line.split('|')[2:-1]] == [f"{p['15:1'][w][k]['worst_extra_mm']:.0f} mm" for w in ('as sold', 'current check 2', 'Revision E')], line
    for name, key in (('n1, small motors', 0), ('x1, small motors', 0), ('n1, heavy motors (H', 'n1, heavy motors'), ('x1, heavy motors (H', 'x1, heavy motors'), ('Revision E, small motors', 0)):
        z = s['more'][key or name]; line = next(l for l in text.splitlines() if l.startswith('| ' + name)); assert [c.strip() for c in line.split('|')[2:-1]] == [str(z['any']), str(z['crashed_or_stopped']), f"{z['highest_peak_a']['eased, voltage at its limit']:.0f} A"], line
    hot = s['machines whose healthy current passed']; lines = text[text.index('| True current passed'):].splitlines()[2:7]
    for (board, a), line in zip((('x1', '81 A'), ('x1', '100 A'), ('x1', '144 A'), ('n1', '48 A'), ('n1', '116 A')), lines): assert line.startswith(f'| {board}: {a}') and [int(c.strip(' *')) for c in line.split('|')[2:-1]] == list(hot[board][a].values()), line
    works = ('eased', 'eased, supply at half', 'eased, high speed', 'eased, voltage at its limit', 'eased, factory current loop', 'steps', 'steps, supply at half', 'steps, high speed', 'steps, voltage at its limit', 'steps, factory current loop')
    lines = text[text.index('| Machines stopped, of 200'):].splitlines()[2:12]
    for w, line in zip(works, lines):
        want = [b[k][f'{q} x, 2']['by_work'].get(w, 0) for k in ('c1', 'n1', 'x1') for q in (1.5, 2)] + [s['revision_e']['by_work'].get(w, 0)]; assert [int(c.strip(' *')) for c in line.split('|')[2:-1]] == want, (w, line, want)
    assert s['moves']['heavy']['moves'] + s['moves']['arm']['moves'] == 450 and not s['moves']['heavy']['drives_stopped'] + s['moves']['arm']['drives_stopped']


def test_share_of_machines_by_hand():
    from independent.commercial.studies.currentcheck import stops as Z
    assert near(Z.upper(0, 200), 1 - .05**(1 / 200)); assert near(Z.upper(3, 60), .1246, abs_=2e-3); assert near(Z.upper(5, 5), 1)
    s = load('stops'); assert s['tune']['stream'] == 'development' and s['score']['stream'] == 'confirmation'


@built
def test_the_false_stop_bench_can_fail():
    """A limit below the working current must stop the drive; the chosen one must not, on this machine."""
    from independent.commercial.studies.currentcheck import stops as Z
    f = lambda q: Z.bm.run(Z.case('c1', 'development', 0, 'eased', (q, 2)))['tele_fault']
    assert f(.8) == 68 and f(1.5) == 0

class CurrentCheck(unittest.TestCase): pass


for _n, _f in list(globals().items()):      # each function above is one test
    if _n.startswith('test_'): setattr(CurrentCheck, _n, staticmethod(_f))
del _n, _f
