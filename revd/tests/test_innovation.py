from unittest import TestCase
from revd import innovation as q
import numpy as np


class Prediction(TestCase):
    def test_filter(self):
        ps=q.E.R.V.inputs(0,q.E.R.R.STAGED,q.TEST)
        args=q.options(0,'opposite')
        def run():return q.F.grip(ps,0,q.TEST,**args)
        first=run()
        with q.route('previous',{}):
            np.testing.assert_array_equal(first,run())
        w=np.zeros(64)
        w[0]=.12
        w[35]=.05
        with q.route('learn',dict(learn=w)):
            fitted=run()
        t=slice(38000,40500,20)
        level=np.clip(first.reading[38000],.4,4.)
        a=fitted.measured_accel[t]
        predicted=a*.12+q.history(a)[:,3]*.05*level
        # The observation can diverge only once control acts.
        m=(fitted.alarm[t]==0)&(first.alarm[t]==0)
        self.assertGreater(m.sum(),30)
        np.testing.assert_allclose((first.reading[t]-fitted.reading[t])[m],
                      np.clip(predicted,-.55*level,.55*level)[m],atol=1.e-10)

    def test_split_and_fit(self):
        self.assertNotEqual(q.TRAIN,q.TEST)
        x=np.arange(40.)
        self.assertEqual(q.history(x)[15,4],11.)
        self.assertEqual(q.history(x)[9,20],0.)
        t=np.sin(x*.2)
        m=q.fit([dict(held=True,serial=1,v=2.+.1*t,a=t),
                 dict(held=False,serial=2)])
        self.assertEqual(m['kept'],[1])
        self.assertEqual(len(m['linear']),64)
        self.assertEqual(max(m['linear'][:32]),0.)
