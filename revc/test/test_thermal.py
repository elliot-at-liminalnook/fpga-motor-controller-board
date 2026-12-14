"""Hand solutions for the thermal solver, heat estimator and derating."""
import math
import numpy as np
import unittest
from revc.held import Mismatch
from revc.thermal import Heat
from revc.junction import distribution,watts,rise,network,limit_temps,thermal_limit,timed,MODELS,duty_term


class HeatNetwork(unittest.TestCase):
    def test_one_pole(self):
        x=Heat.physical([10.],[.2],[])
        self.assertAlmostEqual(x.steady[0,0],5.)
        self.assertAlmostEqual(x.advance([0.],[4.],50.)[0],20.*(1.-math.exp(-1)))
        p=x.periodic([1.,4.],[[10.],[0.]])
        # T_peak = 50*(1-exp(-1/50)) + T_peak*exp(-5/50)
        self.assertAlmostEqual(p[1,0],50*math.expm1(-.02)/math.expm1(-.1))
        self.assertAlmostEqual(p[2,0],p[1,0]*math.exp(-.08))

    def test_shared_heat(self):
        x=Heat.physical([.1,10.],[0.,.2],[(0,1,.5)])
        # 4W crosses 2K/W to sensor with an extra 5K/W to air. 1W only at sensor.
        np.testing.assert_allclose(x.steady@[4.,1.],[33.,25.],rtol=1e-12)
        coarse=x.advance([0.,0.],[4.,1.],2.5)
        fine=x.advance(x.advance([0.,0.],[4.,1.],1.25),[4.,1.],1.25)
        np.testing.assert_allclose(coarse,fine,rtol=1e-12)
        with self.assertRaises(Mismatch):
            Heat.physical([1,1],[0,0],[(0,1,.25)])
        with self.assertRaises(Mismatch):
            Heat.physical([1],[1],[(0,0,1)])
        with self.assertRaises(Mismatch):
            Heat([[-1.,0.],[0.,.1]],np.eye(2))

    def test_independent_sensor_equilibrium(self):
        for model in MODELS:
            # Two different state-space reductions must give the same steady rise.
            np.testing.assert_allclose(rise(model),rise(model,math.inf,True),atol=1e-8)
            self.assertAlmostEqual(rise(model,0.).sum(),0.)
            for plate in (False,True):
                x,h=network(model,plate,True)
                q=np.array([2.,0.,.5,.2,.4,1.])
                s=x.steady@q
                offset=9 if plate else 8
                np.testing.assert_allclose(s[offset:offset+6]-s[:6],
                        q*MODELS[model]['R_junction'],atol=1e-10)
                self.assertAlmostEqual(s[-1],s[6])
                self.assertAlmostEqual(MODELS[model]['to_air'][:offset]@s[:offset],sum(q),places=8)

    def test_averaged_equals_angular_mean(self):
        phase=np.arange(3600)*math.tau/3600
        for model in MODELS:
            mean=distribution(model,33.6,15000,15.)
            sweep=distribution(model,33.6,15000,15.,phase)
            for x,y in zip(mean,sweep):
                np.testing.assert_allclose(x[0],y.mean(axis=0),rtol=5e-7)
            np.testing.assert_allclose(sweep[1].sum(axis=1),1.5*15.**2,atol=1e-10)
            a,b=duty_term(model,phase,33.6,.04)
            np.testing.assert_allclose(b[:,::2],-b[:,1::2],atol=1e-12)

    def test_one_switch(self):
        # 30 A at 0 deg in upper U at 25C, V=24, 15 kHz, inferred switching energy.
        u=30**2*.5*(.00106+.000605)
        always=.5*15000*24*4.51e-7
        hard=15000*1.06*(24*30*(1.63e-8+(.4194*60e-9*(1/.30+1/.20)/2))+30**2*1.834e-8)
        p=watts('x1',distribution('x1',24,15000,30.,np.array([0.])),25.)
        self.assertAlmostEqual(p[0,0],u+hard+always)
        self.assertAlmostEqual(p[0,1],u+450*.0005+always+30000*30*.7e-6)

    def test_temperature_limit_is_current_dependent(self):
        board,j=limit_temps('x1',60.)
        self.assertAlmostEqual(j,115.+25.*60./140.)
        self.assertAlmostEqual(thermal_limit('x1',80.,j),60.)
        self.assertAlmostEqual(thermal_limit('x1',board,100.),60.)
        self.assertAlmostEqual(thermal_limit('x1',40.,115.),120.)
        self.assertEqual(thermal_limit('x1',105.,100.),0.)
        # A hypothetical pulse from an impossible steady point is inadmissible.
        self.assertEqual(timed('x1',48.,24000,'fan_12v',True,30.,60.)['state'],
                         'initial hold unavailable')
        r=timed('x1',33.6,15000,'fan_12v',True,30.,60.,path=.042,euler=True,coupled=True)
        self.assertTrue(150<=r['ceiling_first_ms']<=165)
        self.assertTrue(53.<r['delivered_A']<54.)
        self.assertTrue(1.<r['lost_impulse_pct']<2.)
