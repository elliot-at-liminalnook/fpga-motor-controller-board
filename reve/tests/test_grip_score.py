"""Preserve the rare-event denominator, all failed attempts and raw outcomes."""
import copy
import unittest
import numpy as np
from .test_balance import json,rows,EVIDENCE,manifest
from ..lab import grip_score as s


class Retention(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.refs=s.read('reference',True)
        cls.pairs=s.read('robust',True)

    def test_attack_membership(self):
        src=self.refs
        for change in ('repeat','remove','swap','mass','trip','detector'):
            sample=copy.deepcopy(self.pairs)
            success=next(t for t in sample if t['jobs']['7']['success'])
            if change=='repeat':sample.append(sample[0])
            if change=='remove':sample.pop()
            if change=='swap':sample[0]['seed']=-1
            if change=='mass':sample[1]['mass_g']+=.02
            if change=='trip':success['jobs']['7']['trip']=1
            if change=='detector':success['jobs']['7']['detected']=0
            with self.assertRaises(ValueError):s.counts(sample,src,True)

    def test_joint_support(self):
        extra=s.counts(self.pairs,self.refs,True)
        self.assertEqual(extra.shape,(480,2))
        self.assertEqual(extra.sum(0).tolist(),[60,34])
        m=s.movement(self.pairs)
        self.assertEqual((m['active'],m['clearance'],m['refused']),(34,25,1))
        self.assertEqual(m['distance'],24)
        self.assertEqual(s.movement(self.refs)['changed'],1717)
        self.assertEqual(len(self.refs),5760)

    def test_withheld_support(self):
        t=s.run()
        self.assertEqual(t['ordinary']['valid_bootstraps']+t['ordinary']['empty'],5000)
        self.assertEqual(t['ordinary']['denominators'][6],5)
        self.assertFalse(t['ordinary']['support'])
        a=t['supplement']
        self.assertTrue(a['support'])
        self.assertEqual(a['worst_family'],7)
        self.assertLess(a['intervals'][6]['upper'],.75)
        self.assertLess(a['lower'],.90)
        self.assertGreater(a['mean'],.90)
        self.assertFalse(a['passes_statistical_rule'])
        self.assertEqual(t['candidate']['early'],52)
        self.assertEqual(t['candidate']['refused'],9)
        self.assertEqual(len(rows('grip_score-tasks')),20)

    def test_support_flag_is_not_an_open_command(self):
        for role,expected,missing in [('reference',54,0),('robust',52,184)]:
            entries=[e for e in rows('grip_score-place') if e['role']==role]
            flagged=[e for e in entries if int(e['early'])]
            self.assertEqual(len(flagged),expected*2)
            self.assertTrue(all(int(e['at_table']) and not int(e['carry']) for e in flagged))
            self.assertFalse(any(int(e['command_before_support']) for e in entries))
            self.assertEqual(len({(e['pair'],e['page']) for e in entries
                if int(e['carry']) and not int(e['clear'])}),missing)
