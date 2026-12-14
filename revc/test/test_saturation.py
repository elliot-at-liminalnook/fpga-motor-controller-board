"""Disprove common mistakes in the nonlinear benchmark without rebuilding RTL."""
import math
from dataclasses import replace
import unittest
from revc.held import Mismatch
from revc import drive,saturation as s


class Saturation(unittest.TestCase):
    def setUp(self):
        self.spec=drive.Power('m3',3)
        self.cases={t.name:t for t in s.sweep(self.spec)}

    def test_bad_stimuli_and_partial_readback(self):
        t=self.cases['loaded']
        for bad in [dict(knee=0.),dict(fraction=0.),dict(fraction=1.01),dict(tape=37),
                    dict(inductance=math.inf),dict(periods=93),dict(magnet=-1.),
                    dict(command=60.1),dict(gain=math.nan),dict(series_mohm=-1.),
                    dict(bus=0.),dict(stride=0),dict(steps=0),dict(name='double name')]:
            with self.subTest(bad=bad),self.assertRaises(Mismatch):
                replace(t,**bad).line(self.spec)
        for raw in ['', 'M other 0','V loaded 36 0','M loaded '+'0 '*len(s.METRICS)]:
            with self.assertRaises(Mismatch):s.parse(self.spec,[t],raw)

    def test_waveforms(self):
        for n in (2,3,5):
            spec=drive.Power('m'+str(n),n)
            items=list(s.sweep(spec))
            self.assertEqual(len(items),len(set(t.name for t in items)))
            for t in items:
                rows=t.line(spec).splitlines()
                first=rows[0].split()
                cycles=int(first[6])
                self.assertEqual(len(rows),2+cycles+len(t.case(spec).paths))
                self.assertIn(t.windows//t.periods,(2,4))
                self.assertEqual(t.windows%t.periods,0)
                self.assertGreaterEqual(cycles-t.windows,390)
                self.assertAlmostEqual(float(first[8])*56.*50.e-6*t.windows/(2*math.pi),
                                       t.windows//t.periods)
                self.assertEqual(float(first[9]),t.bus)
                self.assertEqual(list(map(float,rows[-1].split())),[t.command,-t.command])

    def test_incremental_and_energy(self):
        # Integrate current times the incremental d(flux)/d(current).
        # The amplitude-invariant space vector has a three-halves factor.
        def slope(t,r):
            return t.inductance*(1.-(1.-t.fraction)*r*r/(t.knee**2+r*r))
        self.assertAlmostEqual(slope(self.cases['loaded'],60.),8.8)
        self.assertAlmostEqual(slope(self.cases['extreme'],60.),1.6+14.4/3.25)
        self.assertLess(slope(self.cases['extreme'],72.),slope(self.cases['extreme'],60.))
        for t in [self.cases[k] for k in ('linear','loaded','extreme','smd','tht_low')]:
            for r in (.05,30.,60.,72.):
                dx=r/4096.
                u=[(i+.5)*dx for i in range(4096)]
                w=1.5e-6*dx*math.fsum(x*slope(t,x) for x in u)
                a=t.fraction
                formula=.75e-6*t.inductance*(a*r*r+(1.-a)*t.knee**2*math.log1p((r/t.knee)**2))
                self.assertLess(abs(w/formula-1.),2.e-8)
                flux=dx*math.fsum(slope(t,x) for x in u)
                expected=t.inductance*(a*r+(1.-a)*t.knee*math.atan(r/t.knee))
                self.assertLess(abs(flux/expected-1.),1.e-8)
        for z in (1.,2.,3.,5.):
            with self.subTest(extra=z):
                for amp in (0.,60.,72.,200.):
                    self.assertAlmostEqual(slope(self.cases['series_'+str(int(z))],amp)
                                           -slope(self.cases['extreme'],amp),z)


if __name__=='__main__':unittest.main()
