import binascii
import unittest
from revc import exchange as e
from revc.held import Mismatch


class ReportProtocol(unittest.TestCase):
    def test_crc_division(self):
        text=b'123456789'
        self.assertEqual(e.checksum(text,0xffff,e.BASIC),0x29b1)
        for poly in (e.BASIC,e.STRONG):
            for pos in range(256):
                c=0x6119
                for item in (3,45,pos,0xff,5,29):
                    c^=item<<8
                    for _ in range(8):
                        c=(((c<<1)^poly) if c&32768 else c<<1)&65535
                body=bytes([3,45,pos,0xff,5,29])
                self.assertEqual(c,e.checksum(body,0x6119,poly))
                if poly==e.BASIC:self.assertEqual(c,binascii.crc_hqx(body,0x6119))

    def test_sequence_and_session(self):
        for seq in (0,1,255,256,65535,65536,0xffffff,0x1000000,0xffffffff):
            word=e.packet(161,-270,seq,0x1234)
            self.assertEqual(e.decode(word,seq,0x1234),(161,-270,0))
            self.assertEqual(e.decode(word,seq,0x1235)[2],8)
            for bit in range(32):
                self.assertTrue(e.decode(word,seq^(1<<bit),0x1234)[2])
            for bit in range(64):
                self.assertTrue(e.decode(word^(1<<bit),seq,0x1234)[2]&8)
        # A restart with identical counter and context can accept old
        # data. Counters and polynomial arithmetic cannot identify resets.
        word=e.packet(1,-3,1,0xaa66)
        self.assertEqual(e.decode(word,1,0xaa66)[2],0)
        self.assertEqual(e.decode(word,1^(1<<24),0xaa67)[2],0)

    def test_range(self):
        for a in (-2048,-2047,2046,2047):
            for b in (-2048,-2047,2046,2047):
                expected=2 if min(a,b)==-2048 or max(a,b)==2047 else 0
                self.assertEqual(e.decode(e.packet(a,b,1,1),1,1),(a,b,expected))
        with self.assertRaises(Mismatch):e.packet(-2049,0,1,1)

    def test_known_escape(self):
        for poly in (e.BASIC,e.STRONG):
            original=e.packet(0,0,123,0x7fa1,poly)
            mask=e.undetected_example(poly)
            self.assertEqual(mask.bit_count(),6)
            self.assertEqual(e.decode(original^mask,123,0x7fa1,poly)[2],0)
            v=e.decode(original^0x88108,123,0x7fa1,poly)
            self.assertEqual(bool(v[2]),poly==e.STRONG)
        self.assertEqual(e.decode(e.packet(0,0,23,44)^0xc188000000000001,23,44),(1,0,0))

    def test_discrete_schedule(self):
        x=dict(mid=2496,acquisition=285,last=6120,tx_busy=1318,
               elapsed=504,slow=1418,busy=937,latest_busy=0,latest_slow=0,
               decode_busy=216,decode_slow=341,reduce_busy=938,reduce_slow=1519)
        r=e.timing(x,1680,True)
        self.assertEqual(r['arrival'],4504)
        self.assertEqual(r['main_left'],310)
        self.assertEqual(r['slow_left'],8000-3200-120-1519-341-1418-256)
        self.assertEqual(e.timing(x,1680,True,160)['slow_left'],r['slow_left']-160)
        late=e.timing(dict(x,tx_busy=2000),1680,True)
        self.assertLess(late['main_left'],0)
        self.assertGreater(late['arrival'],4504)

    def test_explicit_count_disambiguates_restart(self):
        for bits in (64,72):
            stored=e.packet(100,-200,1,0xaa66,e.STRONG,bits)
            bad=e.decode(stored,0x1000001,0xaa67,e.STRONG,bits)[2]
            self.assertEqual(bad,0 if bits==64 else 12)
            wrong=e.decode(stored,1,0xaa66,e.STRONG,bits)[2]
            self.assertEqual(wrong,0)
        x=e.packet(250,-490,0x01000000,123,bits=72)
        for k in range(72):
            self.assertTrue(e.decode(x^(1<<k),0x01000000,123,bits=72)[2]&8)
        for mask in (0x900800000000004005,0xc18800000000000100):
            self.assertEqual(mask.bit_count(),6)
            self.assertFalse(e.decode(x^mask,0x01000000,123,bits=72)[2])

    def test_receiver_capacity_and_late_word(self):
        from revc import burst as b
        for unit in (8,12):
            t=b.Timing(72,unit)
            full=t.once('rx',0,unit*4*b.BIT-8*b.RX)
            self.assertEqual(full['overflow'],5)
            self.assertEqual(t.once('rx',0,unit*4*b.BIT-8*b.RX-1)['overflow'],0)
            delay=t.once('rx',t.count-1,b.MHZ)
            self.assertEqual(delay['overflow'],0)
            self.assertEqual(delay['usable'],0)
            gap=t.once('tx',0,5*b.MHZ)
            self.assertGreater(gap['gap'],b.MHZ)
            self.assertFalse(gap['usable'])

    def test_transfer_cost_at_clock_boundaries(self):
        from revc import burst as b
        for row in b.table():
            q=b.Timing(row['bits'],row['unit'])
            for side,clk in (('tx',b.TX),('rx',b.RX)):
                limit=row[side.upper()+'_each_cycles']
                self.assertTrue(q.steady(side,limit*clk)['usable'])
                self.assertFalse(q.steady(side,(limit+1)*clk)['usable'])
