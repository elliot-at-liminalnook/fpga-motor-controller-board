import unittest
from math import radians

import numpy as np
from ..lab import passive as m,open_spice as independent


class Windings(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.fn=m.connect(m.library()[0])
        cls.first=m.snapshots()[0]

    def motor(self,**extra):
        cfg=dict(R=.06,Lq=.0003,Lu=.0007,pole=7,K=.07,angle=.3,diode=.8,bus=40.,
                 omega=350.,q=12.,u=-3.)
        cfg.update(extra)
        return cfg

    def test_legal_three_lead_solutions(self):
        # Independent phase check of the stationary-vector minimization.
        # Find one physical neutral potential consistent with each diode law.
        rng=np.random.default_rng(3556)
        counts=set()
        for step in range(512):
            a=rng.uniform(-np.pi,np.pi)
            r=self.motor(angle=a,pole=rng.choice([-7,3,7,21]),q=rng.uniform(-8.,8.),
                        u=rng.uniform(-8.,8.),omega=rng.uniform(-900.,900.))
            dt=rng.uniform(1.e-7,1.2e-4)
            path=m.Circuit()
            y,z=m.study(self.fn,r,dt,dt,path,1)
            self.assertLess(y['residual_J'],1.e-11)
            psi=[]
            leads=np.array([0.,-2.*np.pi/3,2.*np.pi/3])
            for j in [0,1]:
                i=np.array([z[k][j] for k in 'UVW'])
                self.assertLess(abs(sum(i)),1.e-13)
                theta=z['axis'][j]+leads
                terms=np.stack([np.cos(theta),-np.sin(theta)])
                flux=(2./3)*(terms@i)*[r['Lq'],r['Lu']]
                psi.append(flux@terms)
            back=r['K']*r['omega']*(2./3)*np.cos(np.mean(z['axis'])+leads)
            voltage=(psi[1]-psi[0])/dt+i*(r['R']+path.slope)+back
            high=z['terminal'][1]+r['diode']
            low=-r['diode']
            # For zero current a disconnected pole can lie anywhere between clamps.
            floors=np.where(i< -1.e-9,high,low)-voltage
            ceilings=np.where(i>1.e-9,low,high)-voltage
            self.assertLessEqual(max(floors)-min(ceilings),5.e-9)
            self.assertAlmostEqual(z['charge'][1],np.maximum(-i,0.).sum(),places=10)
            counts.add(np.count_nonzero(abs(i)>1.e-9))
        self.assertEqual(counts,{0,2,3})

    def test_lossless_and_symmetry(self):
        # At zero speed the final change in 1/2 C V² equals winding energy.
        path=m.Circuit(esr=0.,slope=0.)
        x=self.motor(omega=0.,R=0.,diode=0.)
        r,_=m.study(self.fn,x,5.e-9,.001,path)
        goal=np.hypot(x['bus'],np.sqrt(2.*r['initial_J']/path.Cdc))
        self.assertLess(abs(goal-r['cap_V']),.0002)
        self.assertAlmostEqual(r['cap_J']+r['numerical_J'],r['initial_J'],places=10)
        y,_=m.study(self.fn,dict(x,angle=x['angle']+radians(120)),5.e-9,.001,path)
        self.assertAlmostEqual(r['cap_J'],y['cap_J'],places=10)

    def test_backdrive_and_three_phase_short(self):
        x=self.motor(omega=1750.,q=0.,u=0.)
        r,_=m.study(self.fn,x)
        self.assertGreater(r['cap_V'],x['bus'])
        self.assertLess(r['shaft_J'],0.)
        z,_=m.study(self.fn,x,path=m.Circuit(short=True))
        self.assertEqual(z['cap_J'],0.)
        self.assertGreater(z['path_J'],0.)
        self.assertGreater(z['last_A'],.1)
        y,_=m.study(self.fn,dict(x,omega=0.,q=0.),path=m.Circuit(short=True))
        self.assertEqual(y['shaft_Nms'],0.)

    def test_rotor_and_failure_inputs(self):
        r,_=m.study(self.fn,self.first,path=m.Circuit(inertia=.0002))
        self.assertLess(abs(r['torque_Nm']-self.first['torque']),1.e-6)
        self.assertAlmostEqual(r['kinetic_J']-r['rotation_error_J'],r['shaft_J'],places=10)
        for bad in [dict(Lu=0.),dict(q=np.nan),dict(pole=.5),dict(omega=np.inf)]:
            with self.assertRaises(ValueError):m.study(self.fn,self.motor(**bad))
        for path in (m.Circuit(inertia=-1.),m.Circuit(Cdc=0.),m.Circuit(esr=-.01)):
            with self.assertRaises(ValueError):m.study(self.fn,self.first,path=path)
        with self.assertRaises(ValueError):independent.unpack(dict(self.first,switching=1.))
        with self.assertRaises(ValueError):independent.unpack(dict(self.first,Lu=.03))
