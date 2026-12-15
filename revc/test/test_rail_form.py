from revc import rail_form as rf
from revc.held import Mismatch
import random
import unittest


class FloatingReference(unittest.TestCase):
    def test_algebra(self):
        bits=random.Random(314)
        for rail in (4.,4.6,5.25):
            for _ in range(1000):
                sw=bits.uniform(-10.,125.)
                out=bits.uniform(-1.,6.5)+sw
                self.assertAlmostEqual((sw+rail)-out,rail-(out-sw),places=12)

    def test_known_deck(self):
        fixed='Vdch hrail sw 4.6\nBpullh hrail hpin I={ V(hrail,hpin)*0.1 }'
        self.assertEqual(rf.eliminate(fixed,4.6),
           'Vdch hrail sw 0\nBpullh hrail hpin I={ (4.6-V(hpin,sw))*0.1 }')
        self.assertRaises(Mismatch,rf.eliminate,fixed+'\nRextra hrail 0 5',4.6)
        self.assertRaises(Mismatch,rf.eliminate,fixed,5.25)
        self.assertRaises(Mismatch,rf.eliminate,fixed.replace('V(hrail,hpin)','V(hrail,sw)'),4.6)
        self.assertRaises(Mismatch,rf.eliminate,fixed+' + V(hrail)',4.6)
