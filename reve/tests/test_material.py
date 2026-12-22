import unittest
import ctypes as ct
import numpy as np

from .test_effort import record
from ..controller import condition as host
from ..controller.identify import Refusal
from ..lab import mesh_task as h
from ..lab.compile import build


class Portable(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        so,_=build('em_execute',['reve/lab/material_check.c'],c=True,shared=True)
        db=ct.CDLL(str(so)).em_execute
        db.argtypes=[ct.c_void_p]*5+[ct.c_size_t]+[ct.c_void_p]*3
        db.restype=ct.c_int
        cls.db=db

    def setUp(self):
        self.mode=np.array([3.,.8,.0002,0.,0.,0.,0.,0.,0.],'f4')
        self.layer=np.zeros(1,dtype=record('f'*22+'u'))
        self.layer['v0']=1.
        self.layer['v20']=.06;self.layer['v21']=1.
        self.layer['v22']=2
        for i in range(18):self.layer['v'+str(i+2)]=.005
        self.rng=np.random.Generator(np.random.PCG64DXSM(338115))

    def words(self,q):
        x=np.zeros(len(q),dtype=record('uuuffff'))
        x['v0']=np.arange(len(q));x['v1']=1;x['v2']=1;x['v3']=q
        return x

    def compute(self,x):
        s=np.zeros(1,dtype=record('uuuff'))
        a=np.zeros(19,'f4')
        cmd=np.zeros(len(x),'f4')
        why=np.zeros(len(x),'u4')
        states=np.full((len(x),18),np.nan,'f4')
        rc=self.db(self.mode.ctypes.data,self.layer.ctypes.data,x.ctypes.data,s.ctypes.data,
                  a.ctypes.data,len(x),cmd.ctypes.data,why.ctypes.data,states.ctypes.data)
        self.assertEqual(rc,0)
        return cmd,why,states

    def test_stops_on_repeated_minor_loops(self):
        q=np.interp(np.arange(1300),[0,300,460,550,920,1000,1299],[0,1,-.04,.12,-1.7,-.4,.1])
        x=self.words(q)
        cmd,why,column=self.compute(x)
        self.assertFalse(why.any())
        point=x['v3'].astype(float)
        z=host.columns(point,abs(point))
        np.testing.assert_allclose(z,column,atol=3.e-5)
        y=point+.005*z.sum(axis=1)
        expected=np.sign(point)*np.clip(np.sign(point)*y,.8*abs(point),abs(point)/.8)
        np.testing.assert_allclose(cmd,expected,atol=5.e-7)

    def test_both_signed_bounds_and_clipping(self):
        for kind in (1,2):
            self.layer['v22']=kind
            n=8000
            x=self.words(self.rng.uniform(-3.,3.,n))
            x['v4']=self.rng.uniform(-6000.,6000.,n)
            x['v5']=self.rng.uniform(-5.e6,5.e6,n)
            x['v6']=self.rng.uniform(-7.,7.,n)
            x['v3'][::5]=0.
            self.mode[7]=.00038
            self.mode[3:6]=[.4,.1,.03]
            for eta in (.7,.8,.9,1.):
                self.mode[1]=eta
                out,why,_=self.compute(x)
                self.assertFalse(why.any())
                self.assertFalse(out[::5].any())

    def test_no_renewal_after_fault(self):
        for i,value in [(0,4),(1,0),(2,0),(3,np.inf),(4,np.nan),(5,np.inf),(6,-np.inf)]:
            x=self.words(np.ones(40))
            x['v'+str(i)][30]=value
            cmd,why,_=self.compute(x)
            self.assertTrue(cmd[:30].all())
            self.assertTrue(why[30:].all())
            self.assertFalse(cmd[30:].any())
        for i in range(23):
            key='v'+str(i)
            old=self.layer[key].copy()
            self.layer[key]=np.nan if i<22 else 0
            self.assertTrue(np.all(self.compute(self.words([.4,.6]))[1]==4))
            self.layer[key]=old


class Host(unittest.TestCase):
    def ideal(self,eta=.8):
        u=h.t.program(1.,1)[:,0]
        a=np.zeros_like(u)
        hold=0.
        for i,t in enumerate(u):
            hold=min(t/eta,max(hold,t*eta))
            a[i]=hold
        return host.Sweep(np.arange(len(a))*host.PERIOD,u,u,a,np.full(len(u),.0002),
                       np.zeros_like(u),True,True,True)

    def test_scale_and_wiring_are_prerequisites(self):
        d=self.ideal()
        for changes in [dict(clear=False),dict(clock=d.clock[::-1]),dict(scale_checked=False),
                         dict(restrained=False),dict(movement=d.command),dict(age=d.age*3.)]:
            with self.assertRaises(Refusal):host.learn(h.replace(d,**changes),1.)
        answer=h.advise(h.replace(d,indicated=d.indicated*.5,feedback=d.feedback*.5),1.)
        self.assertFalse(answer.choice)
        self.assertTrue(answer.warning)

    def test_forward_bounds_and_validation_split(self):
        d=self.ideal()
        a=host.branch(d,1.)
        self.assertLess(abs(a.efficiency()-.8),.01)
        response=host.learn(d,1.)
        perturbed=d.indicated.copy()
        perturbed[len(perturbed)*2//3:]*=.8
        b=host.learn(h.replace(d,indicated=perturbed),1.)
        self.assertEqual(response.weights,b.weights)
        self.assertNotEqual(response.validation,b.validation)
        direct=h.advise(self.ideal(1.),1.)
        self.assertEqual(direct.choice,'preview')


class Integration(unittest.TestCase):
    def test_preslip_and_dahl_stress_integrals(self):
        from .test_balance import rows,EVIDENCE,json,manifest
        for stem in ('preslip','mesh_lab'):
            value=json.loads((EVIDENCE/(stem+'.json')).read_text())
            for k in ('inputs','outputs'):self.assertEqual(manifest(value[k]),value[k])
        path=rows('preslip-path')
        self.assertEqual(sum(int(t['n']) for t in path),1200)
        self.assertLess(max(float(t['mean']) for t in path),1.e-7)
        mot=rows('preslip-trajectory')
        self.assertEqual(len(mot),24)
        self.assertLess(max(float(t['per_bias']) for t in mot if t['steps']=='3'),8.e-5)
        self.assertLess(max(float(t['adaptive']) for t in mot),4.e-9)
        self.assertLess(max(float(t['closure_J']) for t in mot),2.e-10)

    def test_refusal_and_unavailable_response(self):
        from .test_balance import rows
        s=rows('mesh_lab-sweeps')
        u=rows('mesh_lab-trials')
        self.assertEqual((len(s),len(u)),(168,1664))
        declared={(x['spec'],x['index']):x for x in s}
        seen=set()
        for x in u:
            k=x['spec'],x['index']
            self.assertEqual(declared[k]['choice'],x['choice'])
            if x['selected']=='1':
                self.assertFalse(declared[k]['warning'])
                self.assertEqual(x['choice'],x['policy'])
                self.assertNotIn((k,x['condition']),seen)
                seen.add((k,x['condition']))
        self.assertEqual(len(seen),328)
        small=[q for q in u if q['condition']=='small' and q['selected']=='1']
        self.assertEqual(len(small),164)
        self.assertEqual(sum(float(q['total_pct'])>=100. for q in small),75)
        lost=[q for q in u if q['accepted']=='0' and q['selected']=='1']
        self.assertEqual(len(lost),4)
        self.assertTrue(all(t['first']=='8' and t['kind']=='original' for t in lost))
