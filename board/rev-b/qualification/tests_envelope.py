"""Mechanical failure regressions use disposable coordinates."""
import json
import math
import unittest
from envelope import Body,OUT,gap,mating,panel_result,place,proximity


class Envelope(unittest.TestCase):
    def test_extra_plastic(self):
        from mold import extra,limits,extent
        from devices import DEVICES
        self.assertEqual(DEVICES['BAT54H,115']['envelope_mm'][0],3.6)
        self.assertEqual(DEVICES['2EDN8534FXTMA1']['envelope_mm'][1],5.48)
        self.assertEqual(extra('DWN0036A')[:2],(.25,.15))
        with self.assertRaises(ValueError):
            limits('DBZ0003A','Mold flash shall not exceed 0.15 mm per side')
        with self.assertRaises(ValueError):
            extra('NEW')
        dims=json.loads((OUT/'live'/'ti.json').read_text())['devices']['LM4050AEM3-2.5/NOPB']
        self.assertEqual(extent(dims)[0],(2.64,3.54,1.12))

    def test_old_voltage_reference_fit(self):
        from dataclasses import replace
        from mold import support
        fixture=dict(deg=0.,side='top',mpn='test',dnp=False)
        a=place(dict(fixture,ref='R1333',x=65.7,y=120.05),(1.7,.90,.55),(0,0),'')
        b=place(dict(fixture,ref='U1301',x=66.,y=122.5),(2.64,3.54,1.12),(0,0),'')
        self.assertLess(gap(a,b)-a.tol-b.tol,0.)
        narrow=replace(b,w=1.90)
        result=support((a,narrow))
        self.assertGreater(result['lower_mm'],.002)
        self.assertLess(result['upper_mm'],.003)
        moved=replace(a,y=119.55)
        self.assertGreater(gap(moved,b)-moved.tol-b.tol,.47)
        self.assertGreater(support((moved,narrow))['lower_mm'],.50)
        self.assertLess(support((moved,narrow),.01)['upper_mm'],.503)
        with self.assertRaises(ValueError):
            support((a,narrow),0.)

    def test_panel(self):
        def jack(x):
            return {'J2401':dict(deg=0.,mpn='7499010121A',
                       pads=[dict(pin='',x=x+8.89) for _ in range(2)])}
        old=panel_result(jack(273.9))
        self.assertEqual(old['panel_gap_mm'],-2.44)
        self.assertEqual(old['adverse_gap_mm'],-2.99)
        tight=panel_result(jack(276.8))
        self.assertGreater(tight['panel_gap_mm'],0.)
        self.assertLess(tight['adverse_gap_mm'],0.)
        current=panel_result(jack(277.9))
        self.assertEqual(current['panel_gap_mm'],1.56)
        self.assertEqual(current['adverse_gap_mm'],1.01)
        self.assertEqual(current['side_at_max_body_mm'],.075)

    def test_live_jack(self):
        data=json.loads((OUT/'live'/'board.json').read_text())
        self.assertGreater(panel_result(data)['adverse_gap_mm'],0.)

    def test_rotate_center(self):
        src=dict(ref='U1',deg=-90.,x=25.,y=30.,side='top',mpn='test',dnp=False)
        d=place(src,(1.,2.,.6),(1.,2.),'fixture')
        self.assertEqual((d.x,d.y,d.w,d.h),(23.,31.,2.,1.))
        self.assertGreater(d.tol,.1)
        for s in (dict(src,side='bottom'),dict(src,deg=1.)):
            with self.assertRaises(ValueError):
                place(s,(1.,2.,.6),(1.,2.),'fixture')

    def test_geometry(self):
        p=Body('A','trial',0.,0.,0.,2.,2.,3.)
        q=Body('B','trial',4.,5.,0.,2.,2.,3.,True)
        r=Body('C','trial',0.,0.,5.,2.,2.,3.,True)
        self.assertEqual(gap(p,q),4.)
        self.assertEqual(gap(p,q),gap(q,p))
        self.assertEqual(gap(p,r),2.)
        self.assertAlmostEqual(gap(q,r),math.hypot(math.sqrt(41.)-2.,2.))
        rec=proximity([p,q,r])
        self.assertEqual(rec['all_pairs'],3)
        self.assertEqual(len(rec['checks']),2)

    def test_extra_boss(self):
        p=Body('SOM','module',0.,0.,.4,23.,18.,3.1)
        q=Body('J2502','component',0.,6.985,0.,14.8,3.58,1.6,mpn='fixture')
        r=Body('H2','module post',9.525,6.985,0.,5.,5.,1.5,True)
        for body in (q,r):
            self.assertTrue(mating(body,p))
            self.assertTrue(mating(p,body))
        self.assertFalse(mating(q,r))
        self.assertEqual(gap(q,r),0.)

    def test_thermal_interface(self):
        pad=Body('PadA','interface',173.,48.,-2.6,218.,32.,1.)
        sink=Body('BarA','cooler',173.,48.,-7.91,218.,32.,5.31)
        cable=Body('J101','rear lead',86.45,24.95,-4.6,7.,7.,3.,True)
        self.assertTrue(mating(pad,sink))
        for obj in (pad,sink):
            self.assertFalse(mating(obj,cable))
            self.assertAlmostEqual(gap(obj,cable),3.55)


if __name__=='__main__':
    unittest.main()
