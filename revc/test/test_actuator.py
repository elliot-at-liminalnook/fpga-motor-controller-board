"""The comparison must keep job, winding, gearbox and physical units distinct."""
import math
import unittest
from dataclasses import replace
from revc.actuator import Axis,screen,hand_checks
from revc.catalog_motor import catalog
from revc.held import Mismatch


class Actuator(unittest.TestCase):
    def test_analytic(self):
        hand_checks()
        a=Axis('H',series=0.)
        b=replace(a,turns=1.5)
        self.assertAlmostEqual(b.vbus(40.,12.),a.vbus(60.,12.)*1.5)
        self.assertAlmostEqual(a.R/a.L,b.R/b.L)
        self.assertAlmostEqual(a.power(60.,12.)['winding'],b.power(40.,12.)['winding'])
        self.assertAlmostEqual(b.amps(34.56),40.)
        self.assertAlmostEqual(a.amps(34.56),60.)
        self.assertAlmostEqual(a.vbus(0.,12.),a.line_back_emf(12.)/a.util)
        self.assertEqual(b.limit_speed(50.,1.),0.)
        self.assertTrue(math.isinf(b.rise(10.,40.,12.)))

    def test_reflected_inertia_and_motoring_efficiency(self):
        m=Axis('H',reduction=1.5,rotor_J=.0003125)
        self.assertAlmostEqual(m.inertia,.18+.0003125*144)
        # 18 Nm external inertial torque crosses the 90% gearbox. Rotor before it.
        self.assertAlmostEqual(m.accel_current(),(18/10.8+.0003125*1200)/.08)
        b=Axis('H',reduction=1.5,mechanical_eff=.60)
        self.assertAlmostEqual(b.target('peak'),60.)
        with self.assertRaises(Mismatch):
            Axis('H',rotor_J=.01)

    def test_operating_conditions(self):
        a=screen('H',1.5,1.,8)
        b=screen('H',1.,1.5,8)
        self.assertLess(a['nominal_min_dc_V'],23.2)
        self.assertGreater(a['worst_min_dc_V'],23.2)
        self.assertEqual(a['ideal_bus_and_current'],'outside')
        self.assertEqual(b['ideal_bus_and_current'],'candidate')
        self.assertAlmostEqual(a['nominal_peak_A'],b['nominal_peak_A'])
        self.assertLess(b['peak_winding_W'],a['peak_winding_W']/2.)
        self.assertEqual(screen('H',1.,1.,12)['ideal_bus_and_current'],'outside')
        # Pure voltage margin cannot restore lost torque constant at a fixed 60 A limit.
        for g in (1.,1.25,1.5):
            a=Axis('H',reduction=g,corner='high_drop')
            x=a.rise(23.2,a.target('peak'),12.,256)
            y=a.rise(23.2,a.target('peak'),12.,2048)
            self.assertLess(abs(x-y),5e-9)

    def test_read_catalog_carefully(self):
        ri='RI100-KV105'
        self.assertEqual(catalog(ri,12,.9,24)['mechanical_result'],'above rated speed')
        self.assertEqual(catalog(ri,12,.9,48)['mechanical_result'],'inside separate catalog values')
        self.assertEqual(catalog(ri,12,.8,48)['mechanical_result'],'below torque')
        for name in ('RI85-PH-KV85','RI115-PH-KV40'):
            self.assertGreater(catalog(name,10,.9,48)['electrical_time_ratio'],1000)
            self.assertEqual(catalog(name,12,.9,24)['mechanical_result'],'speed unknown')
        with self.assertRaises(Mismatch):
            catalog('AK10-9-V3.0-KV60',9,.9,48)
        self.assertAlmostEqual(catalog('AK10-9-V3.0-KV60',1,1.,48)['backdrive_per_fine_step'],27.777778)
