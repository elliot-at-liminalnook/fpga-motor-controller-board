"""Adversarial tests of result handling. These never stand in for a solver run."""
import json
import tempfile
from pathlib import Path
import unittest
from unittest.mock import patch
from types import SimpleNamespace
from copy import deepcopy

import case_feed
import evidence as e
from provenance import digest, sha, save


class Trust(unittest.TestCase):
    def test_worst_outcome_wins(self):
        for i,word in enumerate(e.STATUS):
            self.assertEqual(e.aggregate([{'status':w} for w in e.STATUS[i:]]),word)
        for values in ([],[{'status':'maybe'}]):
            self.assertRaises(ValueError,e.aggregate,values)

    def test_checkout_integrity(self):
        with tempfile.TemporaryDirectory() as tmp:
            tree=Path(tmp)
            f=tree/'input'
            f.write_text('clean')
            expected=digest(tree)
            f.write_text('altered')
            self.assertNotEqual(expected,digest(tree))
            f.unlink()
            f.symlink_to(tree)
            self.assertRaises(ValueError,digest,tree)

    def test_absent_corrupted_incomplete_records(self):
        with tempfile.TemporaryDirectory() as d, patch.object(e,'RESULTS',Path(d)):
            self.assertEqual(e.latest('feed')['status'],'skipped')
            path=Path(d)/'feed.json'
            path.write_text('{"status":"pass"')
            self.assertEqual(e.latest('feed')['status'],'skipped')
            save(path,dict(status='pass',record_sha256='forged'))
            self.assertEqual(e.latest('feed')['status'],'skipped')

    def test_primary_geometry_or_solver_changed(self):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/'sample'
            path.write_text('unchanged')
            module=SimpleNamespace(__file__=__file__,inputs=lambda: [path])
            row=dict(schema=e.SCHEMA,inputs=e.inputs(module),pin=e.pins()['KiPI'],tool='KiPI',
                     files={str(path):sha(path)},status='pass',cases=[dict(status='pass')])
            with patch.object(e,'verify',side_effect=FileNotFoundError('tool missing')):
                self.assertRaises(FileNotFoundError,e.verify_inputs,row,module)
            path.write_text('changed board or adapter')
            self.assertRaisesRegex(ValueError,'Changed input',e.verify_inputs,row,module)
            row['inputs']=e.inputs(module)
            with patch.object(e,'verify',return_value=True):
                self.assertRaisesRegex(ValueError,'changed evidence',e.verify_inputs,row,module)

    def test_stale_or_damaged_feed(self):
        # Synthetic record checks the comparator without numerical dependencies.
        row=dict(W=6.,via_A=4.,via_xy_mm=[10,10],terminal_mV=dict(AW=105.,BU=95.),
                 drop_mV=100.,islands=[],kcl_fraction=0.,energy_fraction=0.)
        p=dict(sha256='board',z_mm=[.0175+i for i in range(6)],layers=list('abcdef'),
               case_A=dict(branch=60,AW=-30,BU=-30),ports=dict(AW='Q301.9'),wall_mm=.025,
               celsius=100.,copper_mm=.035,rho_ohm_mm=2.25664e-5,runs=[row,row])
        q=dict(p,z_mm=list(range(6)),runs=[dict(row,step=k) for k in ('coarse','medium','fine','grid')])
        vias=[[10,10,.3,4.],[11,10,.3,2.]]
        def evaluate(test,v=vias):
            return case_feed.compare('current','board',p,test,vias,v)['status']
        self.assertEqual(evaluate(q),'pass')
        self.assertRaises(ValueError,evaluate,dict(q,sha256='older'))
        self.assertRaises(ValueError,evaluate,dict(q,runs=q['runs'][:-1]))
        self.assertEqual(evaluate(q,vias[:1]),'disagreement')
        for k,x in [('W',8.),('via_A',3.),('via_xy_mm',[10,11]),('kcl_fraction',.01),
                    ('islands',[{'lands':['Q401.9']}])]:
            changed=deepcopy(q)
            changed['runs'][2][k]=x
            self.assertEqual(evaluate(changed),'disagreement',k)


if __name__=='__main__':
    unittest.main()
