import ctypes as ct
import csv
import json
import unittest
import numpy as np
from ..lab.records import EVIDENCE,manifest
from ..lab.compile import build


class Reflex(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        fn=ct.CDLL(str(build('reflex-probe',['reve/lab/reflex_probe.c'],c=True,shared=True)[0])).scenario
        array=np.ctypeslib.ndpointer(dtype=np.int32,flags=('C_CONTIGUOUS','ALIGNED'))
        fn.argtypes=[ct.c_uint,array,array]
        fn.restype=ct.c_int
        cls.fn=fn

    def run_case(self,x):
        data=np.ascontiguousarray(x,dtype=np.int32)
        out=np.empty((len(data),4),np.int32)
        self.assertEqual(data.shape[1],7)
        self.assertEqual(self.fn(len(data),data,out),0)
        return out

    def test_directions_endpoints_and_truncation(self):
        rng=np.random.default_rng(91)
        choices=np.vstack(([[60000000,30000000],[1,-1],[5,9],[-54999999,19999999]],
                          rng.integers(-30000000,30000001,(1000,2))))
        for mode in range(5):
            for a,b in choices:
                out=self.run_case([(0,mode,a,b,0,1,0)]+[(i,mode,-a,-b,1,1,0) for i in range(1,12)]
                        +[(12,mode,a,b,0,1,0)])
                self.assertEqual(tuple(out[0]),(a,b,0,0))
                for i in range(1,11):
                    k=(-10,10,0,5,10-i)[mode]
                    self.assertEqual(tuple(out[i]),(int(a*k/10),int(b*k/10),0,i))
                self.assertTrue(np.array_equal(out[11:],[[0,0,8,0],[0,0,8,0]]))

    def test_veto_priority_no_reentry(self):
        for col,value,reason in [(0,0,1),(0,2,1),(0,-1,1),(1,1,32),(1,5,32),(2,60000001,2),
                                (3,-30000001,2),(4,2,4),(5,0,4),(6,1,16)]:
            actions=[[i,0,31,-42,1,1,0] for i in range(8)]
            actions[1][col]=value
            out=self.run_case(actions)
            self.assertTrue(np.all(out[1:]==[0,0,reason,0]))

    def test_renewed_agreement(self):
        commands=[[i,1,10+i,-2,int(i%3!=1),1,0] for i in range(8)]
        self.assertEqual(list(self.run_case(commands)[:,0]),[0,11,11,11,14,14,14,17])

    def test_preserve_counterexamples(self):
        for name,count in [('reaction',51),('react_hold',81)]:
            receipt=json.loads((EVIDENCE/(name+'.json')).read_text())
            self.assertEqual(receipt['outputs'],manifest(receipt['outputs']))
            self.assertEqual(receipt['inputs'],manifest(receipt['inputs']))
            with (EVIDENCE/(name+'-cases.csv')).open() as f:
                cases=list(csv.DictReader(f))
            self.assertEqual(len(cases),count)
            for x in cases:
                if int(x['trip'])>=0:self.assertEqual(int(x['trip'])+2,int(x['cut']))
                if x['case']=='fast_24':self.assertEqual(x['reason'],'128')
                if x['case']=='air_shared_fake_2790_1':
                    self.assertEqual(int(x['trip'])-int(x['reported']),10)
                    self.assertEqual(float(x['peak_N']),0)
                if x['change'] in ('delay25','unknown','worse'):
                    self.assertEqual(float(x['peak_N']),0)
                    self.assertGreater(int(x['trip']),0)
                if x['case']=='slow_36':
                    self.assertEqual(x['trip'],'-1')
                    self.assertEqual(float(x['peak_N'])>8.5,x['mode']!='full')
