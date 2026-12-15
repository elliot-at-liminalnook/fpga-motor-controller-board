import unittest
from revc import buyer_rates as rates
from revc import population as pop
from revc.held import Mismatch


class FixedRate(unittest.TestCase):
    def test_gear_changes_current_and_power_separately(self):
        lead=rates.line('H',8,'local_bus')
        self.assertAlmostEqual(lead,.001+.1*.00339*(1.+60*.00393),places=6)
        def sample(hz,gear=8):
            return rates.stationary('H',gear,'x1','fan_12v',10,hz,40.,lead)
        original=sample(15000)
        self.assertAlmostEqual(original['input_peak_W'],671.4+5400.*lead)
        self.assertAlmostEqual(original['capacity_W'],625.)
        self.assertFalse(original['both'])
        self.assertFalse(sample(20000)['static_fit'])
        self.assertTrue(sample(17000)['both'])
        alternative=sample(15000,12)
        self.assertAlmostEqual(alternative['input_peak_W'],460.8+93.6+2400.*lead)
        self.assertTrue(alternative['both'])
        with self.assertRaises(Mismatch):
            sample(16667)

    def test_coupled_pulse_reproduces_prior_baseline(self):
        from revc.gate_result import read
        ref=read('junction-refine')
        row=next(x for x in ref if x['coupled']=='True' and x['euler']=='True' and x['duty_path_R']==.042)
        case=rates.stationary('H',8,'x1','fan_12v',8,15000,40.,0.)
        result=rates.pulse(case)
        self.assertEqual(result['delivered_A'],row['delivered_A'])
        self.assertEqual(result['ceiling_first_ms'],row['ceiling_first_ms'])
        self.assertGreaterEqual(result['max_junction_C'],result['end_hot_C'])
        self.assertFalse(result['both_plus_boost'])

    def test_unsupported_architecture_or_group(self):
        for invalid in [dict(axes=12),dict(cells=6),dict(gear=9),dict(name='bad')]:
            with self.assertRaises(Mismatch):
                pop.System(**invalid)
        with self.assertRaises(Mismatch):
            pop.Architecture('local_star',pop.PER,'spi')
        self.assertEqual(pop.System('buy',cells=10).rate('H'),17000)
        self.assertEqual(pop.System('buy',cells=10,gear=12).rate('H'),15000)
        self.assertEqual(pop.System('heavy-only').rate('arm'),15000)
        self.assertEqual(pop.System('heavy-only').rate('H'),60000)
