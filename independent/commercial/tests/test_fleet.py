import unittest
from independent.commercial.studies.fleet import frames, fleet
class Fleet(unittest.TestCase):
    def test_hand_counted_frame(self):
        # 8-byte FD, 11-bit id, no stuffing: 17+12 nominal, 1+4+64+4+17+6+1=97 data bits
        self.assertEqual(frames.bits(8,extended=False,stuff='min'),(29,97))
        self.assertAlmostEqual(frames.time_us(8,extended=False,stuff='min'),29+97/5,9)
        # classic 11-bit 8-byte: 44+64 = 108 bits, +3 gap = 111
        self.assertEqual(frames.bits(8,extended=False,fd=False,stuff='min')[0],111)
    def test_classic_worst_case_is_the_published_135(self):
        # Davis et al. 2007: 135 bit times for 8 bytes, 11-bit id, including the gap
        self.assertEqual(frames.bits(8,extended=False,fd=False)[0],135)
    def test_vendor_encoder_runs(self):
        p=frames.moteus_payloads()
        self.assertLess(p['int16']['command'],p['float32']['command'])
        self.assertLessEqual(p['float32']['command'],64)
    def test_capacity_boundary(self):
        k=dict(cmd=48,rep=48,turn_us=30.); n=fleet.capacity(1000.,**k)
        self.assertLessEqual(fleet.cycle(n,**k),1000.); self.assertGreater(fleet.cycle(n+1,**k),1000.)
    def test_skew(self): self.assertAlmostEqual(fleet.tip_error_mm(100,4,.4),.16)
if __name__=='__main__': unittest.main()
