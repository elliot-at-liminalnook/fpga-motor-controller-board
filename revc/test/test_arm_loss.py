"""Stop phases, failure isolation, and numerical comparisons."""
import unittest

from revc import arm_loss as m
from revc.test.test_flex_arm import read
from revc.held import Mismatch


class LostDrive(unittest.TestCase):
    def test_cases(self):
        cases=list(m.cases())
        self.assertEqual((len(cases),len({t.label for t in cases})),(58,58))
        self.assertEqual(sum(t.frames*4 for t in cases),1367920)
        self.assertEqual(set(m.SELECT)-{i.label for i in cases},set())
        self.assertTrue(all(run.rest-run.cut>=2400 for run in cases))

    def test_coil(self):
        # Reconstruct the catalog 10% and 90% instants for all four paths.
        for variant in (m.f.BASE,m.f.LIGHT):
            for mode in ('fast','slow'):
                run=m.test('case',backup=variant,timing=mode,feed_delay=11.)
                for j,(unit,gear) in enumerate(run.units()):
                    part=m.f.catch.BRAKES[unit]
                    *_,amount,start,rise=run.shaft(j)
                    self.assertAlmostEqual(amount,.63*part['nominal_Nm']*gear)
                    for level in (10,90):
                        name=('dc' if mode=='fast' else 'slow')+str(level)+'_ms'
                        self.assertAlmostEqual((start+rise*level/100.)*1000.,11.+1.2*part[name])
        for i in range(4):
            run=m.test('failed',failed=1<<i)
            self.assertEqual([run.shaft(j)[5]==0. for j in range(4)],[i==j for j in range(4)])

    def test_completeness(self):
        rows=read('arm-loss-results')
        m.check(rows)
        for k,c in [('base_open','work_J'),('base_level','crack_J'),
                    ('base_fine','force_N'),('light_lowering','balance_check_J')]:
            damaged=[dict(r,**{c:1.}) if r['case']==k else r for r in rows]
            with self.assertRaises(Mismatch):m.check(damaged)

    def test_refinement_failures_remain_visible(self):
        rows=read('arm-loss-results')
        comparison=read('arm-loss-refinement')
        self.assertEqual(comparison,list(m.refinement(rows)))
        self.assertTrue(any(r['first']=='outside' for r in comparison))
        for r in comparison:
            expected=max(r['delta_mm'],r['change_mm'])>=1.
            self.assertEqual(r['uncertainty']=='unresolved',expected)
        repaired=[dict(r,hand_motion_mm=1.) for r in rows]
        with self.assertRaises(Mismatch):m.check(repaired)

    def test_support(self):
        rows=read('arm-loss-results')
        for row in rows:
            self.assertGreaterEqual(row['hand_motion_mm']+1.e-5,max(row['hand_drop_mm'],row['hand_rise_mm']))
            self.assertLessEqual(row['peak_after_ms'],row['window_ms'])
            self.assertAlmostEqual(row['cut_ms'],row['cut']*.05)
            self.assertLess(row['balance_J'],2.e-4)
            if row['enabled']:
                self.assertEqual(row['H_stop'],row['cut'])
                self.assertEqual(row['arm_stop'],row['cut'])
            for j,name in enumerate(m.f.BRANCHES):
                if int(row['failed'])&(1<<j):self.assertEqual(row[name+'_heat_J'],0.)
