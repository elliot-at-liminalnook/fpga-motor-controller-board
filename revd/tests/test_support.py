import unittest
import numpy as np
from scipy.optimize import root
from revd import support as s


class Equilibrium(unittest.TestCase):
    def test_independent(self):
        q=s.create('balanced')
        d=s.takeup(q,s.seat(q,4.5),4.5)
        np.testing.assert_allclose(s.equalize(q,d,0.,4.5),4.5,atol=1.e-9)
        e=s.equalize(q,d-q['lash'],.0666,4.5)
        for i in range(20):
            def equations(y):
                F,shift,u1,u2,x1,x2=y
                pad=np.array([u1,u2])
                stroke=np.array([x1,x2])
                ideal=q['gap'][i]+F/q['object_k'][i]+pad+[shift,-shift]
                drive=d[i]-q['lash'][i]-stroke
                return np.r_[ideal-stroke,
                     .9334*(pad*q['soft'][i]+np.maximum(0.,pad-q['web'][i])*q['back'][i])-F,
                     drive*q['spring'][i]+np.maximum(0.,drive-q['engage'][i])*q['extra'][i]
                      -stroke*q['guide'][i]-F]
            result=root(equations,[3.,0.,.001,.001,.003,.003])
            self.assertTrue(result.success)
            self.assertAlmostEqual(result.x[0],e[i],places=7)

    def test_ideal_and_slack(self):
        q=s.create('balanced')
        d=s.takeup(q,s.seat(q,4.5),4.5)
        loose=s.equalize(q,d-.0005,.10,4.5)
        tighter=s.equalize(q,d-.0002,.10,4.5)
        self.assertTrue((loose<=tighter).all())
        np.testing.assert_array_equal(s.equalize(q,d-.1,.10,4.5),0.)
        self.assertTrue((s.contact(q,d,4.5)>0.).all())

    def test_sharing(self):
        x=s.summary(s.create('balanced'),4.5,0.,0.)
        self.assertLess(x['balanced'],x['static'])
        self.assertLess(x['roll_drop'],x['balanced'])
        self.assertEqual(x['round_stayed'],x['balanced'])
