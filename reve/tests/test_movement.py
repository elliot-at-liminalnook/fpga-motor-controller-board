import unittest
import ctypes as ct
import numpy as np
from ..lab import movement as m
from ..lab.compile import build


class Monitor(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        lib,_=build('roll_test',['reve/lab/roll_test.c'],c=True,shared=True)
        f=ct.CDLL(str(lib)).roll_run
        f.argtypes=[ct.c_void_p,ct.POINTER(m.Mode),ct.c_uint,*([ct.c_void_p]*3)]
        f.restype=ct.c_uint
        cls.f=f

    def full(self,x,law):
        n=len(x)
        status=np.zeros(n,'u4');a=np.zeros(n,'f4');b=np.zeros(n,'f4')
        last=self.f(x.ctypes.data,ct.byref(law),n,status.ctypes.data,a.ctypes.data,b.ctypes.data)
        self.assertEqual(last,int(status[-1]))
        cut=np.flatnonzero(status)
        if len(cut):self.assertTrue(np.all(status[cut[0]:]==last))
        return status,a,b

    def initial(self,n):
        x=np.zeros(n,dtype=np.dtype([('step','u4'),('counts','u4'),('sign','i4'),
                                         ('speed','f4'),('read','f4')],align=True))
        x['step']=np.arange(n)
        x['sign']=1
        return x

    def test_leaky_displacement_latches(self):
        x=self.initial(1000)
        policy=m.Mode(.128,.0004,.0001,0)
        x['read']=2.7
        for s in (-1,1):
            x['speed']=s*.002
            status,u,v=self.full(x,policy)
            self.assertEqual(status[-1],8)
            dt=(.002-.0004-.0001*2.7)
            self.assertEqual(np.argmax(status),4+int(np.floor(.128/dt)))
            self.assertTrue(np.all((u if s==-1 else v)==0.))
            x['speed']=s*.00064
            status,u,v=self.full(x,policy)
            self.assertFalse(np.any(status))
            self.assertTrue(np.all(u+v==0.))

    def test_wrap_and_alternate_signed_wiring(self):
        n=15000
        law=m.Mode(.05,.00025,0.,0)
        x=self.initial(n)
        theta=(np.arange(n)**2/1.e4)*.18
        for p in [1,-1]:
            x['counts']=np.rint(p*theta).astype(int)%3200
            x['sign']=p
            x['speed']=np.diff(theta,prepend=theta[0])*np.pi*30./3200
            out=self.full(x,law)
            self.assertFalse(np.any(out[0]))
        x['sign']=1
        status,*_=self.full(x,law)
        self.assertEqual(status[-1],8)

    def test_timing_and_telemetry_faults(self):
        for key,value,expected in [('step',3,1),('counts',3200,2),('counts',10,4),
                     ('sign',0,2),('speed',np.inf,2),('read',np.nan,2)]:
            x=self.initial(24)
            x[key][12]=value
            code=self.full(x,m.Mode(.1,.0004,.0001,1))[0]
            self.assertEqual(code[12],expected)
            self.assertFalse(code[:12].any())

    def test_reference_max_interval_sum(self):
        x=self.initial(2000)
        stream=np.random.Generator(np.random.PCG64DXSM(99201))
        x['speed']=stream.uniform(-.001,.003,len(x))
        x['read']=stream.uniform(-3.,3.,len(x))
        p=m.Mode(.2,.0004,.0001,0)
        status,u,v=self.full(x,p)
        i=np.argmax(status)
        self.assertGreater(i,4)
        # Sum every prefix in double precision, then subtract the
        # smallest prior prefix. This avoids the recursive implementation.
        for q,k in [(u,1),(v,-1)]:
            d=k*x['speed'].astype(float)-p.offset-p.load*abs(x['read'].astype(float))
            d[:4]=0.
            z=np.cumsum(d)
            expected=z-np.minimum.accumulate(z)
            self.assertLess(np.max(abs(expected[:i]-q[:i])),5.e-6)
            if k==1:self.assertEqual(i,np.argmax(expected>p.boundary))


class Replays(unittest.TestCase):
    def test_balance_path_overlay_is_recorded(self):
        from .test_balance import EVIDENCE,json
        import hashlib
        # A counter freeze applies to the balance task as well as
        # the current loop. Check the generated overlay against the
        # artifact used for the archived replay.
        body=(m.ROOT/'reve/lab/upright.hpp').read_text().replace(
            '"pendulum.hpp"','"../../lab/pendulum.hpp"').replace(
            'current.counts=enc-initial;',
            'if(!contactless::probe || !contactless::probe->stuck(k*10))\n'
            '                current.counts=enc-initial;')
        for sample in ('selection','confirmation'):
            table=json.loads((EVIDENCE/f'wheel_check_{sample}.json').read_text())
            stamp=table['results']['build']['sources']['upright.hpp']
            self.assertEqual(hashlib.sha256(body.encode()).hexdigest(),stamp)

    def test_scoring_includes_unexposed_early_stops_and_shared_losses(self):
        from .test_balance import rows, EVIDENCE, manifest, json
        for phase in ('selection','confirmation'):
            name='wheel_check_'+phase
            results=json.loads((EVIDENCE/(name+'.json')).read_text())
            for k in ('inputs','outputs'):self.assertEqual(results[k],manifest(results[k]))
            self.assertEqual(results['results']['proposal'],'r1_140_150_0')
        vals=rows('wheel_check_confirmation-cases')
        self.assertEqual(len(vals),416)
        still=[v for v in vals if v['scenario']=='locked']
        self.assertEqual(len(still),32)
        self.assertEqual(sum(int(v['early']) for v in still),28)
        selected=[v for v in vals if v['fault']=='both']
        self.assertEqual(len(selected),216)
        for row in selected:
            danger=int(row['angle_tick'])
            issue=int(row['stop'])
            self.assertGreater(danger,int(row['onset']))
            if row['scenario']=='shared':
                self.assertEqual(issue,-1)
                self.assertGreater(int(row['remaining']),0)
            elif int(row['early']):
                self.assertEqual(row['scenario'],'hot')
                self.assertLessEqual(issue,int(row['onset']))
                self.assertEqual(row['uncaught'],'1')
            else:
                self.assertGreater(issue,int(row['onset']))
                self.assertLess(issue,danger)
                self.assertEqual(int(row['remaining']),0)
