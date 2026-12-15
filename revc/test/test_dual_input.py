import struct
import unittest
import zlib
from revc import dual_input as d, messages
from revc.held import Mismatch


class PointStream(unittest.TestCase):
    def packet(self,site,f,point=15):
        t,e=d.case(site,f)
        stream=d.traffic(t,e)
        self.assertEqual(len(stream),68+44*108)
        m,p,s,a,b=d.PAIR.unpack_from(stream,68+point*108)
        self.assertEqual(a[16:24],b[16:24])
        self.assertNotEqual(a[4:12],b[4:12])
        self.assertEqual(struct.unpack_from('<Q',b,16)[0],d.BASE+1000*point)
        angle=messages.decode(a)
        slots=struct.unpack_from('<16B',b,28)
        personal=4*d.SLOT[site]
        self.assertEqual((angle.axis,angle.profile),(slots[personal],slots[personal+1]))
        value=struct.unpack_from('<h',b,30+personal)[0]
        return m,p,s,angle.data[2],value,zlib.crc32(b[:44])==int.from_bytes(b[44:],'little')

    def test_distinct_command(self):
        for site in ('P','arm','H6','H7'):
            m,p,s,t,a,good=self.packet(site,'ok')
            self.assertEqual((m,p,s,good),(300,900,0,True))
            self.assertGreater(t,0)
            self.assertGreater(a,0)
            self.assertEqual(self.packet(site,'main_sign')[3:5],(-t,a))
            self.assertEqual(self.packet(site,'second_sign')[3:5],(t,-a))
            self.assertEqual(self.packet(site,'common_sign')[3:5],(-t,-a))
            self.assertFalse(self.packet(site,'crc')[-1])
            self.assertTrue(self.packet(site,'crc',16)[-1])

    def test_rollover_and_loss(self):
        self.assertLess(d.BASE+5000,2**32)
        self.assertGreater(d.BASE+6000,2**32)
        self.assertEqual(self.packet('arm','miss_permit')[:2],(300,2**32-1))
        self.assertEqual(self.packet('arm','miss_motion')[:2],(2**32-1,900))
        self.assertEqual(self.packet('arm','miss_motion',16)[:2],(300,900))
        self.assertEqual(self.packet('arm','motion_stops',16)[:2],(2**32-1,900))

    def test_integrity(self):
        t,f=d.case()
        b=d.traffic(t,f)
        with self.assertRaises(Mismatch):messages.decode(d.alter(b[80:128],10))
        self.assertEqual([d.shape(k) for k in (0,2,5,8,14,20,26,32,35,38,43)],
                         [0.,0.,.5,1.,1.,0.,-1.,-1.,-.5,0.,0.])
