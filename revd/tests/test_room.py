import unittest
import numpy as np
from revd import room


class Delay(unittest.TestCase):
    def test_distance(self):
        o=room.P.bank(31814)
        counts=set()
        for i in range(128):
            q=room.room(o,i)
            counts.add(q['class_id'])
            if q['delay_ms'] is None:continue
            t=q['delay_ms']*.001
            m=o['m'][i]
            force=.55*sum(o['mu'][i])*o['kin'][i]
            lost=.5*t*t*(9.80665-4.5*force/m)
            ke=m*(2*lost/t)**2/2
            brake=ke/(force*7.5-m*9.80665)
            self.assertAlmostEqual(lost+brake,.002,places=12)
        self.assertIn('free',counts)
        self.assertIn('window',counts)

    def test_impossible(self):
        q=dict(m=[.5],mu=[np.array([.1,.2])],kin=[.85])
        info=room.room(q,0)
        self.assertEqual(info['class_id'],'static')
        self.assertIsNone(info['delay_ms'])
        q['mu']=[np.array([.60,.65])]
        self.assertEqual(room.room(q,0)['class_id'],'kinetic')
