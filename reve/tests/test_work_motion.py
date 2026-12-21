import unittest
import numpy as np
from reve.lab import work_motion as w


class Work(unittest.TestCase):
    def test_derivative(self):
        for name in w.CASES:
            speed=173.
            phase=.382
            move=w.sc.trajectory(name,speed,phase,.4)
            time=np.linspace(.010,.130,301)
            dt=.5e-7
            v,a=np.array([w.states(name,speed,t,phase) for t in time]).T
            np.testing.assert_allclose(v,move(time)[1],atol=2.e-10)
            numerical=(move(time+dt)[1]-move(time-dt)[1])/(2*dt)
            np.testing.assert_allclose(a,numerical,atol=.0002,rtol=2.e-7)
            self.assertLessEqual(abs(a).max(),w.acceleration(name,speed)*1.000001)

    def test_external_work(self):
        data=dict(motor='MJ',condition='collision',index='0',stage='G',speed_request='450.',
                  request='8.',phase='0.',fault='0',shaft_J='2.',net_J='3.')
        v=w.work(data)
        self.assertAlmostEqual(v['external_J'],-2.-.5*56.e-6*(450**2-67.5**2))
        self.assertEqual(w.limits('M83','vibrate')['source'],'unit')
        self.assertAlmostEqual(w.limits('MJ','collision')['peak_inertia_Nm'],14.28)
        with self.assertRaises(ValueError):w.work(dict(data,fault='1'))

    def test_replay(self):
        w.run()
