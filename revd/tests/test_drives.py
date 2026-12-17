from dataclasses import replace
import unittest
import numpy as np
from revd import drives as d,profile as p,study,pilot
from revd.profile import I


class DriveMapping(unittest.TestCase):
    def test_geometry(self):
        # A 3.91 mm drum driving a half-length sector moves the tip
        # 7.82 mm per output radian. Power on each side agrees ideally.
        self.assertAlmostEqual(d.PATHS['remote'].radius,.00782)
        a=d.motor('drum100')
        self.assertAlmostEqual(a.mpr,.00782/100.37,places=12)
        self.assertAlmostEqual(a.inertia,5.e-9*(100.37/.00782)**2)
        omega=235.
        force=a.kt*.4/a.mpr
        self.assertAlmostEqual(force*(a.mpr*omega),omega*a.kt*.4)
        self.assertLess(d.overview('sector35')['ideal_peak_N'],4.5)
        self.assertLess(d.overview('direct35')['ideal_peak_N'],4.5)

    def test_running_point(self):
        for key in d.PATHS:
            path=d.PATHS[key]
            _,ratio,rpm,torque,speed,current=d.GEARS[path.gear]
            m=d.motor(key)
            self.assertAlmostEqual(m.voltage(.15,m.free*m.radius),6.)
            # Frozen sliding and speed-dependent drag evaluated at the
            # maker's load point. This checks a fitted value, not validation.
            q=d.drive(p.J.sample(230428931,1),key)
            w=q.world
            losses=w['dry']*.79+w['viscous']*(speed*d.RPM*m.radius/path.second)
            T=(current*m.kt/m.mpr-losses)/(1.+w["per_load"])*m.radius
            self.assertAlmostEqual(T,torque*.0980665*path.line_efficiency*path.second,places=10)

    def test_station_time_matters(self):
        a=p.J.sample(702591383,0)
        old,info=p.S.own(a)
        q,_=p.inherited(a,p.Design(delay=.20))
        np.testing.assert_array_equal(old.parameters(),q.parameters())
        self.assertGreater(info['pick'],.30)
        _,late=p.inherited(a,p.Design())
        self.assertEqual(late.selected,0.)

    def test_pilot_failure(self):
        q=study.data('pilot')
        self.assertEqual(len(q),512)
        self.assertTrue(all('exception' not in x for x in q))
        def count(k,f):
            return sum(f(x) for x in q if x['arm']==k)
        self.assertEqual(count('C',lambda x:x['traction']['travel_mm']>8),13)
        self.assertEqual(count('stop',lambda x:x['traction']['travel_mm']>8),0)
        self.assertEqual(count('stop',lambda x:x['rescue']),2)
        self.assertEqual(count('soft',lambda x:x['carry']['success']),3)

    def test_power_and_zero_count(self):
        a=p.J.sample(pilot.DRAW,3)
        q,_=p.inherited(a,p.Design())
        for key in ['stop','curve','stiff']:
            v=pilot.retrofit(q,key)
            r=I.one(v,3)
            self.assertLess(r['energy_error_J'],1.e-7)
            self.assertTrue(np.isfinite(r['relative_gf']))
