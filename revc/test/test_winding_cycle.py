"""Check rotating ripple through different voltage and current calculations."""
from dataclasses import replace
import math
import unittest
import numpy as np
from revc import winding_cycle as wc
from revc.held import Mismatch


class Rotating(unittest.TestCase):
    def setUp(self):
        self.axis=wc.ac.Axis('H',reduction=1.5,series=.005,util=.84)
        self.pt=wc.Point(self.axis,37.8,15000,40.,12.)

    def test_sinusoidal_projection(self):
        # Integrate the voltage fundamental of each pulse analytically.
        # The phase-neutral mean cancels in the projection. This approach
        # never propagates a winding state or sums its switching history.
        for speed in (0.,12.,-12.,24.):
            p=replace(self.pt,speed=speed)
            n=729
            center=np.exp(1j*math.tau*np.arange(n)/n)
            ph=center[:,None]*wc.PHASES
            d=p.centered(center)
            fundamental=2.*p.v*np.mean(d*np.sinc(d*p.step/math.tau)*ph.conj())
            expected=(fundamental-p.emf)/p.z
            measured=wc.evaluate(p,n)
            self.assertAlmostEqual(expected.real,measured['iq_A'],places=8)
            self.assertAlmostEqual(-expected.imag,measured['id_A'],places=8)

    def test_existing_frozen_case(self):
        for i in (0.,20.,40.):
            old=wc.bp.Operating('H',12,37.8,i,0.,lead=.003,hz=15000)
            t=wc.Point(old.axis(),37.8,15000,i,0.)
            supply,_,extra=wc.bp.periodic(old,2880)
            result=wc.evaluate(t,2919)
            self.assertAlmostEqual(supply.mean()*37.8,result['ideal_hub_W'],places=6)
            self.assertLess(abs(extra.mean()*t.axis.R/t.axis.Rs-result['ripple_winding_W']),1.e-6)

    def test_history(self):
        n=729
        _,_,values=wc.winding(self.pt,n)
        index=np.arange(n)[::41]
        past=wc.history(self.pt,math.tau*index/n)
        self.assertLess(np.max(abs(past-values[index])),.001)
        self.assertLess(np.max(abs(values.sum(axis=1))),1.e-9)

    def test_ideal_sign_error(self):
        point=replace(self.pt,amps=.05)
        x=wc.evaluate(point)
        self.assertGreater(x['iq_A'],.02)
        self.assertLess(x['iq_A']+.001*x['center_error_mA'],0.)
        self.assertLess(x['iq_A']+.001*x['trough_error_mA'],0.)
        y=wc.evaluate(replace(point,hz=60000))
        self.assertGreater(y['iq_A']+.001*y['pair_error_mA'],0.)

    def test_power_and_regeneration(self):
        f=wc.evaluate(self.pt)
        b=wc.evaluate(replace(self.pt,speed=-12.))
        self.assertGreater(f['ideal_hub_W'],0.)
        self.assertLess(b['ideal_hub_W'],0.)
        for d in (f,b):
            self.assertLess(abs(d['balance_W']),2.e-6)
            self.assertGreaterEqual(d['phase_upper_A']+1.e-9,d['phase_A'])
            self.assertGreater(d['copper_W'],d['ripple_winding_W'])

    def test_speed_counterexample(self):
        p=wc.Point(wc.ac.Axis('H',series=.005,util=.84),42.,15000,60.,24.,.55)
        a=wc.evaluate(p,3645)
        b=wc.evaluate(p,10935,6)
        self.assertGreater(b['phase_A'],73.)
        self.assertLess(abs(a['phase_A']-b['phase_A']),.01)
        self.assertLess(wc.evaluate(replace(p,speed=12.))['phase_upper_A'],72.)
        self.assertLess(wc.evaluate(replace(p,hz=60000))['phase_upper_A'],64.)

    def test_limits(self):
        self.assertEqual(wc.row(replace(self.pt,v=15.),'control','peak')['status'],'voltage')
        with self.assertRaises(Mismatch):wc.evaluate(replace(self.pt,v=15.))
        with self.assertRaises(Mismatch):wc.winding(self.pt,720)
        with self.assertRaises(Mismatch):replace(self.pt,factor=0.)
