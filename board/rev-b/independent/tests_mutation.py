"""Never count an abnormal exit, missing control or stale row as a kill."""
from copy import deepcopy
import unittest
from unittest.mock import patch
from subprocess import CompletedProcess
from case_mutation import adapt,PRIMARY,check
from mutation.score import trial
from mutation.equivalence import selectors,validate,model,script
from pathlib import Path
import csv
import tempfile


def fixture():
    entries=['mutate -mode none']
    modes=['const0','const1','cnot1','cnot0','inv']
    for i in range(255):
        entries.append(f'mutate -mode {modes[i%5]} -module support_guard -cell test{i}')
    rows=[]
    for index,name in enumerate(entries,1):
        status={1:'ORIGINAL',2:'SURVIVED',3:'NEW'}.get(index,'EXISTING')
        rows.append(dict(id=index,selector=index,status=status,mutation=name,
                         assertion='assertion' if index>2 else ''))
    return entries,rows


class Mutations(unittest.TestCase):
    def test_scores(self):
        original,rows=fixture()
        n,m,s=check(rows,original)
        self.assertEqual((n['EXISTING'],n['NEW'],n['ORIGINAL'],s),(253,1,1,[2]))
        self.assertEqual(m['inv'],51)

    def test_lost_or_reassigned_rows(self):
        entries,rows=fixture()
        for patch_row in [dict(id=1),dict(status='NEW'),dict(selector=1),
                          dict(mutation=entries[1]+' '),dict(status='ORIGINAL')]:
            trial_rows=deepcopy(rows)
            trial_rows[1].update(patch_row)
            with self.assertRaises(ValueError):
                check(trial_rows,entries)
        for q in [rows[1:],rows+rows[:1]]:
            with self.assertRaises(ValueError):
                check(q,entries)
        entries[15]=entries[6]
        rows[15]['mutation']=entries[15]
        with self.assertRaises(ValueError):
            check(rows,entries)

    @patch('mutation.score.subprocess.run')
    def test_crash_is_not_a_hit(self,run):
        for code,msg in [(1,''),(-6,''),(42,'fatal'),(0,'NEW one'),(42,'NEW one\ntwo')]:
            run.return_value=CompletedProcess([],code,stdout='',stderr=msg)
            with self.assertRaises(ValueError):
                trial(1)
        run.return_value=CompletedProcess([],42,stdout='',stderr='NEW file:88 test\n')
        self.assertEqual(trial(4),('NEW','file:88 test'))
        run.return_value=CompletedProcess([],0,stdout='PASS loaded handoff\n',stderr='')
        self.assertEqual(trial(0),('SURVIVED',''))

    def test_require_proof_of_every_selector_and_bad_control(self):
        _,rows=fixture()
        rows[2]['mutation']='mutate -mode const1 -module support_guard -cell $logic_and$support_guard.sv:41$57 -port A -portbit 0 -src line'
        a,b=selectors(rows)
        self.assertEqual((a,b),([0,1,2],3))
        with tempfile.TemporaryDirectory() as t:
            w=Path(t)
            with (w/'scores.csv').open('w') as f:
                table=csv.DictWriter(f,fieldnames=list(rows[0]))
                table.writeheader()
                table.writerows(rows)
            (w/'relation.v').write_text(model(a))
            (w/'relation.ys').write_text(script(b))
            line='SAT proof finished - no model found: SUCCESS!\n'
            (w/'relation.log').write_text(3*line)
            with self.assertRaisesRegex(ValueError,'counterexample'):
                validate(w)
            (w/'relation.log').write_text('SAT proof finished - model found: FAIL!\n'+2*line)
            self.assertEqual(validate(w),(a,b))
            (w/'relation.v').write_text(model(a[:-1]))
            with self.assertRaisesRegex(ValueError,'exact batch'):
                validate(w)
        rows[2]['status']='SURVIVED'
        with self.assertRaises(ValueError):
            selectors(rows)

    def test_harness(self):
        raw=PRIMARY[1].read_text()
        out=adapt(raw)
        self.assertIn('g.mutsel=',out)
        self.assertEqual(raw.count('assert(')+1,out.count('assert('))
        self.assertLess(out.index('subset="NEW"'),out.index('  support_edges();'))
        for bad in (raw*2,raw.replace('  support_edges();','')):
            with self.assertRaises(ValueError):
                adapt(bad)


if __name__=='__main__':
    unittest.main()
