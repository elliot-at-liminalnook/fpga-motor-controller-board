from dataclasses import replace
import unittest
import numpy as np

from ..lab import substep,wire,regulation as g,terminal as t,couple as c,regulation_check as rc


class EdgeResolution(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not all((c.OUT/'bin'/x).exists() for x in ('fine.so','tuned.so','wire.so')):
            raise unittest.SkipTest('build divider_check first')
        cls.lib=staticmethod(substep.connect())
        cls.old=g.connect()
        cls.fn=wire.connect()
        cls.setting=rc.code_to_set('rapid1')
        cls.exp=c.prepare(cls.fn,'development',3547,c.Spec(motor='M83',n=300,case='collision'))

    def test_exact_original_when_scale_is_one(self):
        for j,k in enumerate(('S','G','I')):
            h=t.power(k,'development',3582+j)
            z,w,d=g.run(self.old,self.exp,h,self.setting)
            rr,q,b=g.run(self.lib(1),self.exp,h,self.setting)
            self.assertEqual(rr,z)
            for name,a in w.items():np.testing.assert_array_equal(a,q[name])
            for name,a in d.items():np.testing.assert_array_equal(a,b[name])

    def test_counts_and_voltage_integral(self):
        h=replace(t.power('G'),ramp=0.,delay=0.,gap=0.,skew=0.)
        for k in substep.SCALES:
            end,w,v=g.run(self.lib(k,14),self.exp,h,self.setting,t.Method(0,shape=1))
            self.assertEqual(end['fault'],0.)
            counts=v['sent']
            self.assertTrue(np.all((counts>=112.)&(counts<=1288.)))
            np.testing.assert_array_equal(np.floor(counts*k),counts*k)
            if k>1:self.assertGreater(np.mean(counts!=np.round(counts)),.15)
            np.testing.assert_allclose(v['actual']*168.e6,counts*2.,atol=1.e-8,rtol=1.e-11)
            self.assertLess(max(abs(w['balance'])),1.e-11)

    def test_refuse_invalid_precision(self):
        for scale in (-1,0,3,18):
            with self.assertRaises(ValueError):self.lib(scale)
        for bits in (-1,9,11,17):
            with self.assertRaises(ValueError):self.lib(16,bits)

    def test_trips_still_reach_control(self):
        for k in [1,4,16]:
            x=replace(self.exp,b=replace(self.exp.b,sensor='rail'))
            result,w,_=g.run(self.lib(k,16),x,t.power('G'),self.setting,begin=110)
            self.assertEqual(result['at'],111.)
            self.assertFalse(w['accepted'][111:].any())
