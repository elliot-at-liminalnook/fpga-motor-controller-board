import unittest
from revc import curve_bound as cb,curve_guard as cg,guarded as g
from revc.held import HERE,Mismatch


def steps(deltas):
    # Exercise wrap in position, sequence and time.
    angles=[65522]
    for change in deltas:angles.append((angles[-1]+change)%65536)
    return [dict(seq=(0xfffffffd+k)%2**32,stamp=(0xffffa100+8400*k)%2**32,
                 angle=a,good=1) for k,a in enumerate(angles)]


class TestCurvature(unittest.TestCase):
    def test_limits(self):
        self.assertEqual(cb.limits(31)['single'],20)
        self.assertEqual(cb.limits(32)['single'],21)
        self.assertEqual(cb.limits(1536)['single'],64)
        self.assertLess(cb.limits(64)['three_upper'],27)
        self.assertEqual(cb.limits(65)['three_margin'],'')
        for d in [-1,1537,1.75]:self.assertRaises(Mismatch,cb.limits,d)
        slopes=cb.physical()
        self.assertLess(slopes['slow_rad_s'],3.22)
        self.assertGreater(slopes['high'],3.1)

    def test_frozen_after_several_valid_samples(self):
        for sign in (1,-1):
            data=steps([14*sign]*7+[0]*5)
            self.assertFalse(any(v[0] for v in g.independent(data,1)))
            self.assertEqual([v[0] for v in cb.checked(data,1)],[0]*9+[64]*4)
            data[8]['seq']-=1
            self.assertEqual([v[0] for v in cb.checked(data,1)],[0]*8+[2]*5)

    def test_first_rejected_integer(self):
        self.assertFalse(any(y[0] for y in cb.checked(steps([1,21]),1)))
        self.assertEqual(list(cb.checked(steps([1,22]),1))[-1][0],32)
        self.assertEqual(list(cb.checked(steps([1,66]),1))[-1][0],8)
        self.assertEqual(list(cb.checked(steps([9,9,8,0,0,0]),1))[-1][0],0)
        self.assertEqual(list(cb.checked(steps([9,9,9,0,0,0]),1))[-1][0],64)
        self.assertEqual(list(cb.checked(steps([9,9,9,0,0,0]),0))[-1][0],0)

    def test_isolated_replacement(self):
        source={x:(HERE/'m4'/x).read_text() for x in ('angle_guard.c','guarded.cpp')}
        updated=cg.rewrite(source)
        for x in source:
            self.assertEqual(updated[x].count('curve_check('),1)
            self.assertIn('angle_check(',source[x])
        self.assertRaises(Mismatch,cg.rewrite,updated)
