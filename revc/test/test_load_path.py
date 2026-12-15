import math
import unittest
import numpy as np
from revc import load_path as lp
from revc.held import Mismatch


class IndependentSupport(unittest.TestCase):
    def test_weight_already_taken(self):
        self.assertEqual(lp.Event(fraction=1.).result(lp.PRIMARY),(0.,lp.LOAD))
        q,m=lp.Event().result(lp.PRIMARY)
        self.assertEqual(m,2.*lp.LOAD)
        self.assertAlmostEqual(q,2.*lp.LOAD/lp.K)
        with self.assertRaises(Mismatch):lp.Event(fraction=.2,gap_deg=.1)

    def test_free_motion_then_spring(self):
        # Independently advance velocity and position until the first reversal.
        for k in (4000.,lp.K):
            for f,gap in [(0.,.15),(0.,0.),(.65,0.),(.95,0.)]:
                e=lp.Event(fraction=f,gap_deg=gap,release_J=.006)
                p=lp.replace(lp.PRIMARY,stiffness=k)
                J=.18
                q=0.
                v=math.sqrt(2.*e.release_J/J)
                dt=1.e-6
                def drag(x):
                    return f*lp.LOAD+k*max(0.,x-math.radians(gap))
                for _ in range(50000):
                    v+=.5*dt*(lp.LOAD-drag(q))/J
                    q+=dt*v
                    v+=.5*dt*(lp.LOAD-drag(q))/J
                    if v<0.:break
                self.assertLess(v,0.)
                angle,moment=e.result(p)
                self.assertAlmostEqual(q,angle,delta=2.e-9)
                self.assertAlmostEqual(drag(q),moment,delta=.00005)

    def test_matched(self):
        p=lp.PRIMARY
        f,m=lp.optimum(p,p,.05,1.,1.)
        self.assertAlmostEqual(f,.5)
        self.assertAlmostEqual(m,p.static/(1.+.55*math.sqrt(2.)))
        f,m=lp.optimum(p,p,.05,0.,1.)
        self.assertAlmostEqual(m,p.static/(1.+.55))

    def test_worst_flexibility(self):
        a=lp.PRIMARY
        x=lp.replace(a,stiffness=4000.)
        self.assertGreater(lp.optimum(a,x,.05,1.,1.)[1],lp.LOAD)
        paths=[(l,r) for l in (a,x) for r in (a,x)]
        f,m,equal=lp.robust(paths,.05,1.,1.)
        self.assertAlmostEqual(f,.5)
        self.assertAlmostEqual(equal,m)
        self.assertLess(m,lp.LOAD)
        self.assertAlmostEqual(m,a.static/(1.+.55*math.sqrt(1.+a.stiffness/x.stiffness)))

    def test_interval_and_ceiling(self):
        a=lp.Path(100,12,lp.K,.7)
        b=lp.Path(90,10,lp.K,.7)
        cases=[(lp.replace(a,stiffness=i),lp.replace(b,stiffness=j))
               for i in (4000.,lp.K) for j in (4000.,lp.K)]
        f,limit,equal=lp.robust(cases,.05,1.,1.)
        self.assertGreater(limit,lp.LOAD*1.2)
        self.assertLess(equal,lp.LOAD)
        misses=0
        for first in np.linspace(4000.,lp.K,5):
            for second in np.linspace(4000.,lp.K,6):
                left,right=lp.replace(a,stiffness=first),lp.replace(b,stiffness=second)
                for split in np.linspace(f-.05,f+.05,9):
                    for frac in (0.,.5,1.):
                        p,s=lp.transfer(left,right,limit,split,frac)
                        self.assertLessEqual(p[1],a.static+1e-8)
                        self.assertLessEqual(s[1],b.static+1e-8)
                        self.assertLessEqual(max(p[0],s[0]),math.radians(1.)+1e-8)
                        misses+=max(p[1]/a.static,s[1]/b.static)>.99999
        self.assertGreater(misses,0)

    def test_search(self):
        for p in lp.OPTIONS:
            f,m=lp.optimum(lp.PRIMARY,p,.05,1.,1.)
            brute=max(min(lp.capacity(lp.PRIMARY,p,s,.05,1.,1.)) for s in np.linspace(.10,.9,801))
            self.assertGreaterEqual(m,brute-1.e-8)
            self.assertLess(m-brute,.05)

    def test_disconnected_inertia(self):
        row,=[r for r in lp.moving() if r['support']=='90x8' and r['timing']=='mean'
             and r['scale']==.9 and r['initial_rad_s']==12.]
        self.assertAlmostEqual(row['inertia_kgm2'],.18+35.992e-6*64,places=7)
        # Gravity work must be included with the initial kinetic energy.
        self.assertAlmostEqual(row['absorbed_J'],.5*row['inertia_kgm2']*12**2+lp.LOAD*
                               math.radians(row['travel_deg']),places=5)
        self.assertGreater(row['travel_deg'],60.)

    def test_extra_power_and_mass(self):
        rows=list(lp.alternate())
        self.assertEqual(len(rows),150)
        heavy,arm=[next(r for r in rows if r['primary']==a and r['support']==b
                       and r['torque_scale']==.7) for a,b in [('100x12','90x10'),('70x8','60x8')]]
        self.assertEqual(8*(heavy['extra_g']+arm['extra_g']),11120)
        self.assertAlmostEqual(8*(heavy['extra_open_W']+arm['extra_open_W']),132.)
        self.assertAlmostEqual(8*(heavy['extra_pull_W']+arm['extra_pull_W']),1182.4)
        self.assertTrue(arm['fits_plus20'] and heavy['fits_plus20'])
