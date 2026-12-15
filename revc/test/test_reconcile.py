"""Keep the decision audit sensitive to mistakes that alter the recommendation."""
from contextlib import contextmanager
import math
import unittest

from revc import reconcile as r
from revc.held import Mismatch


def inputs(names):
    return [r.read(k,{}) for k in names.split()]


@contextmanager
def change(row,**fields):
    old=row.copy()
    row.update(fields)
    try:yield
    finally:
        row.clear()
        row.update(old)


class Readback(unittest.TestCase):
    def test_reference(self):
        # Downwards at 0.2 m/s from 1.00 to 0.95 mm of penetration.
        # The last 50 us starts at 0.96 mm. No approach damping applies.
        a=dict(ms=1.,z_mm=25.,velocity=-.2)
        b=dict(ms=1.25,z_mm=24.95,velocity=-.2)
        end,peak=r.reconstruct(a,b,24.,25000.)
        self.assertAlmostEqual(end,23.75)
        self.assertAlmostEqual(peak,24.)
        self.assertEqual(r.reconstruct(a,b,26.,25000.),(0.,0.))
        # Constant 2 A and 1 A for 0.3 ms at 26.1 V.
        samples=[dict(ms=t,H_dc=2.,arm_dc=1.) for t in (.05,.1,.3)]
        self.assertAlmostEqual(r.power_integral(samples),.02349)
        self.assertAlmostEqual(r.pose(dict(H_q=0.,arm_q=math.pi/2)),240.+160.j)
        for v in (math.nan,math.inf,-math.inf,.001):
            with self.assertRaises(Mismatch):r.close(v,0.,.00001,'incompatible')
        with self.assertRaises(Mismatch):r.keyed([{'k':'a'},{'k':'a'}],'k')

    def test_motion(self):
        results,stream=inputs('routed-arm-results routed-arm-traces')
        table,score=r.motion(results,stream)
        self.assertEqual(len(table),12)
        self.assertAlmostEqual(score['stop_ms'],26.6)
        self.assertAlmostEqual(score['saving_pct'],45.03,places=2)
        running=next(x for x in stream if x['case']=='region_normal' and x['ms']>55)
        off=next(x for x in stream if x['case']=='local_fast' and x['ms']>26.6)
        for point,substitution in [(running,dict(H_dc=100.)),(running,dict(H_q=.6)),
                (off,dict(H_active=1)),(results[0],dict(net_J=22.))]:
            with change(point,**substitution),self.assertRaises(Mismatch):r.motion(results,stream)

    def test_force(self):
        results,stream=inputs('progress-results progress-traces')
        result=r.contacts(results,stream)
        self.assertLess(result['frame_N'],.002)
        self.assertGreater(result['endpoint_N'],.75)
        # Replacing the peak with the end force is plausible on a plot.
        sample=next(q for q in stream if q['case']=='fast_blind' and q['ms']==92.3)
        with change(sample,force_N=25.*(sample['z_mm']-24.)),self.assertRaises(Mismatch):
            r.contacts(results,stream)
        with change(sample,seen_N=1.),self.assertRaises(Mismatch):r.contacts(results,stream)
        first=next(q for q in results if q['case']=='slow_blind_70')
        with change(first,latch=first['latch']+1),self.assertRaises(Mismatch):r.contacts(results,stream)

    def test_cutoff(self):
        raw=inputs('arm-trip')[0]
        groups=r.trips(raw)
        self.assertEqual(groups['late']['stops'],7)
        self.assertGreater(groups['late']['bound_A'],72)
        self.assertLess(groups['late']['worst_A'],72)
        selected=next(q for q in raw if q['case']=='high_ref1')
        for values in [dict(delay_ns=430.),dict(phase='1',neg_A=70.),dict(bound_A=72.)]:
            with change(selected,**values),self.assertRaises(Mismatch):r.trips(raw)

    def test_synchronization(self):
        trials,checks=inputs('hot-path-trials hot-path-pairs')
        result=r.precision(trials,checks)
        self.assertEqual(result['hot']['wrong_sign'],2)
        self.assertEqual(result['tuned']['inside'],48)
        item=next(x for x in trials if x['case']=='H_hot_candidate3')
        for values in (dict(mean_A=.05),dict(limit_mA=30.),dict(speed=0.)):
            with change(item,**values),self.assertRaises(Mismatch):r.precision(trials,checks)

    def test_shutdown_windows(self):
        args=inputs('cut-scan-grid cut-scan-peaks cut-scan-agreement arm-loss-refinement')
        result=r.braking(*args)
        self.assertEqual((result['epochs'],result['extrema']),(14952,196))
        problems=[(args[0][1],dict(at_ms=12.05)),(args[0][0],dict(hand_motion_mm=500.)),
                  (args[1][0],dict(time_ms=12.05)),(args[2][0],dict(coarse_hand_motion_mm=0.)),
                  (args[3][-1],dict(uncertainty='within example'))]
        for item,values in problems:
            with change(item,**values),self.assertRaises(Mismatch):r.braking(*args)

    def test_supply_identity(self):
        x,y=inputs('full-output-loads installed-choice-balances')
        report=r.supplies(x,y)
        self.assertEqual(report['hidden_overloads'],2)
        self.assertGreater(report['all_30_solved_A'],142.5)
        skew=next(r for r in y if r['demand_left']==0 and r['demand_right']==2)
        for values in [dict(left_A=141.,right_A=141.),dict(each_below_142_5=1.),dict(calculated_right_A=140.)]:
            with change(skew,**values),self.assertRaises(Mismatch):r.supplies(x,y)

    def test_price_boundary(self):
        a,b,c=inputs('installed-choice-designs routed-arm-inventory installed-choice-programs')
        found=r.costs(a,b,c)
        self.assertEqual(found['recovery']['region/buy/24'],57)
        self.assertEqual(found['recovery']['region/buy/48'],29)
        self.assertIsNone(found['recovery']['pair/buy/24'])
        for point,values in [(b[0],dict(arm_phase_m=.2)),(a[0],dict(drive_USD=11000.)),
                             (c[56],dict(robots=99)),(c[56],dict(program_net_USD=-10.)),
                             (c[0],dict(market_adapter_USD=1.))]:
            with change(point,**values),self.assertRaises(Mismatch):r.costs(a,b,c)
