from dataclasses import replace
import unittest
import numpy as np
from revd import assembly as a,fit,shop,coupled as c
from revd.study import EVIDENCE
import json


class Production(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.batch=shop.Batch(651413,10)
        cls.z=a.variables(cls.batch)
        cls.defaults,cls.f=a.construct(cls.z,a.WIDE,force=())

    def test_interference(self):
        v=self.z.copy()
        v['first']=np.zeros((480,2))-.00025
        v['second']=v['first'].copy()
        v['long']=np.zeros(480)
        v['location']=v['long']+.000140
        m,_=a.construct(v,a.BASE,force=())
        # Both holes clear 110 um in diameter, but their pitch misses by 140 um.
        self.assertTrue(np.all(~m['fit']))
        s,_=a.construct(v,a.SEAT,force=())
        self.assertTrue(s['fit'].all())
        self.assertEqual(v['plate'].dtype.kind,'i')
        self.assertFalse(set(a.FIELDS).intersection(shop.printed(self.batch)))
        self.assertFalse(set(a.BANDS).intersection(shop.printed(self.batch)))

    def test_direct_law(self):
        clean=a.World(variability=0.,errors=0.)
        z=a.variables(self.batch,clean)
        x,_=a.construct(z,a.WIDE,clean)
        self.assertAlmostEqual(x['clamp'][0],.10/(.20*.003))
        self.assertAlmostEqual(x['guide'][0],a.leaf.TRANSVERSE.rate/(1+z['long'][0])**3)
        offset=x['extension']
        np.testing.assert_allclose(offset*x['k1']+x['k2']*np.maximum(0.,offset-x['knee']),6.9)
        self.assertTrue(np.all(x['limit']>clean.axial))

    def test_persistent_inputs(self):
        other=a.variables(replace(self.batch,episode=1))
        for k in ('first','second','gain','thrust','strip','length','nut','dry','cable'):
            self.assertEqual(np.array_equal(other[k],self.z[k]),k not in a.FRESH)
        x,_=a.construct(self.z,a.WIDE,force=('wrong',))
        self.assertFalse(np.any(x['route_ok']))
        y,_=a.construct(self.z,a.WIDE,force=('washer',))
        self.assertTrue(np.all(y['plastic']>=self.defaults['plastic']))
        self.assertFalse(y['connection_ok'].any())

    def test_no_perfect_correction(self):
        t=json.loads((EVIDENCE/'assembly.json').read_text())
        for k in fit.LAYOUTS:
            self.assertGreater(t['clean'][k]['starts'],t['clean'][k]['pass_count'])
        x=t['base']
        self.assertLess(x['pins']['pass_count'],x['pins_seated']['pass_count'])
        self.assertLess(x['thin']['pass_count'],x['cassette']['pass_count'])
        self.assertGreater(x['cassette']['pass_count'],t['exposed']['cassette']['pass_count'])

    def test_controller_does_not_read_truth(self):
        q=c.M.J.sample(651413,0)
        first=c.instrument(q,a.WIDE,a.World(),self.z,self.defaults,0)
        different=dict(self.defaults)
        different['motion']=self.defaults['motion']*.98
        different['lash']=self.defaults['lash']+.00010
        different['kt']=self.defaults['kt']*.91
        second=c.instrument(q,a.WIDE,a.World(),self.z,different,0)
        self.assertEqual(first.law,second.law)
        self.assertNotEqual(first.world,second.world)
        self.assertEqual(first.rig,second.rig)
        # Alter a future surface and object. Calibration must stay the same.
        p1,r1=c.calibrate(first,a.WIDE)
        other=replace(first,device=replace(q,gap=.0013,world=q.world|dict(pad=.0001)))
        p2,r2=c.calibrate(other,a.WIDE)
        self.assertEqual(p1.law,p2.law)
        self.assertEqual(r1,r2)
