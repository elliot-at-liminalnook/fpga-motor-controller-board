import math
import unittest
from revc import shortlist as a
from revc.held import Mismatch


def trace(base=2.,amplitude=.25,gain=1.,offset=0.,shift=0.,distortion=0.):
    return [(base+amplitude*math.sin(math.pi*(k//10)/20),
             base+offset+gain*amplitude*math.sin(math.pi*(k+.5)/200+shift)
             +distortion*math.cos(math.pi*(k+.5)/100)) for k in range(1600)]


class MatchedStudy(unittest.TestCase):
    def test_recovers_both_signs(self):
        for sign in (-1,1):
            r,_=a.recover(trace(2*sign,.25*sign),2*sign,.25*sign)
            self.assertAlmostEqual(r['gain'],1.)
            self.assertAlmostEqual(r['tracking_error_pct'],0.)
            r,_=a.recover(trace(2*sign,.25*sign,shift=-math.pi/2),2*sign,.25*sign)
            self.assertAlmostEqual(r['angle_deg'],-90.)
            self.assertAlmostEqual(r['tracking_error_pct'],100*math.sqrt(2))

    def test_drift_and_harmonics(self):
        r,_=a.recover(trace(offset=.03,distortion=.04),2.,.25)
        self.assertAlmostEqual(r['rms_Nm'],math.sqrt(.03**2+.04**2/2))
        self.assertAlmostEqual(r['residual_Nm'],.04/math.sqrt(2))
        self.assertAlmostEqual(r['tone_error_pct'],0.)
        r,_=a.recover(trace(gain=0.),2.,.25)
        self.assertAlmostEqual(r['tracking_error_pct'],100.)

    def test_mismatched_command(self):
        with self.assertRaises(Mismatch):a.recover(trace()[:-1],2.,.25)
        with self.assertRaises(Mismatch):a.recover(trace(),-2.,-.25)
        with self.assertRaises(Mismatch):a.unpack(['A 0 1 0 0 0 0 0 0 0 0 0'])
        with self.assertRaises(Mismatch):a.unpack(['A 0 0 0 0 0 0 0 0 0 0 0']*2)

    def test_non_monotone_orders(self):
        rows=[dict(axes=k,robots=n,spare_per_motor_USD=10 if n in (11,13) else -1)
              for k in (24,48) for n in range(1,101)]
        got=a.thresholds(rows)
        self.assertEqual((got[0]['first'],got[0]['last'],got[0]['winning_orders']),(11,13,2))
        self.assertEqual(next(x['first'] for x in got if x['custom_extra_per_motor_USD']==15),'')
        with self.assertRaises(Mismatch):a.thresholds(rows[:-1])
