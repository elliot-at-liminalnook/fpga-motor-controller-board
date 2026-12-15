"""Cross-check the native timing implementation and per-frame winding integrals."""
import math
import cmath
import unittest
import numpy as np

from revc import pulse_carry as s
from revc.held import Mismatch


def integrate(p, initial, phi, pulses):
    """Independent switched phase solution with continuous rotation.

    Accumulate the rotating current at Gauss points, with no use of
    external voltage area or frame averaging identities.
    """
    x, weights = np.polynomial.legendre.leggauss(6)
    field = np.exp(1j*(phi-np.arange(3)*math.tau/3.))
    y = ((initial+p.emf/p.z)*field).real
    t0 = 0.
    integral = 0.j
    for j, widths in enumerate(pulses):
        # Each high command covers equal pieces at both ends of its period.
        half = widths/(6.*1400)
        edges = sorted(set([*(j/3.+half), *((j+1)/3.-half), (j+1)/3.]))
        for t1 in edges:
            mid = .5*(t0+t1)
            on = np.minimum(mid-j/3., (j+1)/3.-mid) < half
            target = p.v*(on-np.mean(on))/p.axis.Rs
            for a, w in zip(x, weights, strict=True):
                t = mid+.5*(t1-t0)*a
                axis = field*cmath.exp(1j*p.step*t)
                i = target+(y-target)*math.exp(-p.a*(t-t0))-(p.emf/p.z*axis).real
                integral += np.vdot(axis, i)*w*(t1-t0)/3.
            y = target+(y-target)*math.exp(-p.a*(t1-t0))
            t0 = t1
    final = field*cmath.exp(1j*p.step)
    return integral, 2./3.*np.vdot(final, y)-p.emf/p.z


class Quantization(unittest.TestCase):
    def test_physical_pulses(self):
        data = np.array([[[331, 716, 807],[332,715,806],[331,716,807]],
                         [[112,1288,350],[113,1287,351],[112,1288,350]]])
        checked = set()
        for d,p,k,deg in s.points():
            if p.speed < 0 and k == -1:
                phi = .48
                init = .215-1.2j
                mid = np.exp(1j*(phi+(np.arange(2)+.5)*p.step))[:,None]*s.sw.wc.PHASES
                avg,state,_ = s.records(p, mid, data, init)
                for j in range(2):
                    a,b = integrate(p, init, phi+j*p.step, data[j])
                    self.assertLess(abs(avg[j]-a), 1.e-8)
                    self.assertLess(abs(state[j+1]-b), 1.e-8)
                    init = b
                checked.add(d.job)
        self.assertEqual(checked, {'P','H'})

    def test_three_equal_pulses_match_repeated_area(self):
        d,p,k,deg = next(t for t in s.points() if t[1].speed == 12.)
        mid,_ = s.stimulus(d,p,k,deg,n=31)
        arr = 740+np.arange(93).reshape(31,3)
        pulses = np.repeat(arr[:,None],3,axis=1)
        _,_,volts = s.records(p, mid, pulses, 0.)
        other = s.sw.volt_integral(mid, 1.-arr/1400., s.sw.schedule(d), p.step, p.v)
        np.testing.assert_allclose(volts, other, atol=1.e-12)

    def test_short_known_pattern(self):
        x = np.array([[700*4096+1024]*3]*8)
        expected = np.array([700,701,700,700]*2)
        seq = np.broadcast_to(expected[:,None,None], (8,3,3))
        self.assertEqual(s.audit(x, seq, 1), .5)
        with self.assertRaisesRegex(Mismatch, 'Lost timer remainder'):
            s.audit(x, np.full_like(seq,700), 1)

    def test_counts_must_remain_symmetric_and_within_bounds(self):
        x = np.array([[700*4096]*3])
        for samples, reason in [([701,700,699], 'Asymmetric'),([701,698,701], 'Asymmetric'),
                                ([1289,1289,1289],'bounds'),([111,111,111],'bounds')]:
            seq = np.broadcast_to(np.array(samples)[None,:,None], (1,3,3))
            with self.assertRaisesRegex(Mismatch,reason):
                s.audit(x,seq,3)
        for r in (s.MINIMUM*s.UNIT-1,s.MAXIMUM*s.UNIT+1):
            with self.assertRaises(Mismatch):
                s.package([np.full((1,3),r)])

    def test_compiled_remainders_and_stale_pulse(self):
        x = np.array([[700*4096+1024,600*4096,300*4096+2047]]*256)
        with s.execute([x, x]) as (data, meta):
            self.assertIn('8192 remainder cases', meta['result'])
            np.testing.assert_array_equal(data[:512],data[512:])
            s.audit(x,data[:256],1)
            s.audit(x,data[256:512],3)
            np.testing.assert_array_equal(data[:8,0,0],[700,701,700,700]*2)
            # An unchanged word cannot establish freshness. Its next change can.
            self.assertEqual(data[257,1,0], data[256,1,0])
            self.assertNotEqual(data[258,1,0], data[257,1,0])
            data[258,1,0] = data[257,1,0]
            with self.assertRaises(Mismatch):
                s.audit(x,data[256:512],3)
