"""Hand cases for the alternate feedback divider and return polarity."""
import unittest
from divider_choice import predicted


class DividerChoice(unittest.TestCase):
    def test_voltage(self):
        # 500 mV / 10.0 kΩ = 50 µA. Top drop 2.78 V.
        self.assertAlmostEqual(predicted(55.6,10.,0.,0.,0),3280.)
        # A 1 mV difference across the two ground contacts adds
        # 5.56 mV, plus 20 mV from the regulator ground itself.
        self.assertAlmostEqual(predicted(55.6,10.,20.,19.,0),3305.56)
        self.assertAlmostEqual(predicted(56.2,10.2,0.,0.,0),3254.9019607843)
        self.assertAlmostEqual(predicted(56.2,10.2,20.,19.,0),3280.4117647059)

    def test_extremes(self):
        # kΩ × µA = mV. 100 K TCR plus the initial 0.1% is 0.35%.
        v=predicted(55.6,10.,0.,0.,1)
        self.assertAlmostEqual(v,510*(1+55.7946/9.965)+.070*55.7946)
        self.assertLess(predicted(56.2,10.2,0.,0.,-1),3200.)
        self.assertGreater(predicted(56.2,10.2,0.,0.,-1),3199.)


if __name__=='__main__':
    unittest.main()
