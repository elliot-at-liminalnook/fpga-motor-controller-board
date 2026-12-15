import unittest
from itertools import combinations

from revc import containment as c
from revc.held import Mismatch


class Interruption(unittest.TestCase):
    def test_regions_and_interleaving(self):
        for n in (24,48):
            opposite=c.pairs(n,'opposite')
            self.assertEqual(len(opposite),n//3)
            for a,b in combinations(opposite,2):self.assertEqual(a&b,0)
            first_half=(1<<(n//2))-1
            for partner in opposite:
                self.assertEqual((partner&first_half).bit_count(),1)
                self.assertEqual((partner&first_half)<<(n//2),partner&~first_half)
            both=c.slots(range(n))
            self.assertEqual(c.count(both,opposite),n//3)
            self.assertEqual(c.count(first_half,opposite),0)
            self.assertEqual(c.count(first_half,c.pairs(n,'neighbors')),n//6)
        with self.assertRaises(Mismatch):c.slots([0,1,1])
        with self.assertRaises(Mismatch):c.pairs(24,'random')

    def test_shared_failures(self):
        def maximum(layout,part,parts=1,n=24):
            counts=[x.mask.bit_count() for x in c.failures(layout,n,parts) if x.source==part]
            return max(counts,default=0)
        self.assertEqual(maximum('region','data cable'),4)
        self.assertEqual(maximum('buy','CAN segment'),2)
        self.assertEqual(maximum('region','four-axis supply'),4)
        self.assertEqual(maximum('region-star','four-axis supply'),0)
        self.assertEqual(maximum('region-star','permission port'),4)
        self.assertEqual(maximum('pair','pair logic'),2)
        self.assertEqual(maximum('line','line break'),24)
        self.assertEqual(maximum('line','line break',2,48),24)
        self.assertEqual(maximum('region','host link',2),12)
        self.assertEqual(maximum('region','common stop',2),24)

    def test_lost_torque_is_not_lost_fabric(self):
        rows,summary=c.exposure('line',24,2,'opposite')
        t,u=summary
        self.assertEqual((t['regional_max_axes'],u['regional_max_axes']),(4,12))
        self.assertEqual(t['single_masks_both'],0)
        self.assertGreater(t['double_masks_both'],0)
        self.assertEqual(t['worst_double'],8)
        self.assertEqual({f['effect'] for f in rows if f['source']=='line break'},{'commands'})
        self.assertEqual(c.exposure('line',24,1,'opposite')[1][1]['regional_max_pairs'],8)

    def test_exhaustive_small_reference(self):
        for name in ('region','line','pair'):
            for split in (1,2):
                direct=[(j,j+12) for j,a in enumerate('HHaPHaaPHaPP') if a!='P']
                rows,summary=c.exposure(name,24,split,'opposite')
                for scope in summary:
                    fs=c.failures(name,24,split)
                    sets={frozenset(i for i in range(24) if (f.mask>>i)&1)
                          for f in fs if f.scope!='system' and
                             (scope['needed']=='commands' or f.effect=='torque')}
                    double={a|b for a,b in combinations(sets,2)}
                    self.assertEqual(scope['double_masks'],len(double))
                    self.assertEqual(scope['double_masks_both'],
                        sum(any(a in s and b in s for a,b in direct) for s in double))

    def test_two_sources_reserve_two_independent_overheads(self):
        s=c.rc.Loadout('region',24,c.rc.LIMITS['9'],12)
        pooled,split,unbalanced=c.power(s)
        self.assertEqual(pooled['available_per_section_A'],142.5)
        self.assertEqual(split['available_per_section_A'],71.25)
        self.assertAlmostEqual(pooled['urgent_per_section_A'],133.25)
        self.assertEqual(split['available_phase_A'],40.)
        self.assertGreater(2*split['urgent_per_section_A'],pooled['urgent_per_section_A'])
        self.assertLess(unbalanced['available_phase_A'],split['available_phase_A'])
        self.assertAlmostEqual(unbalanced['added_hardware_USD'],45+120+28+8+180+180)
        self.assertGreater(unbalanced['untouched_spare_A'],0.)
        self.assertEqual(split['added_cable_USD'],unbalanced['added_cable_USD'])
        with self.assertRaises(Mismatch):c.Section(s,3)
