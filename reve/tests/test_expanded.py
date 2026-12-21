import ctypes as ct
import unittest
import numpy as np

from ..lab import expanded as e
from ..lab.records import OUT


class Data(ct.Structure):
    _fields_=[('x',ct.c_uint16*75),('a',ct.c_uint),('n',ct.c_uint),('enable',ct.c_uint)]


class Image(ct.Structure):
    _fields_=[('third',ct.c_int32*4096),('data',Data)]


class Expanded(unittest.TestCase):
    def test_gap_cannot_be_cancelled(self):
        for n in range(1,26):
            for k in range(1,n+1):
                self.assertGreater(k*e.INVALID-(n-k)*65535,25*65535)
                self.assertLess(k*e.INVALID+(n-k)*65535,2**31)
        self.assertLess(128*65535,2**24)

    def test_replay(self):
        path=OUT/'bin/expanded.so'
        if not path.exists():self.skipTest('run reve.lab.expanded first')
        library=ct.CDLL(str(path))
        f=library.entry
        f.argtypes=[ct.c_void_p]*4;f.restype=None
        _,lookup=e.samples()
        image=Image()
        np.ctypeslib.as_array(image.third)[:]=lookup[2]
        data=image.data
        data.a=0;data.enable=1
        raw=np.ctypeslib.as_array(data.x).reshape(3,25)
        def run():
            sticky=ct.c_uint(0)
            total=(ct.c_int32*4)()
            f(lookup.ctypes.data,ct.byref(image),ct.byref(sticky),ct.byref(total))
            self.assertEqual(sticky.value,total[3])
            return tuple(total)
        for n in (1,5,12,25):
            data.n=n
            raw[:]=16
            good=run()
            self.assertEqual(good,(*(n*lookup[:,16]),0))
            for j in range(3):
                for k in range(n):
                    for invalid in (0,1,2,4094,4095,4096,65535,32784):
                        raw[j,k]=invalid
                        self.assertEqual(run()[-1],1)
                    raw[j,k]=16
            self.assertEqual(good,run())
        data.a=2**32-1
        self.assertEqual(run()[-1],1)
        data.a=1
        self.assertEqual(run()[-1],1)
        data.n=0
        self.assertEqual(run()[-1],1)
        data.n=4;data.enable=0
        self.assertEqual(run()[-1],1)
