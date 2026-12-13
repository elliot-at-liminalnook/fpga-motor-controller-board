"""KiCad copper regression cases. All destructive injections are confined to out/proof-*."""
from collections import Counter
import unittest
from design import OUT,G,A,V,P
from layout import Layout,Cell,W_LEG,H_LEG,drc,pt,MID,rect
from place_leg import position


def findings(b,key):
    path=b.output(OUT/('proof-'+key))
    return Counter(v['type'] for v in drc(path,show=0)['violations'])


class Copper(unittest.TestCase):
    def test_fixture_tabs(self):
        b=Layout(W_LEG,H_LEG+4)
        for i,x in enumerate((3.25,5.05,19.35,21.25,60.45,62.25)):
            f=b.land(f'X{i}','trial','TestPoint:TestPoint_Pad_D1.0mm',x,78,0)
            f.SetBoardOnly(True)
        self.assertEqual(findings(b,'fixture')['courtyards_overlap'],3)

    def test_sample_clock_hits_stitch(self):
        # A 3.3 V interplane stitch, with neither plane filled yet, was
        # absorbed by the clock line instead of flagging a spacing error.
        b=Layout(W_LEG,H_LEG)
        c=Cell(b,'AU')
        c.part('MOD',32.75,10.85,90)
        clocks_path=[(32.115,7.35),(24.85,7.35),(13.65,18.55),(13.65,74.95)]
        c.track('.MCLK',['MOD:7',clocks_path[0]],.17)
        c.via('.MCLK',*clocks_path[0])
        c.track('.MCLK',clocks_path,.17,'B.Cu')
        c.via(V,14,73.1)
        with self.assertRaisesRegex(ValueError,'net rewrite'):
            b.output(OUT/'proof-stitch')

    def test_touching_repeated_rail(self):
        b=Layout(160,76)
        for x in (2,78):
            b.zone(A,MID,rect(x,74,x+76,75.6),4,.3)
        self.assertGreaterEqual(findings(b,'abut')['zones_intersect'],1)

    def test_sense_exit(self):
        b=Layout(W_LEG,H_LEG)
        c=Cell(b,'AU')
        c.part('SH',36.5,24.5,180)
        c.part('CWIN',39.6,18.5,180)
        c.part('COA',37.05,19.05,-90)
        c.track('.V5ISO',[(39.095,17.18),(37.962,18.313),'COA'],.38)
        c.track('.SENSE_I',['SH:4',(35.5,24.5),(35.5,23.25),(34.68,22.43)],.22)
        result=findings(b,'sense-exit')
        self.assertEqual((result['shorting_items'],result['clearance']),(1,1))

    def test_bias_status_corner(self):
        b=Layout(W_LEG,H_LEG)
        c=Cell(b,'AU')
        c.part('BIAS',62.5,49.6,180)
        c.track('.BIAS_BAD',['BIAS:3',(68.08,53.825),(68.95,54.695)],.22)
        self.assertEqual(findings(b,'bias-status')['shorting_items'],1)

    def test_save_can_rename_unanchored_tracks(self):
        # On 10.0.8 both copper features without pads were silently renamed
        # to AU_SW on save. Require the independently recorded nets to win.
        b=Layout(W_LEG,H_LEG)
        c=Cell(b,'AU')
        c.track('.SW',[(50.7,34.925),(50.175,34.4),(49.2,34.4)],.66)
        c.track('.GH',[(52.825,33.85),(50.1875,33.85),(50.1875,32.7)],.46)
        with self.assertRaisesRegex(ValueError,'net rewrite'):
            b.output(OUT/'proof-save')

    def test_snubber_to_clamp(self):
        b=Layout(W_LEG,H_LEG)
        c=Cell(b,'AU')
        position(c)
        c.track('.SW',[(50.7,34.925),(50.175,34.4),(49.2,34.4)],.66)
        c.track('.GH',[(52.825,33.85),(50.1875,33.85),(50.1875,32.7)],.46)
        self.assertEqual(findings(b,'clamp')['shorting_items'],4)

    def test_first_bridge(self):
        b=Layout(W_LEG,H_LEG)
        c=Cell(b,'AU')
        position(c)
        b.placed['AU.OFFH'].SetPosition(pt(51.1,33.15))
        c.track('.SW',['SCH:2',(50.7,33.85),(50.35,33.5),(45.4,33.5)],.6)
        c.track(G,['SCL:2',(23.05,39.075)],.8)
        c.via(G,31.96,40.18)
        c.via('.SW',32,39)
        c.via('.SW',40.7,26.45)
        c.via('.SW',40.6,26.85)
        v=findings(b,'bridge')
        self.assertEqual(v['hole_to_hole'],1)
        self.assertEqual(v['shorting_items'],3)
        self.assertGreaterEqual(v['clearance'],3)
        self.assertGreaterEqual(v['solder_mask_bridge'],3)

    def test_wire_moved_too_far(self):
        # Keep the motor lead away from both split sensing contacts and
        # the amplifier. The old thermistor ground via blocks the move.
        for key,x,y,errors in [('middle',26.8,24.4,{'courtyards_overlap','clearance'}),
                               ('short',28.1,24.6,{'courtyards_overlap','shorting_items','solder_mask_bridge'}),
                               ('spread',27.75,24.6,{'courtyards_overlap','solder_mask_bridge','clearance'})]:
            b=Layout(W_LEG,H_LEG)
            c=Cell(b,'AU')
            c.part('CMA',29.05,19.15,-90)
            c.part('ISOP',31.75,20.85,90)
            c.part('MOTOR',x,y)
            c.via(G,22.825,28.3)
            v=findings(b,'lead-'+key)
            self.assertTrue(set(v)>=errors,(key,v))
            self.assertEqual(v['courtyards_overlap'],2)

    def test_clock_return(self):
        from leg_routes import critical,apply
        from layout import xy,k
        import math
        b=Layout(W_LEG,H_LEG)
        c=Cell(b,'AU')
        position(c)
        critical(c)
        apply(c)
        vias=[(v.GetNetname(),xy(v.GetPosition())) for v in b.pcb.GetTracks()
              if isinstance(v,k.PCB_VIA)]
        for n,p in vias:
            if n in ('AU_SD','AU_MCLK'):
                d=min(math.dist(p,q) for m,q in vias if m=='GND')
                self.assertLessEqual(d,1.,(n,p,d))


if __name__=='__main__':
    unittest.main()
