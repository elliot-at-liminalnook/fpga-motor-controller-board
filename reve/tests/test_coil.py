"""Conservation, reflected lever properties and deliberate broken wire."""
import unittest
import numpy as np
from ..lab import coil as a
from .test_balance import rows,EVIDENCE,json,manifest


class Passive(unittest.TestCase):
    def test_disconnected(self):
        stem=a.Design(a.H,6,12000.,1.)
        x=stem.body()
        self.assertAlmostEqual(x.inertia,.18+36*.0048)
        self.assertAlmostEqual(x.drive,31.8)
        self.assertAlmostEqual(x.drive**2/x.resistance,155.57538461538)
        broken=stem.body(a.STRESS[2])
        self.assertEqual(broken.drive,0.)
        self.assertLess(a.evaluate(stem,a.STRESS[2])['rate'],1.)
        for m,k in a.OBJECTS:
            p=a.dynamics(broken,m,k)
            self.assertEqual(np.count_nonzero(p[4,:4]),0)
            self.assertEqual(np.count_nonzero(p[:4,4]),0)
            self.assertLess(np.max(np.linalg.eigvals(p).real),0.)

    def test_storage(self):
        for z in [a.Design(a.H,2.,2800.,1.),a.Design(a.S,3.,0.,1.)]:
            x=z.body()
            W=np.array([1.e-4,.003,.0002,.01,.1])
            for m,k in a.OBJECTS:
                dy=a.dynamics(x,m,k)@W
                q=.5*(a.energy(x,m,k,W+dy)-a.energy(x,m,k,W-dy))
                drop=x.drag*W[3]**2+4.*(W[1]-W[3])**2+x.resistance*W[4]**2
                self.assertAlmostEqual(q+drop,0.,places=9)
            trial=a.replay(z,a.NOM,.36,3097.)
            self.assertGreater(trial['winding_pct'],1.)

    def test_frozen_comparison(self):
        data=json.loads((EVIDENCE/'coil.json').read_text())
        for k in ('inputs','outputs'):self.assertEqual(manifest(data[k]),data[k])
        grid=rows('coil-grid')
        self.assertEqual(len(grid),810)
        self.assertEqual(len(rows('coil-chosen')),6)
        for c in rows('coil-chosen'):
            viable=[r for r in grid if r['core']==c['core'] and int(r['stroke_ok'])
                    and float(r['sag_max'])<=float(c['cap'])]
            peak=max(float(r['rate']) for r in viable)
            self.assertLessEqual(peak-float(c['rate']),.01)
        audit=rows('coil-audit')
        self.assertEqual(len(audit),240)
        for k,limit in [('root_error',1.e-10),('power_error',1.e-9),('time_error',.0002)]:
            self.assertLess(max(float(r[k]) for r in audit),limit)
