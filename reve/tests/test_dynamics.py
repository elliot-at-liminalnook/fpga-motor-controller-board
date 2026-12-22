"""Check units, estimator timing, motion limits and paired fixture counterexamples."""
from .test_hot import match,rows,unittest,np
from .test_feed import chosen,number
from ..controller import dynamics as d,gravity as g
from ..controller.identify import Refusal
from ..lab import disks


class Dynamics(unittest.TestCase):
    def test_inputs(self):
        match('disk_cases','gravity','spin')
        self.assertAlmostEqual(disks.STATION.change(),.00056)
        with self.assertRaises(Refusal):d.Added(.2,.05,.05,.01).change()

    def test_integrate_velocity_and_acceleration(self):
        for n in (16,28,53,84):
            x=np.arange(-n,n+1)*.0005
            for model in ('weak','cubic'):
                w=d.weights(n,.0005,model)
                a=(3.+2.*x+1.5*x*x)@w
                np.testing.assert_allclose(a[:2],[2.,3.],rtol=0,atol=2e-9)
                self.assertAlmostEqual(sum(w[:,2]),1.)
                with self.assertRaises(ValueError):w[2,0]=1.
        t=np.arange(1000)*.0005
        corrected=d.align(t+.00036,.0005,.00036)
        np.testing.assert_allclose(corrected[3:-3],t[3:-3],atol=1.e-13)
        with self.assertRaises(Refusal):d.align(t,.0005,.003)

    def test_no_fit_through_damaged_record(self):
        u=np.zeros(1600)
        for ok in (True,False):
            with self.assertRaises(Refusal):d.fit(d.Motion('drive',0,.0005,u,u,ok))
        with self.assertRaises(Refusal):d.Motion('drive',0,.0005,u,u+np.nan,True).check()

    def test_motion_confirmation(self):
        y=rows('disk_cases-fits')
        for kind,delay,count in [('weak',360,71),('cubic',360,34),('weak',0,42)]:
            self.assertEqual(number(y,kind=kind,radius=14,delay=delay,source='estimated',both=count),1)
        r=rows('disk_cases-steps')
        self.assertEqual(number(r,code=0,admit_change=0),72)
        self.assertLess(max(abs(float(p['peak_change']))for p in r),.000108)
        p=rows('disk_cases-pairs')
        for k,n in [('low','alarm'),('paired_error','miss'),('wrong_slot','false_alarm'),('touch','unresolved')]:
            self.assertEqual(number(p,condition=k,status=n),24)

    def test_curve_eliminates_unmeasured_radius(self):
        # The second divided difference is the quadratic coefficient.
        for r in [np.array([-.055,0.,.055]),np.array([-.067,.001,.041])]:
            for gain in (.84,1.,1.13):
                j=.0002+gain*.2*r*r
                f=.024+gain*.2*9.80665*r
                self.assertAlmostEqual(g.infer(j,f,.2),gain,places=11)
                self.assertAlmostEqual(g.infer(j,f,.22),gain*.2/.22,places=11)
                with self.assertRaises(Refusal):g.infer(j[::-1],f[::-1],.2)
                with self.assertRaises(Refusal):g.infer(j,[.2,.2,.3],.2)
        s=rows('gravity-scores')
        for key in ['paired_error','low','cut']:self.assertEqual(number(s,case=key,alarm=60),1)
        self.assertEqual(number(s,case='far',consistent=60),1)
        self.assertEqual(number(s,case='sag',miss=5),1)

    def test_electrical_feedback(self):
        v=rows('spin-motion')
        self.assertEqual(number(v,status=0,sweep=16000),396)
        z=chosen(v,lot='confirmation')
        with_both=chosen(z,method='both')
        base=chosen(z,method='original')
        self.assertEqual(len(with_both),48)
        for i,j in zip(with_both,base,strict=True):
            for k in ('motor','id','position'):self.assertEqual(i[k],j[k])
            self.assertLess(float(i['rms_mrad']),float(j['rms_mrad']))
        self.assertEqual(sum(float(r['saturated'])>0 for r in with_both),10)
        self.assertTrue(9.<max(float(t['amp'])for t in with_both)<9.02)
        self.assertLess(max(abs(float(r['work_gap']))for r in z),1.70e-6)
        signal=chosen(rows('spin-estimation'),lot='confirmation',method='estimated',delay_us=250)
        self.assertEqual(len(signal),48)
        self.assertEqual(sum(abs(float(v['J_error']))<.05 and abs(float(v['c_error']))<.1
                           for v in signal if not v['reason']),47)
