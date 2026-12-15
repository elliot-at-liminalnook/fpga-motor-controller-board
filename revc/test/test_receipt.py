import unittest
from tempfile import TemporaryDirectory
from pathlib import Path

from revc import receipt as r
from revc.held import Mismatch


def data(command='revc.commercial',unit=''):
    return ('a'*40+'\n>> '+command+'\nStarted 1 of 1 2026-12-15T10:13:37+00:00\n'
            +unit+'Reproduced 1 in 1.99 s\n'+r.DONE+'\n')


class Report(unittest.TestCase):
    def test_complete(self):
        x,y,z = r.parse(data())
        self.assertEqual(x,'a'*40)
        self.assertEqual(y,[('revc.commercial','2026-12-15T10:13:37+00:00',1.99)])
        self.assertEqual(z,[])
        nested = data(unit='Reproduced 1560 frequency responses. Delayed feedback remains uncontrolled.\n')
        self.assertEqual(r.parse(nested)[1],y)

    def test_truncation_and_substitution(self):
        base = data()
        for s in (base[3:],base.replace(r.DONE,''),base.replace('1 of 1','1 of 2'),
                  base.replace('>> ','# '),base.replace('Reproduced 1','Reproduced 2'),
                  base.replace('+00:00',''),base.replace('Reproduced','Failed'),
                  base+base,base+'Final exit 1\n',base+'Traceback (most recent call last):\n'):
            with self.assertRaises(Mismatch):r.parse(s)

    def test_unit_tests(self):
        good = data(r.check.COMMANDS[0],'Ran 23 tests in 1.6s\n\nOK\n')
        self.assertEqual(r.parse(good)[2],[23])
        for label in ('OK (skipped=1)','','FAILED','OK\nOK'):
            with self.assertRaises(Mismatch):r.parse(good.replace('OK',label))

    def test_missing_commands(self):
        with TemporaryDirectory() as tmp:
            p = Path(tmp)/'run.log'
            p.write_text(data())
            with self.assertRaises(Mismatch):r.summary([p])
            with self.assertRaises(Mismatch):r.summary([p,p])
            p.write_text(data('revc.never_ran'))
            with self.assertRaises(Mismatch):r.summary([p])

    def test_incremental_runner(self):
        before="COMMANDS=['base','motor']\ndef run(): return 1\n"
        after=before.replace("'motor'","'motor','brakes'")
        self.assertEqual(r.compatibility(before,after,['motor']),2)
        for changed in [after.replace("'motor',",""),after.replace("'base'","'nominal'"),
                        after.replace('return 1','return 0'),after.replace("'brakes'","'base'")]:
            with self.assertRaises(Mismatch):r.compatibility(before,changed,['base'])
        with self.assertRaises(Mismatch):r.compatibility(before,after,['brakes'])
