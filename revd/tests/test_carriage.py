import unittest
from dataclasses import replace
import numpy as np
from revd import carriage as c


class Fit(unittest.TestCase):
    def test_envelopes(self):
        p=c.stack(c.NOMINAL,4.)
        self.assertAlmostEqual(p['beam']['size'][0],5.95)
        self.assertAlmostEqual(p['beam']['size'][1],9.25)
        self.assertAlmostEqual(p['beam']['size'][2],45.)
        self.assertAlmostEqual(p['bolt2']['at'][2]-p['root1']['at'][2],22.)
        self.assertAlmostEqual(p['bolt3']['at'][2]-p['root0']['at'][2],37.)
        self.assertAlmostEqual(p['pad']['at'][0]-p['head2']['at'][0]-p['head2']['length'],.4)
        self.assertTrue(all(x['at'][0]==4.-1. for x in p['beam']['cuts']))
        m=c.drive(c.NOMINAL,0)
        self.assertEqual(m['out0']['axis'],[0,1,0])
        self.assertEqual(m['out0']['length'],10.)
        self.assertEqual(m['out0']['radius'],1.5)

    def test_head_and_length(self):
        b=c.shop.Batch(17723454,10)
        good=c.fit(b,c.NOMINAL)[0]
        bad=c.fit(b,replace(c.NOMINAL,height=2.6))[0]
        long=c.fit(b,replace(c.NOMINAL,screw=10.))[0]
        self.assertGreater(good['usable'].mean(),.93)
        self.assertFalse(bad['flush'].any())
        self.assertFalse(long['engagement'].any())
        np.testing.assert_array_equal(good['holes'],bad['holes'])

    def test_permission(self):
        b=c.shop.Batch(47099412,12)
        a=c.fit(b,c.TIGHT)[0]
        d=c.fit(b,replace(c.TIGHT,bore=4.4))[0]
        self.assertGreater(d['holes'].mean(),a['holes'].mean()+.6)
        np.testing.assert_array_equal(a['edge'],d['edge'])
        self.assertTrue((d['usable']<=d['edge']).all())

    def test_coverage(self):
        cases=c.cases()
        self.assertEqual(len(cases),len(set(x['key'] for x in cases)))
        for x in cases:
            for pair in x['inspect']:
                self.assertTrue(set(pair).issubset(x['pieces']))
        with self.assertRaises(ValueError): c.verify(dict(rows=[]))
