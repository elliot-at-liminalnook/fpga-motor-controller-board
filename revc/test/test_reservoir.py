import math
import tempfile
from pathlib import Path
import unittest

import numpy as np

from revc import can_model as cm, link_filter as lf, bus_pulses as bp, pricing as pr
from revc import reservoir as r, sharing as sh
from revc.held import Mismatch


class Storage(unittest.TestCase):
    def test_invalid_prices_and_tier_selection(self):
        part=r.CANS['ZS'].part
        self.assertEqual(pr.tier(part,49),(10,2.684))
        self.assertEqual(pr.tier(part,50),(50,2.152))
        for m,n in [(part,-1),(part,0),(part,1.5),('unknown',12),(r.CANS['ZL'].part,800)]:
            with self.assertRaises(Mismatch):
                pr.unit(m,n)
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/'input.csv'
            for body in ('P,1,2,https://P','P,1,0,http://P','P,1,1,https://Q',
                         'P,1,1,https://P\nP,1,1,https://P','P,,1,https://P'):
                path.write_text('part,USD_1,USD_50,source\n'+body+'\n')
                with self.assertRaises(Mismatch):
                    pr.prices(path)

    def test_energy_and_ripple_are_distinct(self):
        part=r.CANS['FS']
        base=r.choice('H',8,8,13.8,27.4,part,'initial')
        self.assertEqual((base['energy_count'],base['ripple_count'],base['installed']),(1,5,5))
        alt=r.choice('H',8,8,13.8,27.4,part,'missing')
        self.assertEqual(alt['remaining'],alt['installed']-1)
        self.assertGreater(alt['installed'],base['installed'])
        self.assertAlmostEqual(alt['capacity_uF'],alt['remaining']*640.)
        self.assertAlmostEqual(r.fraction(3.,5.,4.),7/16)
        self.assertEqual(r.fraction(3.,5.,2.),0.)
        self.assertEqual(r.fraction(3.,5.,6.),1.)
        with self.assertRaises(Mismatch):
            r.screen(part,r.SCENES['missing'],1,r.island.Island('H',8,8),13.8,27.4)


class Spectrum(unittest.TestCase):
    point=bp.Operating('H',8,23.2,30.,12.)

    def test_harmonic_bounds_contain_time_solution(self):
        c=lf.Network(10.,1.,600.,3.,1.)
        x,y=lf.transient(self.point,c,n=12)
        a,b=[lf.Spectrum(self.point,n=12,last=k).evaluate(c) for k in (32,256)]
        for low,high,value in [('bank_A','bank_upper_A',x),('feed_ac_A','feed_ac_upper_A',y)]:
            self.assertLess(a[low],b[low])
            self.assertGreater(a[high],b[high])
            self.assertLessEqual(b[low],value)
            self.assertGreaterEqual(b[high],value)
        with self.assertRaises(Mismatch):
            lf.Spectrum(self.point,n=12,last=1).evaluate(c)

    def test_unequal_paths_with_and_without_tail(self):
        spec=lf.Spectrum(self.point,n=36,last=512)
        def trial(name,stop):
            # Collapse the resolved and omitted energy at different cutoffs.
            return sh.paths(r.CANS['ZS'],5,sh.MODES[name],sh.WIRES['branch'],
                spec.f[:stop],spec.density[:stop],spec.energy-spec.density[:stop].sum())
        for name in sh.MODES:
            a,b=trial(name,64),trial(name,512)
            self.assertLessEqual(a['hot_A'],b['hot_A']+1.e-9)
            self.assertGreaterEqual(a['hot_bound_A'],b['hot_bound_A']-1.e-9)
            self.assertLessEqual(b['hot_A'],b['hot_bound_A'])
        self.assertEqual(trial('matched',512)['weighted_hidden'],0)
        x=trial('half resistance',512)
        self.assertGreater(x['first_A'],3.5)
        self.assertLess(x['bank_bound_A'],5.*3.15)
        self.assertEqual(x['weighted_hidden'],1)

    def test_separate_bands(self):
        self.assertAlmostEqual(sh.equivalent(np.array([6.e4,12.e4]),np.array([.81,4.]),r.CANS['ZS']),5.)
        with self.assertRaises(Mismatch):
            sh.equivalent(np.array([20000.]),np.ones(1),r.CANS['ZS'])

    def test_two_pwm_timers_by_direct_integration(self):
        # Integrate the exact piecewise-constant waveform using both sets
        # of transitions. Distinct from the frequency-domain calculation.
        i,d=bp.command(self.point,360)
        for row in sh.carriers():
            if row['volts']!=23.2:break
            phase=row['carrier_degrees']/360.
            p=np.column_stack((d*.5,1.-d*.5))
            t=np.sort(np.column_stack((np.zeros(len(i)),p,(p+phase)%1.,np.ones(len(i)))))
            x=.5*(t[:,1:]+t[:,:-1])
            def wave(shift):
                high=abs((x[:,:,None]-shift+.5)%1.-.5)<.5*d[:,None,:]
                return np.sum(high*i[:,None,:],axis=2)
            y=wave(0.)+wave(phase)
            w=np.diff(t)
            tot=math.sqrt(float(np.mean((w*y*y).sum(axis=1)-(w*y).sum(axis=1)**2)))
            self.assertLessEqual(row['aligned_low_A']-1.e-6,tot)
            self.assertGreaterEqual(row['aligned_high_A']+1.e-6,tot)

    def test_two_terminal_independent_solution(self):
        f=np.array([100.,60000.,1.e6])
        w=2j*math.pi*f
        z=.01+w*2.e-9+1./(w*1.e-4)
        rlc='R1 1 4 .01\nC2 4 3 .0001\nL1 3 2 2e-9'
        np.testing.assert_allclose(cm.terminal(rlc)(f),z,atol=1.e-9)
        with self.assertRaises(Mismatch):
            cm.terminal('X 1 2 1')
        a=z/(z+100.)
        b=1.-a
        sample='# Hz S RI R 50\n'+'\n'.join(
            ' '.join(str(x) for x in (p,s.real,s.imag,t.real,t.imag,t.real,t.imag,s.real,s.imag))
            for p,s,t in zip(f,a,b))
        ref,converted,interp=cm.series(sample)
        np.testing.assert_allclose(converted,z)
        np.testing.assert_allclose(interp(ref),z)
        for bad in [99.,1.e6+1.]:
            with self.assertRaises(Mismatch):
                interp([bad])
        with self.assertRaises(Mismatch):
            cm.series(sample.replace('R 50','R 75'))
