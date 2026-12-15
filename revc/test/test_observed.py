import unittest
from revc import capped as c,observed as o
from revc.held import Mismatch


class CorrectionTests(unittest.TestCase):
    def test_history_maximum(self):
        self.assertEqual([c.maximum(n) for n in (0,8,16)],[0,14,28])
        # Independently enumerate the worst legal occupancy of a window
        # that intersects three epochs, allowing different commands.
        def slots(n):
            filled=[0,0]
            acc=8
            for _ in range(16):
                acc+=n
                filled.append(int(acc>=16))
                acc%=16
            return filled+[0,0]
        for n in (1,5,8,9):
            plans=[slots(t) for t in range(n+1)]
            observed=max(sum((a+b+d)[k:k+32]) for a in plans for b in plans for d in plans for k in range(20))
            self.assertEqual(c.maximum(n),observed)
        with self.assertRaises(Mismatch):c.maximum(17)

    def test_rate_uncertainty(self):
        self.assertTrue(c.estimate(8)['fits'])
        self.assertFalse(c.estimate(8,rate=200)['fits'])
        self.assertFalse(c.estimate(16,rate=0)['fits'])
        self.assertTrue(c.estimate(16,rate=0,fine=False)['fits'])
        self.assertFalse(c.estimate(4)['fits'])
        self.assertTrue(c.monitor()['fits'])
        self.assertFalse(c.monitor(6.)['fits'])

    def test_width_and_center(self):
        # Use exactly 1,400 in all fields. Width = 1390 * 3875/8400,
        # center sum = 2810 * 3875/8400. Only low bits are relevant.
        bits=sum(1400<<k for k in (56,68,80))
        packet={f'w{k}':(bits>>(k*16))&65535 for k in range(8)}
        packet['observed_span']=32*3875
        row=dict(frame=20,pulse_seq=20,pulse_status=63)
        for k in range(3):row.update({f'rise{k}':328,f'fall{k}':969})
        def flags(**kwargs):return o.check_capture(packet,{**row,**kwargs})[0]
        self.assertEqual(flags(),0)
        self.assertEqual(flags(pulse_status=47),64)
        self.assertEqual(flags(pulse_seq=19),64)
        self.assertEqual(flags(fall1=328),128)
        self.assertEqual(flags(rise2=348,fall2=989),8192)
        self.assertEqual(flags(rise1=326),0)
        self.assertEqual(flags(rise1=325),512)
        self.assertEqual(flags(rise2=348,fall2=994),8192|1024)
