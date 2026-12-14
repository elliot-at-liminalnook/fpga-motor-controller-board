"""Drawing controls. The planted values are taken from the 75b745b PCB."""
import math
import unittest
from drawings import pattern
from case_orientation import compare_socket


class Drawings(unittest.TestCase):
    def test_flexible_termination(self):
        # Table 3B with the reviewed 0805 pitch correction versus generic lands.
        for size,c,y,x,old in [('0805',.95,1.24,1.56,(.95,1.,1.45)),
                               ('1210',1.49,1.42,2.91,(1.475,1.15,2.70))]:
            ref=pattern('KEMET_C_'+size+'_FO')['pads']
            self.assertEqual(set(ref),{'1','2'})
            for j,factor in [('1',-1.),('2',1.)]:
                self.assertLess(math.dist(ref[j],(factor*c,0.,y,x)),1.e-8)
                self.assertGreater(math.dist(ref[j],(factor*old[0],0.,*old[1:])),.20)

    def test_standard_termination(self):
        ref=pattern('KEMET_C_1206_B')['pads']
        self.assertLess(math.dist(ref['2'],(1.5,0.,1.15,1.8)),1.e-8)
        self.assertLess(math.dist(ref['1'],(-1.5,0.,1.15,1.8)),1.e-8)

    def test_cathode(self):
        lands=pattern('D_SOD-323_Vishay')['pads']
        # The stock 0.60 x 0.45 mm pad is narrower than the maker land.
        for n,d in [('1',-1.),('2',1.)]:
            x,y,w,h=lands[n]
            self.assertAlmostEqual(x,1.20*d)
            self.assertAlmostEqual(y,0.)
            self.assertEqual(h,.6)
            self.assertEqual(w,.8)
            self.assertGreater(w*h,.60*.45)

    def test_shield_clips(self):
        shield=[(x,y) for n,x,y,d in pattern('RJ45_Wuerth')['drill'] if n=='SH']
        self.assertAlmostEqual(math.dist(*shield),16.)
        self.assertGreater(abs(15.8-math.dist(*shield)),.1)

    def test_stencils(self):
        old=16*1.65*2.10
        p=pattern('PG_HSOF8')['paste']
        holes=[(x,y) for x,y,w,h,s in p if s=='circle' and w==h==1.]
        self.assertEqual(len(set(holes)),42)
        # The rotated tab faces +X. Negative was a drawing-transcription
        # error that put a row of solder on the leads.
        self.assertTrue(all(x-.5>=-1.35 and x+.5<=6.65 and abs(y)+.5<=5.05 for x,y in holes))
        self.assertAlmostEqual(max(x for x,y in holes)-(-5.25),5.79+5.29)
        self.assertEqual([sum(1 for xx,y in holes if xx==x) for x in sorted({x for x,y in holes})],
                         [8,8,6,6,6,8])
        self.assertGreater(old/(math.pi/4*len(holes)),1.68)
        self.assertLess(old/(math.pi/4*len(holes)),1.69)
        self.assertGreater(min(math.dist(a,b) for a in holes for b in holes if a!=b),1.1999)
        for u in ('mask','paste'):
            req=pattern('TI_DDA0008B')[u][0]
            self.assertEqual(req[2:4],(2.71,3.4))
            self.assertNotEqual(req[2:4],(2.6,3.1))
        req=pattern('TI_RMQ0024A')
        self.assertEqual(req['pads']['1'],(-1.475,-.9,.45,.2))
        self.assertGreater(req['paste'][0][2],1.53)

    def test_brake_driver_uses_its_own_rows(self):
        # Figure 25, 2EDN8534F, instead of the narrower TI lead.
        pads=pattern('Infineon_PG-DSO-8')['pads']
        self.assertEqual(pads['1'],(-2.765,-1.905,1.47,.65))
        self.assertEqual(pads['8'],(2.765,-1.905,1.47,.65))
        self.assertNotEqual(pads['1'],pattern('TI_D0008A')['pads']['1'])

    def test_half_turn_and_translation(self):
        data={(k,str(i+1)):((i//2-14.5)*.4,base+(-1,1)[i%2]*1.54)
              for k,base in [('J1',6.985),('J2',-6.985)] for i in range(60)}
        holes=[(x,y) for x in (-9.525,9.525) for y in (-6.985,6.985)]
        origin={n:(30+x,15+y) for n,(x,y) in data.items()}
        self.assertTrue(compare_socket(data,origin,holes)['accepted'])
        rotated={n:(-x,-y) for n,(x,y) in data.items()}
        self.assertFalse(compare_socket(rotated,origin,holes)['accepted'])
        origin.pop(('J1','1'))
        with self.assertRaises(ValueError):
            compare_socket(data,origin,holes)


if __name__=='__main__':
    unittest.main()
