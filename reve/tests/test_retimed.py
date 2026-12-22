"""Check sampled curve reconstruction and retain unannounced-load failures."""
from .test_hot import match,rows,unittest,np
from .test_feed import chosen,number
from ..controller import dynamics,retime as r


class MotionTiming(unittest.TestCase):
    def test_polynomial_and_knots(self):
        t=np.linspace(0.,.15,4)
        def exact(u):return np.column_stack((u**5-2*u*u,5*u**4-4*u,20*u**3-4))
        target=np.linspace(0.,.15,67)
        np.testing.assert_allclose(r.quintic(exact(t),.05,target),exact(target),atol=1.e-12)
        full=np.array([[0.,0.,0.],[.1,1.,0.],[0.,0.,0.]])
        m=r.profile(full,.05,1000,.05)
        np.testing.assert_allclose(m[[0,1000]],np.zeros((2,3)),atol=1.e-10)
        np.testing.assert_allclose(m[500],[.1,.2/.95,0.],atol=1.e-11)
        with self.assertRaises(r.Refusal):r.profile(exact(t),.05,1000,.05)

    def test_binding_current_does_not_rise(self):
        fit=dynamics.Estimate('shaft',1,.00080,.00001,.001,0.,500,200,2.,.03,.07)
        route=np.array([[0.,0.,0.],[.42,0.,0.],[0.,0.,0.]])
        p=r.proposal(route,.05,fit,.03,8.,.65,0.,400,1300)
        self.assertGreater(p.seconds,.2)
        self.assertLessEqual(p.predicted_A,5.2)
        self.assertFalse(p.position.flags.writeable)
        for end,current in ((400,8.),(1300,.1),(1300,15.),(1300,float('nan'))):
            with self.assertRaises(r.Refusal):r.proposal(route,.05,fit,.03,current,.65,0.,400,end)

    def test_conditions_and_no_peeking(self):
        match('retimed')
        data=rows('retimed-motions')
        self.assertEqual(len(data),648)
        self.assertTrue(all(r0['status']=='0'for r0 in data))
        recent=chosen(data,lot='confirmation')
        for mode,n,cross,unsettled in [('original',8,0,2),('slow',3,48,6),('adapt',0,21,2)]:
            cases=chosen(recent,policy=mode)
            self.assertEqual(len(cases),48)
            self.assertEqual(sum(int(c['clip'])>0 for c in cases),n)
            self.assertEqual(number(cases,rest=0),unsettled)
            self.assertEqual(number(cases,overrun=1),cross)
        changes=chosen(data,lot='challenge',policy='adapt')
        self.assertEqual(number(changes,condition='sticky',rest=0),21)
        self.assertEqual(number(changes,condition='light',rest=0),19)
        for row in chosen(changes,condition='sticky'):
            group=chosen(changes,**{k:row[k]for k in ('motor','index','setting')})
            self.assertEqual(len(group),4)
            self.assertEqual(len({(g['motion_ms'],g['planned_A'])for g in group}),1)
