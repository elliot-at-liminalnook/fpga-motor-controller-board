"""Cross-check unpowered replay and retain the worst cut instants."""
from dataclasses import replace
import unittest

from revc import cut_scan as c
from revc.held import Mismatch


class TimeCuts(unittest.TestCase):
    def test_refuse_bad_samples(self):
        x={k:0. for k in c.STATE}
        x.update(ms=20.,case='still')
        p=c.Sample(c.loss.test('trial'),x)
        self.assertEqual(len(p.line().split()),57)
        for t in (replace(p,step=3),replace(p,state=dict(x,H_q=float('nan'))),
                  replace(p,state=dict(x,ms=-1.)),replace(p,window=500)):
            with self.assertRaises(Mismatch):t.line()

    def test_zero_energy_at_release(self):
        state={k:0. for k in c.STATE}
        state.update(case='held',ms=20.,stored_J=0.)
        exe,_=c.native_tool()
        # The first millisecond of gravity is free of springs (initial
        # deflection within the gap), electrical torque and brake effort.
        sample=c.Sample(c.loss.test('trial'),state,1,1)
        row=c.solve(exe,[sample])[0][0]
        h,e=sample.design.body().upper,sample.design.body().reach
        a,b,d,u,v,*_=map(float,sample.design.line().split()[1:8])
        for i in range(4):
            J,r=sample.design.shaft(i)[:2]
            if i&1:
                a-=J/(r*r)
                b-=J/r
                d-=J
            else:a-=J
        ah=(-d*u+b*v)/(a*d-b*b)
        ae=(b*u-a*v)/(a*d-b*b)
        # Explicit drift at a 1 us step, conversion to millimetres.
        dx=-.5*.001*.999*(ah*e+ae*(e-h))
        self.assertAlmostEqual(dx,row['hand_drop_mm'],delta=.000001)
        self.assertEqual(row['work_J'],0)
        with self.assertRaises(Mismatch):
            c.solve(exe,[replace(sample,state=dict(state,stored_J=.001))])

    def test_distinct_coordinates(self):
        # A zero-speed start used to conceal an h-speed / e-angle swap.
        exe,_=c.native_tool()
        sample=next(c.motion_grid())[534]
        self.assertGreater(abs(sample.state['H_w']-sample.state['arm_q']),.01)
        self.assertAlmostEqual(c.solve(exe,[sample])[0][0]['stored_J'],
                               sample.state['stored_J'],delta=5.e-7)
        state=sample.state
        wrong=dict(state,H_w=state['arm_q'],arm_q=state['H_w'])
        with self.assertRaises(Mismatch):c.solve(exe,[replace(sample,state=wrong)])

    def test_full_grid(self):
        baseline=c.read('cut-scan-agreement')
        grid=c.read('cut-scan-grid')
        peaks=c.read('cut-scan-peaks')
        c.check(baseline,grid,peaks)
        bad=list(grid)
        bad[5]=bad[4]
        with self.assertRaises(Mismatch):c.check(baseline,bad,peaks)
        corrupt=list(peaks)
        corrupt[0]=dict(corrupt[0],maximum=999.)
        with self.assertRaises(Mismatch):c.check(baseline,grid,corrupt)
        wrong=list(baseline)
        wrong[2]=dict(wrong[2],error_mm=10.)
        with self.assertRaises(Mismatch):c.check(wrong,grid,peaks)
