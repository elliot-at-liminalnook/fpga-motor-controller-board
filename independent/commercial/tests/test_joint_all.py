"""The published numbers of the joined joint: tables come from their stored runs, the prediction is unchanged, an edited one is refused. SPDX-License-Identifier: MIT"""
import collections, copy, json, math, re, unittest
from independent.commercial.joint import predict
from independent.commercial.joint.cases import backups, layers, level1, play, report, work
from independent.commercial.joint.cases.faults import CASES, LEVEL0
from independent.commercial.joint.outside import data
from independent.commercial.joint.parts import Fault


class Published(unittest.TestCase):
    def test_level_tables_come_from_their_numbers(self):
        for f in report.OUT.glob('levels-*.json'): d = json.loads(f.read_text()); self.assertEqual(report.levels_table(d) + '\n', f.with_suffix('.md').read_text(), f.name); self.assertTrue(all(r['same_values'] for r in d['rows']), 'both levels must get the same faults')

    def test_the_page_quotes_the_stored_runs(self):
        """Headline counts and the table by kind in VIRTUALJOINT.md, counted again from the runs."""
        page = (report.TOP.parents[1] / 'docs/independent-commercial/topics/VIRTUALJOINT.md').read_text(); F = [r for f in ('level1', 'believed') for r in json.loads((report.OUT / f'{f}-confirmation.json').read_text())['faults'] if r['outcome'] != 'not tested']
        alone = {'gear slips', 'coupling broken', 'brake does not grip', 'stop board stuck at run', 'frozen, stop board stuck at run', 'frozen, brake does not grip', 'gear slips, joint angle sensor frozen'}; self.assertLessEqual(alone, {r['case'] for r in F}); n = lambda v: [collections.Counter(r['outcome'] for r in v)[k] for k in ('stopped', 'not stopped', 'missed', 'no effect')]
        rest = [r for r in F if r['case'] not in alone]; a, b, c, d = n(rest); self.assertIn(f'{a:,} of {len(rest):,} fault runs ended in a stop. {b} did not. In {c} nobody noticed although the hand left its path, and {d} had no visible effect', page); x = [r for r in F if r['case'] in alone]; self.assertIn(f'{n(x)[1]} of {len(x)} such runs were not stopped', page)
        rows = [[int(z) for z in q.groups()] for q in re.finditer(r'^\| [^|]+ \| (\d+) \| (\d+) \| (\d+) \| (\d+) \| (\d+) \| (\d+) \|', page, re.M)]; self.assertEqual(len(rows), 12, 'eleven kinds and the holding parts')
        for g, row in zip(dict.fromkeys(r['group'] for r in F), rows): v = [r for r in rest if r['group'] == g]; self.assertEqual(row, [len({r['case'] for r in v}), len(v), *n(v)], g)

    def test_the_page_has_no_holes(self):
        page = (report.TOP.parents[1] / 'docs/independent-commercial/topics/VIRTUALJOINT.md').read_text()
        for hole in ('LASTDATE', 'LAYERS\n', 'LEVELS\n'): self.assertFalse(hole in page, hole)

    def test_chosen_lists_name_real_faults(self): self.assertLessEqual({*LEVEL0, *layers.CASES}, set(CASES))

    def test_table_of_quiet_layers_comes_from_its_numbers(self): d = json.loads((report.OUT / 'backups.json').read_text()); self.assertEqual(backups.table(d), (report.OUT / 'backups.md').read_text())

    def test_only_the_supply_cut_ends_this_push(self):
        """Output stage ignores "off" and the reset lead is broken: with the cut the motor lets go, without it the motor pushes against the closed brake for ever. Power by hand, rotor held: what is left of 15 % of full voltage after the dead time, 1.5 V^2/R, within 10 %."""
        faults = [Fault(k, .75, p, k, value=v) for p, k, v in backups.PLAN['supply cut'][1]]
        def go(off): m = data.heavy(); m['board'] = dict(off=off); return m['joint'], play.run(work.JOBS['lower'], [m], drive=level1.image, faults=faults, end=1.2).trace
        _, T = go(()); self.assertLess(T['j0.gates'][T['t'] > .80].max(), .5)
        j, T = go(('cut',)); k = T['t'] > 1.; self.assertGreater(T['j0.gates'][T['t'] > .75].min(), .5); self.assertLess(abs(T['j0.rotor_rad_s'][k]).max(), .5)
        volts = T['j0.cap_v'][k].mean(); left = .15 * .95 * volts / math.sqrt(3) - 4 / math.pi * 875e-9 * 20e3 * volts; hand = 1.5 * left ** 2 / (j['motor']['r_ohm'] + j['motor']['path_ohm']); sim = ((T['batt_a'][k] - T['neigh_a'][k]) * T['branch_v'][k]).mean(); self.assertAlmostEqual(sim / hand, 1, delta=.1)      # 875 ns: openstack/twin BOARDS, moteus_x1

    @unittest.skipUnless(predict.FILE.exists(), 'no prediction made yet')
    def test_prediction_is_unchanged_and_an_edit_shows(self):
        """The file is locked by a checksum over all of it. One digit changed must be refused."""
        d = json.loads(predict.FILE.read_text()); self.assertEqual(predict.total(d), d['checksum']); e = copy.deepcopy(d); e['predictions']['frozen_mm']['high'] += 1; self.assertNotEqual(predict.total(e), d['checksum']); self.assertEqual(d['stopped_for_nothing'], [])


if __name__ == '__main__': unittest.main()
