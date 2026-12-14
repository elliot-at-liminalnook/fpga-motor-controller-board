"""Negative controls for order codes, IC package drawings and shutdown pins."""
import copy
import json
import unittest
from inventory import OUT
from ti import order_row,SPECS
from ti_audit import inspect,area_ratio
from ti_connections import verify,requirements,polarity_paths


class Qualification(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plan=requirements()
        cls.library={key:dict(sheet=sheet,roles=roles.split(),package=code)
                     for key,sheet,code,*_,roles in SPECS}
        cls.board=json.loads((OUT/'live'/'board.json').read_text())

    def check_pins(self,f):
        return [q for q in verify(f,self.library[f['mpn']],self.plan)
                if not q['label_ok'] or not q['connection_ok']]

    def test_order_ambiguous(self):
        lines=('REF3425IDBVR Active Production null (null) | 3000 Level-2-250C-1 YEAR -40 to 125 19ED\n'
               'REF3425IDBVR.B Active Production SOT-23 (DBV) | 6 3000 Level-2-250C-1 YEAR -40 to 125 19ED')
        self.assertEqual(order_row(lines,'REF3425IDBVR','DBV',6)['reflow_peak_C'],250)
        for page in (lines.replace('.B ','.C '),lines.replace(' | 6 ',' | 5 '),
                     lines.replace('DBVR ','DBVR.B '),lines.replace('125 19ED\n','125 ABC\n')):
            with self.assertRaises(ValueError):
                order_row(page,'REF3425IDBVR','DBV',6)
        # A complete but unrelated second row cannot supply the missing code.
        with self.assertRaises(ValueError):
            order_row(lines.replace('REF3425IDBVR ','PART1 '),'PART1','DBV',6)

    def test_switch_polarity(self):
        for ref,first,second in [
                    ('U101','10','11'),('U102','4','6'),('U105','2','3'),('U1604','1','6'),
                    ('U1304','6','7'),('U1703','1','2'),('U2201','5','7'),('U2401','7','8'),
                    ('U1909','1','2'),('U2601','1','2'),('U2102','9','10'),('U2802','3','4')]:
            with self.subTest(ref=ref):
                f=copy.deepcopy(self.board[ref])
                self.assertFalse(self.check_pins(f))
                pads={p['pin']:p for p in f['pads']}
                a,b=pads[first],pads[second]
                a['net'],b['net']=b['net'],a['net']
                self.assertEqual(len(self.check_pins(f)),2)

    def test_enable_resistor(self):
        board=copy.deepcopy(self.board)
        self.assertTrue(all(q['accepted'] for q in polarity_paths(board)))
        f=board['R1715']
        next(p for p in f['pads'] if p['net']=='B_DENY')['net']='B_ALLOW'
        self.assertEqual([q['ref'] for q in polarity_paths(board) if not q['accepted']],['R1715'])

    def test_nc_and_exposed_pad(self):
        for ref,pin,wrong in [('U701','9','DRV_FB'),('U103','32','AU_FB'),('U2402','6','MDI_TP'),
                              ('U2301','4','GND'),('U1301','3','REF_2V5'),('U1910','17','3V3')]:
            f=copy.deepcopy(self.board[ref])
            self.assertFalse(self.check_pins(f))
            p=next(p for p in f['pads'] if p['pin']==pin)
            p.update(net=wrong,kind='passive')
            self.assertEqual(self.check_pins(f)[0]['pin'],pin)

    def test_maker_role(self):
        f=copy.deepcopy(self.board['U201'])
        for p in f['pads']:
            if p['pin']=='11':
                p['signal']='IN+'
        q,=self.check_pins(f)
        self.assertTrue(q['connection_ok'])
        self.assertFalse(q['label_ok'])

    def test_nominal_and_reversed_body(self):
        for f in self.board.values():
            if f['mpn'] not in self.library:
                continue
            row=inspect(f,self.library[f['mpn']]['package'])
            self.assertFalse(row['land_error']+row['mask_error']+row['paste_error'],row)
        f=copy.deepcopy(self.board['U1910'])
        f['deg']+=180
        self.assertIn('rotated center',inspect(f,'RTE0016C')['land_error'])

    def test_stencil_defects(self):
        f=copy.deepcopy(self.board['U2402'])
        apertures=[p for p in f['pads'] if not p['pin']]
        self.assertEqual(len(apertures),2)
        for p in apertures:
            p['xywh'][3]=.4
        self.assertIn('dimensions',inspect(f,'DQA0010A')['paste_error'])
        d=copy.deepcopy(self.board['U2401'])
        for pad in d['pads']:
            if pad['pin'] in ('6','12','18','24'):
                pad.update(corner_mm=0.,shape='RECT')
        q=inspect(d,'RMQ0024A')
        self.assertTrue(q['paste_error'])
        self.assertAlmostEqual(q['min_area_ratio_100um'],.625)
        self.assertAlmostEqual(area_ratio(.25,.25,.05,.1),.660213,places=6)
        self.assertLess(area_ratio(.25,.25,.04,.1),.66)

    def test_mask_mismatch(self):
        f=copy.deepcopy(self.board['U801'])
        p=next(p for p in f['pads'] if p['pin']=='9')
        p['layers'].append('F.Mask')
        self.assertIn('redundant',inspect(f,'DDA0008B')['mask_error'])


if __name__=='__main__':
    unittest.main()
