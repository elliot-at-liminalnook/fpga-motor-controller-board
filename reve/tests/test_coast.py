import unittest
from dataclasses import replace
import numpy as np

from ..controller import coast,identify
from ..lab import coast_challenge as challenge,openrotor as op,wire,reciprocity as rec


class Passive(unittest.TestCase):
    def record(self,phi=.53,wiring=1,encoder=-1,m=7,Q=.091):
        ctx=coast.Context('fixture',24.,30.,.00016,True,True,True,True)
        turns=[]
        for k,period in enumerate((1.,1.,.5,.5,.75,.75)):
            sense=1-2*(k%2)
            x=np.linspace(0,2*np.pi,2049)
            y=sense*(x+.19*np.sin(x)+.045*np.sin(2*x))-.7
            v=(2*np.pi/period)*sense*(1+.19*np.cos(x)+.09*np.cos(2*x))
            # Explicit balanced phase wave and observable line differences.
            theta=phi+m*wiring*y
            phases=np.stack([np.cos(theta),np.sin(theta-np.pi/6),
                             np.sin(-theta-np.pi/6)],axis=1)
            volt=(phases-np.roll(phases,-1,axis=1))*(Q/1.5)*v[:,None]
            code=(np.rint(encoder*y*65536/(2*np.pi)).astype(int))%65536
            turns.append(coast.Turn(ctx.label,sense,period/2048,code,volt,
                                   np.zeros((40,3)),True,k))
        return ctx,turns

    def test_sign_and_variable_rate(self):
        for e in (1,-1):
            for g in (1,-1):
                ctx,raw=self.record(wiring=g,encoder=e)
                fit=coast.review(raw[:4],raw[4:],ctx,'detail')
                m=fit.model
                self.assertEqual((m.pairs,m.phase_sign,m.encoder_sign),(7,g,e))
                self.assertFalse(fit.warning(ctx))
                self.assertAlmostEqual(m.K,.091,7)
                self.assertLess(abs(m.phi-.53),1e-4)
                self.assertLess(abs(m.skew_s),1.e-6)

    def test_voltage_direction_impossibility(self):
        ctx,raw=self.record()
        mirror=[replace(x,line=-x.line) for x in raw]
        a=coast.review(raw[:4],raw[4:],ctx)
        b=coast.review(mirror[:4],mirror[4:],ctx)
        self.assertFalse(a.warning(ctx))
        self.assertFalse(b.warning(ctx))
        self.assertLess(abs(abs(op.delta(a.model.phi,b.model.phi))-np.pi),1.e-8)
        _,different_machine=self.record(phi=.53+np.pi)
        for y,z in zip(mirror,different_machine):
            np.testing.assert_allclose(y.line,z.line,atol=1.e-12)
            np.testing.assert_array_equal(y.code,z.code)

    def test_voltage_scale_impossibility(self):
        ctx,raw=self.record(Q=.08)
        scale=[replace(x,line=.8*x.line) for x in raw]
        b=coast.review(scale[:4],scale[4:],ctx)
        self.assertFalse(b.warning(ctx))
        self.assertAlmostEqual(b.model.K,.064,7)
        _,different=self.record(Q=.064)
        for y,z in zip(scale,different):
            np.testing.assert_allclose(y.line,z.line,atol=1.e-12)

    def test_inputs(self):
        ctx,rows=self.record()
        for k in ('motor_isolated','movement_reviewed','reference_direction','sense_verified'):
            with self.assertRaises(identify.Refusal):
                coast.review(rows[:4],rows[4:],replace(ctx,**{k:False}))
        with self.assertRaises(identify.Refusal):
            coast.review(rows[:4],rows[:2],ctx)
        with self.assertRaises(identify.Refusal):
            coast.review(rows[:4],rows[4:],ctx,'bogus')
        broken=(dict(valid=False),dict(code=rows[0].code[:-20]),
                dict(quiet=np.zeros((2,3))),dict(quiet=np.full((128,3),np.nan)),
                dict(line=rows[0].line*0.),dict(sign=0),dict(label='another'))
        for x in broken:
            with self.assertRaises(identify.Refusal):coast.observe(replace(rows[0],**x),ctx)
        _,few=self.record(m=2)
        with self.assertRaises(identify.Refusal):coast.review(few[:4],few[4:],ctx)

    def test_non_sine_and_flux(self):
        for key in op.JOBS:
            d=op.setup(key,'core','local','development',2100)
            rec.sine(replace(d.machine,wave=()))
            self.assertLess(rec.differential(d.machine),1.e-7)
        for name in ('trapezoid','unequal'):
            motor=challenge.variant('M83','core',2101,name).machine
            x=np.arange(32768)*op.T/32768
            axis=motor.axis(x)
            u=(motor.coefficient(x)*rec.phase(np.exp(1j*axis))).sum(axis=1)
            self.assertAlmostEqual(u.mean(),motor.K,7)
            self.assertGreater(u.std(),.01*motor.K)

    def test_native_decoder_on_synthetic_observations(self):
        if not (wire.OUT/'bin/wire.so').exists():self.skipTest('Build wire first.')
        fn=wire.connect()
        for i in range(2):
            key='D50'
            d=op.setup(key,'core','fine','development',2090+i)
            turns=op.observations(fn,d,'development',2090+i)
            checked=coast.review(turns[:4],turns[4:],d.case,'detail')
            self.assertFalse(checked.warning(d.case))
            self.assertEqual(op.score(d,checked.model)['credible'],1)
            record=rec.physical(d,checked.model,'magnitude',4)
            self.assertEqual(record['within'],1)
            self.assertLessEqual(record['peak_ratio'],1.2+1.e-12)
