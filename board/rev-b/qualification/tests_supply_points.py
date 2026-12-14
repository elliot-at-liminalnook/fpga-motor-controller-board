"""Probe omission, swapped feed and weak return regressions."""
import json
import unittest
from supply_points import (OUT,book,compare,extra_pins,pairs,results,spec)


class Contacts(unittest.TestCase):
    def test_operates_but_faults(self):
        item=('U1','fixture','ic','3V3',14,7,spec(14,7,3.1,3.5,3.75))
        key=('U1',14,7,'high','regen')
        row,=results({key:(3.15,3.49,3.03,3.9)},[item])
        self.assertTrue(row['normal_inside'])
        self.assertAlmostEqual(row['normal_margin_mV'],10.)
        self.assertIn('above absolute',row['fault_review'])
        self.assertIn('below operating',row['fault_review'])
        row,=results({key:(3.08,3.45,3.03,3.77)},[item])
        self.assertFalse(row['normal_inside'])
        self.assertAlmostEqual(row['normal_margin_mV'],-20.)

    def test_different_grounds(self):
        k=('U1',14,7,'study','idle')
        self.assertAlmostEqual(compare({k:(1.,2.,None,4.)},{k:(1.,2.001,None,4.)})[0],1.)
        for d in ({},{k:(1.,2.,3.,4.)}):
            with self.assertRaises(ValueError):
                compare({k:(1.,2.,None,4.)},d)

    def test_start_requirement(self):
        m='2EDN8534FXTMA1'
        item=('U1','D1.DRV',m,'SAFE12',6,3,book()[m][0])
        key=('U1',6,3,'high','idle')
        row,=results({key:(8.4,12.,7.,14.)},[item])
        self.assertFalse(row['normal_inside'])
        self.assertAlmostEqual(row['normal_margin_mV'],-200.)

    def test_pin_map(self):
        data=json.loads((OUT/'live'/'board.json').read_text())
        items=list(pairs(data))
        self.assertEqual({v[2] for v in items if v[0].startswith(('U','Y'))},set(book()))
        self.assertEqual(len({v[0] for v in items}),115)
        self.assertEqual(len(items),385)
        pts=extra_pins(items)
        self.assertIn('U103.6',pts['DRV15'])
        self.assertIn('U103.7',pts['DRV15'])
        self.assertIn('U103.18',pts['GND'])
        self.assertNotIn('U101.5',pts['DRV15'])
        self.assertIn('U102.5',pts['DRV15'])
        self.assertIn('U101.15',pts['3V3'])
        self.assertIn('J2501.60',pts['5V'])
        self.assertIn('J2502.31',pts['3V3'])
        pin=next(p for p in data['U102']['pads'] if p['pin']=='3')
        pin['net']='AU_SW'
        with self.assertRaises(ValueError):
            list(pairs(data))

    def test_unknown(self):
        with self.assertRaises(ValueError):
            list(pairs({'U7':dict(mpn='unknown',function='fixture',pads=[
                dict(pin='7',net='GND'),dict(pin='14',net='3V3')])}))


if __name__=='__main__':
    unittest.main()
