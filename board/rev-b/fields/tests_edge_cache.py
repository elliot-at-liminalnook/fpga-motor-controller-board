"""No stale success after interrupted, failed or altered switching trials."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from dataclasses import replace
from drive_cases import locations
from edge_deck import attempts,solve_deck,build
from edge_sweep import records,reuse,compute


class Retries(unittest.TestCase):
    def setUp(self):
        self.p=dict(locations())['AU_p30']
        self.prompt=records(self.p)
        self.tmp=TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.folder=Path(self.tmp.name)

    def test_same_physics(self):
        deck=build(self.p)[0]
        trials=list(attempts(self.p))
        self.assertEqual(len(trials),6)
        for backend,step in trials:
            self.assertLessEqual(step,self.p.step)
            case=solve_deck(deck,self.p,backend,step)
            self.assertEqual([line for line in case.replace('.options klu ','.options ').splitlines()
                              if not line.startswith('.tran')],
                             [line for line in deck.splitlines() if not line.startswith('.tran')])
            self.assertIn(f'.tran {step}n {self.p.stop}n 0 {step}n',case)
        self.assertEqual(list(attempts(replace(self.p,backend='klu'))),[('klu',self.p.step)])
        with self.assertRaises(ValueError):
            solve_deck(deck,self.p,'sparse',2*self.p.step)

    def fixture(self):
        # Mock only the cache transaction. No solver result from this test
        # goes into a study. Use the actual AV_p30 fixture for integration.
        folder=self.folder
        (folder/'input.cir').write_text(build(self.p)[0])
        (folder/'wave.dat').write_bytes(b'fixture')
        (folder/'run.log').write_text('fixture')
        stats=dict(backend='sparse',step_ns=self.p.step,retries=0)
        with patch('edge_sweep.run',return_value={}),patch('edge_sweep.measure',return_value=stats):
            compute(folder,self.p,self.prompt,False)
        self.assertEqual(reuse(folder,self.p,self.prompt),stats)

    def test_active_rerun_retires_old_result(self):
        self.fixture()
        with patch('edge_sweep.run',side_effect=RuntimeError('interrupted')):
            with self.assertRaises(RuntimeError):
                compute(self.folder,self.p,self.prompt,False)
        self.assertIsNone(reuse(self.folder,self.p,self.prompt))
        self.assertTrue((self.folder/'earlier-result.json').exists())
        self.assertFalse((self.folder/'result.json').exists())

    def test_wave_or_model_edit(self):
        self.fixture()
        for name in ('wave.dat','run.log','input.cir'):
            path=self.folder/name
            value=path.read_bytes()
            path.write_bytes(value+b'!')
            self.assertIsNone(reuse(self.folder,self.p,self.prompt),name)
            path.write_bytes(value)
        self.assertIsNone(reuse(self.folder,self.p,dict(self.prompt,PCB='wrong')))
        (self.folder/'error.txt').write_text('previous error')
        self.assertIsNone(reuse(self.folder,self.p,self.prompt))
        (self.folder/'error.txt').unlink()
        file=self.folder/'result.json'
        data=json.loads(file.read_text())
        data['stats']['maxV']=0.
        file.write_text(json.dumps(data))
        self.assertIsNone(reuse(self.folder,self.p,self.prompt))
        file.write_text('{')
        self.assertIsNone(reuse(self.folder,self.p,self.prompt))


if __name__=='__main__':
    unittest.main()
