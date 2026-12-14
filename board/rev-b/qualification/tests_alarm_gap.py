"""Exercise the solver with independent, constant threshold examples."""
from dataclasses import replace
import unittest
from alarm_gap import Cut,limits,search
from alarm_options import balance
from shorted_buck import Fault,crossing,ode,evaluate,trace
from inductor_curves import evaluate as inductance
import math


class Alarms(unittest.TestCase):
    def test_bound_order(self):
        # For a single low alarm with a perfect 2.5 V source and a
        # 10 kΩ lower resistor, 3.0–3.2 V means 2–2.8 kΩ.
        x=Cut('3V3','L','x','fixture',3000.,3200.,2500.,2500.,250.,250.,0.)
        (a,_),(b,_)=limits([x],'L')
        self.assertEqual(a,2.)
        self.assertAlmostEqual(b,2.8)
        self.assertAlmostEqual(search([x],'L'),100./3100.)
        y=replace(x,edge='H',normal=3400.,target=3500.,offset=-12.)
        (a,_),(b,_)=limits([y],'H')
        self.assertAlmostEqual(a,3.6)
        self.assertAlmostEqual(b,4.)
        self.assertAlmostEqual(search([y],'H'),50./3462.)
        with self.assertRaises(ValueError):
            limits([x,y],'L')
        with self.assertRaises(ValueError):
            limits([x],'L',accuracy=-.001)

    def test_ideal_meets_but_real_divider_fails(self):
        t=Cut('3V3','L','x','fixture',3135.,3180.,2475.,2525.,249.,251.,0.)
        (a,_),(b,_)=limits([t],'L')
        self.assertGreater(a,b)
        (a,_),(b,_)=limits([t],'L',accuracy=.005)
        self.assertLess(a,b)
        (a,_),(b,_)=limits([t],'L',accuracy=.01)
        self.assertGreater(a,b)

    def test_intersection_not_per_load(self):
        t=Cut('3V3','L','a','motoring',3135.,3180.,2500.,2500.,250.,250.,0.)
        u=replace(t,offset=-52.,contact='b',load='braking')
        self.assertGreater(search([t],'L'),0.)
        self.assertGreater(search([u],'L'),0.)
        self.assertIsNone(search([t,u],'L'))
        (a,which),(b,other)=limits([t,u],'L',accuracy=0.)
        self.assertEqual((which.contact,other.contact),('b','a'))
        self.assertGreater(a,b)



    def test_ideal_and_infeasible_settings(self):
        # 2.7 kΩ gives 3.175 V. For the high edge both signs of
        # the residual margin must survive even when the bounds invert.
        t=Cut('3V3','L','low','test',3125.,3225.,2500.,2500.,250.,250.,0.)
        row=balance([t],'L')
        self.assertAlmostEqual(row['test_mV'],50.)
        self.assertAlmostEqual(row['optimum_kohm'],2.70,places=6)
        t=replace(t,edge='H',normal=3400.,target=3450.,bmin=2450.,bmax=2550.)
        row=balance([t],'H')
        self.assertAlmostEqual(row['best_mV'],-25.,places=4)
        self.assertLess(row['test_mV'],row['best_mV'])


class Short(unittest.TestCase):
    def test_equal_capacitors_ideal_charge_transfer(self):
        # Two identical capacitors exchange voltages in half a period.
        # Current reaches sqrt(C/(2L))*(V1-V2) at equal voltage.
        x=Fault(6.,3.,0.,0.,0.,2.,4.,4.)
        t,solve=x.rise()
        self.assertAlmostEqual(t,2.*math.pi)
        a,b,i=solve(.5*t)
        self.assertAlmostEqual(a,4.5)
        self.assertAlmostEqual(b,4.5)
        self.assertAlmostEqual(i,3.)
        self.assertAlmostEqual(solve(t)[1],6.)
        self.assertAlmostEqual(crossing(solve,t,1,4.5),math.pi)
        self.assertIsNone(crossing(solve,t,1,6.1))
        self.assertAlmostEqual(ode(x,lambda v:4.,lambda v:4.,t,4.5),math.pi)

    def test_fixed_input_not_charge_limited(self):
        f=Fault(6.,3.,.2,.7,0.,1.,math.inf,1.)
        t,value=f.rise()
        self.assertAlmostEqual(t,math.pi)
        self.assertAlmostEqual(value(t)[1],9.)
        self.assertAlmostEqual(value(t)[0],6.)
        self.assertIsNone(crossing(value,t,0,5.))
        self.assertAlmostEqual(value(.5*t)[2],3.7)
        self.assertAlmostEqual(ode(f,lambda v:math.inf,lambda v:1.,t,6.),math.pi/2)
        result=evaluate(f,'stiff',5.,5.,4.,6.,3.)
        self.assertTrue(result['extrapolated_at_absolute'])
        self.assertAlmostEqual(result['first_threshold_us'],math.acos(1./3.))

    def test_stop_at_exhausted_maker_curve(self):
        f=Fault(6.,3.,0.,0.,0.,1.,math.inf,1.)
        def run(limit):
            def ind(i):
                if i>limit:
                    raise ValueError('Unexpected extrapolation')
                return 1.
            return trace(f,lambda v:math.inf,lambda v:1.,ind,limit,5.,4.,3.5,6.,math.pi)
        cut=run(1.5)
        self.assertEqual(cut['status'],'beyond chart')
        self.assertIsNone(cut['absolute_us'])
        self.assertAlmostEqual(cut['axis_exit_us'],math.pi/6)
        self.assertAlmostEqual(cut['last_A'],1.5)
        ok=run(4.)
        self.assertEqual(ok['status'],'ceiling')
        self.assertAlmostEqual(ok['absolute_us'],math.pi/2)
        self.assertAlmostEqual(ok['last_V'],6.)

    def test_inductor_limits_and_plot(self):
        for code,nominal,isat,end,expected in [('SRP4020TA-R47M',.47,12.,12.,.39),
                                              ('SRP7028A-6R8M',6.8,8.,10.,5.7)]:
            value,meta=inductance(code,nominal,isat)
            self.assertAlmostEqual(value(isat),expected,delta=meta['stroke_uH'])
            self.assertLessEqual(value(end),value(isat))
            self.assertGreater(value(0.),value(isat))
            with self.assertRaises(ValueError):
                value(end+.01)

    def test_resistive_path_finite_source_and_load(self):
        f=Fault(5.,3.3,.2,.35,.037,.5,53.,71.)
        t,value=f.rise()
        self.assertAlmostEqual(value(t)[2],f.load)
        for i in range(11):
            s=t*i/10.
            a,b,c=value(s)
            self.assertAlmostEqual((a-f.inlet)*f.cin+(b-f.output)*f.cout,(f.source-f.load)*s)
        for v in (3.465,3.75,4.):
            self.assertAlmostEqual(ode(f,lambda x:f.cin,lambda x:f.cout,t,v),
                                   crossing(value,t,1,v),places=7)
        self.assertIsNone(ode(f,lambda x:f.cin,lambda x:f.cout,t,7.))


if __name__=='__main__':
    unittest.main()
