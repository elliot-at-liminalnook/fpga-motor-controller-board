"""Disposable failures for exact and semantic package readback."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile,ZipInfo
import stat

import cam
sys.path.insert(0,str(cam.DESIGN/'independent'))
import case_fab as fab


class Archive(unittest.TestCase):
    def setUp(self):
        temp=TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.d=Path(temp.name)

    def member(self,entries):
        p=self.d/'test.zip'
        with ZipFile(p,'w') as z:
            for name,content,mode in entries:
                entry=ZipInfo(name)
                entry.external_attr=(mode|0o644)<<16
                z.writestr(entry,content)
        return cam.unpack(p,self.d/'extracted')

    def test_roundtrip(self):
        d=self.d/'original'
        d.mkdir()
        (d/'test.csv').write_text('a,b\n')
        p=self.d/'test.zip'
        cam.zip_tree(d,p)
        self.assertEqual(cam.unpack(p,self.d/'extracted'),1)

    def test_change(self):
        with self.assertRaisesRegex(ValueError,'Manifest mismatch'):
            self.member([('A','short',stat.S_IFREG),
                         (cam.LIST,cam.hash_bytes(b'correct')+'  A\n',stat.S_IFREG)])

    def test_escape(self):
        with self.assertRaisesRegex(ValueError,'Unsafe'):
            self.member([('../err','bad',stat.S_IFREG)])
        self.assertFalse((self.d/'err').exists())

    def test_symlink(self):
        with self.assertRaisesRegex(ValueError,'Unsafe'):
            self.member([('part','../other',stat.S_IFLNK)])

    def test_case_conflict(self):
        with self.assertRaisesRegex(ValueError,'duplicate'):
            self.member([('Foil','A',stat.S_IFREG),('foil','B',stat.S_IFREG)])

    def test_timestamp_cannot_conceal_geometry(self):
        path=self.d/'copper.gbr'
        source='%TF.CreationDate,2026-12-13T20:13:55-05:00*%\nG04 Note*\nX21890000Y50000D01*\n'
        def content(s):
            path.write_text(s)
            return fab.unstamp(path)
        nominal=content(source)
        self.assertEqual(nominal,content(source.replace('20:13','23:33')))
        for change in (source.replace('2189','2188'),source.replace('D01','D02'),
                       source.replace('00*%','00*%\nD03*')):
            self.assertNotEqual(nominal,content(change))

    def test_dnp_is_omitted(self):
        (self.d/'assembly').mkdir()
        (self.d/'assembly/parts.csv').write_text('Fit,References,Quantity\nFit,R1,1\nDNP,R2,1\n')
        (self.d/cam.ALL).write_text('Ref,PosX\nR1,1\nR2,2\n')
        output=self.d/cam.FITTED
        output.write_text('Ref,PosX\nR1,1\n')
        self.assertEqual(fab.components(self.d)['fitted'],1)
        for bad in ['R1,1\nR2,2\n','R2,2\n','R1,2\n','R1,1\nR1,1\n']:
            output.write_text('Ref,PosX\n'+bad)
            self.assertRaises(ValueError,fab.components,self.d)


if __name__=='__main__':
    unittest.main()
