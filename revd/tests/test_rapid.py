import unittest
from revd import rapid as r

class Response(unittest.TestCase):
    def test_disjoint(self):
        from revd import repeat,rematch
        pages=r.H.NORMAL+r.H.RARE
        reserved={func(p) for func in (r.H.seed,rematch.seed) for p in pages}
        reserved.update(repeat.seed(p) for p in repeat.PAGES)
        self.assertTrue(reserved.isdisjoint(r.seed(p) for p in r.NORMAL+r.H.RARE))

    def test_shared_start(self):
        old,new=[r.task((arm,0,3))[0] for arm in r.NAMES[1:]]
        r.contrast([old],[new])
        self.assertNotIn('refusal',old['axes'][0]['station'])
        self.assertIn('detected',old['jobs']['7'])
        new['axes'][0]['station']['scale']=0.
        with self.assertRaises(ValueError):r.contrast([old],[new])

    def test_no_advance_knowledge(self):
        a=r.H.recipe('default')
        devices=[r.H.L.hardware(r.seed(0),i,a)[0] for i in (6,7)]
        import numpy as np
        y,z=[r.accelerated(devices,3,r.seed(0),drop=d,delay=-1.) for d in (.55,1.)]
        np.testing.assert_array_equal(y[:r.H.P.EVENT],z[:r.H.P.EVENT])
        self.assertLessEqual(max(y.command),r.CONFIG.max_request)
        self.assertEqual(max(y.additionalA),0.)
