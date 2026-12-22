import unittest
import ctypes as ct
import numpy as np

from ..lab.compile import build

A32={'f':'f4','u':'u4'}
def record(fmt):
    return np.dtype([('v'+str(i),A32[x]) for i,x in enumerate(fmt)],align=True)


class Outer(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        exe,_=build('ej_current',['reve/lab/effort_check.c'],c=True,shared=True)
        f=ct.CDLL(str(exe)).propose
        f.argtypes=[ct.c_void_p]*4+[ct.c_size_t,ct.c_void_p]
        f.restype=ct.c_int
        cls.f=f

    def setUp(self):
        self.m=np.array([31.5,.90,.004,.15,.028,.1,1.4,.00036,.0000009],'f4')
        self.rng=np.random.Generator(np.random.PCG64DXSM(8234001))

    def run_at(self,mode,words,state=None):
        if state is None:state=np.zeros(1,record('uuuff'))
        out=np.full(len(words),np.nan,'f4')
        issue=np.zeros(len(words),'u4')
        rc=self.f(mode.ctypes.data,state.ctypes.data,words.ctypes.data,out.ctypes.data,len(words),
                issue.ctypes.data)
        self.assertEqual(rc,0)
        return state,out,issue

    def examples(self,n):
        u=np.zeros(n,record('uuuffff'))
        u['v0']=np.arange(n)
        u['v1']=1;u['v2']=1
        u['v3']=self.rng.uniform(-31.5,31.5,n)
        u['v4']=self.rng.uniform(-10000.,10000.,n)
        u['v5']=self.rng.uniform(-1.e7,1.e7,n)
        u['v6']=self.rng.uniform(-90.,90.,n)
        u['v3'][::7]=0.
        return u

    def test_grant_is_checked_even_on_fast_segments(self):
        w=self.examples(32768)
        for eta in (.7,.8,.9,1.):
            self.m[1]=eta
            s,out,code=self.run_at(self.m,w)
            self.assertFalse(np.any(code))
            self.assertEqual(int(s['v0'][0]),len(w))
            v=w['v3'].astype(float)
            self.assertTrue(np.all(out*v>=0.))
            self.assertFalse(np.any(out[::7]))
            self.assertTrue(np.all(abs(out)*eta<=abs(v)+3.e-6))
            self.assertTrue(np.all(abs(out)>=abs(v)*eta-3.e-6))

    def test_zero_and_steady_direction_latch(self):
        for ix,val in enumerate([105,0,2,np.inf,np.nan,-np.inf,100.]):
            w=self.examples(100)
            w['v'+str(ix)][20]=val
            state,out,code=self.run_at(self.m,w)
            self.assertFalse(np.any(code[:20]))
            self.assertTrue(code[20] and np.all(code[20:]==code[20]))
            self.assertFalse(np.any(out[20:]))
            self.assertFalse(np.any(self.run_at(self.m,self.examples(15),state)[1]))

    def test_reject_broken_profile_and_invalid_integrator(self):
        for ix in range(len(self.m)):
            mode=self.m.copy();mode[ix]=np.nan
            self.assertTrue(np.all(self.run_at(mode,self.examples(3))[2]==4))
        s=np.zeros(1,record('uuuff'));s['v3']=np.nan
        self.assertTrue(np.all(self.run_at(self.m,self.examples(3),s)[2]==32))
