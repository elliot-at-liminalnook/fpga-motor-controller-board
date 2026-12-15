import unittest
import math
from dataclasses import replace
from revc import accel as a
from revc.held import Mismatch


class MotionSchedule(unittest.TestCase):
    def test_signed_integral(self):
        expected=[(0.,0.,0.),(.005,0.,0.),(.045,.12,6.),(.060,.21,6.),
                  (.1,.33,0.),(.140,.21,-6.),(.160,.09,-6.)]
        for t,p,w in expected:
            for sign in [-1.,1.]:
                observed=a.angle_speed(t,sign*6.)
                self.assertAlmostEqual(observed[0],sign*p)
                self.assertAlmostEqual(observed[1],sign*w)
        self.assertAlmostEqual((a.angle_speed(.07,6.)[1]-a.angle_speed(.08,6.)[1])/.01,150.)

    def test_common_stimuli(self):
        data=list(a.cases())
        self.assertEqual(len(data),56)
        self.assertEqual(len({j.run.name for j in data}),56)
        for j in data:
            self.assertEqual(j.code().split()[0],j.run.name)
            self.assertEqual(j.run.request,0.)
        self.assertRaises(Mismatch,a.Joint(replace(a.TIMED,bits=14),6.).code)
        self.assertRaises(Mismatch,a.Joint(replace(a.FINE,delay=3),6.).code)

    def test_late_stop_cannot_improve_the_score(self):
        j=a.Joint(a.FINE,6.)
        z=[]
        for k in range(3200):
            p,w=a.angle_speed((k+1)*.00005,j.speed)
            z.append(dict(frame=k,command=0,angle=p,speed=w,stop=32 if k>=1300 else 0,
                  trip=0,active=k<=1300,q=0.,phase=0.,instructions=3,service=0,status=0))
        y=list(a.evaluate(j,z))
        self.assertTrue(all(v['status']=='stopped' for v in y))
        z[-1]['active']=True
        self.assertRaises(Mismatch,list,a.evaluate(j,z))
        z[-1]['active']=False
        z[232]['speed']+=.01
        self.assertRaises(Mismatch,list,a.evaluate(j,z))
