"""Keep the errors found by checking the non-TI power and interface parts."""
import copy
import json
import unittest
from inventory import OUT
from device_connections import verify,requirements
from device_audit import inspect,DEVICES
from transistor_pdf import vectors,evaluate,defect


class Drawings(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        where=OUT/'live'
        cls.board=json.loads((where/'board.json').read_text())
        cls.vectors=vectors()
        rows=[dict(connector=j,pin=n,schematic_alias='unused',required='NC')
              for j in ('J1','J2') for n in range(1,61)]
        # Socket contacts have their own source and defect suite.
        cls.plan=requirements(rows)

    def geometry(self,f):
        return inspect(f,{**DEVICES[f['mpn']],'vectors':self.vectors})

    def test_population(self):
        self.assertEqual(len(DEVICES),27)
        self.assertEqual(len(self.plan),137)
        self.assertEqual({code for code,_ in self.plan.values()},set(DEVICES))

    def test_top_entry_reference_height(self):
        # JST GH p2. Parentheses indicate a reference dimension.
        for n,width in ((4,8.25),(6,10.75),(8,13.25),(12,18.25)):
            part=DEVICES[f'BM{n:02d}B-GHS-TBT(LF)(SN)']
            self.assertEqual(tuple(part['envelope_mm']),(width,4.95,7.30))
            self.assertIn('reference',part['envelope_scope'])

    def test_old_stencil_rows(self):
        f=self.board['Q101']
        self.assertTrue(evaluate(f['pads'],self.vectors)['passed'])
        self.assertTrue(defect(f['pads']))

    def test_rectangular_mask(self):
        f=copy.deepcopy(self.board['Q101'])
        p=next(p for p in f['pads'] if 'F.Mask' in p['layers'] and p['xywh'][2:]==[2.8,8.7])
        p['xywh'][3]=10.10
        self.assertFalse(evaluate(f['pads'],self.vectors)['mask_covered'])
        self.assertIn('PDF vector',self.geometry(f)['mask_error'])

    def test_old_gate_driver(self):
        f=copy.deepcopy(self.board['U1101'])
        p=next(p for p in f['pads'] if p['pin']=='1')
        p['xywh']=[-2.7,-1.905,1.55,.6]
        self.assertIn('land 1',self.geometry(f)['geometry_error'])

    def test_short_terminals(self):
        for ref in ('R1913','D105','FB2401','R106'):
            with self.subTest(ref):
                f=copy.deepcopy(self.board[ref])
                next(p for p in f['pads'] if p['pin']=='1')['xywh'][2]-=.10
                self.assertIn('land 1',self.geometry(f)['geometry_error'])

    def test_unsupported_suffix(self):
        f=copy.deepcopy(self.board['D105'])
        f['mpn']='BAT54H'
        with self.assertRaisesRegex(ValueError,'ordering code'):
            verify(f,self.plan)

    def test_wrong_power_class(self):
        f=copy.deepcopy(self.board['R106'])
        f['mpn']='ERJ-P08J2R0V'
        with self.assertRaisesRegex(ValueError,'ordering code'):
            verify(f,self.plan)

    def test_reverse_or_miswire(self):
        for ref,n in [('Q1102','1'),('U1101','8'),('D105','1'),('D106','2'),('J2301','2'),
                      ('J2401','8'),('J1902','5'),('U2103','7'),('C1001','1'),('R101','4')]:
            with self.subTest(ref=ref,pin=n):
                f=copy.deepcopy(self.board[ref])
                next(p for p in f['pads'] if p['pin']==n)['net']='WRONG_NET'
                self.assertEqual(sum(bool(q['error']) for q in verify(f,self.plan)),1)

    def test_led_polarity(self):
        pins=verify(self.board['J2401'],self.plan)
        self.assertEqual([q['role'] for q in pins[8:12]],
            ['green cathode','green anode','yellow cathode','yellow anode'])

    def test_missing_shield_tab(self):
        f=copy.deepcopy(self.board['J2401'])
        f['pads'].remove(next(p for p in f['pads'] if p['pin']=='SH'))
        with self.assertRaisesRegex(ValueError,'terminal set'):
            verify(f,self.plan)

    def test_hole_location_and_size(self):
        f=copy.deepcopy(self.board['J2401'])
        next(p for p in f['pads'] if p['pin']=='SH')['drill']=[1.5,1.5]
        next(p for p in f['pads'] if not p['pin'])['xywh'][0]+=.08
        problem=self.geometry(f)['geometry_error']
        self.assertIn('drill SH',problem)
        self.assertIn('missing hole',problem)

    def test_thermistor_maximum(self):
        f=copy.deepcopy(self.board['TH101'])
        self.assertEqual(self.geometry(f)['centered_overlap_mm'],.2)
        f['pads'][0]['xywh'][2]=1.1
        self.assertIn('NTC pad maximum',self.geometry(f)['geometry_error'])

    def test_physical_rotation(self):
        for ref in ('C1001','U1101','J1901','J2401','D701','U2103'):
            f=copy.deepcopy(self.board[ref])
            f['deg']+=180
            self.assertIn('mounted center',self.geometry(f)['geometry_error'])


if __name__=='__main__':
    unittest.main()
