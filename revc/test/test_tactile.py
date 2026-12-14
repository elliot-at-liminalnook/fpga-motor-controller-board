import math
import unittest
from dataclasses import replace
from revc.held import Mismatch
from revc.tactile import Touch,scheduled,hold_group,contact_group
from revc.stiffness import kernel1235
from revc.transfer import Hold,challenges


class TactileTiming(unittest.TestCase):
    def test_input(self):
        for profile in ['P','H']:
            for job in [*hold_group(profile),*contact_group(profile)]:
                self.assertTrue(job.line())
            poses=[c.excursion for c in contact_group(profile)]
            self.assertAlmostEqual(min(poses),max(poses))
        for option in [dict(gain=2.),dict(path=3),dict(noise_uv=-.01),dict(latency=5000)]:
            with self.assertRaises(Mismatch):Touch(**option).line()

    def test_schedule(self):
        c=Touch()
        with self.assertRaises(Mismatch):scheduled(replace(c,bump=.001))
        a=scheduled(c)
        self.assertEqual(a['orientations'],90000)
        self.assertLess(a['max_us'],1000.)
        # Each trial applies the load on a specific clock edge. Compute
        # the actual status by summing all steps clocked into that sample.
        h=kernel1235()
        worst=0.;best=1.e6
        for t in range(0,90000,139):
            for clock in range((t//5000+1)*5000,t+40000,5000):
                y=sum(v for i,v in enumerate(h) if math.ceil(clock-i*625/16)>t)
                if y*c.bump*c.rating>c.threshold:break
            else: self.fail('Unseen input')
            delay=(math.ceil((clock+c.latency)/18000)*18000-t)/36.
            best=min(best,delay)
            worst=max(worst,delay)
        self.assertLessEqual(worst,a['max_us']+1.e-4)
        self.assertGreaterEqual(best,a['min_us']-1.e-4)
        self.assertLess(a['max_us']-worst,6.)
        self.assertLess(best-a['min_us'],6.)

    def test_support(self):
        cases=list(challenges())
        self.assertEqual(len(set(c.key for c in cases)),len(cases))
        for c in cases:self.assertTrue(c.line())
        static,dynamic,delay,ramp,rpm=Hold().clamp.capacities()
        self.assertAlmostEqual(static,54.)
        self.assertAlmostEqual(dynamic,static)
        self.assertAlmostEqual(delay+.1*ramp,.055)
        self.assertAlmostEqual(delay+.9*ramp,.090)
        self.assertLess(rpm,1700.)
        self.assertEqual(Hold().protection,3)
        with self.assertRaises(Mismatch):Hold(protection=4).line()
        with self.assertRaises(Mismatch):Hold(carry_ms=5,minimum_ms=6).line()
        with self.assertRaises(Mismatch):Hold(problem='bogus').line()

    def test_unloaded_shaft_bound(self):
        import csv
        from revc.held import EVIDENCE
        from revc.support import arrest
        rows=list(csv.DictReader((EVIDENCE/'transfer.csv').read_text().splitlines()))
        trace=next(t for t in rows if t['case']=='H_break_after')
        # A severed shaft cannot produce drive torque. Constant gravity
        # overestimates its travel. At the farthest possible angle the
        # gravity term is still bounded below by cos(21 degrees).
        case=Hold().clamp
        lag=(float(trace['abort_ms'])-80.)*.001
        self.assertTrue(0.<lag<.002)
        def angle(torque):
            return math.degrees(arrest(.18043896,torque,0.,54.,.050625+lag,.04375).angle)
        upper=angle(17.28)
        lower=angle(17.28*math.cos(math.radians(21.)))
        self.assertLess(upper,21.)
        self.assertLess(lower,float(trace['peak_deg']))
        self.assertLess(float(trace['peak_deg']),upper)
        self.assertLess(abs(case.Jo-.18043896),1.e-10)
        self.assertEqual(float(trace['terminal_rad_s']),0.)
