import cmath
import math
import unittest
from revc.held import Mismatch
from revc.stiffness import frontend,kernel1235,planetary


class OutputSignals(unittest.TestCase):
    def test_mechanical(self):
        items=list(planetary())
        self.assertEqual(len(items),7)
        valid=[r for r in items if r['job']=='H' and r['torque_screen']=='within']
        self.assertEqual([r['frame'] for r in valid],['PLE080'])
        h=valid[0]
        self.assertAlmostEqual(h['rotation_flex_max_arcmin'],4.8)
        self.assertAlmostEqual(h['input_reflected_fraction_high'],.654/10000*64/.2)
        # Worst independent rounding is one half tick at each shaft.
        degrees=(360/8/4096+360/65536)/2
        self.assertAlmostEqual(h['quant_torque_high_Nm'],degrees*60*10,places=6)
        for r in items:
            self.assertGreater(r['K_for_peak_Nm_rad'],r['K_for_one_step_Nm_rad'])

    def test_bridge_filter(self):
        for rate in (4800,7200):
            impulse=kernel1235(rate)
            self.assertAlmostEqual(sum(impulse),1.)
            for hz in (50,200,1100,4000,7200,14400,18000):
                # Independent quotient of sines for a boxcar magnitude.
                def box(n,fs):
                    w=math.pi*hz/fs
                    return abs(math.sin(n*w)/math.sin(w)/n) if abs(math.sin(w))>1.e-10 else 1.
                target=box(64,921600)**5*box(14400/rate,14400)
                got=sum(v*cmath.exp(-2j*math.pi*hz*i/921600.) for i,v in enumerate(impulse))
                self.assertAlmostEqual(abs(got),target,places=12)
        with self.assertRaises(Mismatch):kernel1235(6000)

    def test_sensor_signal(self):
        observed=list(frontend())
        for row in observed:
            if row['adc']=='ADS131M02' and row['excitation_V']==5.:
                self.assertLess(row['absolute_headroom_V'],-1.)
            else:
                self.assertGreater(min(row['absolute_headroom_V'],row['differential_headroom_mV']),0.)
            self.assertGreater(row['zero_hysteresis_mNm'],row['step_mNm'])
        self.assertAlmostEqual(observed[-1]['noise_mNm_rms'],.37*50/5000*1.e3)
        self.assertAlmostEqual(observed[-1]['digital_delay_us'],379/2/921600*1e6,places=5)
