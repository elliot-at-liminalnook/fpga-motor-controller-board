"""Challenge the plain Python reader using a completed local checkpoint.

Each test changes a single record after checksum validation. Expected errors
must describe that change. No file is extracted, overwritten or executed.
"""
import argparse
import csv
import io
import json
from pathlib import Path
import unittest

import read_sealed as reader


class Sealed(unittest.TestCase):
    path=None

    @classmethod
    def setUpClass(cls):
        if cls.path is None:
            raise unittest.SkipTest('Give a completed checkpoint ZIP on the command line')
        reader.review(cls.path)
        outer=reader.tree(cls.path.read_bytes())
        ck=json.loads(outer['CHECKPOINT.json'])
        cls.inner=reader.tree(outer[ck['archive']])
        files=json.loads(outer['qualification/manifest.json'])
        cls.tables={k:reader.table(outer['qualification/'+k+'.csv']) for k in files['records']}
        cls.summary=json.loads(outer['qualification/summary.json'])
        cls.text=outer['qualification/index.html'].decode()
        cls.plots={k:reader.table(outer['qualification/evidence/plotted-'+k+'.csv'])
                   for k in ('pads','mask','holes','leads')}

    def edited(self,name,ref,field,value):
        key='assembly/'+name+'.csv'
        rows=reader.table(self.inner[key])
        target,=[r for r in rows if r.get('Ref')==ref or ref in r.get('References','').split()]
        self.assertNotEqual(target[field],value)
        target[field]=value
        out=io.StringIO()
        writer=csv.DictWriter(out,fieldnames=rows[0])
        writer.writeheader()
        writer.writerows(rows)
        return {**self.inner,key:out.getvalue().encode()}

    def test_wrong_angle(self):
        trial=self.edited('RevB-H-fitted','U2402','Rot','14')
        with self.assertRaisesRegex(ValueError,'Machine placement U2402'):
            reader.assembly(trial,self.tables)

    def test_accidental_termination(self):
        trial=self.edited('component-bom','R2304','Fit','Fit')
        with self.assertRaisesRegex(ValueError,'Order or variant R2304'):
            reader.assembly(trial,self.tables)

    def test_incomplete_order(self):
        trial=self.edited('component-bom','J2501','Manufacturer_PN','DF40C-60DS-0.4V')
        with self.assertRaisesRegex(ValueError,'Order or variant J2501'):
            reader.assembly(trial,self.tables)

    def test_wrong_ethernet_pin(self):
        pins=list(self.tables['pins'])
        i,=[n for n,v in enumerate(pins) if v['ref']=='U2401' and v['pin']=='5']
        pins[i]=dict(pins[i],raw_net='GND' if pins[i]['raw_net']!='GND' else '3V3')
        with self.assertRaisesRegex(ValueError,'Schematic pin or net'):
            reader.assembly(self.inner,dict(self.tables,pins=pins))

    def test_report_differs_from_artwork(self):
        for name,field,ref,reason in [
                ('pads','w_mm','Q301','Report copper or paste'),('mask','outline_mm','D604','Report mask'),
                ('holes','hole_mm','H1','Report drill'),('leads','print_gap_mm','U2401','Lead artwork')]:
            with self.subTest(reference=ref):
                entries=list(self.plots[name])
                i=next(n for n,r in enumerate(entries) if r.get('layer','F_').startswith('F_') and r['ref']==ref)
                entries[i]={**entries[i],field:'0.000345' if name!='mask' else '1,1 2,1 1,2'}
                with self.assertRaisesRegex(ValueError,reason):
                    reader.viewer(self.text,self.tables,self.summary,{**self.plots,name:entries})


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('bundle',type=Path)
    Sealed.path=parser.parse_args().bundle
    unittest.main(argv=['tests_sealed'],verbosity=2)
