"""Reject a changed shield pin, unrequested slot and exposed copper."""
from copy import deepcopy
import unittest
import shapely as s
import shield_contact as sch
from shield_plot import measure


class Shield(unittest.TestCase):
    def test_wiring(self):
        parts=sch.read(sch.OUT/'live/board.json')
        sch.assignments(parts)
        for name,pin in [('C2412','2'),('J2401','8'),('J2401','SH')]:
            edit={**parts,name:deepcopy(parts[name])}
            pad=next(p for p in edit[name]['pads'] if p['pin']==pin)
            pad['net']='CHASSIS' if name=='C2412' else 'GND'
            self.assertRaises(ValueError,sch.assignments,edit)

    def test_two_known_capacitors(self):
        row=sch.ramp(1.,20.,50.,'isolated_plates')
        self.assertEqual(row['external_V'],25.)
        self.assertEqual(row['internal_V'],25.)
        self.assertAlmostEqual(row['ideal_A'],1.25)
        case=sch.ramp(1.,20.,50.,'shield')
        self.assertIsNone(case['internal_V'])
        self.assertAlmostEqual(case['ideal_A'],2.5)
        self.assertAlmostEqual(case['stored_external_uJ'],1.25)
        self.assertRaises(ValueError,sch.ramp,1.,0.,50.,'shield')

    def test_gerbers(self):
        ch=s.box(282.99,131.,286.,134.)
        mask=s.box(281.5,131.575,282.6,133.425)
        g=s.box(281.5,131.6,282.575,133.4)
        grid=[sch.separation(ch,g,'board','F.Cu')]
        def check(foil=ch,holes=mask):
            return measure({'CHASSIS':foil,'GND':g},holes,'F.Cu',grid)
        self.assertAlmostEqual(check()['plot_gap_mm'],.415)
        self.assertAlmostEqual(check()['mask_distance_mm'],.4)
        with self.assertRaisesRegex(ValueError,'Unexpected wash'):
            check(holes=s.union(mask,sch.CLEAN))
        with self.assertRaisesRegex(ValueError,'Unexpected copper'):
            check(foil=ch-s.box(283.1,132.,283.2,132.1))
        with self.assertRaisesRegex(ValueError,'distance mismatch'):
            check(foil=ch.union(s.box(282.55,132.,284.,133.)))


if __name__=='__main__':
    unittest.main()
