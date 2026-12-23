"""The stop board's program: small cases for each failure found, hand calculations, stored results, and the page's tables. SPDX-License-Identifier: MIT
OUR PROGRAM executed on this computer and, where the tools are present, in the maker's processor model. Nothing here is hardware."""
import csv, json, os, re, subprocess as sp, sys, unittest
from independent.commercial.studies.boardfirmware import board, build, emulate, flips, search, tables, tapes
from independent.commercial.studies.boardfirmware.board import HERE, Raw
load = lambda n: json.loads((HERE / f'results/{n}.json').read_text())
ROOT = board.bm.TOP / 'data/raw/boardfirmware/root/usr/lib'


def play(tape, defines=(), cfg=None, upto=None):
    p = board.Program(cfg, defines)
    for raw, _, _ in tape[:upto]: p.step(Raw.from_buffer_copy(raw))
    return p


class Small(unittest.TestCase):
    """Every failure found, with the old rule (must fail) and the present one."""
    @classmethod
    def setUpClass(cls): cls.crowd, cls.cfg, cls.ran = emulate.crowd('answers', 1); cls.stop = []; _, b = tapes.run('drive program stops', tape=cls.stop); cls.one = b.p.cfg

    def test_the_angle_pulse_may_always_come_in_the_other_half_millisecond(self):
        self.assertEqual(play(self.crowd, cfg=self.cfg).stage(), 'run'); self.assertEqual(play(self.crowd, ('SB_OLD_PHASE',), self.cfg).stage(), 'reset')

    def test_one_wrong_bit_does_not_undo_a_stop(self):
        k = next(i for i in range(2200, 2300) if play(self.stop, cfg=self.one, upto=i).stage() == 'reset') + 5
        for old in (False, True):
            p = play([], ('SB_OLD_GO',) if old else (), self.one); rows = flips.sweep(p, self.stop, k, 700, (0,), asking=True)[0]; woke = {flips.where(x[0]) for x in rows if x[5] >= 0}
            self.assertEqual(woke, {'branch go', 'branch ack'} if old else set())

    def test_the_microsecond_counter_goes_round(self):
        """A health wire silent for 71.6 minutes: the counter is back near the old edge, and the wire must not look alive."""
        for defines, ran in (((), 0), (('SB_PLANT_EDGE',), 1)):
            p = play(self.crowd, defines, self.cfg, 1012); r = Raw.from_buffer_copy(self.crowd[1011][0]); r.n = 0; edge = r.j[0].edge_us
            for j in r.j: j.edge_new = 0
            r.now_us = (edge + 59_900) & 0xffffffff; p.step(r); r.now_us = (edge + 60_400) & 0xffffffff; p.step(r); r.now_us = (edge + 100) & 0xffffffff
            f = r.f[0]; i, d = board.told(board.OPEN | 15); r.n, f.id, f.len = 1, i, 8; f.d[:8] = d; r.j[0].ang_new = 1; p.step(r); r.n = 0; p.step(r); self.assertEqual(p.stage(), 'opening'); self.assertEqual(p.joint().ran, ran)

    def test_a_drive_that_nobody_asks_for_goes_back_to_reset(self):
        for defines, end in (((), 'reset'), (('SB_OLD_READY',), 'ready')):
            p = play(self.crowd, defines, self.cfg, 1000); r = Raw.from_buffer_copy(self.crowd[999][0]); r.n = 0
            for _ in range(20010): p.step(r)
            self.assertEqual(p.stage(), end)

    def test_a_drive_that_moves_against_its_closed_brake(self):
        for defines, end in (((), 'reset'), (('SB_OLD_PUSH',), 'ready')):
            p = play(self.crowd, defines, self.cfg, 1000)
            for k in range(60):                                                     # 1 rad/s: 0.05 rad is passed after 50 ms, 100 steps would be too late for the old rule as well
                for q in (0, 1): r = Raw.from_buffer_copy(self.crowd[998 + q][0]); r.n = 0; r.now_us += 500 * (2 + 2 * k); r.j[0].edge_us += 500 * (2 + 2 * k); r.j[0].ang_high += round(k * 1e-3 * 4096 / 6.2832 * 42500 / 4119); p.step(r)
                if p.stage() != 'ready': break
            self.assertEqual(p.stage(), end); self.assertEqual(p.stage(1), 'ready')
            if end == 'reset': self.assertAlmostEqual(k, 50, delta=3)

    def test_no_start_by_itself(self):
        """The robot computer asks for ever, nobody touches the button; and a restart at any moment."""
        p = board.Program(self.cfg); r = Raw.from_buffer_copy(self.crowd[350][0])
        for _ in range(3000): o = p.step(Raw.from_buffer_copy(flips.ask(bytes(r), 4)))
        self.assertEqual((p.stage(), list(o.brake_hi), list(o.reset)), ('off', [0] * 4, [1] * 4)); x = flips.restarts(100); self.assertGreater(x['moments'], 15); self.assertEqual((x['drive_let_go'], x['brake_ordered_open']), (0, 0))

    def test_a_damaged_order_does_nothing(self):
        i, d = board.told(board.START)
        for b in range(64):
            p = play(self.crowd, cfg=self.cfg, upto=360); r = Raw.from_buffer_copy(self.crowd[360][0]); f = r.f[0]; bad = bytearray(d); bad[b // 8] ^= 1 << b % 8; f.d[:8] = bytes(bad); p.step(r); self.assertEqual(p.branch().stage, 0x695ac30f)

    def test_times_against_hand(self):
        """Pulses end: at most the 230 us limit and one step. Planned stop: 90 steps of hold and the step that sees it."""
        t = []; a, _ = tapes.run('drive program stops', tape=t); at = next(x for x, _, w in a.log if 'health wire quiet' in w); self.assertLessEqual(at - .75, 230e-6 + 2 * board.TICK + 1e-9); self.assertGreater(at, .75)
        t = []; tapes.run('planned stop', tape=t); p = board.Program(self.one); s = [(p.step(Raw.from_buffer_copy(raw)), p.stage())[1] for raw, _, _ in t]; self.assertEqual(s.index('limp') - s.index('braked'), 90)


class Stored(unittest.TestCase):
    def test_results_belong_to_this_program(self):
        for n in ('proof', 'search', 'flips', 'emulator', 'injoint'): self.assertEqual(load(n)['program_sha256'], board.source(), n)

    def test_proof_and_searches(self):
        r = load('proof'); self.assertEqual(r['translation']['different'], 0); self.assertGreater(len(r['rules']), 50); self.assertEqual({x['result'] for x in r['rules']}, {'proved'}); self.assertTrue(all(r['planted'].values()))
        r = load('search'); self.assertTrue(all(r['planted'].values()))
        for k in ('one', 'two'): self.assertFalse([x for x in r[k]['properties'] if x['broken']]); self.assertTrue(all(r[k]['states_by_stage'] + r[k]['states_by_branch']))

    def test_emulator(self):
        r = load('emulator'); every = r['tapes'] + r['longest'] + r['dirty']
        for x in every: self.assertEqual((x['ended'], x['steps'], x['orders_differ'], x['state_differs'], x['answers_differ'], x['faults'], x['instructions_with_an_order_before_step_1']), ('done', x['of'], 0, 0, 0, [], 0))
        self.assertTrue(any(x['answers'] for x in every)); self.assertTrue(all(x['joints_running'] == 4 for x in r['longest'])); self.assertLess(r['worst_step_us'], 500); self.assertLessEqual(r['stack_bytes'], r['build']['stack_bound_bytes'])
        self.assertGreater(r['stack_bytes'], .9 * r['build']['stack_bound_bytes']); self.assertEqual((r['build']['heap_calls'], r['build']['stack_kinds'], r['build']['indirect_calls']), ([], ['static'], 0))
        self.assertEqual(r['hang']['ended'], 'watchdog'); self.assertAlmostEqual(r['hang']['fed_to_bite_ms'], r['hang']['hand_ms'], delta=.02); self.assertEqual(r['blank']['last_orders'][:12], [0] * 8 + [1] * 4); self.assertEqual(r['blank']['last_orders'][12:20], [0] * 8)

    def test_one_wrong_bit(self):
        r = load('flips')
        for x in r['sets']: self.assertEqual((x.get('brake_ordered_open', 0), x.get('drive_let_go', 0), x.get('stop_missed', 0), x['alive_pin_stopped']), (0, 0, 0, 0), x['moment'])
        self.assertTrue(any(x['drive_let_go'] for x in r['before_the_repair'])); self.assertEqual(r['limits']['missed'], 0); self.assertLessEqual(r['limits']['longest_ms'], r['limits']['hand_ms'])

    def test_both_boards_in_the_joint(self):
        """The program looks every 0.5 ms, so it may notice one step apart from the modelled board, and a joint at 2 rad/s and 0.45 m moves under 0.5 mm in that time."""
        for s in ('development', 'confirmation'):
            d = {}
            for x in load('injoint')[s]: d.setdefault((x['machine'], x['case']), {})[x['board']] = x
            self.assertEqual(len(d), {'development': 3, 'confirmation': 6}[s] * 11)
            for k, v in d.items():
                a, b = v['model'], v['program']
                if k[1] == 'nothing wrong': self.assertEqual((a['stopped'], b['stopped']), (False, False), k); self.assertAlmostEqual(a['planned_stop_mm'], b['planned_stop_mm'], delta=.5); continue
                self.assertEqual((a['outcome'], a['held']), (b['outcome'], b['held']), k); self.assertAlmostEqual(a['moved_mm'], b['moved_mm'], delta=.5, msg=str(k)); self.assertEqual(a['noticed_ms'] is None, b['noticed_ms'] is None)
                if a['noticed_ms'] is not None: self.assertAlmostEqual(a['noticed_ms'], b['noticed_ms'], delta=.55, msg=str(k))

    def test_page(self):
        page = (board.bm.TOP.parents[1] / 'docs/independent-commercial/topics/BOARDFIRMWARE.md').read_text()
        for name, text in tables.all().items(): self.assertIn(text, page, f'{name}: run tables.py')


class Wiring(unittest.TestCase):
    def test_pins(self):
        """pins.csv (from the data sheet) against the emulator's own wiring table. That the program uses the same pins is shown by the emulator: a wrong pin reads nothing."""
        soc = (HERE / 'emu/src/soc.rs').read_text(); rows = list(csv.DictReader((HERE / 'pins.csv').read_text().splitlines())); pins = [p for r in rows for p in r['pin'].split() if '-' not in p]; self.assertEqual(len(pins), len(set(pins)))
        port = lambda p: ('ABCDE'.index(p[1]), int(p[2:])); want = {(int(m[1]) - 1, int(m[2]), *port(r['pin'])) for r in rows if (m := re.fullmatch(r'ADC(\d)_IN(\d+)', r['peripheral']))}
        have = {tuple(map(int, m)) for m in re.findall(r'\((\d), (\d+), (\d), (\d+), \d+\)', soc.split('const ADC_PINS')[1].split(';\n')[0])}; self.assertEqual(want, have); self.assertEqual(len(have), 16)
        angle = {(m[0], int(m[1]), int(m[2]), int(m[3])) for m in re.findall(r'\((TIM\d+), (\d), (\d+), (\d)\)', soc.split('const ANGLES')[1].split(';\n')[0])}; self.assertEqual(angle, {(r['peripheral'].split('_')[0], *port(r['pin']), int(r['mode'][2:])) for r in rows if r['signal'] == 'output angle in'})


class Live(unittest.TestCase):
    def test_search_finds_a_planted_mistake(self): self.assertIn('no start without a press and release of the button since the last one', [x['name'] for x in search.run('SB_PLANT_NOPERSON')['properties'] if x['broken']])

    @unittest.skipUnless(ROOT.exists(), 'z3 is not unpacked: fetch.sh')
    def test_proof_again(self):
        code = "import json; from independent.commercial.studies.boardfirmware import prove as p; print(json.dumps([p.same(p.C()), [x['rule'] for x in p.prove() if x['result'] != 'proved'], [x['rule'] for x in p.prove(('SB_OLD_ON',)) if x['result'] != 'proved']]))"
        r = sp.run([sys.executable, '-B', '-c', code], env=dict(os.environ, LD_LIBRARY_PATH=str(ROOT), PYTHONPATH=str(next(ROOT.glob('python3*')) / 'site-packages')), cwd=board.bm.TOP.parents[1], capture_output=True, text=True); self.assertEqual(r.returncode, 0, r.stderr[-500:]); same, bad, planted = json.loads(r.stdout); self.assertEqual((same['different'], bad), (0, [])); self.assertTrue(planted)

    @unittest.skipUnless(build.tools() and emulate.EXE.exists(), 'no Arm compiler or emulator here: emulate.py prepare')
    def test_machine_code_gives_the_same_answers(self):
        """The compiled machine code, 1,120 steps with four joints: the same orders and the same memory. A wrong answer in the recording must show."""
        t, c, _ = emulate.crowd('answers', 20); elf, _ = build.main(); r = emulate.replay(t, elf, cfg=c); self.assertEqual((r['steps'], r['orders_differ'], r['state_differs']), (1120, 0, 0))
        o = bytearray(t[1050][1]); o[0] ^= 1; t[1050] = (t[1050][0], bytes(o), t[1050][2]); self.assertEqual(emulate.replay(t, elf, cfg=c)['orders_differ'], 1)


if __name__ == '__main__': unittest.main()
