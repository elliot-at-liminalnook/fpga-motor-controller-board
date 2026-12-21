import csv
import json
import unittest

import numpy as np

from reve.controller import identify as alg
from reve.lab import relative as lab
from reve.lab.instrument import device,metrology
from reve.lab.records import EVIDENCE,digest


class Readout(unittest.TestCase):
    def test_ranges(self):
        self.assertAlmostEqual(metrology('H','fast')['allowed_code_per_phase'],.3072)
        self.assertAlmostEqual(metrology('H','fast')['positive_A'],92.)
        self.assertFalse(metrology('P','fine')['in_range'])
        self.assertEqual(device('H','isolated').span,100)
        self.assertAlmostEqual(metrology('H','hall')['offset_limit_mA'],40.)

    def test_baseline(self):
        for name in ['calibration','instrument']:
            stamp=json.loads((EVIDENCE/(name+'.json')).read_text())
            for key in ['inputs','outputs']:
                for p,sha in stamp[key].items():
                    self.assertEqual(digest(p),sha)
        with open(EVIDENCE/'calibration.csv') as f:
            d={(r['job'],r['channel'],int(r['degC']),r['method']):r for r in csv.DictReader(f)}
        self.assertEqual(d['P','hall',25,'curve']['refused'],'64')
        self.assertEqual(d['H','fast',25,'curve']['misses'],'97')
        self.assertEqual(d['H','fast',60,'curve+ref']['all_good'],'14')

    def test_zero_gates_and_faults(self):
        proof=dict(inhibited=True,still=True,supported=True,witness=True)
        for k in proof:
            with self.assertRaises(alg.Refusal):
                alg.zero(np.zeros((4096,3)),.05,**dict(proof,**{k:False}))
        for shape in [(511,3),(512,2),(513,4)]:
            with self.assertRaises(alg.Refusal):
                alg.zero(np.zeros(shape),.05,**proof)
        bad={r['fault']:r for r in lab.faults()}
        for case in ['swapped','wrong_gain','false_zero','stale_reference']:
            self.assertEqual(bad[case]['curve'],'admit')
        for case in ['stale_reference','false_zero']:
            self.assertEqual(bad[case]['curve+ref'],'admit')
        for case in ['swapped','wrong_gain','single_line','constant','reversed']:
            self.assertEqual(bad[case]['curve+ref'],'refuse')

    def test_unobservable_scale_and_real_table(self):
        quiet=np.zeros((512,3))
        f=alg.zero(quiet,.05,inhibited=True,still=True,supported=True,witness=True)
        theta=np.linspace(0,2*np.pi,320)
        x=lab.vectors(theta)*300
        for gain in [.80,1.11]:
            fit=alg.relative(f,gain*x)
            np.testing.assert_allclose(fit.convert(x),x*.05,atol=1e-10)
            self.assertFalse(fit.absolute)
            self.assertLess(fit.residual,1e-9)
        device=lab.draw('H','fast','development',10)
        observed=lab.setting(device,lab.rng('development',10,'calibration'))
        fit=dict(lab.identify(device,observed))['curve+ref']
        table=fit.table()
        self.assertTrue(np.all(table[:,:3]==-32768) and np.all(table[:,-2:]==-32768))
        x=np.repeat(np.arange(-300,301)[:,None],3,axis=1)
        estimates=(x+table[:,x[:,0]+2048].T/32)*fit.code_A
        np.testing.assert_allclose(estimates,fit.convert(x),atol=fit.code_A/64)
        self.assertTrue(fit.absolute)
        self.assertFalse(fit.inside([[800,-400,-400]]).all())
