"""Test a fixture rotation independently of the feedback experiment."""
from .test_hot import match,rows,unittest,np
from .test_feed import chosen,number
from ..controller import mirror as m
from ..controller import gravity as g
from ..controller.identify import Refusal


class Mirrored(unittest.TestCase):
    def test_rotation_and_translation(self):
        for phi in [0.,-.045,.26,.46,-.96]:
            a=np.array([np.cos(phi),np.sin(phi)])
            for k in [.91,1.,1.04]:
                r=np.array([-.057,.002,.05])
                x=np.array([.04,-.005])+k*.2*9.80665*r[:,None]*a
                j=.00013+k*.2*r*r
                self.assertAlmostEqual(g.infer(j,m.projected(x),.2),k,places=11)
                x[1]+=.02*np.array([-a[1],a[0]])
                with self.assertRaises(Refusal):m.projected(x)
        with self.assertRaises(Refusal):m.projected(np.zeros((3,2)))

    def test_one_direction_cannot_be_counted_twice(self):
        z=g.fit.Motion('x',0,.0005,np.zeros(1600),np.zeros(1600),True)
        with self.assertRaises(Refusal):m.combine(z,z)
        with self.assertRaises(Refusal):m.fit_three([z]*3,[z]*3)

    def test_full_loop_and_wrong_reference(self):
        match('mirrored')
        self.assertEqual(rows('mirrored-selection')[0]['model'],'projected')
        v=rows('mirrored-episodes')
        self.assertEqual(number(v,status=0),2358)
        self.assertEqual(sum(int(row['clip'])>0 for row in v),117)
        b=rows('mirrored-trials')
        c=chosen(b,lot='confirmation')
        self.assertEqual(number(c,outcome='consistent',normal=1),120)
        self.assertEqual(number(c,outcome='alarm',normal=0),72)
        self.assertLess(max(float(r['error'])for r in c),.0173)
        self.assertEqual(number(b,lot='challenge',case='alias',outcome='miss'),12)
        self.assertEqual(number(b,lot='challenge',case='load',outcome='unresolved'),12)
