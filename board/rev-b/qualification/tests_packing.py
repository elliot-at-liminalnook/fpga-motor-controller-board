"""Choose exact-order drawings and reject a plausible alternate reel or finish."""
import hashlib
from pathlib import Path
import tempfile
import unittest
import packing as p


class Packs(unittest.TestCase):
    def test_order_code_and_plating(self):
        entry=p.read(p.REGISTER)['order']
        p.ordering(entry)
        for a,b in [('934059278115','934059278135'),('BAT54H,115','BAT54H,135'),
                    ('Tin solder','Nickel'),('SOD123F','SOD123'),('2026-12-13','2020-12-13')]:
            text=entry['fact'].replace(a,b)
            bad=dict(entry,fact=text,fact_sha256=hashlib.sha256(text.encode()).hexdigest())
            self.assertRaises(ValueError,p.ordering,bad)

    def test_read_only_pinned_table(self):
        with tempfile.TemporaryDirectory() as d:
            f=Path(d)/'table'
            f.write_bytes(b'no spreadsheet')
            self.assertRaises(ValueError,p.notice_row,f)
        self.assertEqual(p.check_bat([])['location']['H195'],'BAT54H-Q')

    def test_timing_capacitor(self):
        part=p.read(p.LIVE/'chip-sources.json')[p.TIMING]
        fam,=[t for t in p.rows(p.LIVE/'chip-families.csv') if t['code']==p.TIMING]
        text=p.strip(p.pages(p.ROOT/part['path']))
        self.assertEqual(p.chip(part,fam,text)['narrower'],'B')
        for a,b in [('Paper','Plastic'),('4000','3000'),('178mm','180mm'),
                    ('130 pF','120 pF'),('0.35mm','0.45mm'),('CC0603JRN','CC0805JRN')]:
            with self.subTest(source=a):
                self.assertIn(a,text)
                self.assertRaises(ValueError,p.chip,part,fam,text.replace(a,b))


    def test_quantity_exception(self):
        code='CC1210KKX7R8BB226'
        text=p.strip(p.pages(p.ROOT/'docs/datasheets/revb/yageo-gphc.pdf',10,10))
        family={'outline':'GC'}
        reel=dict(code=code,quantity='1000',tape='Plastic',reel_mm=178)
        actual=p.match_reel(reel,family,text)
        self.assertEqual(actual['family_quantity'],500)
        self.assertTrue(actual['quantity_conflict'])
        self.assertFalse(p.match_reel(dict(reel,quantity='500'),family,text)['quantity_conflict'])
        for k in ['500*','22uF','180 MM / 7 INCH']:
            with self.subTest(changed=k):
                self.assertIn(k,text)
                self.assertRaises(ValueError,p.match_reel,reel,family,text.replace(k,'other'))

    def test_missing_pocket_tolerance(self):
        from other_packing import spare,register,TOLL,BAT
        nominal=spare(register()[TOLL],(10.1,11.88,2.4))
        self.assertEqual(nominal['short_nominal_spare_mm'],.1)
        self.assertIsNone(nominal['long_adverse_spare_mm'])
        exact=spare(register()[BAT],(1.68,3.2,1.))
        self.assertEqual(exact['short_adverse_spare_mm'],0.)
        self.assertTrue(exact['review_margin'])

    def test_wrong_reel(self):
        from other_packing import register,cross,CAN
        f=p.read(p.LIVE/'devices.json')['devices'][CAN]
        placement=dict(maker=f['maker'],mpn=CAN,ref='C1')
        self.assertEqual(cross(CAN,f,register()[CAN],[placement])['locations'],1)
        self.assertRaises(ValueError,cross,CAN,f,register()[CAN],[dict(placement,mpn=CAN+'A')])
        self.assertRaises(ValueError,cross,CAN,dict(f,envelope_mm=[10.5,10.5,13.]),register()[CAN],[placement])

    def test_mirrored_terminal_and_wrong_angle(self):
        from other_packing import orient,ORIENTATION,TOLL
        from copy import deepcopy
        board=p.read(p.LIVE/'board.json')
        for k in ORIENTATION:
            device=next(v for v in board.values() if v['mpn']==k)
            orient(device)
            self.assertRaises(ValueError,orient,dict(device,deg=device['deg']+90))
            self.assertRaises(ValueError,orient,dict(device,side='bottom'))
            copy=deepcopy(device)
            first=next(x for x in copy['pads'] if x['pin']=='1')
            first['x'],first['y']=copy['x'],copy['y']
            self.assertRaises(ValueError,orient,copy)
            if k==TOLL:
                copy=deepcopy(device)
                next(x for x in copy['pads'] if x['pin']=='3')['x']+=.01
                self.assertRaisesRegex(ValueError,'pitch',orient,copy)


if __name__=='__main__':
    unittest.main()
