import math
import unittest
from dataclasses import replace
import numpy as np
from revc import commutate as c,edge_fit as f,ripple_plot as g,probe_response as p
from revc.held import Mismatch


class SwitchingWaveforms(unittest.TestCase):
    def test_current_reference(self):
        self.assertAlmostEqual(f.RIPPLE,16.36363636)
        for load in f.LOADS:
            low=f.stimulus(load,True)
            high=f.stimulus(load,False)
            self.assertAlmostEqual(low+high,2*load)
            self.assertLess(low,load)
        self.assertEqual(len(list(f.challenge())),216)

    def test_interpolated_edges(self):
        t=np.arange(0.,150.,.1)
        y=np.clip(t-24.,0.,6.)*8.
        for up,wave in ((True,y),(False,48.-y)):
            i,j=c.timing(t,wave,12.,up,48.)
            self.assertAlmostEqual(i,24.6)
            self.assertAlmostEqual(j,29.4)
            self.assertAlmostEqual(f.trace(t,wave,up,12.)['width_ns'],4.8)
        self.assertRaises(Mismatch,c.timing,t,y*0.,12.,True,48.)
        self.assertTrue(math.isnan(c.crossing(t,y,100.,0.)))

    def test_analytic_oscillation(self):
        t=np.arange(0.,150.,.025)
        y=np.clip(t-24.,0.,4.)*12.
        # Continue from a known peak. The upward slope reaches the
        # final level before the peak and remains unambiguous.
        w=t>=29.
        y[(t>=28.)&~w]+=6.*(t[(t>=28.)&~w]-28.)
        y[w]+=6.*np.cos((t[w]-29.)*math.tau/4.)*np.exp(-.08*(t[w]-29.))
        z=f.trace(t,y,True,12.)
        self.assertAlmostEqual(z['swing_V'],6.,places=3)
        self.assertAlmostEqual(z['period_ns'],4.,places=3)
        self.assertAlmostEqual(z['decay_ns'],.08,places=3)

    def test_filter_scale(self):
        t=np.arange(0.,40.,.005)
        v=48.+5.*np.sin(math.tau*t)
        for mode in ('rc','gauss'):
            a,b=p.response(t,v,mode,1.)
            region=(a>10.)&(a<30.)
            self.assertLess(abs(np.ptp(b[region])/10.-math.sqrt(.5)),.001)
            self.assertLess(abs(np.mean(b[region])-48.),.003)
        self.assertRaises(Mismatch,p.response,t,v,'ideal',.25)

    def test_ripple_fit(self):
        t=np.arange(680)
        x=270.-60.*g.triangle(t,132.,340.,.25)
        y=np.arange(418)[:,None]
        image=np.empty((418,680,3))
        image[:]=255.
        image[:,:,1]=255.-np.exp(-((x-y)/2.)**2)*220.
        r=g.extract(image)
        self.assertLess(abs(r['ripple_A']-60.*100./414),.02)
        self.assertAlmostEqual(r['period_px'],132.,places=2)
        self.assertAlmostEqual(r['high_fraction'],.25,places=3)

    def test_noninteger_blank_has_no_terminal_breakpoint(self):
        # A 6-tick guard once forced a time step below 1e-21 s.
        x=c.Edge(gap=6.*1.e3/168.,after=235.,slew=.55)
        self.assertAlmostEqual(x.end,283.264285714)
        for up in (True,False):
            last=x.drive('l','0',up)[0].split()[-2]
            self.assertTrue(last.endswith('n'))
            self.assertGreater(float(last[:-1]),x.end+.99)

    def test_bad_case_and_solver_warning(self):
        for opts in (dict(common=.4),dict(step_ps=.1),dict(current=151.),
                     dict(rail=0.),dict(solver='stub'),dict(slew=11.),dict(series=0.)):
            self.assertRaises(Mismatch,replace(c.Edge(),**opts).check)
        sample=dict(score=1.,warnings=2,period_ns=4.)
        self.assertRaises(Mismatch,f.choose,[sample])
        self.assertEqual(f.choose([sample,dict(sample,warnings=0,score=5.)])['score'],5.)

    @unittest.skipUnless(c.device_model.MODEL.is_file(),'EPC model unavailable')
    def test_power_loop_connectivity(self):
        trial=c.Edge(snub_pf=150.,loop=1.2,common=.2,gate=2.)
        text=trial.body()
        for line in ('Lbus feed dh 0.8n','Lsharedh sh sw 0.2n','Lsharedl sl 0 0.2n',
                     'Xupper gh dh sh ihg ihd ihs studied','Xlower gl sw sl ilg ild ils studied',
                     'Csnubh nh sh 150p','Csnubl nl sl 150p'):
            self.assertIn(line,text)
        self.assertNotIn('Cprobe',text)
