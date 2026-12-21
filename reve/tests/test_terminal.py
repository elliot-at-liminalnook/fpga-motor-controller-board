import json
from dataclasses import replace
import unittest
import subprocess as sp
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np

from ..lab import terminal as t,couple as c,wire,transitions as checks
from ..lab.compile import CXX,FP,WARN
from ..lab.records import EVIDENCE,ROOT


class TerminalNumerics(unittest.TestCase):
    def test_area_and_carriers(self):
        with TemporaryDirectory() as folder:
            exe=Path(folder)/'carrier'
            sp.run([CXX,'-std=c++20','-O3',*WARN,*FP,ROOT/checks.PROGRAM,'-o',exe,'-lm'],
                    check=True,timeout=90)
            values=list(map(float,sp.check_output([exe],text=True,timeout=30).split()))
        self.assertLess(values[0],1.e-12)
        self.assertLess(values[1],1.e-7)
        self.assertLess(values[2],1.e-16)
        self.assertLess(values[4],.00005)
        self.assertLess(values[5],.0001)

    def test_price_attributes(self):
        checks.prices(False,False)
        s=json.loads((EVIDENCE/'edge-stock.json').read_text())
        self.assertEqual(s['j3501']['componentSpecificationEn'],'SOT-23-6')
        self.assertEqual(s['j3601']['componentSpecificationEn'],'SOT-23-5')


class TerminalFeedback(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not all((c.OUT/f'bin/{name}.so').exists() for name in ('terminal','wire','orient')):
            raise unittest.SkipTest('Run transitions and orient_check first')
        cls.lib=t.connect()
        cls.fn=wire.connect()
        cls.follower=t.o.connect()
        cls.control=t.oc.guided()

    def trial(self,key='D50',i=771,n=240):
        return c.prepare(self.fn,'development',i,c.Spec(motor=key,case='reverse',n=n))

    def test_no_lag(self):
        # Extra subdivision at carrier boundaries in the terminal solver.
        h=replace(t.power('G'),delay=0.,gap=0.,ramp=0.,refinement=4)
        cfg=c.Policy(field=7,refine=4)
        for i in range(772,775):
            x=self.trial(i=i)
            before,baseline,_=t.emf.simulate(self.follower,x,self.control,cfg)
            end,v,d=t.run(self.lib,x,h,policy=cfg)
            self.assertEqual(end['fault'],0.)
            self.assertAlmostEqual(before['peak'],end['peak'],places=7)
            for k in ('q','u','peak','torque'):
                np.testing.assert_allclose(baseline[k],v[k],rtol=0.,atol=5.e-8)
            for k in ('avg_a','read_q','width_a','width_b','width_c'):
                np.testing.assert_array_equal(baseline[k],v[k])
            np.testing.assert_allclose(d['actual'],d['observed'],rtol=0.,atol=1.e-15)

    def test_one_code_can_branch_the_future(self):
        x=self.trial(i=774)
        h=replace(t.power('G'),delay=0.,gap=0.,ramp=0.)
        _,a,_=t.emf.simulate(self.follower,x,self.control)
        _,b,_=t.run(self.lib,x,h)
        self.assertLess(max(abs(a['q'][:120]-b['q'][:120])),6.e-7)
        self.assertEqual(np.flatnonzero(a['read_q']!=b['read_q'])[0],130)
        self.assertGreater(max(abs(a['q']-b['q'])),.01)

    def test_causal_triangle(self):
        for i in (812,813,817):
            x=self.trial('D50',i)
            h=t.power('S','development',i)
            cfg=t.Method(3,True,2.)
            z,v,log=t.run(self.lib,x,h,cfg,t.capture('development',i))
            self.assertFalse(z['fault'])
            m=c.learn.winding(x.b.motor)
            self.assertEqual(m.Lq,m.Ld)
            # Sum six captured rectangular pulses, shifted separately for
            # each measured edge. No controller weights used for replay.
            p=log['observed'].reshape(-1,3)
            moment=.5*(log['rise']+log['fall']).reshape(-1,3)/22400.-.5
            i=np.arange(3,x.b.n)
            ids=3*i[:,None]-np.arange(2,8)
            n=np.arange(2,8)[None,:,None]
            kernels=1.-abs((n-.5-moment[ids])/3.-x.b.age-.5)
            voltage=(np.sum(kernels*p[ids],axis=1)/c.s.T)*x.b.voltage
            abc=np.stack([v['avg_'+j] for j in 'abc'],axis=1)
            voltage-=.5*(m.R+x.b.contact_R)*(abc[i]+abc[i-1])
            voltage-=m.Lq/c.s.T*(abc[i]-abc[i-1])
            transform=(2./3)*np.exp(2j*np.pi*x.d.m.phase_sign*np.arange(3)/3.)
            error=voltage@transform-(log['est_x'][i]+1j*log['est_y'][i])
            self.assertLess(max(abs(error)),1.2e-5)

    def test_cannot_command_on_missing_capture(self):
        x=self.trial()
        off=34
        for d in (t.Capture(lost=off*9+1),t.Capture(stuck=off*9+8)):
            for sensor in (t.Method(0,True),t.Method(2),t.Method(3),t.Method(5,True)):
                result,v,log=t.run(self.lib,x,t.power('G'),sensor,d)
                self.assertEqual(result['fault'],2048.)
                self.assertEqual(result['at'],off)
                self.assertFalse(v['accepted'][off:].any())
                self.assertTrue(v['accepted'][:off].all())
                # The faulty carrier took place before the refusal.
                self.assertGreater(log['events'][off],0.)
            result,v,_=t.run(self.lib,x,t.power('G'),t.Method(4),d)
            self.assertEqual(result['fault'],0.)

    def test_guard_and_rail(self):
        x=self.trial('BW',237)
        for mode in range(6):
            cmd=c.request(x.b)
            cmd[52:,1]=1.
            r,v,d=t.run(self.lib,x,t.power('S'),t.Method(mode),cmd=cmd)
            self.assertEqual((r['fault'],r['at']),(16.,52.))
            sent=d['sent'][:52]
            self.assertGreaterEqual(sent.min(),112.)
            self.assertLessEqual(sent.max(),1288.)
            self.assertFalse(v['accepted'][52:].any())
