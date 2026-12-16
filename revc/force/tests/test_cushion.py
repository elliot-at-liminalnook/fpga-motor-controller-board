"""Energy gradients, forced impulses and momentum with a folded guide."""
import unittest
import numpy as np
from scipy.linalg import expm
from revc.held import Mismatch
from ..cushion import Locked,BUMP
from ..fold import BASE
from ..seating import PAIR,SECOND,UNEVEN,ALIGNED,describe
from ..sleeve import PILOT,depth,tangent
from ..unseen_motion import result
from ..finger import FS,run,balance,INPUT


class Cushion(unittest.TestCase):
    def test_equilibrium(self):
        for s in (PAIR,SECOND,UNEVEN,ALIGNED):
            def report(x):return s.loads(x,4.,.002,2.)
            pos=np.array([.0001,.0013,.00005])
            gradient=np.array([(report(pos+h)["potential"]-report(pos-h)["potential"])/2.e-9
                                 for h in np.eye(3)*1.e-9])
            np.testing.assert_allclose(gradient,report(pos)["residual"],rtol=1.e-8,atol=2.e-9)
        bad=describe(PAIR,4.,.003,0.)
        self.assertGreater(abs(bad["tilt_deg"]),25.)
        self.assertEqual(bad["min_N"],0.)
        self.assertLess(abs(describe(ALIGNED,4.,.003,0.)["tilt_deg"]),1.)

    def test_moving_mass(self):
        # Independently integrate kinetic energy for arbitrary end
        # velocities. Include both pairs, curved shape and linear coil.
        b=BASE
        self.assertAlmostEqual(b.total,b.base+b.moving+2.*b.shared,places=13)
        u,w=np.polynomial.legendre.leggauss(7)
        u=.5*(u+1.)
        w*=.5
        j=(3.-2.*u)*u*u
        for a,f in ((2.,-3.),(.5,.5),(0.,3.)):
            v=.5*(a+f)
            double=2.*b.bank.kg*(w@((a+j*(v-a))**2+(v+j*(f-v))**2))
            double+=1.e-6*(b.tip_mg*f*f+b.return_mg*v*v+b.coil_mg*(w@(a+u*(f-a))**2))
            self.assertAlmostEqual(double,b.base*a*a+b.moving*f*f+2.*b.shared*a*f,places=13)

    def test_dynamic_stiffness(self):
        for coupling in (0.,.00015):
            m=Locked((.011,.001,.00031),(9000.,3.e5,1.e3,3.e4),(.5,.12,.15,1.2),coupling)
            A=m.system()
            rows=[0,1,2,4,5,6]
            for freq in (0.,80.,820.,15000.):
                s=2j*np.pi*freq
                v=np.zeros(9,dtype=complex)
                v[3],v[7]=1.,s
                v[rows]=np.linalg.solve(s*np.eye(6)-A[np.ix_(rows,rows)],(A@v)[rows])
                self.assertLess(abs(A[8]@v-m.impedance(s)),5.e-9)
            T=expm(A/FS)
            x=np.zeros(9)
            path=np.random.default_rng(9832).normal(size=88)*2.e-6
            actual=[]
            for speed in np.diff(path)*FS:
                x[7:]=speed,0.
                x=T@x
                actual.append(x[8]*FS)
            np.testing.assert_allclose(actual,m.response(path),atol=1.e-12,rtol=1.e-11)


class Sleeve(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rig,cls.y=result(2,BUMP,change=PILOT.apply)

    def test_work_momentum_and_force(self):
        x,w,c,z,meta=self.rig
        y=self.y
        j=meta["first"]+BUMP.start
        k=j+BUMP.length
        self.assertLess(max(abs(balance(y)))*1.e9,.2)
        self.assertGreater(w["common_mass"],.00005)
        b=np.diff(y.foot_speed)*FS
        f=np.diff(y.speed)*FS
        force=y.actual[1:]+y.dead_load[1:]+w["tip_mass"]*b+w["face_mass"]*f
        # The beam sees both contributions from the shared inertia.
        self.assertGreater(max(abs(force-y.beam_force[1:])),.005)
        force+=w["common_mass"]*(b+f)
        np.testing.assert_allclose(y.beam_force[1:],force,rtol=1.e-10,atol=5.e-10)
        # Use a stationary pre-load for the independent inverse.
        part=slice(j-60,j)
        surface=x[part,list(INPUT).index("surface")]
        residual=y.face_mean[part]-surface-depth(y.actual[part],w)
        self.assertLess(max(abs(residual)),2.e-8)
        linear=tangent(w,BUMP.load,y.reaction_k[j])
        path=BUMP.motion(meta["i"],meta["seed"],len(y)-meta["first"])
        locked=linear.response(path[BUMP.start:BUMP.end+1])
        self.assertLess(max(abs(y.actual[j:k]-y.actual[part].mean()-locked)),.003)

    def test_invalid_physics(self):
        x,w,c,z,_=self.rig
        for d in (dict(common_mass=.02),dict(power=.4),dict(skin=-.1),
                  dict(skin_turn=0.),dict(g1=.1),dict(skin=0.)):
            with self.assertRaises(Mismatch):run(x[:10],w|d,c,z)
