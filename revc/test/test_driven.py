import unittest
from dataclasses import replace
import numpy as np
from revc import driven as d,driver_curve as iv,event_pair as ev
from revc.held import Mismatch


class DrivePhysics(unittest.TestCase):
    def test_bias_and_time(self):
        for ohm,ns in ((.7,8.),(.4,4.)):
            path=iv.upi(ohm,ns)
            self.assertAlmostEqual(path.current(ohm*.5),.5)
            self.assertAlmostEqual(path.duration(3.),ns)
            self.assertAlmostEqual(path.strength(.5).duration(3.),2.*ns)
        for k in ('static','weak','strong','loaded','sinkweak','pullweak'):
            source,sink=d.paths(k)
            v=np.linspace(-.5,5.5,2000)
            for part in (source,sink):
                self.assertTrue(np.all(np.diff(part.current(v))>0.))
                self.assertTrue(np.all(v*part.current(v)>=0.))
        self.assertAlmostEqual(d.paths('weak')[0].current(5.),.85)
        self.assertAlmostEqual(d.paths('strong')[1].current(5.),4.3)
        self.assertAlmostEqual(d.paths('loaded')[1].duration(),2.3)
        self.assertRaises(Mismatch,d.paths,'ideal')
        self.assertRaises(Mismatch,iv.PathIV,3.,-1.,0.)

    def test_voltage_exposure(self):
        t=np.arange(9).astype(float)
        v=np.array([0.,100.,120.,100.,90.,110.,90.,100.,105.])
        self.assertAlmostEqual(d.above(t,v,100.),4.)
        self.assertAlmostEqual(d.above(t,v,120.),0.)
        self.assertAlmostEqual(d.above(t,v,110.),1.)
        self.assertAlmostEqual(d.above(t,v,-1.),8.)

    def test_component_limits_are_independent(self):
        sample=dict(pin_min_V=-.5,pin_above_V=.5,gmax_V=6.,gmin_V=-4.,
                    drain_V=95.,slope_V_ns=250.)
        self.assertEqual(ev.stress(sample),())
        self.assertEqual(ev.stress(dict(sample,drain_V=105.)),('voltage',))
        self.assertEqual(ev.stress(dict(sample,drain_V=125.)),('voltage','transient'))
        self.assertEqual(ev.stress(dict(sample,pin_min_V=-.53)),('pin',))
        self.assertEqual(ev.stress(dict(sample,gmax_V=6.1)),('gate',))

    def test_duty_sets_the_dwell_power(self):
        row=dict(gap=25.,slew=1.,before=10.,after=200.)
        for k in ev.PARTS:
            row['lo_'+k+'_W']=2.
            row['hi_'+k+'_W']=10.
            row[k+'_uJ']=4.
        self.assertAlmostEqual(ev.watts(row,60000,.25)['upper'],4.24)
        self.assertAlmostEqual(ev.watts(row,60000,.75)['upper'],8.24)
        self.assertRaises(Mismatch,ev.watts,row,1.e6,.1)
        self.assertRaises(Mismatch,ev.watts,row,60000,0.)

    @unittest.skipUnless(d.dev.MODEL.is_file(),'Local EPC model unavailable')
    def test_channel_against_scalar(self):
        # Compare the vectorized channel estimate to the independent
        # scalar arithmetic at reverse conduction and high drain voltage.
        for temp in (25.,125.):
            dev=d.device(temp)
            g=np.repeat(np.array([-.8,0.,1.2,3.,5.]),7)
            v=np.tile(np.array([-2.,-.01,0.,.01,2.,48.,80.]),5)
            s=np.arange(len(v))*.41
            a=d.channel(dev,g+s,v+s,s)
            b=[dev.values(gate,drain)['gswitch'] for gate,drain in zip(g,v)]
            np.testing.assert_allclose(a,b,rtol=1.e-9,atol=1.e-10)
            self.assertTrue(np.all(a*v>=0.))

    @unittest.skipUnless(d.dev.MODEL.is_file(),'Local EPC model unavailable')
    def test_external_connection(self):
        x=d.Driven()
        self.assertRaises(Mismatch,replace(x,sink=1.).body)
        text=x.body()
        for line in ('Vdch hrail sw 4.6','Vdcl lrail 0 5','Bpullh hrail hpin',
                     'Bsinkh hpin sw','Bresl lpin lout','Lgatel lout gl'):
            self.assertIn(line,text)
