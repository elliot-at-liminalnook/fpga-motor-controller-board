import unittest
from unittest.mock import patch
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

    def test_transcript(self):
        with TemporaryDirectory() as tmp:
            p=Path(tmp)/'run.log'
            p.write_text(data(unit='Proof logs '+str(r.WORK)+'/proof-copy  \n'))
            text=r.transcript([p])
            self.assertNotIn(str(r.WORK),text)
            self.assertIn('revc/out/proof-copy\n',text)
            parts=list(r.unpack(text))
            self.assertEqual(len(parts),1)
            self.assertEqual(parts[0][:2],(p.name,r.digest(p)))
            self.assertEqual(r.parse(parts[0][2]),r.parse(p.read_text()))
            for altered in ('',text.replace('run.log','../bad.log'),
                            text.replace('>> ','/tmp/'),text.replace('Check log','List')):
                with self.assertRaises(Mismatch):list(r.unpack(altered))
            for bad in ('/home/private/file','/tmp/user',r.MARKER+'junk'):
                p.write_text(data(unit=bad+'\n'))
                with self.assertRaises(Mismatch):r.transcript([p])

    def test_unreplayed_change(self):
        after=['revc/README.md','revc/HANDOVER.md','revc/evidence/study-output.txt',
               'revc/evidence/study-replay.csv','revc/evidence/study-replay.json']
        self.assertEqual(r.late_changes(after),[])
        for changed in ('revc/plant/motor.hpp','revc/check.py','revc/evidence/command-fit-cases.csv',
                        'revc/studio/market.js','docs/rev-c/SHORTLIST.md','revc/receipt.py'):
            self.assertEqual(r.late_changes(after+[changed]),[changed])

    def test_readback_timing(self):
        with TemporaryDirectory() as tmp:
            a,b=Path(tmp)/'unit.log',Path(tmp)/'run.log'
            a.write_text(data(r.check.COMMANDS[0],'Ran 3 tests in 1.7s\nOK\n'))
            with patch.object(r.check,'COMMANDS',[r.check.COMMANDS[0],'revc.commercial']):
                b.write_text(data())
                with self.assertRaisesRegex(Mismatch,'overlap'):r.summary([a,b])
                b.write_text(data().replace('13:37','13:38'))
                text=r.transcript([a,b])
                stages,rows=r.summary([a,b])
                self.assertEqual(r.report(r.unpack(text)),(stages,rows))
                self.assertEqual(stages[0]['tests'],[3])
                self.assertEqual(rows[1]['log'],'run.log')
                with self.assertRaisesRegex(Mismatch,'overlap'):r.summary([b,a])
                with self.assertRaisesRegex(Mismatch,'Repeated'):r.report(r.unpack(text+text))
                with self.assertRaises(Mismatch):r.report(r.unpack(text+'Failed capture\n'))
