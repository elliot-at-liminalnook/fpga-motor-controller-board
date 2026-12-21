import unittest
from dataclasses import replace
import numpy as np

from ..lab import return_path as r,inverse as inv,forecast_check as fc,forecast as t,couple as c,emf


class Scalar(unittest.TestCase):
    def test_voltage_injection(self):
        # Reconstruct the output transfer via two independent calculations.
        for k in c.DUTY:
            for l in (.52,1.,1.35):
                x=r.Cell(k,L=l,read=1.01)
                m,n,p,d=r.matrix(x,.81,.47,1.84)
                for f in (5.,419.,2400.,5000.,9918.):
                    response=r.response(x,f,.81,.47,1.84)
                    z=np.exp(2j*np.pi*f*r.T)
                    measured=p@np.linalg.solve(np.eye(10)*z-m,n[:,2])+d[2]+1.
                    self.assertLess(abs(measured-1./(1.+response)),2.e-12)

    def test_continuous_integral(self):
        for k in c.DUTY:
            case=r.Cell(k,L=.83)
            L,ohms,*_=case.parameters()
            a,b,u,v,w,s=r.integrals(L,ohms,case.wait)
            f=lambda t:np.exp(-ohms*t/L)*1.3+.76*(-np.expm1(-ohms*t/L))/ohms
            self.assertAlmostEqual(1.3*a+.76*b,f(1.),places=13)
            split=1.-case.wait
            for left,right,value in [(0.,split,u*1.3+v*.76),(split,1.,w*1.3+s*.76)]:
                d=np.linspace(left,right,5001)
                self.assertAlmostEqual(np.trapezoid(f(d),d),value,places=8)

    def test_regeneration_and_selection(self):
        chosen=fc.options()
        winner=list(chosen)[-1]
        self.assertTrue(chosen[winner].taps)
        taps=tuple(chosen[winner].taps)
        cfg=fc.fs.FITS[winner]
        np.testing.assert_allclose(inv.fit(cfg),taps,atol=1.e-7,rtol=0.)
        self.assertAlmostEqual(sum(taps),1.,places=6)
        self.assertLess(max(inv.envelope(cfg)@taps),1.000001)
        for motor in c.DUTY:
            for scale in (.5,.52,.55,.64,.77,.85,1.,1.09,1.24,1.40):
                x=r.Cell(motor,L=scale)
                self.assertLess(fc.pole(x,chosen[winner])[0],1.)
            self.assertGreater(r.probes(r.Cell(motor,L=.52),.81,.47,1.84)[0],1.1)


class Rotating(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not all((c.OUT/f'bin/{name}.so').exists() for name in ('wire','forecast','emf')):
            raise unittest.SkipTest('Run forecast_check and motion_search first')
        cls.opts=fc.options()
        cls.lib=t.connect()
        cls.fn=c.wire.connect()

    def test_exact_reference(self):
        x=c.prepare(self.fn,'development',132,c.Spec(motor='MJ',case='reverse',n=600))
        g=self.opts['variable']
        original,a,r=emf.simulate(emf.connect(),x,g)
        result,b,s=emf.simulate(self.lib,x,g)
        self.assertEqual(original,result)
        for k in a:np.testing.assert_array_equal(a[k],b[k])
        for k in r:np.testing.assert_array_equal(r[k],s[k])

    def test_refuse_damaged_weights(self):
        x=c.prepare(self.fn,'development',141,c.Spec(n=200))
        g=self.opts['variable']
        for taps in ((.5,),tuple([.04]*25),(4.,-3.),(np.nan,1.)):
            with self.assertRaises(ValueError):
                emf.simulate(self.lib,x,replace(g,taps=taps))

    def test_preserved_reversal(self):
        x=c.prepare(self.fn,'challenge',2752,c.Spec(motor='N34',reader='core',case='reverse',Lgain=.52))
        old=self.opts['variable']
        new=list(self.opts.values())[-1]
        z1,_,_=emf.simulate(self.lib,x,old)
        z2,w,_=emf.simulate(self.lib,x,new)
        self.assertEqual(z1['first_wrong'],8.)
        self.assertGreater(z1['peak'],27.)
        self.assertEqual(z2['first_wrong'],-1.)
        self.assertLess(z2['peak'],24.)
        cmd=c.request(x.b)
        cmd[45,3]=0.
        out,v,_=emf.simulate(self.lib,x,new,cmd=cmd)
        self.assertEqual((out['at'],out['fault']),(45.,1.))
        self.assertFalse(v['accepted'][45:].any())
