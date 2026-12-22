import unittest
import numpy as np

from ..lab import fresh as f


class Fresh(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.call=f.connect(f.library()[0])

    def test_reject_transport(self):
        disk=np.zeros(65,dtype=int)
        for trap,at in [(0,8),(1,29),(2,31)]:
            self.assertEqual(f.onset(self.call,'core',disk,disk,fault=at,trap=trap),(at,4))

    def test_wait_for_old_optical_data(self):
        q=np.full(87,8)
        for reader,at in [('core',9),('poll',6)]:
            disk=np.zeros(87,dtype=int)
            disk[at:]=-2
            disk[at+2:]=-3
            loc,reason=f.onset(self.call,reader,q,disk)
            self.assertEqual(reason,1)
            self.assertEqual(loc,max(at+(f.policy(reader)[2]-1)*3,
                       (at+2+f.policy(reader)[1]+2)//3*3))

    def test_same_sample_different_reads(self):
        t=np.arange(144)
        a=(t//3*4)&65535
        self.assertEqual(f.onset(self.call,'core',a,t),(-1,0))
        self.assertEqual(f.onset(self.call,'light',a,t),(3,4))
        self.assertEqual(f.onset(self.call,'light',(t//3%2)*16,t),(15,2))
        self.assertEqual(f.onset(self.call,'light',(t//3%3)*16,t),(-1,0))

    def test_repeated_frozen_pose_cannot_be_authenticated(self):
        q=np.zeros(65560)
        self.assertEqual(f.onset(self.call,'light',q,q),(-1,0))
