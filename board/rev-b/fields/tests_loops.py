"""Independent geometry and circuit current checks for the switching study."""
import math
import unittest
import numpy as np
import shapely as s
from loop_basis import Circuit,window,crop,Metal,LEGS,model


class LoopCheck(unittest.TestCase):
    def test_brake_hole_on_window(self):
        # Cropping D1 at y=48.000 mm was tangent to three 0.30 mm
        # drills. The partial cut prevented conforming triangulation.
        c=Circuit('D1')
        pts=[(x,47.85,.30,'',range(6)) for x in (30.25,31.85,33.45)]
        g=s.box(20,13,50,56)
        for x,y,d,*_ in pts:
            g=g.difference(s.Point(x,y).buffer(d/2,quad_segs=12))
        pads={k:s.box(24,17,48,37.325) for p in c.ports.values() for a in p.values() for k in a}
        m=Metal('GND',[g]*6,pts,pads)
        limits,grid=window(c,10.,.125,lambda n:m)
        self.assertGreater(limits[3],48.025)
        reduced=crop(m,limits)
        self.assertEqual(len(reduced.barrels),3)
        self.assertGreaterEqual(len(reduced.layers[0].interiors),3)
        self.assertGreaterEqual(grid.bottom,limits[3]+.25)

    def test_switch_sense(self):
        for tag in (*LEGS,'D1','D2'):
            c=Circuit(tag,bulk=True)
            p=tag+'.'
            phase=tag in LEGS
            cap=p+('DC0' if phase else 'CHF')
            a=p+('QH' if phase else 'CLAMP')
            b=p+('QL' if phase else 'Q')
            net=tag+'_SW'
            def check(key,n,name,current):
                part=model().parts[key]
                pin=part.ref+'.'+str(n)
                self.assertEqual(part.net(n),name)
                self.assertEqual(c.current[name][pin][c.names.index(cap.split('.')[1])],current)
            check(cap,1,'LINK',1.)
            check(a,9,'LINK',-1.)
            check(a,2,net,1.)
            check(b,9,net,-1.)
            check(b,2,'GND',1.)
            check(cap,2,'GND',-1.)
            if phase:
                h,l=c.devices[-2:]
                self.assertEqual(h.direction[c.names.index('SNL')],0.)
                self.assertEqual(l.direction[c.names.index('SNH')],0.)
                self.assertEqual(c.count,9)
            else:
                self.assertIn('CL',c.names)
                self.assertEqual(c.count,3)


    def test_common_inductance(self):
        from division import split
        # Both branches share 12 nH. Each independent arm contributes
        # 2 nH and 6 milliohms. At 10 MHz two 1 uF capacitors in parallel
        # present half the reactance of one. Mutual L must survive.
        for n in [2,4]:
            z,j=split([10.],np.eye(n)*6,np.eye(n)*2.+12.,np.full(n,1000.))
            w=20.*math.pi
            expected=6/n+1j*(w*(12.+2./n)-1.e3/(w*n))
            self.assertAlmostEqual(abs(z[0]-expected),0.,places=8)
            np.testing.assert_allclose(j,1/n,atol=1.e-11)
        f=np.array([.5,2.,8.])
        cap=np.array([2000.,200.])
        w=2j*np.pi*f
        z,j=split(f,np.diag([5.,10.]),np.diag([1.,8.]),cap)
        a,b=5.+w+500./w,10.+w*8+5000./w
        np.testing.assert_allclose(z,a*b/(a+b),atol=1.e-9)
        np.testing.assert_allclose(j[:,0],b/(a+b),atol=1.e-11)

    def test_input_drive(self):
        for leg in (*LEGS,'D1','D2'):
            c=Circuit(leg,bulk=True,gates=True)
            if leg in LEGS:
                for side in 'HL':
                    part=model().parts[leg+'.DRV'+side]
                    for k,n,sign in [(4,'ON',1),(6,'OFF',1),(7,'CL',1),(8,'CL',-1),(8,'OFF',-1),(5,'ON',-1)]:
                        node=part.ref+'.'+str(k)
                        self.assertEqual(c.current[part.net(k)][node][c.names.index(n+side)],sign)
                self.assertEqual(c.count,15)
            else:
                self.assertEqual(c.count,5)
                self.assertIsNone(c.devices[-2].gate)

    def test_voltage_curve(self):
        from link_caps import POWER,BRAKE,DAMP
        # The KEMET p2 plot loses about two thirds of nominal at 50 V.
        self.assertAlmostEqual(POWER.factor(50.),1.-315./477.5,places=8)
        self.assertTrue(.36<BRAKE.factor(50.4)<.38)
        self.assertTrue(.27<DAMP.factor(60.3)<.31)
        for part in POWER,BRAKE,DAMP:
            self.assertEqual(part.factor(0.),1.)
            with self.assertRaises(ValueError):
                part.factor(100.)


if __name__=='__main__':
    unittest.main()
