import csv
import unittest
from unittest.mock import patch

import numpy as np

from ..lab import excitation as e,excitation_check as xc,couple as c
from ..lab.records import EVIDENCE


class Excitation(unittest.TestCase):
    def test_coherent(self):
        b=c.Spec(motor='BW')
        for code in range(3):
            w=e.multiple(b,code)
            a=np.tile(w,(6,1))
            a[-2]=np.roll(a[-2],3)
            values,spread=e.samples(a)
            np.testing.assert_allclose(values[-2]/values[-1],
                          np.exp(-6j*np.pi*e.BINS/e.NY),atol=1.e-12,rtol=1.e-12)
            self.assertTrue(min(abs(values[-1]))>1.e-4)
            self.assertLess(spread.max(),1.e-12)

    def test_negative_return(self):
        w=np.linspace(.001,2.,100)*1j
        expected=.32/np.expm1(w)
        readings=np.zeros((6,len(w)),complex)
        readings[-1]=2.-.1j
        readings[0]=-readings[-1]*expected/(1.+expected)
        readings[3]=3.*readings[-1]
        np.testing.assert_allclose(e.response(readings,0)[0],3.)
        np.testing.assert_allclose(e.response(readings,1)[0],expected)
        np.testing.assert_allclose(e.response(readings,2)[0],expected)

    def test_late_outlier_revokes_settling(self):
        from types import SimpleNamespace
        x=SimpleNamespace(b=c.Spec(motor='M83',case='rest'))
        wave=np.zeros((6,x.b.n))
        wave[3:,400:700]=1.
        wave[3:,700:]=-1.
        with patch.object(e,'apply',return_value=({'why':0},wave)):
            def apply():return e.step(None,x,None,None,None,None,1.)[0]
            ok=apply()
            self.assertAlmostEqual(ok['end_settle_ms'],.05)
            self.assertAlmostEqual(ok['mean_down_ms'],.05)
            wave[4,680]=1.05
            late=apply()
            self.assertEqual(late['end_settle_ms'],-1.)
            self.assertGreater(late['mean_settle_ms'],0.)
            wave[4,680]=1.
            wave[4,679]=.94
            self.assertGreater(apply()['end_settle_ms'],0.)

    def test_preserve_unresolved_trials(self):
        with (EVIDENCE/'excite-meter.csv').open() as f:
            rows=list(csv.DictReader(f))
        def take(key,location,scope='base'):
            return [r for r in rows if r['method']==key and r['source']==str(location)
                       and r['fraction']=='1.0' and r['variant']==scope]
        self.assertEqual(len(rows),1344)
        for r in rows:
            if r['passes']=='1':
                self.assertEqual(r['resolved'],'1')
                self.assertEqual(r['active_clip'],'0')
                self.assertEqual(r['flips'],'0')
        earlier=take('before1',2)
        self.assertEqual(sum(r['passes']=='1' for r in earlier),0)
        fresh=take(xc.rc.chosen(),2)
        self.assertEqual(len(fresh),48)
        self.assertEqual(sum(r['passes']=='1' for r in fresh),48)
        self.assertLess(max(abs(float(r['base_min'])-float(r['angle'])) for r in fresh),.7)
        self.assertEqual(sum(r['passes']=='1' for r in take(xc.rc.chosen(),2,'low')),0)
        missing=[r for r in take(xc.rc.chosen(),0) if r['resolved']!='1']
        self.assertEqual(len(missing),6)
        self.assertEqual({r['motor'] for r in missing},{'BW'})
