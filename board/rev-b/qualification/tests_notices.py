"""Reject the wrong lot, a shorter suffix or a reversed withdrawal table."""
from types import SimpleNamespace
from unittest.mock import patch
import unittest

import notices as n
from part_evidence import MISSING,PARTIAL,LIVE


class Notices(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        src=n.Sources()
        board=n.read(LIVE/'board.json')
        cls.e=SimpleNamespace(folder=LIVE,sources=src,parts={k:p for k,p in board.items()
                                         if p['mpn'] in src.parts})

    def check_edit(self,key,edit):
        item=self.e.sources.changes[key]
        pages=n.pages(n.ROOT/item['path'],item['sha256'])
        n.check_document(key,item,pages,self.e.sources.parts)
        with self.assertRaises(ValueError):
            n.check_document(key,item,[edit(p) for p in pages],self.e.sources.parts)

    def test_no_full_clearance(self):
        changes=n.validate(self.e)
        self.assertEqual(len(changes),145)
        self.assertEqual(sum(int(x['positions']) for x in changes.values()),1131)
        self.assertEqual({d['status'] for d in changes.values()},{MISSING,PARTIAL})
        self.assertIn('defined receiver state',changes['AM26LV32EIPWR']['evidence'])
        self.assertIn('other codes',changes['UCC21750DWR']['evidence'])
        self.assertEqual(changes['CC0603JRNPO9BN131']['status'],MISSING)

    def test_wrong_variant(self):
        self.check_edit('20240409000.1',lambda s:s.replace('LM5164DDAR','LM5164DDAT'))

    def test_wrong_role(self):
        # An exact match alone survives this swap. The first column is the old order.
        def reverse(s):
            return n.re.sub(r'UCC21750DW\s+UCC21750DWR\b','UCC21750DWR  UCC21750DW',s)
        self.check_edit('20240301002.3A',reverse)

    def test_wrong_origin(self):
        self.check_edit('20240409000.1',lambda s:s.replace('ASH','MEX'))

    def test_transposed_pad(self):
        v=n.rows(LIVE/'dda-print.csv')
        p=n.rows(LIVE/'dda-patches.csv')
        g=n.regulator(p,v)
        self.assertEqual([round(float(i['delta_pct']),1) for i in g],[23.8,0.])
        x=next(x for x in p if x['ref']=='U801' and x['trial']=='center')
        x['length_mm'],x['width_mm']=x['width_mm'],x['length_mm']
        with self.assertRaises(ValueError):
            n.regulator(p,v)

    def test_untested_source(self):
        def missing(path):
            items=original(path)
            return items[1:] if path.name=='revision-scan.csv' else items
        original=n.rows
        with patch.object(n,'rows',side_effect=missing),self.assertRaises(ValueError):
            n.validate(self.e)

    def test_errata_cannot_disappear_into_boilerplate(self):
        item=next(i for i in self.e.sources.items if i['mpn']=='IPT067N20NM6ATMA1')
        with patch.object(n,'pages',return_value=['Errata. Voltage limit corrected.']),self.assertRaises(ValueError):
            n.screen(item)


if __name__=='__main__':
    unittest.main()
