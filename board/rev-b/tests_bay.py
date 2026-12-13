"""Reproduce power-bay routing errors on a scratch copy before fixing the layout."""
import unittest
from design import P,G,V,A,F,OUT
from layout import Cell,Layout,MID,BOT,TOP,pt
from tests_routing import findings


class Bay(unittest.TestCase):
    def test_inline_amplifier(self):
        b=Layout(62,80)
        c=Cell(b,'IN',0,40)
        c.part('CUR',27.5,-8.25,90)
        c.part('SH',27.5,0)
        c.track('SH_LINK',['SH:4',(28.52,0),(27.825,-.695),'CUR:3'],.21)
        c.track(G,['CUR:4',(29.55,-5.35)],.32)
        c.via(G,29.55,-5.35,.55,.25)
        self.assertEqual(findings(b,'input-ground')['clearance'],1)


    def test_dump_clearances(self):
        b=Layout(60,70)
        c=Cell(b,'D1')
        c.part('OPEN2',22.5,39)
        c.part('CMP',13.25,45.5)
        c.track('.OMID',[(23.325,37.35),'OPEN2'],.24)
        c.track('.REF',['CMP:2',(9.45,44.865),(8.125,46.19)],.2)
        c.track('.DIV',[(8.45,45.185),(9.4,46.135),'CMP:3',(11.74,46.135),
                        (11.74,47.44),(11.32,47.86),(8.48,47.86)],.18)
        c.via(G,9.1,47.405,.45,.2)
        errors=findings(b,'dump-divider')
        self.assertEqual((errors['tracks_crossing'],errors['clearance']),(1,4))


    def test_same_net_wicking(self):
        from solder import check
        b=Layout(60,70)
        c=Cell(b,'D1')
        c.part('Q',30,24.5,90)
        # Drain pad ends at y=25.85. Add 0.025 mm expansion and
        # 0.150 mm barrel radius. First is inside, second just too close.
        for x,y in [(30,24),(32,26.17),(34,26.175)]:
            c.via('.SW',x,y,.6,.3)
        self.assertEqual([(r[2],r[-2]) for r in check(b.pcb)],[('9',30),('9',32)])


    def test_five_volt_to_status(self):
        b=Layout(60,60)
        c=Cell(b,'DC',10,24)
        c.part('U3',23.5,1.3,180)
        c.part('CIN3',22.4,-2.05)
        c.part('OUT1',19.25,2.75,-90)
        c.track(F,['OUT1',(20.75,1.275),(21.45,.575),'CIN3'],.57)
        self.assertEqual(findings(b,'status-clearance')['clearance'],1)


    def test_low_voltage_crossing(self):
        # A 3.3 V stitch intersecting the long SAFE12 track caused KiCad
        # to rename 14 tracks. DRC on the saved file did not report a short.
        b=Layout(72,200)
        b.via(V,55.75,80.04)
        b.track(V,[(55.38,79.67),(55.75,80.04)],.28,MID)
        b.track('SAFE12',[(55.3,68.18),(55.3,144)],.85,BOT)
        with self.assertRaisesRegex(ValueError,'net rewrite'):
            b.output(OUT/'proof-supply-rename')

    def test_regulator_enable_crossing(self):
        b=Layout(72,200)
        b.track('PG15',[(48.66,164.18),(60.26,152.58)],.23,BOT)
        c,d=Cell(b,'DRV',23,163),Cell(b,'DC',62,154)
        c.part('ENH',3.4,8,180)
        d.part('U5',0,0)
        c.part('OUT1',30.2,-5.15,-90)
        d.part('CIN',-5.25,.6,-90)
        d.via('PG15',-1.74,-1.42,.5,.22)
        d.track('PG15',['U5:2',(-1.35,-.25),(-1.74,-.64),(-1.74,-1.42)],.2)
        c.track(G,['OUT1:2',(29.45,-3.675),(29.45,-2.49)],.42)
        d.track(G,['CIN:2',(-6,2.075),(-6,3.22)],.47)
        for x,y in [(52.45,160.51),(56,157.22)]:
            b.via(G,x,y)
        errors=findings(b,'regulator-enable')
        self.assertEqual((errors['shorting_items'],errors['hole_clearance']),(2,2))


    def test_trip_routing(self):
        b=Layout(120,150)
        c=Cell(b,'LIMIT',50,96)
        c.part('CAMPS',10.85,18.6,-90)
        c.part('AMPS',16,19.6)
        c.part('LOW',7.1,19.7,180)
        c.track('ILO',['LOW',(9.3,19.7),(9.4,19.6),'AMPS:4'],.23)
        c.track(G,['CAMPS:2',(9.78,19.375)],.34)
        c.via(G,9.78,19.375,.55,.25)
        self.assertEqual(findings(b,'trip-route')['shorting_items'],3)

    def test_high_reference_on_brake_supply(self):
        b=Layout(120,150)
        c=Cell(b,'LIMIT',50,96)
        c.part('MID',7.1,17.7)
        c.track('IHI',['MID',(5.2,17.7)],.2)
        c.via('IHI',5.2,17.7,.55,.25)
        b.track('SAFE12',[(54.85,68.18),(54.85,143.55)],.85,BOT)
        with self.assertRaisesRegex(ValueError,'net rewrite'):
            b.output(OUT/'proof-brake-current')


if __name__=='__main__':
    unittest.main()
