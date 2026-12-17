from dataclasses import replace
import unittest
import json
import numpy as np
from revd import lifecycle as l,panel as h
from revc.force.affordable import challenge as c


class Population(unittest.TestCase):
    def test_identity(self):
        seq=l.stages(85294784,l.A.WIDE,robots=50)
        baseline=seq['guided']
        after=seq['service']
        self.assertTrue(baseline.flags['good'].any())
        for k in l.FIXED:
            np.testing.assert_array_equal(baseline.f[k],after.f[k])
        for k in ('first','strip','guide','gain','magnet','copper','flank','jig','tool_error'):
            np.testing.assert_array_equal(baseline.z[k],after.z[k])
        for k in ('cable','bearing','seat','fastener','eccentric'):
            self.assertFalse(np.array_equal(baseline.z[k],after.z[k]))
        # Wear and service have the same new installation mistakes.
        for k in after.f:
            np.testing.assert_array_equal(after.f[k],seq['worn'].f[k])
        np.testing.assert_array_equal(l.describe(after,0)['good'],int(after.flags['good'][0]))

    def test_held(self):
        r=l.Recipe('bad',l.A.WIDE,world=l.A.World(bad_jig=.04))
        x=h.case('bad',r,14,52851176)
        for d in x['axes']:
            self.assertIn('refusal',d['station'])
            h.validate(d['jobs'],h.AXIS,True)
        h.validate(x['jobs'],h.JOINT,True)
        y=x['jobs']['6']
        y['success']=1
        with self.assertRaises(ValueError): h.validate(x['jobs'],h.JOINT,True)

    def test_stale(self):
        a=l.Recipe('a',l.A.WIDE)
        b=replace(a,state='stale')
        p,x=l.installed(76842,0,a)
        q,y=l.installed(76842,0,b)
        self.assertEqual(p.law,q.law)
        self.assertNotEqual(p.world,q.world)
        f,k=l.installed(76842,0,replace(a,state='worn'))
        self.assertNotEqual(q.law,f.law)
        self.assertEqual(f.world,q.world)

    def test_panel_rules(self):
        self.assertEqual(len(h.places(h.NORMAL)),960)
        self.assertEqual(len(h.places(h.RARE)),5760)
        self.assertTrue(set(h.NORMAL).isdisjoint(h.RARE))
        self.assertEqual(len({h.seed(k) for k in h.NORMAL+h.RARE}),56)
        with self.assertRaises(ValueError): h.validate({},[3],False)
        with self.assertRaises(ValueError):
            h.validate({'3':dict(success=1,trip=1)},[3],False)
        with self.assertRaises(ValueError):
            h.validate({'7':dict(success=1,trip=0,original=1,detected=0)},[7],False)
        with self.assertRaises(ValueError):h.check([],'C',False)

    def test_archived(self):
        path=h.T.HERE.parent/'revc/force/affordable/evidence/joint/late.jsonl'
        expected=[json.loads(s) for s in path.read_text().splitlines()]
        for arm,slot in [('reference','reference'),('C','guarded')]:
            r=h.case(arm,arm,23,c.LATE)
            exp=[x for x in expected if x['pair']==23 and x['design']==slot]
            self.assertEqual(len(exp),18)
            for z in exp:
                k=z['job']
                q=r if k in h.JOINT else r['axes'][z['device']%2]
                out=q['jobs'][str(k)]
                self.assertEqual(out['trip'],z['trip'])
                self.assertEqual(out.get('original',out['success']),z['success'])
                for name in ('travel_mm','relative_gf','peak_N','slide_mm'):
                    if name in z:self.assertAlmostEqual(out[name],z[name],places=8)
