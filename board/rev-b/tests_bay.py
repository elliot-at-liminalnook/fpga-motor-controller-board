"""Reproduce power-bay routing errors on a scratch copy before fixing the layout."""
import unittest
from design import P,G,V,A,F,OUT
from layout import Cell,Layout,MID,BOT,TOP,pt
from tests_routing import findings


class Bay(unittest.TestCase):
    def test_brake_neck(self):
        from collections import Counter
        from layout import drc,rect
        from power_copper import fields
        def make(right):
            b=Layout(60,56)
            c=Cell(b,'D2',60,56,180)
            c.zone('.SW',[TOP,MID,BOT],[(22.8,9),(25.5,6.3),(32.7,6.3),(35.5,9.1),(35.5,15.65),
                                    (44.95,15.65),(47,17.7),(47,21.83),(37,21.83),(36.15,22.68),
                                    (36.15,26.92),(22.8,26.92)],6,.28)
            c.zone(P,[TOP,MID,BOT],[(37.4,6),(50,6),(52.5,8.5),(52.5,37.5),(45,45),(45,49.15),
                                 (36.38,49.15),(36.38,35),(36.72,34.65),(36.72,23.2),(37.6,22.32),
                                 (47.5,22.32),(47.5,17.32),(45.35,15.17),(37.4,15.17)],6,.34)
            fields(c,'.SW',35.7,18.15,0,1.1,8)
            fields(c,'.SW',37.85,21.33,1.17,0,8)
            fields(c,P,37.3,22.72,1.05,0,10)
            c.zone(P,BOT,rect(.6,.6,right,54),2,.65,.6)
            path=b.output(OUT/'proof-neck')
            res=drc(path,refill=True,save=True,show=0)
            return Counter(v['type'] for v in res['violations'])
        self.assertEqual(make(59)['connection_width'],1)
        self.assertEqual(make(27)['connection_width'],0)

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
        # The updated transistor has unnumbered, shaped windows over
        # copper pad 9. Check both the copper edge and mask distance.
        tab=b.pad('D1.Q',9)
        self.assertEqual(tab.GetNetname(),'D1_SW')
        self.assertAlmostEqual(tab.GetBoundingBox().GetBottom()/1e6,25.85,places=5)
        result=check(b.pcb)
        self.assertEqual([(r[2],r[-2]) for r in result],[('',30),('',32)])
        self.assertAlmostEqual(result[1][0],.145,places=5)


    def test_five_volt_to_status(self):
        b=Layout(60,60)
        c=Cell(b,'DC',10,24)
        # The original error is on the earlier six-pin device. Keep
        # exactly that footprint and pin 5 assignment in this case.
        fp=b.land('U902','TLV62569PDDCR','RevBH:TI_DDC0006A_SOT-23-6_Thin',33.5,25.3,180)
        for p in fp.Pads():
            label=('5V','GND','DC_SW33','5V','PG33','DC_FB33')[int(p.GetNumber())-1]
            p.SetNet(b.net(label))
        c.part('CIN3',22.4,-2.05)
        c.part('OUT1',19.25,2.75,-90)
        c.track(F,['OUT1',(20.75,1.275),(21.45,.575),'CIN3'],.57)
        self.assertEqual(findings(b,'status-clearance')['clearance'],1)


    def test_bad_3v3_output_location(self):
        # The 1210 replacement landed on PG33 in the first placement.
        b=Layout(112,170)
        c=Cell(b,'DC',62.,154.)
        c.part('COUT3',34.75,0,-90)
        b.track('PG33',[(91.25,152.15),(103.55,152.15)],.16)
        # With a floating end KiCad reassigns the track on reload.
        with self.assertRaisesRegex(ValueError,"net rewrite.*'PG33', '3V3'"):
            b.output(OUT/'proof-pg-rewrite')
        # Anchor PG at the far end as on the routed board. This preserves
        # both net labels so DRC itself must find the copper/mask conflict.
        fp=b.land('X1','PG33','TestPoint:TestPoint_Pad_D1.0mm',91.25,152.15,0)
        for p in fp.Pads():
            p.SetNet(b.net('PG33'))
        result=findings(b,'short-output-monitor')
        self.assertEqual(result['shorting_items'],1)
        self.assertEqual(result['solder_mask_bridge'],1)

    def test_sequence_ground_hole(self):
        from solder import check
        # A ground via centered in a neighboring ground land passes
        # electrical DRC but can drain solder from C906.
        b=Layout(112,170)
        c=Cell(b,'DC',62.,154.)
        c.part('OUT1',19.25,2.75,-90)
        c.via(G,20.32,4.75)
        self.assertEqual([r[1:3] for r in check(b.pcb)],[('C906','2')])

    def test_sequence_return_crossing(self):
        # A via moved inside the brake continuity trace D2_PRESENT.
        b=Layout(112,170)
        c=Cell(b,'DC',62.,154.)
        c.via(G,29.6,-6.05)
        c.track(G,[(29.6,-4.8),(29.6,-6.05)],.32)
        b.track('D2_PRESENT',[(83.25,156.45),(92.65,147.05)],.16,BOT)
        with self.assertRaisesRegex(ValueError,'net rewrite'):
            b.output(OUT/'proof-detector-crossing')

    def test_logic_regulator_pins(self):
        b=Layout(50,40)
        c=Cell(b,'DC',5.,15.)
        c.part('U3',23.5,1.3)
        self.assertEqual([c.signal('U3',n) for n in range(1,9)],
                        ['5V','GND','GND','DC_FB33','3V3','PG33','DC_SW33','DC_EN33'])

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

    def test_filter_pulldown(self):
        b=Layout(120,150)
        c=Cell(b,'LIMIT',50,96)
        c.part('FAIL',15.7,24.05)
        c.part('AMPS',16,19.6)
        c.track('IMON',['AMPS:5',(14.5,20.25),(14.875,20.625),'FAIL'],.23)
        c.track('IHI',[(14.5,21.55),'AMPS:7'],.20)
        c.via('IHI',14.5,21.55,.55,.25)
        counts=findings(b,'filter-short')
        self.assertEqual((counts['shorting_items'],counts['hole_clearance']),(1,1))

    def test_branch_sample_breakout(self):
        b=Layout(120,150)
        c=Cell(b,'LIMIT',50,96)
        c.part('LHR',8,9.4,180)
        c.part('LHF',8,11.4,180)
        fp=b.land('X4','BR_ZERO','TestPoint:TestPoint_Pad_D1.0mm',56.1,106.30,0)
        fp.SetBoardOnly(True)
        self.assertEqual(findings(b,'filter-port')['courtyards_overlap'],2)

    def test_fail_via_vs_branch(self):
        b=Layout(120,150)
        c=Cell(b,'LIMIT',50,96)
        c.part('FAIL',15.7,24.05)
        c.track(G,['FAIL:2',(17.65,24.05)],.26)
        c.via(G,17.65,24.05,.5,.22)
        c.part('IS',7.1,21.7)
        c.track('BR_I',['IS',(6.275,24.18),(12.25,24.18)],.21)
        c.via('BR_I',12.25,24.18,.5,.22)
        b.track('BR_I',[(62.25,120.18),(86.8,120.18)],.21,MID)
        counts=findings(b,'filter-sense-via')
        self.assertEqual((counts['shorting_items'],counts['hole_clearance']),(1,1))

    def test_pull_via_vs_reference(self):
        b=Layout(120,150)
        c=Cell(b,'LIMIT',50,96)
        c.part('FAIL',15.7,24.05)
        c.part('REF',16,26.5)
        c.track('REF_2V5',[(14.95,25.55),'REF',(18.575,25.55)],.27)
        c.track(G,['FAIL:2',(17.5,25.025)],.26)
        c.via(G,17.5,25.025,.5,.22)
        self.assertEqual(findings(b,'filter-reference')['clearance'],1)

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
