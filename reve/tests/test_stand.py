import json
import unittest
from collections import Counter
from dataclasses import replace

import numpy as np

from ..lab import joint_cases as lab
from .test_balance import rows, EVIDENCE, manifest


class TorqueStand(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.trials=rows('joint_lab-trials')

    def test_context_and_all_attempts(self):
        x=json.loads((EVIDENCE/'joint_lab.json').read_text())
        for name in ('inputs','outputs'):
            self.assertEqual(manifest(x[name]),x[name])
        expected=Counter((tag,s.task,s.name,s.condition,s.sign,s.fault,s.hz,s.drive,
                    s.parts,c.name,i) for i in lab.DEV for tag,s,c in lab.cases(i))
        self.assertEqual(Counter((u['setting'],u['task'],u['motor'],u['condition'],
            int(u['sign']),u['fault'],float(u['Hz']),u['drive'],int(u['parts']),u['policy'],
            int(u['index'])) for u in self.trials),expected)
        self.assertEqual(len(expected),1652)
        for u in self.trials:
            self.assertEqual(u['approved_map'],'1')
            self.assertLessEqual(float(u['peak_source_A'])*1.2,float(u['cap_A']))
            self.assertEqual(u['accepted']=='1',u['first']=='0')
            if u['first']=='0':
                self.assertEqual(float(u['duration_ms']),int(u['ticks'])/20.)
            else:
                self.assertLess(int(u['ticks']),20.*float(u['duration_ms']))

    def test_scheduled_motion_is_independent_of_true_joint(self):
        s=lab.S('arm')
        ctrl=lab.DRY
        known=lab.j.schedule(s)
        changed=replace(s,mass=1.55,efficiency=.7,zero=.001,stiffness=210.,fault='invert')
        self.assertEqual(ctrl.pack(s),ctrl.pack(changed))
        np.testing.assert_array_equal(known,lab.j.schedule(changed))
        np.testing.assert_array_equal(-known,lab.j.schedule(replace(s,sign=-1)))
        for i in (200,580,1340,2155):
            for k in (0,1):
                speed=(known[i+1,k]-known[i-1,k])*1e4
                self.assertAlmostEqual(known[i,k+1],speed,delta=.00006*abs(speed)+1.e-6)

    def test_fourier_power_accounting(self):
        for t in self.trials:
            total=float(t['total_Nm'])
            amp=float(t['tone_Nm'])
            angle=np.deg2rad(float(t['phase']))
            gain=float(t['gain'])
            harmonic=np.hypot(1-gain*np.cos(angle),gain*np.sin(angle))
            self.assertAlmostEqual(total**2,
                   float(t['bias_Nm'])**2+float(t['ripple_Nm'])**2+.5*(amp*harmonic)**2,
                   delta=2.e-12*max(1.,total**2))
            self.assertAlmostEqual(total*np.sqrt(2.),float(t['total_pct'])*amp/100.)

    def test_original_refusals_and_silent_faults(self):
        f=[r for r in self.trials if r['setting']=='fault']
        early=[r for r in f if int(r['ticks'])<lab.j.EVENT]
        self.assertEqual(len(early),32)
        self.assertTrue(all((r['task'],r['first'],r['policy'])==('P','8','dry') for r in early))
        self.assertEqual(Counter(r['fault'] for r in f if r['accepted']=='1'),
                         dict(common=16,rotor=20))
        for t in f:
            if int(t['ticks'])>=lab.j.EVENT and t['fault'] in ('half','invert'):
                self.assertEqual(t['first'],'4')

    def test_friction_correction_can_be_worse(self):
        for name,low,high in [('H','dry','preview'),('GBM','preview','dry')]:
            def err(mode):
                return [float(x['total_pct']) for x in self.trials
                         if (x['condition'],x['policy'],x['motor'])==('small',mode,name)
                         and x['setting'] in ('compare','commercial')]
            self.assertLess(3*max(err(low)),min(err(high)))
