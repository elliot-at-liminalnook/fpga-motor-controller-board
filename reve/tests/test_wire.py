import unittest
import csv
import numpy as np

from ..lab import wire as w


class Wire(unittest.TestCase):
    def test_manufacturer(self):
        self.assertEqual(w.encode('AMT14',np.array([8619])).tolist(),[[0xab,0x61]])
        np.testing.assert_array_equal(w.crc_reference(np.array([[0x31,0x32,0x33]],np.uint8)),
                                      np.array([0xc0]))
        self.assertEqual(w.encode('AS',np.array([0,1,0x3fff])).tolist(),
                         [[0,0],[0x80,1],[0x3f,0xff]])
        with self.assertRaises(ValueError):
            w.encode('OA',np.array([4096]))

    def test_crc_independent(self):
        if not (w.OUT/'bin/wire.so').exists():self.skipTest('Build wire test first')
        fn=w.connect()
        t=np.arange(65536,dtype=int)
        code=t%4096
        temp=(t*89+1)%65536
        r=w.receive(fn,'OA_CRC',w.encode('OA_CRC',code,temp))
        self.assertFalse(r.status.any())
        np.testing.assert_array_equal(r.turn,code*16)
        np.testing.assert_array_equal(r.temp,temp)
        for n in ('AS','AMT14','AMT12','OA','OA_CRC'):
            self.assertIn(w.verify(fn,n),(4096,16384))

    def test_time(self):
        q={r['format']:r for r in w.timing()}
        self.assertLess(q['OA_CRC']['two_in_50us'],0)
        self.assertGreater(q['OA']['two_in_50us'],0)
        self.assertAlmostEqual(q['AMT14']['single_us'],18.)
        self.assertLess(q['AS_10']['half_clock_less_51ns'],0.)
        self.assertGreater(q['AS']['half_clock_less_51ns'],40.)

    def test_coverage(self):
        with (w.EVIDENCE/'wire-damage.csv').open() as f:
            got={(r['format'],int(r['bits'])):r for r in csv.DictReader(f)}
        self.assertEqual(len(got),20)
        for name in w.FORMAT:
            self.assertEqual(got[name,1]['no_code_error'],'0')
        for distance in (2,3):
            self.assertEqual(got['OA_CRC',distance]['no_code_error'],'0')
        self.assertEqual(got['OA',2]['changed_angle'],'56')
        self.assertEqual(got['AS',2]['changed_angle'],'105')
