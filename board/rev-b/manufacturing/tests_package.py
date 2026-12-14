"""Failure injection for final assembly files. Requires current local qualification."""
from collections import Counter
from copy import deepcopy
import csv
from pathlib import Path
import shutil
import tempfile
import unittest
from unittest.mock import patch

import package as p
from package import cam,drawings,inv


class Printed(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.board=p.read(p.LIVE/'board.json')
        cls.geom=p.checked_inputs(cam.sha(cam.BOARD))
        cls.rows=p.layout(cls.board,cls.geom)

    def setUp(self):
        t=tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.root=Path(t.name)

    def test_archived_interfaces(self):
        for name in p.INTERFACES:
            shutil.copyfile(p.ELECTRICAL/name,self.root/name)
        self.assertEqual(p.interfaces(self.root,self.board),dict(module_contacts=120,scan_bits=40,power_origins=27))
        for name in p.INTERFACES:
            table=self.root/name
            original=table.read_bytes()
            table.write_bytes(original.replace(b',',b',bad-',1))
            with self.assertRaises(ValueError):
                p.interfaces(self.root,self.board)
            table.write_bytes(original)
        for ref,pin in [('J2502','3'),('U2805','6'),('U2804','10')]:
            data=deepcopy(self.board[ref])
            next(v for v in data['pads'] if v['pin']==pin)['net']='WRONG'
            with self.assertRaises(ValueError):
                p.interfaces(self.root,{**self.board,ref:data})

    def test_wrong_outline_and_copper(self):
        src=p.inv.SRC
        pcb=self.root/cam.BOARD.name
        shutil.copyfile(src/'RevB-H.kicad_pro',self.root/'RevB-H.kicad_pro')
        self.assertEqual(len(p.stack(src)),11)
        text=cam.BOARD.read_text()
        for old,new in [('(end 294 242)','(end 294 243)'),('(thickness 0.035)','(thickness 0.018)'),
                        ('(pad_to_mask_clearance 0.025)','(pad_to_mask_clearance 0.005)')]:
            self.assertIn(old,text)
            pcb.write_text(text.replace(old,new,1))
            with self.assertRaises(ValueError):
                p.stack(self.root)

    def test_all_codes_and_variants(self):
        groups,n=p.order(p.ELECTRICAL)
        self.assertEqual(n,145)
        self.assertEqual(sum(int(r['Quantity']) for r in groups['lands-only.csv']),26)
        self.assertEqual(sum(int(r['Quantity']) for r in groups['component-bom.csv']),1131)
        lines=inv.rows(p.ELECTRICAL/'parts.csv')
        for change in [dict(Fit='Fit'),dict(Quantity='3'),dict(Manufacturer='')]:
            bad=[dict(r,**change) if 'R2304' in r['References'].split() else r for r in lines]
            inv.table(self.root/'parts.csv',bad)
            with self.assertRaises(ValueError):
                p.order(self.root)

    def test_orientation_and_identity(self):
        self.assertEqual(Counter(x['action'] for x in self.rows),
                         dict(fit=1130,omit=1,wire=14,test=12,mount=20))
        t=next(v for v in self.rows if v['ref']=='R2304')
        self.assertEqual((t['zone'],t['page'],t['action']),('D3',13,'omit'))
        for change in [dict(side='bottom'),dict(dnp=True),dict(mpn='other'),dict(pads=[]),dict(x=-.001)]:
            with self.assertRaises(ValueError):
                drawings.make_index(dict(self.board,C101=dict(self.board['C101'],**change)),self.geom)
        wrong=deepcopy(self.board['H1'])
        wrong['pads'][0]['drill']=[1.9,1.9]
        with self.assertRaisesRegex(ValueError,'mounting geometry'):
            p.layout(dict(self.board,H1=wrong),self.geom)

    def test_mislabelled_drawing(self):
        pth=self.root/'index.csv'
        drawings.site_table(pth,self.rows)
        p.check_csv(pth,self.rows)
        for patchfield in [dict(page=14),dict(pin1_net='other'),dict(degrees=3.5),dict(x_mm=0.)]:
            rows=[dict(x,**patchfield) if x['ref']=='C101' else x for x in self.rows]
            drawings.site_table(pth,rows)
            with self.assertRaisesRegex(ValueError,'index.csv'):
                p.check_csv(pth,self.rows)

    def test_pin_one_stays_outside_the_lettering(self):
        # D604 was clipped on the initial drawing. Check both orientations.
        for mark_x in (-1.2,1.2):
            offset,width,size=drawings.label_space(2.85,1.5,(mark_x,0.))
            self.assertLess(offset*mark_x,0)
            self.assertGreaterEqual(abs(mark_x-offset)-width*.5,.29999)
            self.assertGreater(width,2.)
            self.assertLessEqual(abs(offset)+width*.5,2.85*.426)
        self.assertEqual(drawings.label_space(2.85,1.5,None)[0],0.)
        self.assertEqual(sum(drawings.tiny(r) for r in self.rows),28)

    def test_actual_pdf_detects_covered_or_displaced_pin_one(self):
        pdf=self.root/'assembly.pdf'
        drawings.build(self.root,self.board,self.geom,cam.sha(cam.BOARD))
        result=p.printed_labels.labels(pdf,self.rows)
        self.assertEqual(result['printed_pin1'],230)
        self.assertGreater(result['min_dot_label_gap_mm'],0.)
        moved=[dict(r,pin1_x_mm=r['pin1_x_mm']+.08) if r['ref']=='U902' else r for r in self.rows]
        with self.assertRaisesRegex(ValueError,'Wrong pin 1 mark at U902'):
            p.printed_labels.labels(pdf,moved)

        # Restore the original centred lettering at D604, leaving the
        # underlying index and board untouched. Text counts alone miss this.
        original=drawings.body
        def centered(c,r,*args):
            if r['ref']=='D604':
                with patch.object(drawings,'label_space',lambda w,h,_:(0.,.85*w,min(1.2,.63*h))):
                    return original(c,r,*args)
            return original(c,r,*args)
        with patch.object(drawings,'body',centered):
            drawings.build(self.root,self.board,self.geom,cam.sha(cam.BOARD))
        with self.assertRaisesRegex(ValueError,'Label D604 overlaps pin 1 at D604'):
            p.printed_labels.labels(pdf,self.rows)

    def test_pdf_requires_labels(self):
        drawings.build(self.root,self.board,self.geom,cam.sha(cam.BOARD))
        image=self.root/'assembly.pdf'
        self.assertEqual(p.count_pdf(image,17),17)
        text=p.subprocess.check_output(['pdftotext','-raw',image,'-']).decode().split('\f')
        for row in self.rows:
            n=text[row['page']-1].split().count(row['ref'])
            self.assertEqual(n,2 if drawings.tiny(row) else 1,row['ref'])
        with self.assertRaisesRegex(ValueError,'sheet count'):
            p.count_pdf(image,16)
        (self.root/'drawings').mkdir()
        with patch.object(p,'count_pdf'),patch.object(p.subprocess,'check_output',return_value=b'\x0c'*17):
            with self.assertRaisesRegex(ValueError,'Missing assembly'):
                p.pages(self.root,self.rows)


if __name__=='__main__':
    unittest.main()
