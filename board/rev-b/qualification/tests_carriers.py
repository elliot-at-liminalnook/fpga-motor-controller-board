"""Negative controls for the manufacturer coordinate and carrier readers."""
import copy
import unittest
from carriers import carrier,compare,datasheet,position,record,top
from outline_read import audit,read_at,decode
from part_evidence import LIVE,read

OPN='ESD2CAN24DBZRQ1'
DRAWING='DBZ0003A'
REEL="""Carrier Material Report for ESD2CAN24DBZRQ1
 ESD2C       DBZ      SOT-23        3     3000 180 8.4  2.9 3.35 1.35 4 8 Q3
 AN24D
 BZRQ1

"""
PAGE=""" ESD2CAN24DBZRQ1 SOT-23 DBZ 3 3000 180.0 8.4 2.9 3.35 1.35 4.0 8.0 Q3
 ESD2CAN24DBZRQ1.B SOT-23 DBZ 3 3000 180.0 8.4 2.9 3.35 1.35 4.0 8.0 Q1
"""


class Pockets(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.part=read(LIVE/'board.json')['U2302']
        cls.device=read(LIVE/'ti.json')['devices'][OPN]
        cls.car=carrier([REEL],OPN,DRAWING)
        cls.sheet=datasheet(['','',PAGE],OPN,DRAWING)
        cls.row=compare(OPN,cls.device,cls.car,cls.sheet)

    def test_code_and_dimensions(self):
        for wrong in [REEL.replace('AN24D','AN24E'),REEL.replace(' DBZ ',' DBV '),
                      REEL.replace(' 3 ',' 4 '),REEL.replace('1.35','nan'),
                      REEL.replace('1.35','-0.9'),REEL.replace('BZRQ1','BZRQ1.B'),
                      REEL.replace('Q3','Q5'),REEL.replace(OPN,OPN+'.B')]:
            with self.assertRaises(ValueError):
                carrier([wrong],OPN,DRAWING)

    def test_mixed_and_repeated(self):
        with self.assertRaises(ValueError):
            carrier([REEL,REEL.replace('Q3','Q1')],OPN,DRAWING)
        self.assertEqual(list(carrier([REEL,REEL],OPN,DRAWING).values()),[[1,2]])

    def test_sheet_mismatch(self):
        change=datasheet([PAGE.replace('Q3','Q2')],OPN,DRAWING)
        with self.assertRaises(ValueError):
            compare(OPN,self.device,self.car,change)
        self.assertEqual(self.row[0]['data_sheet_pages'],'3')
        self.assertFalse(compare(OPN,self.device,self.car,{})[0]['data_sheet_pages'])

    def test_orthogonal_span_and_orientation(self):
        self.assertEqual(self.row[0]['spare_a_mm'],-.14)
        self.assertEqual(self.row[0]['spare_b_mm'],.71)
        got=position(self.part,self.device,self.row)
        self.assertEqual(got['drawing_ccw_deg'],270)
        self.assertEqual((got['pad1_x_mm'],got['pad1_y_mm']),(285.70,149.70))
        for quadrant,start,expected in [('Q1',(-1,-1),0),('Q2',(1,-1),90),
                                        ('Q3',(-1,1),270),('Q4',(1,1),180)]:
            sim=position(self.part,self.device,[dict(self.row[0],pin1=quadrant)])
            self.assertEqual(sim['drawing_ccw_deg'],expected)
            self.assertEqual(tuple(round(x) for x in top(*start,expected)),(-1,-1))

    def test_actual_rotated_chip_mirror_and_flip(self):
        with self.assertRaises(ValueError):
            position(dict(self.part,deg=-90.),self.device,self.row)
        with self.assertRaises(ValueError):
            position(dict(self.part,side='bottom'),self.device,self.row)
        wrong=copy.deepcopy(self.part)
        for a in wrong['pads']:
            a['y']=2.*wrong['y']-a['y']
        with self.assertRaises(ValueError):
            position(wrong,self.device,self.row)

    def test_controlling_inches(self):
        from outline_read import inches
        from mold import extent
        self.assertEqual(inches(['.228-.244']),[5.7912,6.1976])
        for v in ('5.80-6.19','[5.80-6.19]','.244-.228','.069mm'):
            with self.assertRaises(ValueError):
                inches([v])
        doc=read(LIVE/'ti.json')['devices']['LM2903BIDR']
        self.assertEqual(extent(doc)[0],(6.1976,5.3086,1.7526))
        records=list(audit('LM2903BIDR','D0008A',43,doc['source'],doc))
        self.assertEqual(len(records),7)
        self.assertTrue(all(r['match'] and r['units']=='inch' for r in records))

    def test_dimension_marks(self):
        self.assertEqual(decode(['0.25+0.05','-0.10'],'a&b'),[.15,.30])
        self.assertEqual(decode(['[0.41-1.27]'],'a'),[.41,1.27])
        self.assertEqual(decode(['1.9±0.1'],'a'),[1.8,2.])
        self.assertEqual(decode(['11.5','0.25'],'a+b'),[11.25,11.75])
        for w in [[],[('1',10,20),('2',11,20)],[('1',10,23)]]:
            with self.assertRaises(ValueError):
                read_at(w,'10:20')

    def test_reproduces_two_historical_errors(self):
        for k,pkg,page,field,bad in [(OPN,DRAWING,23,'lead_span_x_mm',[2.18,2.64]),
                                      ('SN74LVC1G123DCTR','DCT0008A',23,'terminal_width_mm',[.15,.38])]:
            d=read(LIVE/'ti.json')['devices'][k]
            self.assertTrue(all(v['match'] for v in audit(k,pkg,page,d['source'],d)))
            d['dimensions'][field]=bad
            self.assertEqual([v['field'] for v in audit(k,pkg,page,d['source'],d)
                              if not v['match']],[field])


if __name__=='__main__':
    unittest.main()
