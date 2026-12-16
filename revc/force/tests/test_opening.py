"""Challenge onset memory with a different plant, noise and broken permission."""
import unittest
import numpy as np

from revc.held import Mismatch
from .test_ruler import receipt,rows
from .. import opening as m


class Opening(unittest.TestCase):
    def test_update_uses_a_previous_measurement(self):
        t=np.arange(m.SPAN+800)
        z=np.zeros(len(t))
        x=np.zeros(m.SPAN)
        np.testing.assert_array_equal(m.revise(x,z,z),x)
        d=np.sin(2*np.pi*t/400)*.01
        y=m.revise(x,d,z)
        np.testing.assert_allclose(y,-m.revise(x,z,d,delay=0.),atol=1.e-14)
        # Away from the start and taper, the filter has a known gain.
        phase=2*np.pi/400.
        expected=.48*.01*np.exp(-.5*(18.*phase)**2)*np.sin(phase*(t[150:700]+38.9))
        np.testing.assert_allclose(y[150:700],expected,atol=3.e-7)
        self.assertEqual(y[-1],0.)
        self.assertEqual(np.max(m.revise(x,z+10.,z)),.035)
        self.assertEqual(np.min(m.revise(x,z,z+10.)),-.035)
        with self.assertRaises(Mismatch):m.revise(x,d[:10],z)
        with self.assertRaises(Mismatch):m.revise(x,d,z+np.nan)
        with self.assertRaises(Mismatch):m.revise(z,d,z)

    def test_a_different_copy_must_see_an_error(self):
        a=np.pi*(np.arange(400)+.5)/200
        trim=.035*np.sin(a)
        x=np.zeros(m.SPAN)
        amplitude=[.035,0.]
        self.assertEqual(m.witness(1,amplitude,x,trim)[0],-1)
        self.assertEqual(m.witness(-1,amplitude,x,trim)[0],0)
        # Both paths trusting the inverted permission hides the fault.
        self.assertEqual(m.witness(-1,amplitude,x,-trim)[0],-1)
        trim[101]+=.001
        self.assertEqual(m.witness(1,amplitude,x,trim)[0],101)

    def test_restored_trials_and_cancellation(self):
        old,_=m.originals()
        meta=receipt("opening")
        episodes=meta.pop("episodes")
        builds=meta.pop("build")
        self.assertEqual(meta,m.source())
        self.assertEqual(set(builds),{"arm","fpga"})
        results=iter(rows("opening"))
        for entry,(cpu,i,seed,grid) in zip(episodes,m.cases(),strict=True):
            self.assertEqual(tuple(entry[k] for k in ("cpu","i","seed","refine")),(cpu,i,seed,grid))
            if grid==1:
                denial=entry["denial"]
                self.assertEqual(denial["frame"],247)
                self.assertNotEqual(denial["normal"],denial["corrupt"])
                self.assertEqual(denial["normal"],entry["signals"][2*m.ROUNDS+2]["history"])
            else:self.assertEqual(entry["denial"],{})
            expected=[("practice",k,1.) for k in range(m.ROUNDS)]
            expected.extend((name,m.ROUNDS,scale)
                 for scale in ((1.,) if grid!=1 else (1.,.8,1.25)) for name in ("wave","onset"))
            expected.append(("reversed",m.ROUNDS,1.))
            records=iter(entry["signals"])
            pre_by_scale={}
            profiles=set()
            for name,k,scale in expected:
                both=[]
                for sign in (1,-1):
                    row=next(results)
                    signal=next(records)
                    self.assertEqual(tuple(row[field] for field in ("cpu","i","seed","refine","method","round","sign")),
                                     tuple(map(str,(cpu,i,seed,grid,name,k,sign))))
                    self.assertEqual(float(row["scale"]),scale)
                    self.assertLessEqual(m.GF*float(row["permitted_correction_gf"]),.0350001)
                    self.assertLess(float(row["balance_nJ"]),1000.)
                    self.assertLessEqual(float(row["first_gf"]),float(row["first_peak_gf"]))
                    self.assertLessEqual(float(row["through_80ms"]),float(row["peak_80ms"]))
                    self.assertEqual(int(row["first_pass"]),int(row["reached"]=="1" and
                         (int(row["denied"])<0 or int(row["denied"])>=400) and float(row["first_gf"])<=.25))
                    if row["entire"]=="1":
                        self.assertEqual(row["first_pass"],"1")
                        self.assertEqual(row["cycles_above"],"0")
                    flag=int(row["witness_at"])
                    self.assertEqual(flag>=0,name=="reversed")
                    if name!="practice":
                        self.assertEqual(int(row["noise"]),m.REPLAY)
                        pre_by_scale.setdefault(scale,set()).add(signal["before"])
                        if name in ("onset","reversed"):profiles.add(signal["profile"])
                        else:
                            self.assertEqual(float(row["trim_gf"]),0.)
                            if seed==m.r.SEED:
                                self.assertEqual(old[cpu,i,grid,scale,sign],signal["history"])
                    both.append(signal)
                for field in ("profile","before"):self.assertEqual(both[0][field],both[1][field])
                self.assertNotEqual(both[0]["history"],both[1]["history"])
            self.assertEqual(len(profiles),1)
            self.assertTrue(all(len(v)==1 for v in pre_by_scale.values()))
            self.assertIsNone(next(records,None))
        self.assertIsNone(next(results,None))
