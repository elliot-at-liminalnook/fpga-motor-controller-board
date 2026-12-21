import unittest
from dataclasses import replace
import numpy as np

from ..lab import couple as c,replay


class Rotating(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        for key in ('rotate','phase_replay','wire'):
            if not (c.OUT/f'bin/{key}.so').exists():raise unittest.SkipTest('build replay first')
        cls.lib=c.connect()
        cls.ref=replay.connect()
        cls.wire=c.wire.connect()

    def run_sample(self,b,setting,i):
        x=c.prepare(self.wire,'development',i,b)
        result,wave=c.simulate(self.lib,x,setting)
        self.assertEqual(result['fault'],0)
        self.assertLess(result['conservation'],2.e-13)
        d=replay.compare(self.ref,x,setting,wave)
        self.assertLess(d['relative_torque_ppm'],20)
        self.assertLess(d['peak'],.0005)
        return x,wave

    def test_flux(self):
        seen=set()
        for k in ('M83','MJ','MAD'):
            for i in (2610,2611,2612):
                b=c.Spec(motor=k,case='reverse',n=85,field='distorted')
                x,w=self.run_sample(b,c.Policy(field=15),i)
                seen.add(x.d.m.phase_sign)
                self.assertGreater(w['q'][-30:].mean(),.7*b.amp)
        self.assertEqual(seen,{-1,1})

    def test_protection_keeps_output_off(self):
        x=c.prepare(self.wire,'development',280,c.Spec(n=240))
        command=c.request(x.b)
        for choice in (0,1,7,15):
            for code,value,tag in ((0,61.,128.),(3,0.,1.),(1,62.,16.)):
                seq=command.copy()
                seq[72,code]=value
                z,v=c.simulate(self.lib,x,c.Policy(field=choice),seq)
                self.assertEqual(z['at'],72)
                self.assertEqual(z['fault'],tag)
                self.assertTrue(v['accepted'][:72].all())
                self.assertFalse(v['accepted'][72:].any())
        # The shaped mode reserves 20% before granting its request.
        command[11,0]=51.
        z,v=c.simulate(self.lib,x,c.Policy(field=15),command)
        self.assertEqual(z['at'],11)
        self.assertEqual(z['fault'],128)

    def test_causality(self):
        b=c.Spec(n=100)
        x=c.prepare(self.wire,'development',161,b)
        z,a=c.simulate(self.lib,x)
        late=x.stream.copy()
        late[b.warm+61]['data'][0]^=1
        r,v=c.simulate(self.lib,replace(x,stream=late))
        self.assertEqual(r['at'],61)
        for k in v:np.testing.assert_array_equal(v[k][:61],a[k][:61])
        z,w=c.simulate(self.lib,replace(x,bypass=x.bypass+1.))
        for k in a:np.testing.assert_array_equal(w[k],a[k])
