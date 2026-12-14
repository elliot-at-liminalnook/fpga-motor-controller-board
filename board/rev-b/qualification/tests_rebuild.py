"""Exercise serial workflow failures without running a second heavy job."""
from contextlib import redirect_stdout
import io
import json
from pathlib import Path
from types import SimpleNamespace
import tempfile
import unittest
from unittest.mock import patch

import rebuild as r


class Sequence(unittest.TestCase):
    def test_plan_covers_thirteen_tools_and_all_paths_exist(self):
        order=r.stages('board','readback')
        self.assertEqual(order[-2:],['package','readback'])
        actual=[q for name in order for q in r.STEPS[name]]
        self.assertEqual(actual.count('ARCHIVE'),1)
        self.assertEqual(actual[0],'schematic.py --read-only')
        self.assertLess(actual.index('qualification/placement_log.py'),actual.index('qualification/inventory.py'))
        self.assertEqual(actual[-1],'manufacturing/checkpoint.py --archive ZIP')
        self.assertLess(actual.index('REFERENCE'),actual.index('fields/transfer_check.py --original out/reference-link --original-board out/reference-link/RevB-H.kicad_pcb'))
        tools=[name for q in actual if q.startswith('@') and not q.startswith('@--')
               for name in q[1:].split(' --')[0].split()]
        self.assertCountEqual(tools,'feed thermal fab si loop volume xyce formal sensitivity orientation clearance motor mutation'.split())
        for op in actual:
            cmd=r.args_for(op,Path('a held.zip'))
            if cmd[0:1]==['python3'] and cmd[3].endswith('.py'):
                script=r.DESIGN/cmd[3]
                self.assertTrue(script.is_file(),cmd[3])
                if script.name.startswith('tests_'):
                    self.assertIn('unittest.main(',script.read_text(),cmd[3])
            if 'ZIP' in op.split():
                self.assertIn('a held.zip',cmd)
                self.assertGreater(actual.index(op),actual.index('ARCHIVE'))
                with self.assertRaises(ValueError):
                    r.args_for(op,None)
        with self.assertRaises(ValueError):
            r.stages('readback','package')

    def test_rebuild_retains_all_fixture_suites(self):
        commands=[r.args_for(item,Path('held.zip')) for stage in r.STEPS.values() for item in stage]
        fixture_names={arg for cmd in commands for arg in cmd}
        self.assertTrue({'discover','qualification','tests_*.py'}<=fixture_names)
        loop=(r.DESIGN/'fields/loop_sequence.sh').read_text()
        for fixture in r.DESIGN.glob('tests_*.py'):
            self.assertIn(fixture.stem,fixture_names)
        for folder in ('independent','fields','manufacturing'):
            for fixture in (r.DESIGN/folder).glob('tests_*.py'):
                arg=str(fixture.relative_to(r.DESIGN))
                if folder=='fields' and arg in loop and 'loops' in r.STEPS and 'LOOPS' in r.STEPS['loops']:
                    continue
                self.assertIn(arg,fixture_names)

    def test_archive_requires_exact_identity(self):
        with tempfile.TemporaryDirectory() as d,patch.object(r,'DESIGN',Path(d)):
            root=Path(d)/'out/manufacturing'
            root.mkdir(parents=True)
            prefix='Run the independent comparison on '
            payload=b'example'
            code=r.hashlib.sha256(payload).hexdigest()[:12]
            good=root/('RevB-H-manufacturing-review-HOLD-source-'+code+'.zip')
            good.write_bytes(payload)
            self.assertEqual(r.archive_path(prefix+str(good)),good)
            for wrong in (Path(d)/good.name,root/good.name.replace('HOLD','other')):
                wrong.write_bytes(payload)
                with self.assertRaises(ValueError):
                    r.archive_path(prefix+str(wrong))
            good.write_bytes(b'changed')
            with self.assertRaises(ValueError):
                r.archive_path(prefix+str(good))
            with self.assertRaises(ValueError):
                r.archive_path('completed')

    def test_disagreement_stays_visible_after_other_success(self):
        dst=io.StringIO()
        with patch.object(r,'STEPS',{'s':['@si','ok.py','@--report']}),redirect_stdout(io.StringIO()),\
             patch.object(r.subprocess,'run',side_effect=[SimpleNamespace(returncode=i) for i in (1,0,0)]):
            self.assertEqual(r.workflow(['s'],None,dst),1)
        self.assertEqual([json.loads(t)['returncode'] for t in dst.getvalue().splitlines()],[1,0,0])

    def test_primary_failure_blocks_export(self):
        with patch.object(r,'STEPS',{'s':['broken.py','ARCHIVE']}),redirect_stdout(io.StringIO()),\
             patch.object(r.subprocess,'run',return_value=SimpleNamespace(returncode=1)),\
             patch.object(r.subprocess,'Popen') as export:
            with self.assertRaisesRegex(RuntimeError,'Primary'):
                r.workflow(['s'],None,io.StringIO())
            export.assert_not_called()

    def test_exact_incomplete_detector_run_still_fails(self):
        # The diagnostic must have just produced 32 distinct dispositions.
        cases=[(a+'_'+k,j,v) for a in ('p','n') for k,j in (('normal','study'),('loose','cold'),
               ('loose','late'),('weak','leak'),('sharp','coupling'),('normal_full','study'))
               for v in ([0.] if k.endswith('_full') else [0.,4.,12.])]
        missing=sorted(r.KNOWN)
        lines=['UNRESOLVED %s %s %.1f'%row for row in missing]+[
                'RuntimeError: Only 20 of 32 solved, missing '+repr(missing)]
        result='\n'.join(lines)
        csv='pcb,pulse,case,lead_nH\n'+''.join(r.REVIEWED+',%s,%s,%.1f\n'%key
                                             for key in cases if key not in missing)
        with tempfile.TemporaryDirectory() as d,patch.object(r,'DESIGN',Path(d)),\
             patch.object(r,'STEPS',{'s':[r.DETECTOR,'after.py']}),redirect_stdout(io.StringIO()):
            report=Path(d)/'out/fields/desaturation/joint/coupled.csv'
            report.parent.mkdir(parents=True)
            report.write_text(csv)
            self.assertTrue(r.detector_failure(r.REVIEWED,result,report))
            self.assertFalse(r.detector_failure('other',result,report))
            self.assertFalse(r.detector_failure(r.REVIEWED,result.replace('p_loose','p_other'),report))
            self.assertFalse(r.detector_failure(r.REVIEWED,'\n'.join(lines[1:]),report))
            self.assertFalse(r.detector_failure(r.REVIEWED,result+'\nError',report))
            report.write_text(csv.replace('n_normal_full','p_normal_full'))
            self.assertFalse(r.detector_failure(r.REVIEWED,result,report))
            report.unlink()
            def fake(cmd,**kwargs):
                if cmd[-1]==r.DETECTOR:
                    report.write_text(csv)
                    return SimpleNamespace(returncode=1,stdout=result)
                return SimpleNamespace(returncode=0)
            dst=io.StringIO()
            with patch.object(r.subprocess,'run',side_effect=fake):
                self.assertEqual(r.workflow(['s'],None,dst),1)
            self.assertEqual([json.loads(line)['returncode'] for line in dst.getvalue().splitlines()],[1,0])
            with patch.object(r.subprocess,'run',return_value=SimpleNamespace(returncode=1,stdout=result)),\
                 self.assertRaisesRegex(RuntimeError,'Primary'):
                r.workflow(['s'],None,io.StringIO())

    def test_board_and_archive_cannot_change_between_checks(self):
        with tempfile.TemporaryDirectory() as d,patch.object(r,'STEPS',{'s':['@fab --archive ZIP']}),\
             patch.object(r,'PCB',Path(d)/'board'),redirect_stdout(io.StringIO()):
            archive=Path(d)/'review.zip'
            for target,issue in ((archive,'ZIP'),(r.PCB,'board')):
                archive.write_bytes(b'held')
                r.PCB.write_bytes(b'original')
                def fake(cmd):
                    self.assertEqual(cmd,['independent/run.sh','fab','--archive',str(archive)])
                    target.write_bytes(b'edited')
                    return SimpleNamespace(returncode=0)
                with patch.object(r.subprocess,'run',side_effect=fake),self.assertRaisesRegex(ValueError,issue):
                    r.workflow(['s'],archive,io.StringIO())


if __name__=='__main__':
    unittest.main()
