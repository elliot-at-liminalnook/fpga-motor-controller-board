import struct
import unittest
import zlib
from revc import batches,intention as m,intent_budget as b,transport
from revc.held import Mismatch


class Permission(unittest.TestCase):
    def test_structure(self):
        cfg=m.Bound()
        due=4294968000
        packet=m.encode(cfg,8,due,(-5,0,9830,-9830))
        self.assertEqual(len(packet),48)
        self.assertEqual(packet[:4],b'\x26\x06\x01\x04')
        self.assertEqual(packet[12:16],b'\x08\0\0\0')
        self.assertEqual(int.from_bytes(packet[16:24],'little'),due)
        self.assertEqual(packet[28:32],b'\x15\x01\xfb\xff')
        self.assertEqual(zlib.crc32(packet[:-4]),struct.unpack('<I',packet[-4:])[0])
        with self.assertRaises(Mismatch):m.messages.decode(packet)
        with self.assertRaises(Mismatch):m.encode(cfg,1,due,(0,))

    def test_rounding(self):
        for d in range(2*13107+1):
            self.assertEqual((d*52429)>>20,d//20)
        self.assertEqual(m.interpolate(0,1),(0,)*10+(1,)*10)
        self.assertEqual(m.interpolate(0,-1),(0,)*10+(-1,)*10)
        for start,end in ((-13107,13107),(30,30),(221,-411),(-2,-39)):
            x=m.interpolate(start,end)
            for i,v in enumerate(x):
                self.assertLessEqual(abs(20*(v-start)-i*(end-start)),10)
                self.assertLessEqual(min(start,end),v)
                self.assertLessEqual(v,max(start,end))

    def test_packet_population(self):
        cases=list(m.cases())
        self.assertEqual(len(cases),1798)
        self.assertEqual(sum(x.legal for x in cases),1230)
        self.assertEqual({len(x.native()) for x in cases},{160})
        seen={x.wire for x in cases if x.name=='bit_flip'}
        self.assertEqual(len(seen),384)
        first=cases[0]
        self.assertLess(first.now,2**32)
        self.assertGreater(first.due,2**32)

    def test_compiler_control(self):
        self.assertEqual(batches.program(0),batches.SAMPLE.read_text())
        self.assertIn('unroll_count(13)',batches.program(13))
        self.assertEqual(batches.program(13).count('volatile'),1)
        with self.assertRaises(Mismatch):batches.program(0x8000)


class Windows(unittest.TestCase):
    def test_slots(self):
        w=b.Work(548,554,382,1131,62,2912,224)
        s=transport.STRESS[2]
        self.assertEqual(b.choose(w)['min_margin'],101)
        row=b.exercise(w,s,96,False)
        self.assertEqual((row['slot1'],row['slot2']),(215,167))
        self.assertGreaterEqual(row['service_margin_ns'],0)
        self.assertTrue(row['fits'])
        self.assertFalse(b.exercise(w,s,96,True)['fits'])
        self.assertTrue(b.exercise(w,s,128,False)['fits'])
        self.assertFalse(b.exercise(w,s,192,False)['fits'])
        self.assertFalse(b.exercise(w,s,96,False,6.)['fits'])
        self.assertLess(b.layout(w,4.,96,(1000,1500))['decoder'],0)
        self.assertLess(b.layout(w,4.,96,(1300,1800))['rise_hold'],0)
        self.assertLess(b.layout(w,4.,96,(950,2100))['fall_hold'],0)
        self.assertEqual(b.finish(5000,100,50),158000)
        self.assertGreater(b.finish(5000,1,0),transport.MS)
