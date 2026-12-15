"""Causality and confounds in the measured tactile replay."""
from types import SimpleNamespace
import unittest

import numpy as np
from scipy.spatial.transform import Rotation

from revc.held import Mismatch
from ..pillars import markers,T
from ..gripping_data import packet
from ..slip import scores,metrics,assignment,select,first
from ..segments import alarm,channels
from ..transfer_slip import movement,window,grade


def load(change=0,tick=1012):
    t=np.arange(2000)*.001
    # Shear rises 1.5 N/s on every cell from 0.75 seconds.
    x=np.zeros((len(t),8,2))
    x[:,:,0]=1.5*np.maximum(0.,t[:,None]-.75)
    if change:
        x[tick:,:change]=x[tick,:change]
    return t,x


class SlipTest(unittest.TestCase):
    def test_missing_marker_is_not_a_last_event(self):
        a=np.zeros((3,9,T),bool)
        a[1,3,1523]=True
        a[2,0,2000:]=True
        a[2,7,2357:]=True
        _,start,end=markers(a)
        np.testing.assert_array_equal(start,[T,1523,2000])
        np.testing.assert_array_equal(end,[-1,1523,2357])
        q=metrics(np.array([T,1523,2337]),start,end)
        self.assertEqual(q["in_window"],1)
        self.assertEqual(q["late"],1)
        self.assertEqual(q["stop_fp"],0)

    def test_folds_score_first_alarm_and_include_stops(self):
        p=assignment()
        for j in range(5):
            self.assertEqual(sum(p[198:]==j),6)
            self.assertIn(sum(p[:198]==j),(39,40))
        y=np.array([[.12,.92,.03],[.2,.16,.35]])
        t=np.array([1900,2050,2150])
        level=select(y,np.array([2010,T]),np.array([2100,-1]),[.1,.6],t)
        self.assertEqual(level,.6)
        np.testing.assert_array_equal(first(y,level,t),[2050,T])
        self.assertEqual(first(y,.1,t)[0],1900)

    def test_no_following_sample_enters_the_current_estimate(self):
        t,x=load(2)
        a=x.transpose(1,2,0)[None]
        b=a.copy()
        b[:,:,:,1080:]=50.
        times=np.arange(504,1700,5)
        old=scores(a,times)
        new=scores(b,times)
        for key in old:
            np.testing.assert_array_equal(old[key][:,times<1080],new[key][:,times<1080])
        self.assertFalse(np.all(old["motion"]==new["motion"]))
        k=alarm(t,x,100,"both")
        self.assertGreater(k,1012)
        self.assertLess(k,1120)
        x[k+1:]=0.
        self.assertEqual(alarm(t,x,100,"both"),k)

    def test_uniform_stop_is_quiet_but_elastic_redistribution_can_trigger(self):
        for n in (0,8):
            t,x=load(n)
            self.assertEqual(alarm(t,x,100,"both"),len(t))
        # These forces are also consistent with a piecewise-compliant
        # stuck contact where a local stiffness changes. The detector
        # sees only shear. It cannot tell what produced the plateau.
        t,x=load(2)
        j=alarm(t,x,100,"both")
        self.assertLess(j,len(t))
        rot=np.array([[.6,-.8],[.8,.6]])
        self.assertEqual(alarm(t,x@rot,100,"both"),j)
        self.assertEqual(alarm(t,-x+1.5,100,"both"),j)
        self.assertEqual(channels(x.transpose(1,2,0),"two").shape,(2,2,len(t)))

    def test_so3_not_difference_of_axis_angles(self):
        t=np.arange(1500)*.001
        ref=Rotation.from_euler("y",165.,degrees=True)
        a=np.clip((t-.7)*10.,0.,6.)
        r=np.zeros((len(t),6))
        r[:,3:]=(Rotation.from_euler("z",a[:,None],degrees=True)*ref).as_rotvec()
        r[:,2]=.5*np.deg2rad(a)/1000.
        hi,mean=movement(t,r,"trans+rot")
        self.assertAlmostEqual(max(hi),3.)
        self.assertLess(max(mean),1.6)
        w=window(t,r,"rot")
        self.assertTrue(grade(dict(event="slip"),t,w,845)["in_window"])
        self.assertFalse(grade(dict(event="slip"),t,w,894)["in_window"])
        self.assertTrue(grade(dict(event="stop"),t,w,845)["stop_fp"])

    def test_reject_external_memo_reference(self):
        ops=[(SimpleNamespace(name="BINUNICODE"),"robot_data",0),
             (SimpleNamespace(name="LONG_BINGET"),100,1)]
        with self.assertRaises(Mismatch):
            packet(ops)


if __name__=="__main__":
    unittest.main()
