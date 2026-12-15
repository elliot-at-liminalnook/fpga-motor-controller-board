import math
import unittest
from revc import encoder_link as e
from revc.held import Mismatch


class TestLinkMargins(unittest.TestCase):
    def test_limits(self):
        self.assertEqual(e.Path(168,32,1).properties()['status'],'clock out of range')
        x=e.Path(168,128,.2).properties()
        self.assertAlmostEqual(x['transfer_us'],48/1.3125,places=5)
        self.assertLess(x['ready_slack_us'],0.)
        y=e.Path(168,64,1).properties()
        self.assertAlmostEqual(y['next_rise_setup_ns'],1000./2.625-248.,places=5)
        self.assertLess(y['next_fall_setup_ns'],0.)
        self.assertEqual(y['status'],'timing candidate')
        z=e.Path(168,64,1.01).properties()
        self.assertEqual(z['status'],'delay compensation required')
        self.assertEqual(e.Path(160,32,.2).properties()['status'],'late signal')
        for args in [(120,32,1),(168,16,.2),(160,32,-1)]:
            self.assertRaises(Mismatch,e.Path(*args).properties)

    def test_two_position_inputs(self):
        y=e.accuracy(*e.HEADS[0],0.,10.)
        self.assertEqual(y['lag_deg'],0.)
        self.assertAlmostEqual(y['reference_half_step_deg'],180./4096.)
        y=e.accuracy(*e.HEADS[0],50.,10.)
        self.assertAlmostEqual(y['lag_deg'],math.degrees(.004))
        self.assertLess(y['room_at_256'],0.)
        self.assertEqual(e.accuracy(*e.HEADS[-1],100.,0.)['within_rate'],0)
        self.assertEqual(e.accuracy(*e.HEADS[0],100.,0.)['within_rate'],1)
        self.assertEqual(e.accuracy(*e.HEADS[2],100.,0.)['within_rate'],'')

    def test_opposed_budgets(self):
        values=[dict(samples=6,max_checked=313.,max_current=1060.,margin_64=1152.)]
        self.assertEqual(e.deadline(values,6,64)['conservative_clocks'],1152)
        self.assertRaises(Mismatch,e.deadline,values,7,64)
        values[0]['margin_64']=1000.
        self.assertRaises(Mismatch,e.deadline,values,6,64)
