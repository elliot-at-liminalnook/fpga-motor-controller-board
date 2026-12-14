"""Reject false agreements and unsafe package layouts."""
import unittest
from zipfile import ZipInfo
from case_clearance import compare
from cq_runtime import validate_entry


class Solids(unittest.TestCase):
    primary=dict(board_sha256='board',positions=['U1','C2'],checks=[dict(left='U1',right='C2',mm=.25)])
    cad=dict(board_sha256='board',count=2,separations=[['U1','C2',.25]])

    def test_closer_and_touching(self):
        self.assertTrue(compare(self.primary,self.cad,'board')['accepted'])
        for d in (.249,0.):
            trial=dict(self.cad,separations=[['U1','C2',d]])
            self.assertFalse(compare(self.primary,trial,'board')['accepted'])

    def test_stale_or_missing(self):
        for q in (dict(self.cad,separations=[]),dict(self.cad,count=1),dict(self.cad,board_sha256='old'),
                  dict(self.cad,separations=self.cad['separations']*2),
                  dict(self.cad,separations=[['U1','C2',float('nan')]])):
            with self.assertRaises(ValueError):
                compare(self.primary,q,'board')

    def test_payload(self):
        validate_entry(ZipInfo('OCP/__init__.py'),{'OCP'})
        for k in ('other/f','OCP/../../outside','OCP/module.pth','/OCP/abs'):
            with self.assertRaises(ValueError):
                validate_entry(ZipInfo(k),{'OCP'})
        link=ZipInfo('OCP/mount')
        link.external_attr=0o120777<<16
        with self.assertRaises(ValueError):
            validate_entry(link,{'OCP'})


if __name__=='__main__':
    unittest.main()
