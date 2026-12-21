from dataclasses import replace
import ctypes as ct
from pathlib import Path
import tempfile
import unittest
import numpy as np

from ..lab import short as d,short_cost as profile,couple as c,wire,slots as s,terminal as t
from ..lab import pulse_budget as b,thumb


class Accounting(unittest.TestCase):
    def test_schedule(self):
        for core,kind,mode in b.PATHS:
            for n in (8,16):
                result,slots=b.budget(core,kind,mode,False,n,'table')
                self.assertEqual([g['slot'] for g in slots],[0,1,2])
                clk=b.CLOCK[core]
                self.assertEqual(result['total'],sum(g['cost'] for g in slots))
                for g in slots:
                    self.assertGreaterEqual(g['finish'],g['prepared'])
                    self.assertGreater(g['finish'],g['available'])
                    self.assertGreaterEqual(g['idle'],0)
                    self.assertEqual(g['finish']+g['slack'],clk.ticks)
                    self.assertLess(g['stretched'],g['slack'])

    def test_falsification(self):
        self.assertFalse(b.budget('m4','direct',True,False,8,'table')[0]['screen'])
        self.assertFalse(b.budget('m7','early',False,True,12,'table')[0]['screen'])
        self.assertTrue(b.budget('m7','early',False,True,8,'table')[0]['screen'])
        self.assertFalse(b.budget('m7','early',False,True,8,'busy')[0]['screen'])
        with self.assertRaises(ValueError):b.budget('m4','early',True,False,8,'table')
        with self.assertRaises(ValueError):b.budget('m4','integrate',True,False,12,'table')

    def test_charge(self):
        values=[x for x in b.read('gather-chunks')]
        self.assertEqual(len(values),80)
        b.run()


class Prepared(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not all((c.OUT/'bin'/(name+'.so')).exists() for name in
                   ('short7','short7_advance','short','slots','wire','short_unit')):
            raise unittest.SkipTest('Build the prepared and original controllers first')
        cls.tool=ct.CDLL(str(c.OUT/'bin/short_unit.so'))
        cls.tool.replay_one.argtypes=[ct.c_void_p]*3
        cls.tool.replay_one.restype=ct.c_int
        cls.tool.verify_drop.restype=ct.c_float
        cls.tool.verify_drop.argtypes=[]
        cls.arm=staticmethod(d.connect(c.OUT/'bin/short7_advance.so'))
        cls.full=staticmethod(d.connect(c.OUT/'bin/short7.so'))
        cls.low=staticmethod(d.connect(c.OUT/'bin/short.so'))
        cls.stock=s.connect()
        cls.fn=wire.connect()
        cls.slow=s.rc.code_to_set('rapid1')
        cls.fast=s.fit.methods()['fast_full']
        cls.h=t.power('S','development',4038)
        cls.tap=t.capture('development',4038)

    def test_closed_form(self):
        maximum=self.tool.verify_drop()
        self.assertGreaterEqual(maximum,0.)
        self.assertLess(maximum,.0001)

    def test_faults(self):
        signals=self.tool
        with tempfile.TemporaryDirectory(dir=c.OUT) as root:
            path=Path(root)/'entry.dat'
            records=profile.capture(self.fn,self.arm,path,[d.Plan('early',0)],ids=(4039,))
            data=path.read_bytes()
            magic,n,s1,s2,s3,s4=thumb.HEADER.unpack_from(data)
            self.assertEqual(n,len(records));self.assertEqual(magic,0x414d3445)
            pointer=thumb.HEADER.size
            count=0
            for identity in records:
                p=data[pointer:pointer+s1]
                x=data[pointer+s1:pointer+s1+s2]
                y=data[pointer+s1+s2:pointer+s1+s2+s3]
                value=signals.replay_one(p,x,y)
                self.assertGreater(value,0,(identity,value))
                count+=value
                pointer+=s1+s2+2*s3+2*s4
            self.assertEqual(pointer,len(data));self.assertGreater(count,len(records)*2)

    def test_scale(self):
        plan=d.Plan('original',divider=1)
        for k in ('D50','GBM'):
            x=c.prepare(self.fn,'development',4041,c.Spec(motor=k,n=120))
            def run(fn):
                return s.run(fn,x,self.h,self.tap,self.fast,self.slow,samples=12)
            orig=run(self.stock)
            actual=run(self.low(plan))
            self.assertEqual(orig[0],actual[0])
            for idx in (1,2):
                for key in orig[idx]:np.testing.assert_array_equal(orig[idx][key],actual[idx][key])

    def test_phase(self):
        plan=d.Plan('early',0)
        for i,k in enumerate(c.DUTY):
            x=c.prepare(self.fn,'development',4050+i,c.Spec(motor=k,case='collision',n=1050))
            def run(fn,x):
                return s.run(fn(plan),x,self.h,self.tap,self.fast,self.slow,samples=plan.n)
            z,r,q=run(self.full,x)
            u,sig,v=run(self.arm,x)
            self.assertEqual((z['fault'],u['fault']),(0,0))
            self.assertGreater(u['conservation'],0.)
            self.assertLess(u['conservation'],1.e-10)
            # Quantized pulses can diverge. Check the mean torque difference
            # on the complete matched record and an abrupt precontact change.
            unit=x.b.amp*x.d.m.K
            self.assertLess(abs((r['torque']-sig['torque']).mean())/unit,.0002)
            self.assertLess(abs(q['preset']-v['preset']).max(),.006)
            a=replace(x,stream=x.stream.copy())
            a.stream['data'][x.b.warm+730:,0]^=16
            f,g,w=run(self.arm,a)
            np.testing.assert_array_equal(g['torque'][:730],sig['torque'][:730])
            np.testing.assert_array_equal(w['q'][:730],v['q'][:730])
