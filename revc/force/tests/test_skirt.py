"""Independent small-motion stiffness, seated guide geometry and concealed impacts."""
import unittest
import numpy as np
from dataclasses import replace
from revc.held import Mismatch
from ..flange import TALL,WIDE,EIGHT,FAIL,test as evaluate
from ..skirt import RATE,COIL
from ..skirt import FEATHER,setup,GF,FS
from ..pretension import stiffness
from ..finger import run,balance
from ..flick import Law,BOTH


class Guides(unittest.TestCase):
    def test_energy_fit(self):
        for m in (TALL,WIDE):
            a=m.sheet
            self.assertLess(abs(stiffness(a,False)/a.clamped()-1.),1.e-10)
            self.assertLess(abs(stiffness(a,order=16)/stiffness(a,order=39)-1.),1.e-10)
            self.assertGreater(stiffness(a),stiffness(a,bond=0.))
        a=replace(WIDE.sheet,film=5.e-6)
        q=a.outside/a.inside
        # The membrane estimate is the limit as bending energy vanishes.
        self.assertAlmostEqual(2.*stiffness(a,order=58)/stiffness(a,False,order=58),
                              np.log(q)*(q*q+1.)/(q*q-1.),delta=.01)

    def test_stock_units(self):
        self.assertTrue(5.2<RATE<5.3)
        self.assertAlmostEqual(RATE*.00254,.0133446648458,places=11)
        self.assertTrue(6.e-6<COIL<7.e-6)

    def test_compression_and_balance(self):
        rig,y=setup(2,FEATHER,shape=replace(FAIL,preload=0.))
        x,w,c,z,m=rig
        self.assertGreater(np.ptp(y.lace_count),1.)
        self.assertLess(max(abs(balance(y))),1.e-9)
        # Compute all four or eight separations geometrically from the
        # recorded end of each frame, independent of the contact forces.
        angles=np.arange(8)*np.pi/4.+w["lace_phase"]
        local=y.foot-y.finger+np.outer(w["laces"]*np.cos(angles),y.tilt)
        k=np.array([w["lace_k"+str(i)] for i in range(8)])
        bias=np.array([w["lace_x"+str(i)] for i in range(8)])
        force=np.maximum(0.,local+bias[:,None])*k[:,None]
        np.testing.assert_array_equal(y.lace_count,np.sum(force>0.,axis=0))
        self.assertTrue(np.all(y.lace_peak+1.e-12>=force.max(axis=0)))
        self.assertLess(max(y.lace_count),8.)
        omega=FS*w["rim_inertia"]*np.diff(y.tilt_rate)
        np.testing.assert_allclose(omega,w["rim_lever"]*y.actual[1:]-y.moment[1:],
                                   rtol=0.,atol=3.e-11)
        with self.assertRaises(Mismatch):run(x[:10],w|dict(lace_many=0.),c,z)

    def test_hard_impact(self):
        old=evaluate(2,model=None)
        fine=evaluate(2,model=None,refine=3)
        new=evaluate(2,model=EIGHT)
        self.assertGreater(old["real_gf"],6.)
        self.assertLess(old["indicated_gf"],2.)
        self.assertGreater(old["post_gf"],2.)
        self.assertGreater(fine["real_gf"],5.)
        self.assertLess(new["real_gf"],1.6)
        self.assertTrue(new["usable"])
        self.assertEqual(new["post_gf"],0.)

    def test_later_commands(self):
        law=Law("test",BOTH,.070,macro=.2,lead=.15)
        rig,y=setup(4,FEATHER,law,EIGHT)
        x,w,c,z,m=rig
        begin=m["start"]+300
        x[begin:,0]=GF*.55
        changed=run(x,w,c,z)
        for key in ("request","actual","estimated","aux_volts","amps","q"):
            np.testing.assert_array_equal(y[key][:begin],changed[key][:begin])
        self.assertGreater(max(abs(y.actual[begin:]-changed.actual[begin:])),.002)
        self.assertLess(max(abs(balance(y))),2.e-9)


if __name__=="__main__":
    unittest.main()
