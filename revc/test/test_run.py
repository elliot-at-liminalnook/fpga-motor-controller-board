import io
from contextlib import redirect_stdout
import subprocess as sp
import unittest
from unittest.mock import patch

from revc import check
from revc.held import Mismatch


class SerialRunner(unittest.TestCase):
    def run_counterexample(self,keep):
        log=io.StringIO()
        with patch.object(check,'documents'),patch.object(check,'COMMANDS',['one','two']), \
             patch.object(check.sp,'run',side_effect=[sp.CalledProcessError(1,'one'),None]) as invoke, \
             redirect_stdout(log):
            with self.assertRaises(Mismatch if keep else sp.CalledProcessError):
                check.run(keep)
        self.assertEqual(invoke.call_count,2 if keep else 1)
        self.assertIn('Failed 1 code 1',log.getvalue())
        self.assertNotIn('All recorded outcomes reproduced',log.getvalue())
        self.assertEqual('Reproduced 2' in log.getvalue(),keep)

    def test_fail_fast(self):
        self.run_counterexample(False)

    def test_complete_list_cannot_mask_failure(self):
        self.run_counterexample(True)

    def test_incomplete_plan(self):
        for names in ([],['one','one']):
            with patch.object(check,'documents'),patch.object(check,'COMMANDS',names),\
                 patch.object(check.sp,'run') as invoke,self.assertRaises(Mismatch):
                check.run(True)
            invoke.assert_not_called()
