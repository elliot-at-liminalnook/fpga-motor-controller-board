import math
import unittest
from revc.probe import decision,projection,ORDER,scenarios,assess
from revc.held import Mismatch


class ConnectorCheck(unittest.TestCase):
    def test_orthogonal(self):
        for step in range(2048):
            start=math.tau*step/2048
            for seq in ORDER:
                a=projection(seq,start)
                b=projection(seq,start+math.pi/2)
                if seq=='UVW':
                    self.assertAlmostEqual(a,1.)
                    self.assertAlmostEqual(b,1.)
                elif seq in ('VWU','WUV'):
                    self.assertAlmostEqual(a,-.5)
                    self.assertAlmostEqual(b,-.5)
                else:
                    self.assertAlmostEqual(a+b,0.)
                    self.assertLessEqual(min(a,b),1.e-12)

    def test_real_motion_required(self):
        good=dict(limit=-1,bad=0,field=0,counts=20,rotor=.00184)
        self.assertEqual(decision(good,0,1,8),'consistent')
        for flaw in [dict(limit=124),dict(bad=1),dict(counts=-20),dict(counts=0),
                     dict(counts=32),dict(rotor=.0005),dict(rotor=-.002),dict(field=16384)]:
            self.assertNotEqual(decision(dict(good,**flaw),0,1,8),'consistent')
        self.assertEqual(decision(dict(good,counts=-20,rotor=-.00185),0,-1,8),'consistent')

    def test_missing_pose(self):
        with self.assertRaises(Mismatch):
            assess([dict(trial='a',angle_deg=0,axis='A',decision='consistent')])

    def test_trial_coverage(self):
        for n in ('P','arm','H'):
            trials=list(scenarios(n))
            self.assertEqual({r.wiring for r in trials if r.label=='reference'},set(ORDER))
            self.assertTrue(all(0<r.target<=.1*r.rig.p['peak'] for r in trials))
            self.assertTrue(all(r.line(0)!=r.line(90) for r in trials))
