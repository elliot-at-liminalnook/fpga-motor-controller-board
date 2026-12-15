import unittest
from revc import bus_time as bt,network_clock as nc
from revc.held import Mismatch


class Clock(unittest.TestCase):
    def test_pll_and_samples(self):
        rows=nc.clocks()
        self.assertFalse(any(x['integer_data'] for x in rows if x['source']=='earlier' and x['fast_Mbps']==5))
        self.assertEqual(nc.same_point(30,5),dict(nominal=(1,19,10),data=(1,3,2),sample='2/3'))
        self.assertEqual(nc.same_point(40,5)['sample'],'5/8')
        self.assertFalse(nc.same_point(30,4))
        self.assertTrue(nc.same_point(40,4))
        self.assertFalse(nc.same_point(84,5))
        for row in rows:
            if not row['match']:continue
            self.assertTrue(row['integer_nominal'] and row['integer_data'])

    def test_pt_boot_and_collision(self):
        result=nc.large()
        self.assertEqual(len(result['unassigned']),15)
        for role,pin in [('SPI0_SCK',19),('SPI0_CS0',16),('SPI0_PICO',37),('TIMG8_C1',12)]:
            with self.assertRaises(Mismatch):nc.large({**nc.PT,role:pin})
        self.assertFalse(any(r['count'] for r in nc.allocation() if not r['allow_uart_rx']))

    def test_stamp(self):
        self.assertEqual(nc.extend(1,65530,7),65537)
        self.assertEqual(nc.extend(65535,2**40+1,2),2**40-1)
        self.assertEqual(nc.rollover(),5000)
        for args in [(0,32768,32768),(1,65530,6),(65536,65535,1),
                     (65535,0,1),(0,0,0.1),(0,-1,1)]:
            with self.assertRaises(Mismatch):nc.extend(*args)
        # An unnoticed outage of a whole wrap is intrinsically invisible.
        self.assertEqual(nc.extend(1234,1234,0),1234)


class Frames(unittest.TestCase):
    def test_counts(self):
        self.assertEqual(bt.fixed(64,False),(29,550))
        self.assertEqual(bt.fixed(64,True),(48,550))
        self.assertEqual(bt.fixed(20,False)[1]-bt.fixed(16,False)[1],37)
        self.assertEqual(bt.measure(0x345,b'\xaa'*8),bt.Time(29,97))
        self.assertEqual(bt.measure(0,b''),bt.Time(31,33))
        self.assertEqual(bt.moteus(2),(24,20))
        self.assertEqual(bt.moteus(4),(32,32))
        self.assertEqual(bt.maximum(48)[0].ns(5),135400)
        self.assertEqual(bt.maximum(64)[0].ns(5),167600)
        self.assertEqual(bt.maximum(64,True)[0].ns(5),190600)

    def test_all_base_ids_and_one_byte(self):
        for esi in (0,1):
            self.assertEqual(max(bt.measure(i,b'',esi=esi).ns(5) for i in range(2048)),
                             bt.maximum(0,False,None,esi)[0].ns(5))
            for wide,i in [(False,0x78),(True,0x8001)]:
                values=[bt.measure(i,bytes([v]),wide,esi) for v in range(256)]
                bound=bt.maximum(1,wide,i,esi)[0]
                for rate in (2,4,5):
                    self.assertEqual(max(v.ns(rate) for v in values),bound.ns(rate))

    def test_corrupt_lengths(self):
        for i,payload,w in [(-1,b'',False),(2048,b'',False),(2**29,b'',True),(1,bytes(17),False),
                            (1,bytes(63),True),(1,bytearray(20),False)]:
            with self.assertRaises(Mismatch):bt.measure(i,payload,w)
        with self.assertRaises(Mismatch):bt.maximum(9)
        with self.assertRaises(Mismatch):bt.maximum(64)[0].ns(8)


class Edges(unittest.TestCase):
    def test_remote_versus_loop(self):
        from revc import bus_edge as b
        av,hgv=b.SAMPLES
        data=list(b.scan())
        self.assertEqual(len(data),38)
        for p in b.SAMPLES:
            for f,t in [(30,4),(40,6)]:
                x=b.recommended(data,p,f)
                self.assertLess(x['raw_echo_ns'],0)
                self.assertEqual(x['tdco'],t)
        self.assertAlmostEqual(b.model(hgv,30,4,4)['remote_margin_ns'],7.933333,places=5)
        self.assertLess(b.model(hgv,40,6,6)['remote_margin_ns'],0)
        self.assertGreater(b.model(hgv,40,5,6)['remote_margin_ns'],0)
        self.assertLess(b.model(av,30,4,3)['echo_margin_ns'],0)
        self.assertLess(b.model(av,30,4,4)['static60V_headroom_V'],0)
        with self.assertRaises(Mismatch):b.model(av,40,4,8)
