"""Independent checks of the second brake path's electrical burden."""
from dataclasses import replace
from itertools import combinations
import unittest

from revc import installed_support as ins
from revc.held import Mismatch

a=ins.dist.REFERENCE


def sample(label='9',gear=12,extra='both',name='region',axes=24):
    s=ins.Installation(name,axes,ins.rail.LIMITS[label],gear,extra=extra)
    return s,ins.ip.sized(s,a)


class SupportLoad(unittest.TestCase):
    def test_physical_counts(self):
        s,_=sample()
        base=ins.totals(replace(s,extra='none'))
        pair=ins.totals(s)
        self.assertEqual([base['brakes'],pair['brakes']],[16,32])
        self.assertEqual(pair['mass_g']-base['mass_g'],11120)
        self.assertAlmostEqual(pair['open_W']-base['open_W'],132.)
        self.assertAlmostEqual(pair['pull_W'],2008.)
        h=ins.totals(replace(s,extra='heavy'))
        self.assertEqual(h['brakes'],24)
        self.assertAlmostEqual(h['open_W']-base['open_W'],8*10.6)

    def test_rejected_cases(self):
        s,w=sample()
        for k in (-1,0,1.5,True,17):
            with self.subTest(k=k),self.assertRaises(Mismatch):
                ins.simultaneous(s,w,k)
        with self.assertRaises(Mismatch):
            replace(s,extra='unproven')
        with self.assertRaises(Mismatch):
            replace(s,profile=ins.rail.LIMITS['10-charge'])

    def test_all_pairs(self):
        # Solve all 120 nonempty pairs with the nonlinear model, independently
        # of the k-largest construction and of the example's index selection.
        s,w=sample()
        grant,limit,drop,which=ins.simultaneous(s,w,2)
        home=ins.ip.loads(s,w.phases,'hold',a,w.setting)
        n=w.tree.n-s.axes
        z=[2.*e.R(w.setting)+r for e,r in zip(w.dc,ins.ip.series(w.setting,n,a))]
        floor=s.profile.low
        extra=ins.ip.shared_power(s,a)
        rows=0
        worst=0.
        for p in combinations(which,2):
            def draw(v):
                result=[extra]+[0.]*(n-1)
                for i,d in enumerate(home,n):
                    delta=dict(H=155.-17.3,arm=96.-10.6)[d.k] if i in p else 0.
                    result.append(d.point(v[i])[0]+delta/.9)
                return result
            flow=w.tree.solve(floor,z,draw)
            self.assertLessEqual(flow.amps[0],grant)
            for j in range(w.tree.n):
                self.assertLessEqual(flow.amps[j],limit[j]+1.e-9)
                self.assertLessEqual(floor-flow.voltage[j],drop[j]+1.e-9)
            worst=max(worst,flow.amps[0])
            rows+=1
        self.assertEqual(rows,120)
        self.assertAlmostEqual(grant,44.75)
        self.assertGreater(worst,40.6)

    def test_staging_and_supply(self):
        for v,g in [('8',8),('9',12),('10',8)]:
            for name in ('region','buy'):
                s,w=sample(v,g,name=name)
                stages=list(ins.releases(s,w))
                self.assertTrue(all(t['within_drop'] for t in stages))
                self.assertTrue(all((t['min_room_V']<0)==(v=='8') for t in stages))
                self.assertTrue(all(u['booked_A']<t['booked_A'] for u,t in zip(stages,stages[1:])))
                self.assertLess(stages[1]['booked_A'],.5*stages[-1]['booked_A'])

    def test_missing_drop_guarantee(self):
        s,w=sample()
        w=replace(w,setting=replace(w.setting,drop_target=.0001))
        t=list(ins.releases(s,w))[-1]
        self.assertFalse(t['within_drop'])
        self.assertEqual(t['reserve_extra_A'],'')
        self.assertEqual(t['min_room_V'],'')

    def test_steady_burden(self):
        d=ins.drive(*sample())
        b=ins.drive(*sample(extra='none'))
        self.assertAlmostEqual(d['joint_W'],b['joint_W'])
        self.assertAlmostEqual(d['coil_input_W']-b['coil_input_W'],132/.9,places=4)
        self.assertGreater(d['run_W']-b['run_W'],132/.9)
        self.assertLess(d['efficiency_pct'],b['efficiency_pct'])
        self.assertAlmostEqual(d['extra_A'],3.25)
        self.assertLess(b['return_W'],d['return_W'])
        self.assertAlmostEqual(ins.drive(*sample('10',8))['extra_A'],.25)

    def test_grid(self):
        self.assertEqual(len(set(ins.systems())),72)
        self.assertEqual(len(ins.references()),24)
        self.assertIn('revc/evidence/path-alternate.csv',ins.inputs())
        for s in ins.systems():
            self.assertTrue(all(s.store(k)['installed']>0 for k in ('P','arm','H')))
