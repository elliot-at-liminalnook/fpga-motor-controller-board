"""The station can reject a capture. It cannot grant authority."""
from .test_hot import match,rows,unittest,np
from .test_feed import chosen,number
from ..lab import intake as lab,quiet
from ..controller import intake as api
from dataclasses import replace


class Intake(unittest.TestCase):
    def test_provenance_and_setup_obligations(self):
        match('intake','quiet')
        req=lab.instances('M83','development',9).req
        for key,value in [('other',req.primary),('topology','two'),('critical',False),
                ('nominal_pairs',0),('nominal_pairs',True),('revision','abc')]:
            with self.assertRaises(api.Refusal):replace(req,**{key:value}).windows()
        with self.assertRaises(api.Refusal):api.review(req,None)
        with self.assertRaises(api.Refusal):api.estimate(req,(),None)
        self.assertFalse(api.Draft('experiment',None,None,1.,1.,100.).can_enable)

    def test_separate_path_deliberately_inconsistent(self):
        api.confirm(np.ones((2,2)))
        for x in [1.06,0.959,1j,-1,np.nan,np.exp(.071j)]:
            with self.assertRaises(api.Refusal):api.confirm(x*np.ones((2,2)))

    def test_ordinary_refusals_and_shared_failures(self):
        a=rows('intake-trials')
        self.assertEqual(len(a),160*31)
        x=chosen(a,lot='confirmation')
        self.assertEqual(number(x,case='plain',admitted=1,credible=1),84)
        self.assertEqual(number(x,case='plain',current_single=1),64)
        self.assertEqual(number(x,case='plain',motor='GBM',admitted=0),12)
        self.assertEqual(number(x,family='single',admitted=1),0)
        self.assertEqual(number(x,family='shared',incorrect=1),504)
        self.assertEqual(number(x,case='moved',admitted=0,limit_crossed=1),42)
        loaded=chosen(x,case='loaded',admitted=1)
        self.assertEqual(len(loaded),84)
        self.assertTrue(all(float(t['high_current_drop'])>.22 for t in loaded))
        self.assertLess(max(float(t['peak_deg'])for t in chosen(x,case='plain',admitted=1)),.344)

    def test_standstill_separate_and_required(self):
        q=quiet.q
        prior=q.Prior('a','a',.00025,.00032,np.zeros(101,dtype=int),
                  np.zeros((101,3)),np.zeros(3),True,True,True)
        self.assertEqual(q.alarm(prior),'')
        self.assertTrue(q.alarm(replace(prior,angle=np.arange(101))))
        self.assertTrue(q.alarm(replace(prior,line=prior.line+.007)))
        for bad in [replace(prior,clamp=False),replace(prior,captured='b'),
                    replace(prior,delay=.003),replace(prior,line=prior.line+np.nan)]:
            with self.assertRaises(api.Refusal):q.alarm(bad)

    def test_unseen_motion_and_weak_range(self):
        a=chosen(rows('quiet-preceding'),lot='challenge')
        self.assertEqual(number(a,case='rest',blocked=0),128)
        self.assertEqual(number(a,case='roll',blocked=1),128)
        self.assertEqual(number(a,danger_unseen=1),256)
        for key in ('after','lost'):self.assertEqual(number(a,case=key,danger_unseen=1),128)
        g=chosen(rows('quiet-gimbal'),lot='challenge')
        self.assertEqual(number(g,case='plain',gain=4,admitted=1,incorrect=0),16)
        self.assertEqual(number(g,case='plain',gain=1,admitted=1),0)
        self.assertEqual(number(g,case='gain',admitted=1),0)
        self.assertEqual(number(g,case='plain',gain=16,front_noise=.003,admitted=1),9)
