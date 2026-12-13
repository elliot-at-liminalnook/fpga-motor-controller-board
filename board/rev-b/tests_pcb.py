"""Held-board regressions, including a real KiCad DRC run on defective test copies."""
import unittest
from collections import Counter
from design import OUT
from layout import Layout,Cell,drc,pt,W_LEG,H_LEG
from place_leg import position


class Placement(unittest.TestCase):
    def test_supply_pin_gaps(self):
        # The two catalog DDA EPs sit 0.45 mm from four high-potential
        # pads each. A 0.6 mm blanket condition incorrectly rejects these.
        b=Layout()
        b.place('DRV.REG',25,30)
        b.place('SAFE.REG',45,30)
        b.place('IN.CUR',65,30)
        r=drc(b.output(OUT/'proof-supply'),show=0)
        self.assertEqual(Counter(v['type'] for v in r['violations']),{})
        # Move the actual pad 40 um closer to VIN. A neighboring track
        # outside the package must still hold the full 0.6 mm gap.
        b.pad('DRV.REG',9).SetPosition(pt(24.96,30))
        b.track('GND',[(21,28.5),(21,31.5)])
        b.track('SH_LINK',[(60,29),(60,31)])
        b.track('GND',[(59.3,29),(59.3,31)])
        r=drc(b.output(OUT/'proof-supply-planted'),show=4)
        gaps=[v['description'] for v in r['violations'] if v['type']=='clearance']
        self.assertEqual(sum("DDA exposed-pad spacing" in s for s in gaps),2)
        self.assertGreaterEqual(sum("Traction separation" in s for s in gaps),2)

    def test_clearance_rules(self):
        import spacing
        b=Layout()
        self.assertFalse((spacing.HOT|spacing.CABLE)-b.c.nets().keys())
        for j,(a,x,other) in enumerate([('LINK',.68,'3V3'),('BU_WIN',.67,'GND'),
                                        ('CAN_L',2.5,'A_LIVE'),('CAN_GND',2.9,'GND')]):
            y=15+j*10
            b.track(a,[(35,y),(65,y)])
            b.track(other,[(35,y+x),(65,y+x)])
        r=drc(b.output(OUT/'proof-spacing'),show=4)
        for name,count in [('Traction separation',2),('CAN cable separation',2)]:
            self.assertEqual(sum(name in v['description'] for v in r['violations']
                                 if v['type']=='clearance'),count)

    def test_mechanical_library(self):
        # Mechanical-only footprints are absent from the electrical model.
        b=Layout()
        b.holes([(8,8)])
        path=b.output(OUT/'proof-hole')
        f=path.parent/'fp-lib-table'
        original=f.read_text()
        f.write_text(''.join(x for x in original.splitlines(True) if 'MountingHole' not in x))
        r=drc(path,show=0)
        self.assertEqual([v['type'] for v in r['violations']],['lib_footprint_issues'])
        f.write_text(original)
        self.assertEqual(drc(path,show=0)['violations'],[])

    def test_connector_conflict(self):
        b=Layout()
        for rec in [('ETH.CT',279.8,114.85,-90),('ETH.J',275,116.7),
                    ('ETH.CR',273.15,127,-90),('ETH.PHY',250,121,90),
                    ('ETH.IO0',246.45,121,180),('ETH.IO1',244.6,121,180),
                    ('SENSA.CRX',245.8,92.2,180),('SENSA.TD',249.45,92.4,180),
                    ('SENSA.ADC',220.85,96.75),('SENSA.CDP',222.45,100,-90)]:
            b.place(*rec)
        r=drc(b.output(OUT/'proof-ports'),show=0)
        types=Counter(v['type'] for v in r['violations'])
        self.assertEqual(types['courtyards_overlap'],6)
        self.assertEqual(types['shorting_items'],2)
        self.assertEqual(types['pth_inside_courtyard'],1)
        self.assertEqual(types['silk_edge_clearance'],2)

    def test_timing_parts(self):
        b=Layout()
        for rec in [('PERMITA.RTEST',150.25,91.1,-90),('PERMITA.CTEST',148.15,88.95,180),
                    ('PERMITA.RARM',150.25,101.1,-90),('PERMITA.CCLOCK',148.15,98.95,180),
                    ('PROOF.CWTA',139.35,115,-90),('PROOF.WTA',141.4,112.9)]:
            b.place(*rec)
        r=drc(b.output(OUT/'proof-timing'),show=0)
        self.assertEqual(Counter(v['type'] for v in r['violations']),{'courtyards_overlap':3})

    def test_power_bay(self):
        # Original voltage divider short to the reference and collision
        # between the switching inductor and an accessible test point.
        b=Layout()
        for rec in [('IN.V3',49.7,112.5),('LIMIT.REF',52.5,113.8),
                    ('DRV.TP',47.2,163.4),('DRV.L',39.6,157.85),
                    ('D1.CDRV',19.55,32.25,-90),('D1.RG',21.6,29.75),
                    ('DC.FF',84,158.5),('DC.OUT1',81.25,156.75,-90),
                    ('IN.CL2',38,141,180),('IN.BLEED3',30,141.75)]:
            b.place(*rec)
        r=drc(b.output(OUT/'proof-power-bay'),show=0)
        types=Counter(v['type'] for v in r['violations'])
        self.assertEqual(types['courtyards_overlap'],5)
        self.assertEqual(types['shorting_items'],1)

    def test_first_power_cell(self):
        # First attempt placed bulk bypass over driver lead 8, input bypass
        # into lead 16 and diode and filter courtyards too close together.
        b=Layout(W_LEG,H_LEG)
        c=Cell(b,'AU')
        position(c)
        seed=dict(CBL=(20.3,36.9),CDL=(7.05,46.9),NEGL=(20.55,49.6),
                  DSL=(23.35,49.05),CIN=(32.75,18.35),ISOP=(31.75,20.4),
                  ISON=(33.75,20.4),CWIN=(39.6,18.5),OCIN=(39.95,20.55),
                  PGB=(70,55.8))
        for tag,(x,y) in seed.items():
            b.placed[c.key(tag)].SetPosition(pt(x,y))
        r=drc(b.output(OUT/'proof-placement'),show=0)
        findings={v['type'] for v in r['violations']}
        self.assertTrue({'courtyards_overlap','silk_overlap','silk_over_copper',
                         'shorting_items','clearance','solder_mask_bridge'}<=findings)

    def test_placement(self):
        b=Layout(W_LEG,H_LEG)
        position(Cell(b,'AU'))
        r=drc(b.output(OUT/'proof-clean'),show=0)
        self.assertEqual(Counter(v['type'] for v in r['violations']),{})


if __name__=='__main__':
    unittest.main()
