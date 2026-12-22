"""Membership and integrity before comparing actuator percentages."""
import copy
import json
from pathlib import Path
import unittest

from ..lab import handpanel as p
from ..lab.records import EVIDENCE,manifest


class ReferencePanel(unittest.TestCase):
    def test_lots(self):
        seeds={p.base.seed(lot,page) for lot in p.base.cohort.LOTS
               for page in p.h.NORMAL+p.h.RARE}
        self.assertEqual(len(seeds),224)
        self.assertNotIn(p.base.optimize.TEST,seeds)
        info=json.loads((EVIDENCE/'handbase.json').read_text())
        self.assertEqual(manifest(info['inputs']),info['inputs'])
        result=info['results']
        self.assertEqual(result['size'],120)
        self.assertEqual(result['layout'],'drum100s')
        self.assertEqual(result['matched'],[['reference',0],['robust',0],['robust',1],['robust',112]])
        libraries=result['chain']['libraries']
        self.assertEqual(len(libraries),4)
        self.assertTrue(all(Path(k).is_relative_to('reve/out/fingers') for k in libraries))
        self.assertEqual(p.h.T.pack(p.base.sources()),p.h.T.pack(result['chain']['programs']))
        self.assertEqual(len(p.membership('reference',False)),960)
        self.assertEqual(len(p.membership('reference',True)),5760)

    def test_refusals_stay_in_the_denominator(self):
        normal=p.h.T.data('market_pairs')
        role='robust'
        pair=copy.deepcopy(next(r for r in normal if r['design']==role and r['pair']==112))
        pair.update(page=0,seed=p.base.seed(p.LOT,0))
        keys=[(0,112)]
        p.check_rows([pair],role,keys)
        with self.assertRaises(ValueError):p.check_rows([],role,keys)
        with self.assertRaises(ValueError):p.check_rows([pair],role,[(0,113)])
        changed=copy.deepcopy(pair)
        changed['jobs']['7']['success']=1
        with self.assertRaises(ValueError):p.check_rows([changed],role,keys)
        pair['axes'][0]['jobs'].pop('10')
        with self.assertRaises(ValueError):p.check_rows([pair],role,keys)
