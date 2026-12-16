"""Independent checks for force standards, strain history and inverse fitting."""
import unittest

import numpy as np
from scipy.signal import lfilter

from ...held import Mismatch
from .. import GF
from ..calibration import assess,trajectory,trials
from ..stand import FS,FIT,features,BUDGET,measure,check_range
from ..weights import SEED,tare,probe,WARM,fits,ramp,anchor
from ..calibrated import Readout,configure
from ..finger import run,INPUT


class StandTests(unittest.TestCase):
    def test_plateaus_and_reversal_score(self):
        force,columns,true=trajectory(4.)
        np.testing.assert_array_equal(force[columns],np.broadcast_to(true[:,None],columns.shape))
        self.assertEqual(assess(true+.3*GF,true)["step"],1)
        self.assertEqual(assess(true+.3*GF,true)["within"],0)
        damaged=true.copy()
        damaged[9]=true[10]
        self.assertEqual(assess(damaged,true)["sign"],0)
        self.assertEqual(assess(damaged,true)["step"],0)
        self.assertEqual(assess(damaged,true)["one"],1)
        with self.assertRaises(Mismatch): check_range(BUDGET["small"],[10.5])
        with self.assertRaises(Mismatch): ramp(((0.,.005),))

    def test_slow_terms_against_analytic_loading_and_release(self):
        w=dict(range_N=20.,gauge_fast=.02,gauge_t1=.007,
               gauge_slow=-.035,gauge_t2=.24,gauge_return=2.,
               gauge_zT=.003,gauge_zT2=.0001,gauge_gT=.0005,
               gauge_shape=0.,gauge_curve=.003)
        y=measure(w,{},np.r_[np.full(2000,5.),np.zeros(2300)],-5.)
        t=np.arange(len(y))/FS
        def response(tau):
            rise=1.-np.exp(-np.minimum(t,.10)/tau)
            return rise*np.exp(-np.maximum(0.,t-.10)/(2.*tau))
        expected=.25*(.02*response(.007)-.035*response(.24))
        np.testing.assert_allclose(y.creep,expected,rtol=0.,atol=8.e-15)
        self.assertAlmostEqual(y.thermal[990],-5.*(.003-.0005+5.*.0005))
        self.assertAlmostEqual(y.thermal[-1],-5.*(.003-.0005))
        self.assertAlmostEqual(y.curvature[43],.003*.75)
        self.assertAlmostEqual(y.curvature[-1],0.)

    def test_held_material_does_not_churn_and_zero_can_retain_history(self):
        w=dict(range_N=20.,gauge_turn=.025,gauge_radius=.1,gauge_minor=.3)
        y=measure(w,{},np.r_[0.,np.ones(500)*20.,np.zeros(70)])
        x=1.-np.exp(-10.)
        self.assertAlmostEqual(y.memory[2],.0125*(.7*x+.3))
        self.assertEqual(np.ptp(y.memory[2:502]),0.)
        self.assertAlmostEqual(y.memory[-1],.0125*(.7*(-1.+(1.+x)*np.exp(-10.))-.3))
        self.assertFalse(np.any(y.overload))
        z=measure(w,{},np.r_[0.,20.1,np.zeros(4)])
        self.assertEqual(list(z.overload),[0.,0.,1.,1.,1.,1.])

    def test_inverse_matches_independent_feature_implementation(self):
        law=dict(cal_span=6.,cal_gain=1.1,cal_offset=.02,cal_tare=.001)
        coeff=np.arange(-7.,8.)*.00038
        law.update(zip(FIT,coeff,strict=True))
        n=5000
        temp=np.sin(np.arange(n)/500.)*15.
        force=2.+1.97*np.sin(np.arange(n)/417.)
        y=measure(dict(range_N=6.),law,force,temperature=5.,thermometer=temp)
        good=y.sample>0
        data=(y.raw-.02)*1.1*good
        x=data/6.
        a=temp/10.*good
        flags=[good,x,x*x,x**3,a,a*a,a*x]
        for width in (.007,.035,.125,.36):
            last=0.
            branch=[]
            for delta in np.diff(x,prepend=0.):
                last=max(-1.,min(1.,last+delta/width))
                branch.append(last)
            flags.append(branch)
        for t in (.025,.16,.8,5.):
            decay=np.exp(-1./(FS*t))
            flags.append(lfilter([1.-decay],[1.,-decay],x))
        rows=np.array(flags).T
        np.testing.assert_allclose(features(y),rows,rtol=0.,atol=5.e-13)
        expected=data+rows@coeff-.001*good
        np.testing.assert_allclose(y.calibrated,expected,rtol=0.,atol=8.e-14)

    def test_settled_first_conversion(self):
        # Table 6 of ADS1235. First indication at 564 us plus
        # 20 us delivery delay, observed on the 50 us control clock.
        f=np.zeros(500)
        c=dict(cal_span=20.,cal_offset=-1.)
        w=dict(range_N=20.,noise_uV=0.,zero=-1.,link_us=20.)
        bad=measure(w,c,f)
        self.assertGreater(np.max(abs(bad.calibrated)),.80)
        for refine in (1,2,5,8):
            y=measure(w|dict(start_us=564.,refine=refine),c,f)
            at=np.flatnonzero(np.diff(y.sample,prepend=0.)>0)
            ideal=np.ceil((584.e-6+np.arange(len(at))/7200.)*FS)
            np.testing.assert_array_equal(at,ideal)
            self.assertLess(np.max(abs(y.calibrated)),.00002)
        with self.assertRaises(Mismatch): measure(w|dict(start_us=100.),c,f)

    def test_thermometer_and_fit_are_causal(self):
        n=25000
        fixed=np.full(n,1.)
        hot=fixed.copy()
        hot[3210:]=16.
        a,b=(probe(x,3030,41) for x in (fixed,hot))
        np.testing.assert_array_equal(a[:5000],b[:5000])
        self.assertGreater(b[5000],a[5000])
        s=BUDGET["small"]
        c=fits(s,SEED)["history"]
        world=s.device(SEED)
        y,z=(measure(world,c,fixed,t,thermometer=p) for t,p in ((fixed,a),(hot,b)))
        np.testing.assert_array_equal(y.calibrated[:3211],z.calibrated[:3211])
        v=measure(world,c,fixed,fixed,thermometer=b)
        np.testing.assert_array_equal(v.raw,y.raw)
        np.testing.assert_array_equal(v.calibrated[:5000],y.calibrated[:5000])
        self.assertGreater(max(abs(v.calibrated-y.calibrated)),1.e-5)

    def test_preload_moves_the_entire_reference(self):
        w=dict(range_N=4.,noise_uV=0.)
        c=dict(cal_span=4.)
        new=tare(w|dict(seed=30),c,0.,0.,.40*GF)
        y=measure(w,new,np.full(2300,GF))
        self.assertAlmostEqual(np.mean(y.calibrated[-1500:])/GF,.60,places=3)
        with self.assertRaises(Mismatch): measure(w,dict(cal_tare=2.),[0.])
        with self.assertRaises(Mismatch): measure(dict(gauge_t1=0.),{},[0.])
        with self.assertRaises(Mismatch): measure(w,c,[np.nan])

    def test_unknown_trial_and_direct_fit(self):
        cases=list(trials("lever",SEED,"warm",WARM,10.5,True))
        self.assertEqual(len(cases),8)
        self.assertLess(cases[-1]["peak"],.06)
        bad=list(trials("tiny",SEED,"warm",WARM,10.5))
        self.assertGreater(bad[0]["peak"],.25)
        c=anchor(BUDGET["small"],SEED)
        self.assertGreater(c["cal_gain"],0.)
        self.assertLess(abs(c["cal_gain"]-1.),.005)

    def test_closed_loop_receives_only_indication_and_thermometer(self):
        meta,moves,(u,w,law,z)=configure(2,4.,Readout())
        y=run(u[:2000],w,law,z)
        # A change in true temperature cannot affect a bridge with
        # its physical temperature coefficients disabled.
        v=w|dict(gauge_zT=0.,gauge_zT2=0.,gauge_gT=0.)
        s=u[:2000].copy()
        fixed=run(s,v,law,z)
        s[:,list(INPUT).index("temperature")]=33.
        other=run(s,v,law,z)
        np.testing.assert_array_equal(fixed,other)
        self.assertGreater(np.max(abs(y.calibrated-y.sensed)),.00001)
        self.assertLess(np.max(abs(y.corrected-y.calibrated)),1.e-12)
