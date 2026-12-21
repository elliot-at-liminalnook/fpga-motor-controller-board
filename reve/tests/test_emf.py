import unittest

import numpy as np

from ..lab import emf as e
from ..lab import couple as c


class Motion(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not all((c.OUT/f'bin/{k}.so').exists() for k in ('emf','rotate','wire')):
            raise unittest.SkipTest('Build motion_search and replay first')
        cls.lib=e.connect()
        cls.direct=c.connect()
        cls.fn=c.wire.connect()

    def test_stays_off(self):
        x=c.prepare(self.fn,'development',155,c.Spec(n=200))
        orders=c.request(x.b)
        orders[103,3]=0.
        z,w,_=e.simulate(self.lib,x,cmd=orders)
        self.assertEqual(z['fault'],1.)
        self.assertEqual(z['at'],103.)
        self.assertTrue(w['accepted'][:103].all())
        self.assertFalse(w['accepted'][103:].any())
        with self.assertRaises(ValueError):
            e.simulate(self.lib,x,cfg=c.Policy(ideal=True))
        with self.assertRaises(ValueError):
            e.simulate(self.lib,x,e.Detector(alpha=1.04))

    def test_held_inert(self):
        for coordinate in ('positive','negative','collision','vibrate'):
            x=c.prepare(self.fn,'development',124,c.Spec(motor='MJ',case=coordinate,
                      n=400,warm=900))
            base=c.Policy(field=7)
            d=e.Detector(use=0.,phase=0.)
            reference,a=c.simulate(self.direct,x,base)
            result,b,diag=e.simulate(self.lib,x,d,base)
            self.assertEqual(reference,result)
            for k in b:np.testing.assert_array_equal(a[k],b[k])
            # Compare direct sum of six actual pulses in complex form to
            # the recurrence used by the C program. First three warm up.
            r,i=e.separate(x,a)
            m=diag['est_x']+1j*diag['est_y']
            t=diag['change']+1j*diag['across']
            self.assertFalse(diag['fresh'][:3].any())
            self.assertTrue(diag['fresh'][3:].all())
            self.assertLess(max(abs((r-m)[3:])),8.e-6)
            self.assertLess(max(abs((i-t)[3:])),6.e-7)

    def test_faster_than_sensor_alone(self):
        x=c.prepare(self.fn,'development',9,c.Spec(case='vibrate',reader='core'))
        z,wave,diag=e.simulate(self.lib,x,e.Detector(use=0.,phase=0.))
        row=e.scoring(x,diag,'sample',c.Policy(field=7),z,wave)
        self.assertLess(row['speed_rms'],.3)
        self.assertGreater(row['encoder_rms'],4.)
        self.assertGreater(row['torque_peak'],10.)
