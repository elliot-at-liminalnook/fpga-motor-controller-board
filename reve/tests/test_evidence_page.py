"""Keep the controller review local and reject changed, lost or conflicting evidence."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from ..lab import atlas, readback as audit


class Evidence(unittest.TestCase):
    def test_receipt_inventory_includes_the_final_page(self):
        files=atlas.EVIDENCE
        self.assertEqual(audit.inventory(),(files.parent/'receipts.sha256').read_text())
        index=json.loads((files/'atlas.json').read_text())
        page=atlas.DOCS/'index.html'
        self.assertEqual(index['outputs'],{'docs/rev-e/index.html':audit.digest(page)})
        self.assertEqual(index['results']['bytes'],page.stat().st_size)
        self.assertEqual(set(p.name for p in atlas.DOCS.glob('*.md')),
             {Path(k).name for k in index['inputs'] if k.startswith('docs/rev-e/') and k.endswith('.md')})
        self.assertEqual(index['results']['motors'],22)
        self.assertEqual(index['results']['comparisons'],2430)
        for f in atlas.FILES:
            self.assertEqual(index['inputs']['reve/review/'+f],audit.digest(atlas.ASSETS/f))

    def test_local_report_and_unusual_source_text(self):
        page=(atlas.DOCS/'index.html').read_text()
        self.assertIn("connect-src 'none'",page)
        self.assertIn("default-src 'none'",page)
        self.assertNotIn('<script src=',page)
        original={'caption':'12 < 20, "A"&B, </script> and ±1'}
        body=atlas.payload(original)
        self.assertNotIn('<',body)
        self.assertEqual(json.loads(body),original)
        with self.assertRaises(ValueError):
            atlas.payload([float('nan')])

    def test_changed_file_ambiguous_reference_and_missing_family(self):
        with TemporaryDirectory()as tmp:
            root=Path(tmp)
            data=root/'reve/evidence'
            data.mkdir(parents=True)
            path=data/'value.csv'
            path.write_bytes(b'watts\n12\n')
            key=str(path.relative_to(root))
            with patch.multiple(audit,ROOT=root,EVIDENCE=data):
                top={'baseline':audit.BASE,'inputs':{key:audit.digest(path)},'outputs':{}}
                audit.files({'result':top})
                wrong={**top,'inputs':{key:'0'*64}}
                with self.assertRaisesRegex(ValueError,'Conflicting'):
                    audit.files({'result':top,'other':wrong})
                with self.assertRaises(ValueError):
                    audit.files({'result':{**top,'inputs':{'../elsewhere':audit.digest(path)}}})
                summary=data/'summary.json'
                summary.write_text(json.dumps(top))
                original=audit.inventory(data)
                path.write_bytes(b'watts\n21\n')
                with self.assertRaisesRegex(ValueError,'Changed evidence'):
                    audit.files({'result':top})
                path.unlink()
                summary.unlink()
                self.assertNotEqual(original,audit.inventory(data))

    def test_unregistered_and_misnamed_evidence_cannot_fill_a_plot(self):
        with TemporaryDirectory()as tmp:
            root=Path(tmp)
            data=root/'reve/evidence'
            data.mkdir(parents=True)
            path=data/'demo.csv'
            path.write_bytes(b'frame,heat\n0,2\n1,4\n')
            with patch.multiple(atlas,ROOT=root,EVIDENCE=data):
                with self.assertRaisesRegex(ValueError,'No record'):
                    atlas.Extract().table('demo')
                key='reve/evidence/demo.csv'
                (data/'record.json').write_text(json.dumps({'outputs':{key:audit.digest(path)}}))
                pull=atlas.Extract()
                self.assertEqual(pull.history('demo','','frame heat')[''],[[0,2],[1,4]])
                path.write_bytes(b'frame,heat\n1,4\n0,2\n')
                with self.assertRaisesRegex(ValueError,'Stale table'):
                    pull.table('demo')
                (data/'record.json').write_text(json.dumps({'outputs':{key:audit.digest(path)}}))
                with self.assertRaisesRegex(ValueError,'out of time order'):
                    atlas.Extract().history('demo','','frame heat')

    def test_planner_without_examples_simulator_site_packages_or_project_path(self):
        import shutil
        import subprocess
        import sys
        # Build a minimal local copy, with no working tree, selected example
        # actuators, lab packages, site packages or interpreter search path.
        with TemporaryDirectory()as temp:
            home=Path(temp)
            for name in ('__init__.py','controller/__init__.py','controller/profile.py',
                         'controller/review.py','reference/motors.psv'):
                target=home/'reve'/name
                target.parent.mkdir(parents=True,exist_ok=True)
                shutil.copyfile(atlas.ROOT/'reve'/name,target)
            def call(*args,valid=True):
                script=('import sys,runpy;sys.path.insert(0,sys.argv.pop(1));'
                        'runpy.run_module("reve.controller.review",run_name="__main__")')
                result=subprocess.run([sys.executable,'-I','-S','-B','-c',script,str(home),
                    *args,'--json'],capture_output=True,text=True,cwd=temp,timeout=10)
                if valid:
                    self.assertEqual(result.returncode,0,result.stderr)
                    answer=json.loads(result.stdout)
                    self.assertIsNone(answer['permission'])
                    return answer
                self.assertNotEqual(result.returncode,0)
                self.assertFalse(result.stdout)
                return result.stderr
            test=call('--motor','D50','--task','land','--point','34.56','12','8','.9','42')
            self.assertAlmostEqual(test['comparison']['peak_phase_A'],154.84,places=2)
            args=('--custom','motor.json','--task','land','--point','28.33','18','12','.9','42')
            file=home/'motor.json'
            file.write_text(json.dumps(dict(name='Independently supplied model',drive='three',
                phase=True,Nm_A=.083,R_mohm=24,L_uH=9.9,pairs=20)))
            result=call(*args)
            self.assertAlmostEqual(result['comparison']['peak_phase_A'],28.33/(12*.9*.083))
            self.assertIn('rating',result['issues'])
            file.write_text('{"name":"Unknown","drive":"three","phase":true,"phase":false}')
            self.assertIn('Duplicate motor field',call(*args,valid=False))
            file.write_text('{"name":"Unknown","drive":"three","phase":false,"Nm_A":0.08}')
            call(*args,valid=False)
