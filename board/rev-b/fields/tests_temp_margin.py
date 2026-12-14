"""Pulse polarity, modal reduction and numerical safeguards."""
import math
from itertools import product
import unittest
import numpy as np

from temp_margin import ramp,edge,bound
from temp_modes import network,envelope,time_above
from temp_train import PERIOD,SPACING

SOURCE='vsource input 0 1'


class Coupling(unittest.TestCase):
    def test_negative_spike_is_not_an_open_circuit(self):
        x=np.arange(3)*SPACING
        w=np.array([[1.,-50.,0.],[4.,-5.,0.],[-2.,1.,0.],[.5,-.5,0.]])
        q=bound(x,w,5.)
        self.assertEqual(q['peak_history'],'1101')
        self.assertEqual(q['max_positive_mV'],5.5)
        self.assertEqual(q['histories_above'],1)
        self.assertAlmostEqual(q['max_time_above_ns'],SPACING)
        self.assertEqual(time_above(x,np.array([0.,2.,0.]),1.),SPACING)

    def test_rc_modes_conserve_ramp_and_bound_earlier_words(self):
        x=np.arange(0.,7.999,.02)
        c=network([SOURCE,'ri input out 50','ca out 0 20p'],'out')
        self.assertAlmostEqual(edge(22.,.4),.80283,4)
        self.assertAlmostEqual(edge(35.,1.),1.42486,4)
        w,b=c.response(x,.6,8.,4)
        for j in range(4):
            response=np.array([ramp(t,.6,1.) for t in x+8.*j])
            np.testing.assert_allclose(w[:j+1].sum(0),response,rtol=0.,atol=2.e-14)
        self.assertAlmostEqual(b,1.-ramp(24.,.6,1.),12)
        more,_=c.response(x,.6,8.,12)
        self.assertLessEqual(np.maximum(more[4:],0.).sum(0).max(),b+2.e-15)

    def test_actual_filter_and_bias_units(self):
        # Independently calculate the exact DC divider and pole in 1/ns.
        a=network([SOURCE,'ri input out 10k','rb out 0 590k',
                   'c1403 out 0 100n','cl out 0 470p'],'out')
        self.assertAlmostEqual(a.dc,590./600.,14)
        conductance=1./10000.+1./590000.
        pole=-conductance/((100.e-9+470.e-12)*1.e9)
        self.assertAlmostEqual(a.poles[0].real/pole,1.,13)
        for r,c in [('1m','100n'),('10k','100u'),('0','100p'),('10k','100')]:
            with self.assertRaises(ValueError):
                network([SOURCE,'ri input out '+r,'c1403 out 0 '+c],'out')

    def test_series_rlc_poles(self):
        cards=[SOURCE,'ra input start 50','ci start 0 10p',
               'r1 start inside 2','l1 inside out 5n','co out 0 5p']
        a=network(cards,'out')
        self.assertAlmostEqual(a.dc,1.)
        # Input current flows through parallel branches at the source pad.
        p=np.poly1d([1.,0.])
        b=(p*.01+.02)*(p*.005*(p*5.+2.)+1.)+p*.005
        np.testing.assert_allclose(np.sort_complex(a.poles),np.sort_complex(b.r))

    def test_zero_coupling_and_reversing_arrows(self):
        pair=[SOURCE,'ri input drv 50','ci drv 0 20p','r1 drv x 1','l1 x load 8n','co load 0 4p',
              'rb sens 0 30','cp sens 0 16p','r2 sens y 1','l2 y end 5n','cq end 0 4p']
        x=np.arange(0.,PERIOD,.08)
        outputs=[]
        for sign in [0.,.2,-.2]:
            model=network(pair+[f'km l1 l2 {sign}'],'end')
            w,b=model.response(x,.4,PERIOD,4)
            self.assertLess(b,1.e-8)
            outputs.append(w)
        self.assertLess(np.max(abs(outputs[0])),1.e-13)
        self.assertGreater(np.max(abs(outputs[1])),.01)
        np.testing.assert_allclose(outputs[1],-outputs[2],atol=1.e-12)
        v=outputs[1]
        g,h,j,y=envelope(v)
        self.assertEqual(len(h),4)
        self.assertAlmostEqual(g,max(max(np.array(word)@v) for word in product((0,1),repeat=4)))
        self.assertAlmostEqual(g,y[j])

    def test_broken_arms_are_rejected(self):
        simple=[SOURCE,'ri input out 50','ci out 0 20p']
        for card in ['l1 out 0 3n','cx out 0 2n','ri out 0 10','vin spur 0 1','rx out 0 -1']:
            with self.assertRaises(ValueError):
                network(simple+[card],'out')


if __name__=='__main__':
    unittest.main()
