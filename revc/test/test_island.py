from math import sqrt,inf
from unittest import TestCase
from revc.held import Mismatch
from revc.island import Island,final_voltage,required,envelope
from revc.coast_spice import compare


class Shutdown(TestCase):
    def test_charge_and_energy(self):
        c=.00047
        self.assertAlmostEqual(final_voltage(38.,0.,c,.1),sqrt(38**2+.2/c))
        u=final_voltage(38.,14.,c,.1)
        self.assertAlmostEqual(.5*c*(u*u-38**2),.1+14.*c*(u-38.))
        self.assertEqual(final_voltage(38.,14.,c,0.),38.)
        with self.assertRaises(Mismatch):
            final_voltage(38.,14.,0.,1.)

    def test_independent_storage_solution(self):
        # Direct inverse when delay and ESR are zero.
        c=required(38.,14.,46.,72.,.1,0.,0.)
        self.assertAlmostEqual(c,.2/((46.-14.)**2-(38.-14.)**2),places=12)
        self.assertEqual(envelope(38.,39.,.001,72.,.1,0.,0.),inf)
        self.assertEqual(envelope(38.,14.,.001,72.,.1,.001,0.),inf)
        self.assertEqual(required(38.,14.,46.,72.,.1,0.,.2),inf)
        self.assertEqual(required(38.,38.,46.,72.,.1,0.,0.),inf)

    def test_extra_inductance_costs_headroom(self):
        for a in (Island(),Island('arm',8),Island('P',10)):
            self.assertEqual(a.estimate()['screen'],'above budget')
        self.assertGreater(Island(added_uH=20.).estimate()['needed_effective_uF'],1100.)
        self.assertEqual(Island(override_uF=680.).estimate()['screen'],'inside ideal screen')
        self.assertEqual(Island(ratio=4.).estimate()['screen'],'speed or shutdown unsupported')

    def test_solvers_must_detect_disagreement(self):
        ok=dict(peak_terminal_V=45.,peak_dc_A=64.,kcl_A=1e-10,final_cap_V=44.)
        def delta(**changes):
            return compare('seed','linear',100.,2.,45.,ok,dict(ok,**changes))
        self.assertEqual(delta()['voltage'],'agree on rail')
        self.assertEqual(delta(peak_terminal_V=46.)['voltage'],'solver disagreement')
        self.assertEqual(delta(peak_dc_A=60.)['current'],'peak disagreement')
        with self.assertRaises(Mismatch):
            delta(kcl_A=.001)
