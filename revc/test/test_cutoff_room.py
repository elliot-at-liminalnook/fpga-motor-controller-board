import math
import itertools
import unittest
import numpy as np
from revc import cutoff_room as cut
from revc.held import Mismatch


class DisconnectTests(unittest.TestCase):
    def test_noncoincident_maximum(self):
        c,l,v,e,r=.000576,19.4e-6,44.75,14.63,.005
        j=l*72**2
        # Independently maximize terminal voltage over capacitor voltage,
        # using the field budget for every positive rectified current.
        cap=np.linspace(v,e+math.sqrt((v-e)**2+2*j/c),100001)
        field=j-c*(cap**2-v**2)/2+e*c*(cap-v)
        raw=cap+r*np.sqrt(4.*np.maximum(field,0.)/(3.*l))
        bound=cut.energy_bound(v,e,c,l,j,r)
        self.assertLessEqual(raw.max(),bound+1e-12)
        self.assertLess(bound-raw.max(),.000001)
        self.assertLess(raw.argmax(),len(raw)-1)

    def test_two_phases_are_not_the_only_state(self):
        # Rectified current can exceed the largest initial phase at the
        # same magnetic energy. Dropping the factor 2/sqrt(3) is unsafe.
        u=np.array([2.,-1.,-1.])/math.sqrt(3.)
        self.assertAlmostEqual(sum(u**2),2.)
        self.assertGreater(max(u),1.)
        self.assertAlmostEqual(max(u),math.sqrt(2./3.*sum(u**2)))

    def test_original_limit(self):
        a=cut.Storage()
        old,new,early=a.bounds(6)
        self.assertAlmostEqual(old,50.491984,places=5)
        self.assertAlmostEqual(new,50.085060,places=5)
        self.assertLess(early,new)
        self.assertLess(a.bounds(7)[0],50.)
        self.assertGreater(new,50.)
        with self.assertRaises(Mismatch):a.bounds(0)

    def test_early_interval(self):
        v0,v1,first=cut.voltage(43.5,14.,.01,.000001,72.,5.e-6,.1)
        self.assertGreater(first,50.)
        self.assertGreaterEqual(v1,first)
        self.assertLessEqual(v1,v0)
        self.assertTrue(math.isinf(cut.voltage(43.,40.,.0005,.00002,72.,1.e-5,.005,41.)[1]))
        with self.assertRaises(Mismatch):cut.voltage(43.,14.,.0005,.00002,72.,1.e-5,-.005)

    def test_unavailable(self):
        s=cut.Storage(speed=4.)
        self.assertEqual(cut.count(s),(None,None))
        self.assertEqual(cut.allowance(s,6,500.,'latency'),'')
        self.assertTrue(math.isinf(s.bounds(6)[1]))

    def test_corner_checks(self):
        for p,imp,n in itertools.product(cut.reservoir.CANS.values(),(0.,1.),(1,6,12)):
            s=cut.Storage(offset=imp,part=p)
            a=s.model()
            _,upper,_=s.bounds(n)
            for f,k in itertools.product(np.linspace(.64,1.2,9),np.linspace(.85,1.15,7)):
                u=cut.voltage(s.trip,a.emf,p.uF*n*f*1.e-6,k*a.axis.L+1.e-6,a.i,a.dt,.002*p.mohms/n)
                self.assertLessEqual(u[1],upper+1.e-10)

    def test_ceiling(self):
        s=cut.Storage()
        t=cut.allowance(s,6,500.,'latency')
        self.assertAlmostEqual(t,9.199,places=3)
        self.assertLessEqual(cut.replace(s,latency=t).bounds(6)[1],50.)
        self.assertGreater(cut.replace(s,latency=t+.0001).bounds(6)[1],50.)

    def test_replay(self):
        r=cut.replay()
        cases=[x for x in r if x['status']=='compared']
        self.assertEqual(len(cases),468)
        self.assertEqual(sum(x['solver_pairs'] for x in cases),29)
        self.assertEqual(sum(x['joint_V']<=x['limit_V']<x['original_V'] for x in cases),37)
        self.assertTrue(all(x['margin_over_trial_V']>-.000001 for x in cases))

    def test_baselines_preserved(self):
        r=list(cut.inventory())
        self.assertEqual(len(r),192)
        c={x['case']:x for x in r if x['series']==9 and x['gear']==12 and x['part']=='ZS'
           and x['method']=='original'}
        self.assertEqual([c[k]['heavy'] for k in ('earlier','slower','forced')],[6,7,11])
        self.assertEqual(c['external']['indexed_USD'],'')
        self.assertEqual(c['slower']['caps_24'],128)
