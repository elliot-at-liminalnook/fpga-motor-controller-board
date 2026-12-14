"""Check simulation wiring and deterministic logic generation."""
import copy
import os
import subprocess
import sys
import unittest

from revc.circuit import generate,verify as verify_circuit
from revc.held import Mismatch,ROOT,read
from revc.pins import verify as verify_pins


class Circuit(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.a=read()

    def test_bindings(self):
        self.assertEqual(64,verify_pins())
        self.assertGreater(verify_circuit(),0)

    def test_rc_parts_bound(self):
        a=copy.copy(self.a)
        for ref in ['R1613','R1714','C1503','C1704','U1103','U1202','Q1201']:
            a.mpn=dict(self.a.mpn)
            a.mpn[ref]='other'
            with self.assertRaisesRegex(Mismatch,'boundary'):
                generate(a)

    def test_logic_really_comes_from_circuit(self):
        a=copy.copy(self.a)
        a.nets=dict(self.a.nets)
        a.nets[('U1605','9')]='GND'
        bad,_=generate(a)
        self.assertIn('A_LOAD_OK = false && B_PH_OK',bad)
        self.assertNotEqual(bad,generate(self.a)[0])

    def test_hash_order_independent(self):
        for seed in (4,943):
            subprocess.run([sys.executable,'-B','-m','revc.circuit'],cwd=ROOT,
                env=dict(os.environ,PYTHONHASHSEED=str(seed)),check=True,stdout=subprocess.PIPE)
