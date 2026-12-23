"""Do the tests guard the rules? Plants one mistake at a time in hold.py, in memory only, and runs tests/test_holdarm.py's class Handover against it. SPDX-License-Identifier: MIT

    independent/commercial/bin/light python3 -B -m independent.commercial.studies.holdarm.mutants ['name']        one takes up to 90 s; without a name all, one after the other
In the first round five of these passed all tests."""
import importlib.util, subprocess, sys, unittest
M={'mute':("mute_s=.008","mute_s=.200"),'pushes':("return 'm0' in h and","return False and"),'key':("r = self.last[0]; return not self.silent","r = self.last[0]; return True or not self.silent"),
'fault':("'drive reports a fault' if r and r.fault else None","None"),'slow brake':("grip_s=unit['grip_s'])","grip_s=3 * unit['grip_s'])"),'late close':("self.close2[i] = self.early; return","return"),
'hanging':("if load < rub else","if False else"),'friction':("if self.drag: c","if False: c"),'excess':("excess_s=.010","excess_s=9."),'angle':("'angle sensor' if q is None","'angle sensor' if False")}
names = sys.argv[1:] or list(M)
if len(names) > 1: sys.exit(max(subprocess.run([sys.executable, '-B', '-m', 'independent.commercial.studies.holdarm.mutants', n]).returncode for n in names))      # each in a fresh program
name = names[0]; full = 'independent.commercial.studies.holdarm.hold'
import independent.commercial.studies.holdarm as pkg
spec=importlib.util.find_spec(full); src=open(spec.origin).read(); a,b=M[name]; assert src.count(a)==1,(name,src.count(a)); mod=importlib.util.module_from_spec(spec); sys.modules[full]=mod; exec(compile(src.replace(a,b),spec.origin,'exec'),mod.__dict__); pkg.hold=mod
from independent.commercial.tests import test_holdarm as t
assert t.hold is mod
r=unittest.TextTestRunner(stream=open('/dev/null','w'),failfast=True).run(unittest.defaultTestLoader.loadTestsFromTestCase(t.Handover))
bad = r.failures + r.errors; print('planted:', name, '->', 'caught by ' + bad[0][0]._testMethodName if bad else 'NOT CAUGHT', flush=True); sys.exit(not bad)
